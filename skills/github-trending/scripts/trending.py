#!/usr/bin/env python3
"""抓取 GitHub Trending 榜单、或体检单个仓库的热度真伪。

用法示例：
  python3 trending.py                      # 今日全语言榜单
  python3 trending.py --since weekly -n 5  # 本周前 5
  python3 trending.py --language python    # 按语言
  python3 trending.py --spoken zh          # 中文项目
  python3 trending.py --new               # 最近 7 天新建、star 最多的仓库
  python3 trending.py --format json        # 机器可读
  python3 trending.py --inspect owner/repo # 热度体检：star 密度、活跃度、产物
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

UA = {
    "User-Agent": "Mozilla/5.0 (compatible; trending-skill/1.1)",
    "Accept": "text/html,application/vnd.github+json",
}


def http_get(url, timeout=25, retries=2):
    """带退避的 GET。403 且命中限流时立刻抛出，不做无意义重试。"""
    last = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", "replace")[:200]
            except Exception:
                pass
            if e.code in (403, 429) and "rate limit" in body.lower():
                raise RuntimeError("GitHub API 限流（403），稍后再试或改用 Trending 页面") from None
            last = "HTTP %s %s" % (e.code, body.replace("\n", " ")[:120])
            if e.code < 500:
                break
        except Exception as e:  # 超时、连接重置
            last = "%s: %s" % (type(e).__name__, e)
        if attempt < retries:
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(last or "未知网络错误")


def strip_tags(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()


def parse_trending(html):
    items = []
    for art in re.findall(r'<article class="Box-row">(.*?)</article>', html, re.S):
        m = re.search(r'<h2[^>]*>.*?href="/([^"]+)"', art, re.S)
        if not m:
            continue
        repo = m.group(1).replace(" ", "")
        desc = re.search(r'<p class="col-9[^"]*">(.*?)</p>', art, re.S)
        lang = re.search(r'itemprop="programmingLanguage">([^<]+)<', art)
        today = re.search(r"([\d,]+)\s*stars\s+(?:today|this week|this month)", art)
        total = re.search(r'href="/[^"]+/stargazers"[^>]*>\s*([\d,]+)', art, re.S)
        if not total:
            total = re.search(r"([\d,]+)\s*</a>\s*</span>", art)
        items.append({
            "repo": repo,
            "url": "https://github.com/" + repo,
            "description": strip_tags(desc.group(1)) if desc else "",
            "language": lang.group(1) if lang else "",
            "stars_period": today.group(1) if today else "",
            "stars_total": total.group(1) if total else "",
        })
    return items


def fetch_new(days=7, limit=10):
    """最近 N 天新建、按 star 排序的仓库（走 GitHub 搜索 API，可能被限流）。"""
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
    url = ("https://api.github.com/search/repositories?q=created:>%s"
           "&sort=stars&order=desc&per_page=%d" % (since, max(1, min(limit, 50))))
    try:
        data = json.loads(http_get(url))
    except Exception as e:
        return [], "搜索 API 不可用：%s" % e
    out = [{
        "repo": it["full_name"],
        "url": it["html_url"],
        "description": it.get("description") or "",
        "language": it.get("language") or "",
        "stars_period": "",
        "stars_total": str(it.get("stargazers_count", "")),
    } for it in data.get("items", [])]
    return out, ""


def _api(path):
    return json.loads(http_get("https://api.github.com" + path))


def inspect(repo):
    """体检一个仓库：star 密度、维护活跃度、是否有可运行产物。"""
    repo = repo.strip().strip("/").replace("https://github.com/", "")
    if repo.count("/") != 1:
        raise SystemExit("仓库参数格式应为 owner/repo，例如 kunkundi/crossdesk")

    info = _api("/repos/" + repo)
    created = datetime.fromisoformat(info["created_at"].replace("Z", "+00:00"))
    pushed = datetime.fromisoformat(info["pushed_at"].replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    age_days = max((now - created).days, 1)
    stars = info.get("stargazers_count", 0)

    try:
        rel = _api("/repos/%s/releases/latest" % repo)
        latest_release = rel.get("tag_name", "")
    except Exception:
        latest_release = ""

    report = {
        "repo": info["full_name"],
        "url": info["html_url"],
        "stars": stars,
        "forks": info.get("forks_count", 0),
        "open_issues": info.get("open_issues_count", 0),
        "age_days": age_days,
        "stars_per_day": round(stars / age_days, 1),
        "days_since_push": (now - pushed).days,
        "created_at": info["created_at"][:10],
        "pushed_at": info["pushed_at"][:10],
        "license": (info.get("license") or {}).get("spdx_id") or "无",
        "archived": info.get("archived", False),
        "has_issues": info.get("has_issues", True),
        "latest_release": latest_release,
        "description": info.get("description") or "",
    }

    flags = []
    if report["archived"]:
        flags.append("仓库已归档，不再维护")
    if report["days_since_push"] > 180:
        flags.append("超过半年没提交，热度可能是历史积累")
    if not latest_release:
        flags.append("没有 release，装起来大概率要自己编译")
    if report["age_days"] < 30 and stars > 5000:
        flags.append("新建不足一个月就有 5k star，需要看曲线（star-history）确认有没有投放")
    if report["open_issues"] > stars * 0.3 and stars > 1000:
        flags.append("issue 数与 star 比例偏高，可能在集中报 bug")
    report["flags"] = flags
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="daily", choices=["daily", "weekly", "monthly"])
    ap.add_argument("--language", default="")
    ap.add_argument("--spoken", default="", help="spoken_language_code，如 zh")
    ap.add_argument("-n", "--limit", type=int, default=10)
    ap.add_argument("--new", action="store_true", help="改查最近 N 天新建的高星仓库")
    ap.add_argument("--days", type=int, default=7, help="配合 --new 使用")
    ap.add_argument("--inspect", default="", metavar="OWNER/REPO", help="对一个仓库做热度体检")
    ap.add_argument("--format", default="md", choices=["md", "json"])
    a = ap.parse_args()

    if a.limit < 1:
        ap.error("-n 必须 ≥ 1")

    if a.inspect:
        try:
            rep = inspect(a.inspect)
        except SystemExit:
            raise
        except Exception as e:
            print("体检失败：%s" % e, file=sys.stderr)
            sys.exit(1)
        if a.format == "json":
            print(json.dumps(rep, ensure_ascii=False, indent=2))
            return
        print("## 热度体检：%s" % rep["repo"])
        print()
        print("| 指标 | 数值 |")
        print("|---|---|")
        print("| Star | %d（日均 %.1f） |" % (rep["stars"], rep["stars_per_day"]))
        print("| Fork / Issue | %d / %d |" % (rep["forks"], rep["open_issues"]))
        print("| 创建 / 最近提交 | %s / %s（%d 天前） |"
              % (rep["created_at"], rep["pushed_at"], rep["days_since_push"]))
        print("| 许可证 / 最新版本 | %s / %s |"
              % (rep["license"], rep["latest_release"] or "无 release"))
        if rep["description"]:
            print()
            print("简介：" + rep["description"])
        print()
        if rep["flags"]:
            print("风险点：")
            for f in rep["flags"]:
                print("- " + f)
        else:
            print("没发现明显异常；仍建议打开 star-history 看曲线是否平滑。")
        return

    if a.new:
        items, err = fetch_new(a.days, a.limit)
        title = "GitHub 新项目榜（最近 %d 天创建，按 star 排序）" % a.days
        if err:
            print(err, file=sys.stderr)
    else:
        url = "https://github.com/trending"
        q = []
        if a.since != "daily":
            q.append("since=" + a.since)
        if a.language:
            q.append("language=" + a.language)
        if a.spoken:
            q.append("spoken_language_code=" + a.spoken)
        if q:
            url += "?" + "&".join(q)
        try:
            items = parse_trending(http_get(url))
        except Exception as e:
            print("抓取失败：%s" % e, file=sys.stderr)
            sys.exit(1)
        if not items:
            print("页面结构可能变了：拿到 HTML 但解析出 0 条，先手动打开 %s 确认" % url,
                  file=sys.stderr)
        items = items[: a.limit]
        label = {"daily": "今日", "weekly": "本周", "monthly": "本月"}[a.since]
        title = "GitHub Trending（%s%s%s）" % (
            label,
            "／" + a.language if a.language else "",
            "／中文项目" if a.spoken == "zh" else "",
        )

    if a.format == "json":
        print(json.dumps({"title": title, "items": items}, ensure_ascii=False, indent=2))
        return

    print("## " + title)
    print()
    for i, it in enumerate(items, 1):
        gain = ("+%s★" % it["stars_period"]) if it["stars_period"] else ""
        total = ("共 %s★" % it["stars_total"]) if it["stars_total"] else ""
        meta = " · ".join(x for x in [it["language"], gain, total] if x)
        desc = it["description"].replace("|", "／")[:90]
        print("%d. [%s](%s) — %s" % (i, it["repo"], it["url"], meta))
        if desc:
            print("   %s" % desc)
    if not items:
        print("（本次没有取到数据，检查网络或稍后重试）")


if __name__ == "__main__":
    main()

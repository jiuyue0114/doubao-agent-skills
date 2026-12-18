#!/usr/bin/env python3
"""文本"AI 味"体检：连接词密度、套话、段落均匀度、句首重复、句长起伏。

用法：
  python3 style_check.py 原文.txt
  python3 style_check.py -            # 从标准输入读
  python3 style_check.py 原文.txt --json

只做统计与提示，不改文本。改完再跑一次，对比分数是否下降。
"""
import argparse
import json
import re
import sys
from statistics import mean, pstdev

CONNECTIVES = [
    "首先", "其次", "再次", "此外", "另外", "同时", "然而", "因此", "总之",
    "综上所述", "由此可见", "不难发现", "值得注意的是", "需要指出的是",
    "换句话说", "换言之", "总的来说", "综上所述", "第一", "第二", "最后",
]

CLICHES = [
    "让我们一起", "未来可期", "在当今社会", "随着社会的发展", "在现代社会",
    "在互联网时代", "众所周知", "不可否认", "毋庸置疑", "赋能", "抓手",
    "闭环", "底层逻辑", "颗粒度", "对齐", "拉通", "打法", "组合拳",
    "在生活的方方面面", "我们常常看到", "具有重要意义", "起到关键作用",
    "为……注入新动能", "按下加速键", "交出了一份答卷",
]

PUNCT_END = "。！？!?；;…"


def split_paragraphs(text):
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def split_sentences(text):
    parts = re.split(r"[。！？!?；;\n]+", text)
    return [p.strip() for p in parts if p.strip()]


def analyze(text):
    n_chars = len(re.sub(r"\s", "", text))
    paras = split_paragraphs(text)
    sents = split_sentences(text)

    para_lens = [len(re.sub(r"\s", "", p)) for p in paras] or [0]
    sent_lens = [len(s) for s in sents] or [0]

    conn_total = {}
    for w in CONNECTIVES:
        c = text.count(w)
        if c:
            conn_total[w] = c
    conn_count = sum(conn_total.values())

    cliche_hits = {}
    for w in CLICHES:
        # "为……注入新动能"这种带省略号的按首尾片段匹配
        if "……" in w:
            a, b = w.split("……", 1)
            c = len(re.findall(re.escape(a) + ".{0,12}" + re.escape(b), text))
        else:
            c = text.count(w)
        if c:
            cliche_hits[w] = c

    starts = {}
    for s in sents:
        key = s[:4]
        if len(key) >= 2:
            starts[key] = starts.get(key, 0) + 1
    repeated_starts = {k: v for k, v in starts.items() if v >= 3}

    para_cv = 0.0
    if len(para_lens) >= 3 and mean(para_lens) > 0:
        para_cv = pstdev(para_lens) / mean(para_lens)

    sent_cv = 0.0
    if len(sent_lens) >= 5 and mean(sent_lens) > 0:
        sent_cv = pstdev(sent_lens) / mean(sent_lens)

    issues = []
    per_100 = conn_count * 100 / max(n_chars, 1)
    if per_100 >= 1.2:
        issues.append(("高", "连接词过密：每 100 字 %.1f 个（%d 个，共 %d 字）"
                       % (per_100, conn_count, n_chars), conn_total))
    elif per_100 >= 0.6:
        issues.append(("中", "连接词偏多：每 100 字 %.1f 个" % per_100, conn_total))

    if cliche_hits:
        lvl = "高" if sum(cliche_hits.values()) >= 3 else "中"
        issues.append((lvl, "套话命中 %d 处" % sum(cliche_hits.values()), cliche_hits))

    if len(para_lens) >= 3 and para_cv < 0.25:
        issues.append(("中", "段落长度过于均匀（变异系数 %.2f），像按模板切出来的" % para_cv,
                       {"段落数": len(para_lens), "均长": round(mean(para_lens), 1)}))

    if len(sent_lens) >= 5 and sent_cv < 0.30:
        issues.append(("中", "句长起伏太小（变异系数 %.2f），缺长短交错" % sent_cv,
                       {"句数": len(sent_lens), "均长": round(mean(sent_lens), 1)}))

    if repeated_starts:
        issues.append(("中", "有句首重复出现 3 次以上", repeated_starts))

    if sents and sum(1 for s in sents if len(s) > 60) * 100 / len(sents) > 25:
        issues.append(("中", "超长句（>60 字）占比超过四分之一", {}))

    if not issues:
        issues.append(("低", "没有明显机器痕迹；仍建议通读一遍，看有没有空话", {}))

    score = 100
    for lvl, _msg, _detail in issues:
        score -= {"高": 18, "中": 8, "低": 0}[lvl]
    score = max(score, 10)

    return {
        "chars": n_chars,
        "paragraphs": len(paras),
        "sentences": len(sents),
        "avg_sentence_len": round(mean(sent_lens), 1) if sent_lens else 0,
        "connective_per_100": round(per_100, 2),
        "score": score,
        "issues": [{"level": l, "issue": m, "detail": d} for l, m, d in issues],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", help="文本文件路径，或 - 表示标准输入")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    text = sys.stdin.read() if a.path == "-" else open(a.path, encoding="utf-8").read()
    if not text.strip():
        print("输入为空", file=sys.stderr)
        sys.exit(1)

    r = analyze(text)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return

    print("字数 %d ｜ 段落 %d ｜ 句子 %d ｜ 平均句长 %.1f"
          % (r["chars"], r["paragraphs"], r["sentences"], r["avg_sentence_len"]))
    print("机器感评分：%d / 100（越低越像人写的）" % r["score"])
    print()
    for it in r["issues"]:
        print("[%s] %s" % (it["level"], it["issue"]))
        if it["detail"]:
            items = list(it["detail"].items())[:8]
            print("     " + "、".join("%s×%s" % (k, v) for k, v in items))
    print()
    print("改法：先删连接词与套话，再拆长句、打乱段长，最后补具体细节（不编造）。")


if __name__ == "__main__":
    main()

#!/usr/bin/env bash
# 复核 Sherlock 扫描出的命中项：逐个请求真实状态码与页面标题，剔除假命中。
# 用法: bash verify_hits.sh osint-out/xxx.txt
# 输出: 同目录下 xxx_verified.csv（状态码 / 站点 / URL / 标题）
# 说明: 每个 URL 只发一次请求（读正文同时取状态码），避免对站点重复施压。
set -uo pipefail

IN="${1:?用法: bash verify_hits.sh <sherlock 结果 txt>}"
[ -f "$IN" ] || { echo "[!] 文件不存在: $IN" >&2; exit 1; }

OUT="${IN%.txt}_verified.csv"
echo "status_code,site,url,title" > "$OUT"

total=0
n200=0

while IFS= read -r line; do
  site="${line%%:*}"
  url="${line#*: }"
  [ -n "$url" ] || continue
  total=$((total+1))

  # 一次请求：正文与状态码一起拿回，最后一行是状态码
  resp="$(curl -s -L --max-time 15 -A "Mozilla/5.0" -w $'\n%{http_code}' "$url" 2>/dev/null)"
  code="${resp##*$'\n'}"
  body="${resp%$'\n'*}"
  [[ "$code" =~ ^[0-9]{3}$ ]] || code="000"
  [ "$code" = "200" ] && n200=$((n200+1))

  title="$(printf '%s' "$body" | tr -d '\n\r' \
    | grep -oiE '<title[^>]*>[^<]{0,120}' | head -1 \
    | sed 's/<[^>]*>//g' | tr -d ',' | tr -s ' ')"
  echo "$code,$site,$url,$title" >> "$OUT"
  printf '%s  %-24s %s\n' "$code" "$site" "$title"
done < <(grep '^\[+\]' "$IN" | sed 's/^\[+\] //')

echo "---"
echo "共复核 $total 条，返回 200 的 $n200 条。"
echo "明细: $OUT"
echo "判定参考：200 且有正常标题 = 可能真实；404/410 = 假命中；"
echo "         200 但标题含 not found / 页面不存在 / 登录墙 = 假命中或无法确认。"

#!/usr/bin/env bash
# 用户名溯源：封装 Sherlock 的安装检查、检索与结果落盘
# 用法：
#   bash sherlock_search.sh <用户名>              # 全站检索
#   bash sherlock_search.sh <用户名> --safe       # 仅必查站点（快）
#   bash sherlock_search.sh <用户名> GitHub Reddit  # 指定站点
# 输出：osint-out/<用户名>_<时间戳>.txt 与 .csv
# 注意：无命中时 sherlock 不生成 csv，这是正常现象，txt 里会有完整过程记录。

set -uo pipefail

if [ $# -lt 1 ]; then
  echo "用法: bash sherlock_search.sh <用户名> [--safe | 站点名...]" >&2
  exit 2
fi

USERNAME="$1"; shift

if ! command -v sherlock >/dev/null 2>&1; then
  echo "[*] 未找到 sherlock，尝试安装 ..." >&2
  python3 -m pip install --quiet sherlock-project || {
    echo "[!] 安装失败：需要 Python 3.9+ 与 pip" >&2
    exit 1
  }
  export PATH="$HOME/.local/bin:$PATH"
fi

OUTDIR="$(pwd)/osint-out"
mkdir -p "$OUTDIR"
TS="$(date +%Y%m%d-%H%M%S)"
SAFE_NAME="$(printf '%s' "$USERNAME" | tr -c 'A-Za-z0-9._-' '_')"
BASE="$OUTDIR/${SAFE_NAME}_$TS"
CSVDIR="$OUTDIR/.tmp_$TS"
mkdir -p "$CSVDIR"

ARGS=("$USERNAME" --timeout 10)

if [ "${1:-}" = "--safe" ]; then
  for s in GitHub Reddit Instagram Twitter Telegram Steam Pinterest Medium; do
    ARGS+=(--site "$s")
  done
elif [ $# -gt 0 ]; then
  for s in "$@"; do
    ARGS+=(--site "$s")
  done
fi

echo "[*] 检索中：$USERNAME" >&2
sherlock "${ARGS[@]}" --csv --folderoutput "$CSVDIR" 2>&1 | tee "$BASE.txt" >/dev/null

STATUS=${PIPESTATUS[0]}
COUNT=$(grep -c '^\[+\]' "$BASE.txt" 2>/dev/null || true)
COUNT=${COUNT:-0}

if [ -f "$CSVDIR/$USERNAME.csv" ]; then
  mv "$CSVDIR/$USERNAME.csv" "$BASE.csv"
fi
rmdir "$CSVDIR" 2>/dev/null || true

echo "用户名: $USERNAME"
echo "命中数: $COUNT"
if [ "$COUNT" -gt 0 ]; then
  echo "--- 命中站点 ---"
  grep '^\[+\]' "$BASE.txt"
  echo "（提示：部分站点对任意用户名都返回页面，需人工点开确认）"
fi
echo "过程日志: $BASE.txt"
[ -f "$BASE.csv" ] && echo "结构化结果: $BASE.csv"

if [ "$STATUS" -ne 0 ]; then
  echo "[!] 检索过程有非零退出码 $STATUS，可能是个别站点超时或限流" >&2
fi
exit 0

#!/usr/bin/env bash
# 从模板创建一个可编译的 Compose 工程。
#
# 用法：bash scripts/new_project.sh <目标目录> [--package com.foo.bar] [--app-name 显示名]
# 例：  bash scripts/new_project.sh ~/proj/MyApp --package com.jiuyue.myapp --app-name 我的应用
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TEMPLATE="$HERE/assets/template"

TARGET=""; PKG="com.example.demoapp"; APP="DemoApp"
[[ $# -ge 1 ]] || { echo "用法: $0 <目标目录> [--package 包名] [--app-name 名称]" >&2; exit 2; }
TARGET="$1"; shift
while [[ $# -gt 0 ]]; do
  case "$1" in
    --package) PKG="$2"; shift 2 ;;
    --app-name) APP="$2"; shift 2 ;;
    *) echo "未知参数: $1" >&2; exit 2 ;;
  esac
done

[[ "$PKG" =~ ^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+$ ]] || { echo "包名不合法: $PKG（需全小写，至少两段）" >&2; exit 2; }

mkdir -p "$TARGET"
rsync -a --exclude build --exclude .gradle "$TEMPLATE/" "$TARGET/"

# 包名：目录结构 + 代码 + 构建脚本
OLD_PKG=com.example.demoapp
if [[ "$PKG" != "$OLD_PKG" ]]; then
  OLD_PATH="$TARGET/app/src/main/java/${OLD_PKG//./\/}"
  NEW_PATH="$TARGET/app/src/main/java/${PKG//./\/}"
  mkdir -p "$(dirname "$NEW_PATH")"
  mv "$OLD_PATH" "$NEW_PATH"
  grep -rl "$OLD_PKG" "$TARGET" | while read -r f; do
    sed -i.bak "s|$OLD_PKG|$PKG|g" "$f" && rm -f "$f.bak"
  done
fi

# 应用名
if [[ "$APP" != "DemoApp" ]]; then
  sed -i.bak "s|>DemoApp<|>$APP<|g" "$TARGET/app/src/main/res/values/strings.xml" && rm -f "$TARGET/app/src/main/res/values/strings.xml.bak"
  sed -i.bak "s|text = \"DemoApp\"|text = \"$APP\"|" "$TARGET/app/src/main/java/${PKG//./\/}/MainActivity.kt" \
    && rm -f "$TARGET/app/src/main/java/${PKG//./\/}/MainActivity.kt.bak"
fi

echo "已创建：$TARGET"
echo "  包名：$PKG"
echo "  应用名：$APP"
echo "下一步：bash $(dirname "${BASH_SOURCE[0]}")/build_apk.sh $TARGET"

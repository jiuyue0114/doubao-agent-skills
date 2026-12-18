#!/usr/bin/env bash
# 构建 debug APK 并自检（aapt2 badging + apksigner verify + sha256）。
#
# 用法：bash scripts/build_apk.sh <工程目录> [--root <工具链根目录>] [--release]
# 前置：先跑 scripts/setup_env.sh
set -euo pipefail

ROOT="$HOME/android"
PROJ=""; VARIANT="assembleDebug"
[[ $# -ge 1 ]] || { echo "用法: $0 <工程目录> [--root 路径] [--release]" >&2; exit 2; }
PROJ="$1"; shift
while [[ $# -gt 0 ]]; do
  case "$1" in
    --root) ROOT="$2"; shift 2 ;;
    --release) VARIANT="assembleRelease"; shift ;;
    *) echo "未知参数: $1" >&2; exit 2 ;;
  esac
done

export JAVA_HOME="$ROOT/jdk17"
export PATH="$JAVA_HOME/bin:$PATH"
export ANDROID_HOME="$ROOT/sdk"
export ANDROID_SDK_ROOT="$ANDROID_HOME"
export GRADLE_USER_HOME="${GRADLE_USER_HOME:-$ROOT/gradle-home}"

# 环境里常有空的代理变量，Java 会解析失败直接退出
unset HTTP_PROXY HTTPS_PROXY http_proxy https_proxy ALL_PROXY all_proxy || true

GRADLE_BIN="$(ls -d "$ROOT"/gradle-*/bin/gradle 2>/dev/null | head -1)"
[[ -x "$GRADLE_BIN" ]] || { echo "未找到 Gradle，请先运行 scripts/setup_env.sh" >&2; exit 1; }

JVMARGS="-Xmx1280m -Dfile.encoding=UTF-8"
if [[ -f "$ROOT/truststore.jks" ]]; then
  JVMARGS="$JVMARGS -Djavax.net.ssl.trustStore=$ROOT/truststore.jks -Djavax.net.ssl.trustStorePassword=changeit"
fi
if [[ -f "$ROOT/truststore.jks" ]]; then export GRADLE_OPTS="-Djavax.net.ssl.trustStore=$ROOT/truststore.jks -Djavax.net.ssl.trustStorePassword=changeit"; fi

printf 'sdk.dir=%s\n' "$ANDROID_HOME" > "$PROJ/local.properties"

cd "$PROJ"
"$GRADLE_BIN" --no-daemon "-Dorg.gradle.jvmargs=$JVMARGS" \
  "-Dkotlin.daemon.jvmargs=-Xmx768m ${JVMARGS#-Xmx1280m }" "$VARIANT"

APK=$(ls -t app/build/outputs/apk/*/*.apk 2>/dev/null | head -1)
[[ -n "$APK" ]] || { echo "构建结束但没找到 APK" >&2; exit 1; }

BT_DIR="$(ls -d "$ANDROID_HOME"/build-tools/* | sort -V | tail -1)"
echo
echo "APK: $APK  ($(du -h "$APK" | cut -f1))"
"$BT_DIR/aapt2" dump badging "$APK" | grep -E "^package|^minSdkVersion|^targetSdkVersion|^application-label:" | head -5
"$BT_DIR/apksigner" verify "$APK" && echo "签名校验: 通过"
sha256sum "$APK"

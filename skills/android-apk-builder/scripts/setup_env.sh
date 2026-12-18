#!/usr/bin/env bash
# 一次性安装安卓构建工具链：Temurin JDK17 + Gradle 8.13 + SDK 三件套。
# 不依赖 sdkmanager（它在本环境会因代理变量/TLS 中间人报错），直接用官方 zip 解包。
#
# 用法：bash scripts/setup_env.sh [--root <安装根目录>] [--force]
# 默认根目录：$HOME/android
set -euo pipefail

ROOT="$HOME/android"
FORCE=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --root) ROOT="$2"; shift 2 ;;
    --force) FORCE=1; shift ;;
    *) echo "未知参数: $1" >&2; exit 2 ;;
  esac
done

JDK_VER=17
GRADLE_VER=8.13
BT_VER=35.0.0
BT_ZIP=build-tools_r35_linux.zip
PLAT_ZIP=platform-35_r01.zip
PT_ZIP=platform-tools_r35.0.2-linux.zip

mkdir -p "$ROOT/dl" "$ROOT/sdk/cmdline-tools" "$ROOT/sdk/build-tools" "$ROOT/sdk/platforms"
cd "$ROOT/dl"

need() { [[ $FORCE -eq 1 || ! -e "$1" ]]; }

# 1. JDK17
if need "$ROOT/jdk17/bin/java"; then
  echo "[1/4] 下载 Temurin JDK$JDK_VER"
  curl -fsSL -o jdk17.tar.gz "https://api.adoptium.net/v3/binary/latest/$JDK_VER/ga/linux/x64/jdk/hotspot/normal/eclipse"
  mkdir -p "$ROOT/jdk17"
  tar xzf jdk17.tar.gz -C "$ROOT/jdk17" --strip-components=1
fi
"$ROOT/jdk17/bin/java" -version 2>&1 | head -1

# 2. Gradle
if need "$ROOT/gradle-$GRADLE_VER/bin/gradle"; then
  echo "[2/4] 下载 Gradle $GRADLE_VER"
  curl -fsSL -o gradle.zip "https://services.gradle.org/distributions/gradle-$GRADLE_VER-bin.zip"
  unzip -q -o gradle.zip -d "$ROOT"
fi

# 3. SDK 组件（zip 直下，绕开 sdkmanager）
dl_google() { curl -fsSL -o "$1" "https://dl.google.com/android/repository/$1"; }

if need "$ROOT/sdk/build-tools/$BT_VER/aapt2"; then
  echo "[3/4] 下载 build-tools $BT_VER"
  dl_google "$BT_ZIP"
  rm -rf /tmp/abt && mkdir -p /tmp/abt && unzip -q -o "$BT_ZIP" -d /tmp/abt
  mv /tmp/abt/android-* "$ROOT/sdk/build-tools/$BT_VER"
fi

if need "$ROOT/sdk/platforms/android-35/android.jar"; then
  echo "[3/4] 下载 platform android-35"
  dl_google "$PLAT_ZIP"
  unzip -q -o "$PLAT_ZIP" -d "$ROOT/sdk/platforms"
fi

if need "$ROOT/sdk/platform-tools/adb"; then
  echo "[3/4] 下载 platform-tools"
  dl_google "$PT_ZIP"
  unzip -q -o "$PT_ZIP" -d "$ROOT/sdk"
fi

# 4. TLS 信任库：出口若做中间人，JDK 自带 cacerts 不认网关根证书，Gradle 会报
#    "Plugin ... was not found"（即使 curl 能下载）。把网关根证书导入副本后由构建脚本指过去。
if need "$ROOT/truststore.jks"; then
  echo "[4/4] 生成 TLS 信任库"
  cp "$ROOT/jdk17/lib/security/cacerts" "$ROOT/truststore.jks"
  for host in dl.google.com repo.maven.apache.org services.gradle.org; do
    timeout 30 openssl s_client -connect "$host:443" -showcerts </dev/null 2>/dev/null \
      | awk '/BEGIN CERT/{n++} n==2' | awk '/BEGIN/,/END/' > /tmp/_ca.pem || true
    if [[ -s /tmp/_ca.pem ]]; then
      "$ROOT/jdk17/bin/keytool" -importcert -noprompt -alias "ca-$host" \
        -file /tmp/_ca.pem -keystore "$ROOT/truststore.jks" -storepass changeit >/dev/null 2>&1 || true
    fi
  done
fi

echo
echo "环境就绪："
echo "  JAVA_HOME=$ROOT/jdk17"
echo "  ANDROID_HOME=$ROOT/sdk"
echo "  GRADLE=$ROOT/gradle-$GRADLE_VER/bin/gradle"
"$ROOT/sdk/build-tools/$BT_VER/aapt2" version
du -sh "$ROOT/jdk17" "$ROOT/sdk" "$ROOT/gradle-$GRADLE_VER" 2>/dev/null

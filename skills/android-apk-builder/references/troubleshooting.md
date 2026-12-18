# 构建报错处置

按报错原文查，不要按症状猜。

## 环境与 SDK

**`Error: The proxy server URL extracted from HTTP_PROXY or HTTPS_PROXY environment variable could not be parsed`**
环境里有空的代理变量，Java 解析空串报错。
`unset HTTP_PROXY HTTPS_PROXY http_proxy https_proxy ALL_PROXY all_proxy`

**`Warning: Failed to download any source lists!` / `Failed to find package 'platform-tools'`**
sdkmanager 连不上 dl.google.com 的清单（TLS 中间人或不稳定）。
处置：不要用 sdkmanager，直接下 zip 并按目录结构解开（`setup_env.sh` 就是这么做的）：
- `build-tools_r35_linux.zip` → `<sdk>/build-tools/35.0.0/`（zip 内目录名是 `android-15`，要改名）
- `platform-35_r01.zip` → `<sdk>/platforms/android-35/`
- `platform-tools_r35.0.2-linux.zip` → `<sdk>/platform-tools/`

**`SDK location not found`**
工程根目录缺 `local.properties`，写 `sdk.dir=<ANDROID_HOME 绝对路径>`。

## Gradle 与插件

**`Plugin [id: 'com.android.application', version: 'X'] was not found in any of the following sources`**
两种情况，先分清：
1. 版本号不存在 → 查 `maven-metadata.xml`（见 SKILL.md 坑 3）；
2. 版本存在但下载失败 → 看 `--debug` 日志里有没有 `Connecting to dl.google.com/...:443` 之后立刻 `Shutdown connection`。这是 TLS 握手中断，即中间人证书不受信。用 `keytool -importcert` 把网关根证书导入 cacerts 副本，再用 `-Djavax.net.ssl.trustStore` 指向副本。

**`Unsupported class file major version` / `Unsupported Java`**
JDK 版本与 AGP 不匹配。AGP 8.x 必须 JDK 17+，JDK 11 会直接失败。

**`Could not resolve androidx.compose...`**
依赖仓库没配或网络问题。`settings.gradle.kts` 里 `google()` 必须在 `mavenCentral()` 之前。

**`Daemon disappeared` / 构建卡死 / `OutOfMemoryError`**
内存不够。降 `org.gradle.jvmargs`（1280m）、`kotlin.daemon.jvmargs`（768m），必要时加 `--no-daemon`、`--max-workers=2`。

## 打包与签名

**`Unable to strip the following libraries ... packaging them as they are`**
警告非错误，NDK 缺失导致没法裁符号，可以忽略。

**安装时报 `解析软件包时出现问题`**
APK 未完整下载或签名损坏。重新 `apksigner verify`；分发给别人时确认对方系统版本 ≥ minSdk（26 = Android 8.0）。

**`INSTALL_FAILED_UPDATE_INCOMPATIBLE`**
同一包名已用另一份 debug 签名装过。先卸载旧包，或换 `applicationId`。

## 上架相关（不是构建问题）

- 商店要求 **APP 备案号**（工信部），个人主体可办，找接入商代提交；单机应用或服务器在境外的另有通道；
- 需要 release 签名、隐私政策、权限最小化说明；
- `debug` 包永远不能上架。

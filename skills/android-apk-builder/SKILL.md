---
name: android-apk-builder
display_name: "安卓打包流水线"
description: 在 Linux 无图形环境下从零搭好安卓构建工具链，并把 Kotlin/Jetpack Compose 工程编译成可安装的 APK，含签名校验与常见报错处置。用户要"打个安卓包""把这段代码做成 App""从零开发一个安卓应用""帮我出个 APK""安卓环境装不上/构建失败"时使用；也用于把网页或脚本能力包成手机端应用。
---

# 安卓打包流水线

## 何时走这条流水线

用户要一个能装到手机上的 APK、要复现"从零开发安卓 App"、或安卓构建报错卡住时。全程不需要图形界面、不需要模拟器，命令行为准。

## 三步走

```bash
# 1. 装工具链（首次约 1.1 GB，之后幂等跳过）
bash scripts/setup_env.sh                 # 默认装到 ~/android，--root 可改

# 2. 从模板生成工程
bash scripts/new_project.sh <目标目录> --package com.your.name --app-name "应用名"

# 3. 构建 + 自检（输出 APK 路径、badging、签名结果、sha256）
bash scripts/build_apk.sh <目标目录>
```

产物路径：`<工程>/app/build/outputs/apk/debug/app-debug.apk`。

## 模板里是什么

`assets/template/` 是一个已实测可编译的最小工程：Kotlin 2.0.21 + AGP 8.11.2 + Gradle 8.13 + Compose BOM 2024.10.00，单 Activity（ComponentActivity + setContent），minSdk 26 / targetSdk 35，无 XML 布局、无第三方图标。改界面就改 `app/src/main/java/<包名>/MainActivity.kt`。

要加权限就改 `app/src/main/AndroidManifest.xml`；要加依赖就改 `app/build.gradle.kts` 的 `dependencies {}`，别动 `compileSdk`。

## 必须知道的四个坑

按出现频率排序，全部在真实环境踩过：

1. **空代理变量**：`sdkmanager` 一启动就 `proxy server URL could not be parsed`。执行前 `unset HTTP_PROXY HTTPS_PROXY http_proxy https_proxy ALL_PROXY all_proxy`。脚本里已处理。
2. **TLS 中间人**：Gradle 报 `Plugin [id: 'com.android.application' ...] was not found`，但 curl 下同一个 pom 返回 200。原因是出口网关签了自己的根证书，JDK 的 `cacerts` 不认，握手直接断。`setup_env.sh` 会把网关根证书导入 `truststore.jks`，`build_apk.sh` 用 `-Djavax.net.ssl.trustStore` 指过去。
3. **AGP 版本不存在**：别凭记忆写版本号。查真实版本：
   `curl -s https://dl.google.com/dl/android/maven2/com/android/tools/build/gradle/maven-metadata.xml | grep -o '<version>8\.[0-9.]*</version>' | tail`
   AGP 与 Gradle 有硬绑定（AGP 8.11+ 需 Gradle 8.13+）。
4. **内存不足**：2 核 3 GB 的机器要限制堆，模板已设 `-Xmx1280m`，Kotlin 守护进程 `-Xmx768m`。别把 Gradle 并发开太高。

更多报错与处置见 `references/troubleshooting.md`，只在真的报错时读。

## 交付方式

- APK 用 present_files 交付，同时把 sha256 和 `aapt2 dump badging` 的包名/版本读给用户；
- 源码目录打包成 zip 一并交付，方便用户在自己电脑的 Android Studio 里继续改；
- 明确说清 debug 包的限制：debug 签名不能上架、不同机器的 debug 签名不同、覆盖安装会失败。

## 边界

- 不代为提交应用商店；上架涉及 APP 备案（工信部）+ 商店审核，需用户主体材料；
- 打 release 包必须先有用户的 keystore，不要用 debug 签名冒充正式包；
- 不在 APK 里塞任何未说明的权限、统计 SDK 或网络请求。

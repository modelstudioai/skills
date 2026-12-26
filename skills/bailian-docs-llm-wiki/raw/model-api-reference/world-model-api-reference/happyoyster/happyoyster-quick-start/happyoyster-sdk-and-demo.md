---
source_url: https://help.aliyun.com/zh/model-studio/happyoyster-sdk-and-demo
---

# 下载 SDK 与 Demo

下载 HappyOyster 各端客户端 SDK 与服务端 Demo 参考实现。

<a id="客户端-sdk-与-demo"></a>

<a id="ho-sdk-client"></a>

## 客户端 SDK 与 Demo

SDK 封装了 RTC 连接与 Travel 控制，开箱即用。请根据您的目标平台选择对应 SDK 文档：

| 平台 | 接入指南 | API 参考 | SDK 包 | Demo |
| --- | --- | --- | --- | --- |
| Android | [接入指南](../../../../_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md) | [API 参考](../../../../_short/happyoyster-android-sdk-api-reference-2e55bd454caa0124.md) | [Maven：cn.happyoyster:opensdk](https://central.sonatype.com/artifact/cn.happyoyster/opensdk) (`cn.happyoyster:opensdk:0.3.3`) | [源码](https://github.com/Future-Living-Lab/happyoyster-sdk-demo-android/blob/main/README.zh-CN.md) ｜ [Playground体验](../../../../_short/happyoyster-android-playground-guide-9f72e5f97e240161.md) |
| iOS | [接入指南](../../../../_short/happyoyster-ios-sdk-integration-guide-41ea7eabc2facd22.md) | [API 参考](../client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md) | [HappyOysterSDK 0.3.1](https://github.com/Future-Living-Lab/happy-oyster-sdk-ios/tree/0.3.1)（CocoaPods 从 Git 引入，或使用 Swift Package Manager） | [源码](https://github.com/Future-Living-Lab/happyoyster-sdk-demo-ios) |
| Web | [接入指南](../../../../_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md) | [API 参考](../client-sdk/web-sdk/happyoyster-web-sdk-api-reference.md) | [npm包：@happy-oyster/js-sdk](https://www.npmjs.com/package/@happy-oyster/js-sdk) | [开箱即用的前端Demo（附带Node服务）](https://github.com/Future-Living-Lab/happyoyster-sdk-demo-web/blob/main/README.zh-CN.md) |

Web 接入指南以 Adventure 1.5 为例。使用 Adventure 1.5 时，通过 `sendCommand` 的 `interaction` 字段发送[预设动作](../client-sdk/happyoyster-adventure-control-commands.md)。如需发送自由文本指令，请使用 Android、Web 或 iOS SDK 的 `sendInstruct`，或调用[发送自由文本指令 API](../../../../_short/happyoyster-adventure-instruct-travel-api-refere-ccf96f037fe5f95d.md)。

<a id="服务端-demo"></a>

<a id="ho-sdk-server"></a>

## 服务端 Demo

服务端 Demo 通过 `/server-api/*` 演示 temporary API Key（token）签发、一次性 `ticket` 换取，以及 World、历史、产物等服务端接口逻辑，供您自建后端参考。

| 服务端 | Demo |
| --- | --- |
| Node | [Node服务端参考实现](https://github.com/Future-Living-Lab/happyoyster-sdk-demo-node/blob/main/docs/zh/README.md) |
| Python | [Python服务端参考实现](https://github.com/Future-Living-Lab/happyoyster-sdk-demo-python/blob/main/docs/zh/README.md) |

> **说明**
>
> **生产环境请在自有后端实现**，不要直接依赖 Demo 中的服务。

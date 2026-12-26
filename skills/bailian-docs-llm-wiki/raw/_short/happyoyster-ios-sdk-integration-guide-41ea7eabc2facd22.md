---
source_url: https://help.aliyun.com/zh/model-studio/happyoyster-ios-sdk-integration-guide
---

# HappyOyster iOS SDK 接入指南

本文是 iOS 集成方的最短上手路径：从初始化，到画面出来，到发送控制指令，再到结束体验。完整的方法签名、字段、错误码以 iOS SDK API Reference 为准。

完整的方法签名、字段、错误码以 [HappyOyster iOS SDK API Reference](../model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md) 为准。

<a id="你将完成什么"></a>

<a id="ho-ios-bp-s0h"></a>

## 你将完成什么

一次“进入世界 → 实时视频体验 → 互动 → 结束”的最小闭环。运行时入口是全局的 `HappyOysterEngine.shared`，以及它创建出的单次会话句柄 `OysterTravel`。

<a id="code-block"></a>

```text
HappyOysterEngine.shared: initialize → updateToken → createTravel
OysterTravel:             videoView / events → start → sendInstruct / sendCommand → end
```

<a id="环境要求"></a>

<a id="ho-ios-bp-s1h"></a>

## 环境要求

| 项 | 要求 |
| --- | --- |
| 最低系统 | iOS 15.0+ |
| 语言 | Swift（`async/await`） |
| 线程 | 公开接口 `@MainActor`，在主线程调用 |
| 引入 | `import HappyOysterSDK`（聚合入口，已 `@_exported` Core + World） |

> **说明**
>
> 实时通信（AliRTC）由 SDK 内部封装，集成方无需直接接触 RTC API。

<a id="通过-cocoapods-引入-sdk"></a>

<a id="ho-ios-bp-s1ah"></a>

### 通过 CocoaPods 引入 SDK

在 `Podfile` 中通过 Git 引入 SDK。以下示例将 SDK 和各个 subspec 固定在 `0.3.1` 标签；RTC 厂商依赖仍从 CocoaPods 公开源解析。

<a id="code-block-2"></a>

```ruby
source 'https://cdn.cocoapods.org/'

platform :ios, '15.0'
use_frameworks!

target 'YourApp' do
  sdk_source = { :git => 'https://github.com/Future-Living-Lab/happy-oyster-sdk-ios.git', :tag => '0.3.1' }
  # 聚合入口（Core + World），import HappyOysterSDK 一行即用。
  pod 'HappyOysterSDK', sdk_source
  # 可选：默认 UI 组件（视频视图、操控 HUD）。
  pod 'HappyOysterSDK/UI', sdk_source
  # 视频流 + AliRTC 引擎适配器（已依赖 Stream，无需单独声明）。
  pod 'HappyOysterSDK/StreamAliRTC', sdk_source

  # RTC 厂商二进制：SDK 弱引用、不随 SDK 分发，由集成方自行引入（CocoaPods 公开源）。
  pod 'AliVCSDK_ARTC', '7.11.0'
end
```

执行 `pod install` 后，打开生成的 `.xcworkspace`。后续安装沿用 `Podfile.lock` 锁定的提交。若省略 `:tag`，首次安装会拉取默认分支的最新提交，之后可通过 `pod update HappyOysterSDK` 更新。

> **说明**
>
> 引入 `HappyOysterSDK/StreamAliRTC` 时 **`AliVCSDK_ARTC` 为必需**：缺失时 SDK 会静默回落 Loopback——能连上、状态走到 `running`，但**黑屏不报错**。

<a id="通过-swift-package-manager-引入-sdk"></a>

### 通过 Swift Package Manager 引入 SDK

在 Xcode 中添加 [HappyOyster iOS SDK](https://github.com/Future-Living-Lab/happy-oyster-sdk-ios.git)，选择 `0.3.1` 标签。将 `HappyOysterSDK` 和 `HappyOysterStreamAliRTC` 加入 App target，按需添加 `HappyOysterUI`。从厂商 iOS 发行包中将 `AliVCSDK_ARTC.framework` 和 `alivcffmpeg.framework` 加入同一 target，并设为 **Embed & Sign**。

<a id="鉴权模型-两类凭证"></a>

<a id="ho-ios-bp-s2h"></a>

## 鉴权模型（两类凭证）

SDK 自己**不获取、不刷新**任何凭证，全部由你注入：

| 凭证 | 来源 | 用途 | 注入方式 |
| --- | --- | --- | --- |
| **HTTP 鉴权 token** | 你的 App 从**自家后端**获取 | SDK 调用网关的通用鉴权（长期、需续期） | `updateToken(_:)`，SDK 只存最新一个 |
| **一次性 ticket** | 你的服务端经 Travel 凭证接口换取后下发 | 仅用于一次体验，用完即失效 | 作为 `createTravel(ticket:)` 入参 |

> **说明**
>
> 两者**不可混用**：`updateToken` 是通用鉴权，`ticket` 是一次性入房凭证。AK / 签名密钥只存在于你的服务端，客户端永不接触。

<a id="接入步骤"></a>

<a id="ho-ios-bp-s3h"></a>

## 接入步骤

生命周期：**配置麦克风权限 → 初始化 → 注入 token → 创建会话 → 挂载视频并订阅事件 → 开始播放 → 互动 → 结束体验**。

<a id="step-1-配置麦克风权限"></a>

<a id="ho-ios-bp-s3ah"></a>

### Step 1：配置麦克风权限

AliRTC 使用本地音频采集维持实时数据通道。在 App 的 `Info.plist` 中添加 `NSMicrophoneUsageDescription`，并在开始体验前处理用户拒绝授权的情况。未配置用途说明时，[iOS 会在访问麦克风时终止 App](https://developer.apple.com/documentation/avfaudio/avaudioapplication/requestrecordpermission%28completionhandler%3A%29)。

<a id="code-block-3"></a>

```xml
<key>NSMicrophoneUsageDescription</key>
<string>进入世界时需要访问麦克风，以维持实时互动连接。</string>
```

<a id="step-2-初始化-sdk"></a>

<a id="ho-ios-bp-s3bh"></a>

### Step 2：初始化 SDK

调用其他 API 前先执行 `initialize(config:)`，SDK 会自动注册流引擎。空闲时可重新初始化以切换网关或模型，已注入的 token 保留；有进行中的体验时，本调用会被忽略，需先 `end()`。

<a id="code-block-4"></a>

```swift
let engine = HappyOysterEngine.shared
engine.initialize(config: OysterConfig(
    apiHost: "[workspace-id].[region].maas.aliyuncs.com",  // 百炼网关地址
    model: "happyoyster-1.5-adventure"                     // 必须与 World 所属模型及版本一致
))
// 可选：覆盖日志级别 / 信令回调超时
// OysterConfig(apiHost: "…", model: "…", logLevel: .debug, callbackTimeoutMs: 30_000)

// apiHost 与 model 都必填、都没有默认值：HappyOyster 按模式拆成了不同子模型，
// 模型名（含版本）取值见 HappyOyster 系列模型文档，须与 token 同账号、同区域。
```

<a id="step-3-注入-http-鉴权-token-push"></a>

<a id="ho-ios-bp-s3ch"></a>

### Step 3：注入 HTTP 鉴权 token（push）

从你自己的后端取百炼临时 API Key 后注入。过期后重新获取并再次注入即可。

<a id="code-block-5"></a>

```swift
let token = await fetchTokenFromYourBackend()
engine.updateToken(token)
```

<a id="step-4-创建会话句柄"></a>

<a id="ho-ios-bp-s3dh"></a>

### Step 4：创建会话句柄

用一次性 `ticket` 创建 `OysterTravel`。**此时尚未建连**，视频视图已可取用。

<a id="code-block-6"></a>

```swift
let travel = try engine.createTravel(ticket: ticket)
```

<a id="step-5-挂载视频-订阅事件"></a>

<a id="ho-ios-bp-s3eh"></a>

### Step 5：挂载视频 + 订阅事件

SDK 出视图、宿主摆放；`start()` 前就订阅事件，避免漏掉早期状态。

<a id="code-block-7"></a>

```swift
containerView.addSubview(travel.videoView)     // SwiftUI 用 OysterVideoView(travel:)

let eventTask = Task {
    for await event in travel.events {
        switch event {
        case .statusChanged(let status): render(status)   // running / paused / ended / failed…
        case .error(let error):          handle(error)    // error.code / error.kind 见 API Reference
        }
    }
}
```

<a id="step-6-开始体验"></a>

<a id="ho-ios-bp-s3fh"></a>

### Step 6：开始体验

建连并开始播放。成功后 SDK **内部自动**维持实时连接与状态轮询，状态经 `events` 透出。

<a id="code-block-8"></a>

```swift
let data = try await travel.start()
// data.encryptedTravelId —— 本次体验的标识，问题排查 / 服务端对账时使用
// data.encryptedWorldId  —— 本次进入的世界标识
// data.mode              —— adventure（世界探索）/ directing（实时导演）/ acting（角色演绎）
// data.model             —— 服务端为本次体验选定的模型，可能为 nil
// data.maxExperienceTimeSec —— 服务端实际获准时长（秒），可能为 nil
// data.aspectRatio       —— 画幅（"9:16" / "16:9"）；仅 acting 有值，用于决定播放器方向
```

> **说明**
>
> `start(maxExperienceTimeSec:)` 只对 Adventure 生效。1.0 支持 60、90、120 秒；1.5 支持 60–600 秒的任意整数（含端点）；两个版本默认均为 60 秒。用 `data.maxExperienceTimeSec` 显示实际获准时长，以服务端返回的 `ended` 状态判断体验是否结束。

`ticket` 必须由你的服务端使用 World 所属的模型和版本换取，并与 Step 2 初始化时配置的 `model` 一致。Adventure 1.0 和 1.5 是不同入口，仅匹配 `mode=adventure` 不够。`start()` 会把 `ticket` 发往当前模型的网关路由，不匹配时进房失败。

切换模式或版本前，用对应模型重新 `initialize()`，无须 `cleanup()` 或重新 `updateToken`：

<a id="code-block-9"></a>

```swift
HappyOysterEngine.shared.initialize(config: OysterConfig(
    apiHost: "…", model: "happyoyster-1.0-acting"))   // 换成本次 World 所属的模型
```

SDK 不会预先校验 `ticket` 与模型是否匹配。只接入一个模型版本的 App 初始化一次即可。

> **说明**
>
> 若有进行中的体验，重复调用 `initialize()` 会被忽略并告警，需先 `end()` 再切。

<a id="step-7-实时互动-按模式选择"></a>

<a id="ho-ios-bp-s3gh"></a>

### Step 7：实时互动（按模式选择）

`start()` 返回时画面可能尚未就绪。等到 `.running` 后，再根据 `data.mode` 和 `data.model` 开放交互。Adventure 1.0 和 1.5 都支持方向、视角与动作控制；要发送 1.5 的原始动作键，可使用 `interactionKey`，例如 `WAVE`。

Adventure 1.5、实时导演的 `simple` 模式及角色演绎支持文本指令，Adventure 1.0 不支持。实时导演的 `simple` 模式和角色演绎暂停时，SDK 只缓存最新一条文本并返回 `accepted=false`，不会自动恢复；恢复或回溯到 `.running` 后，SDK 尝试补发。

<a id="code-block-10"></a>

```swift
// 操控按钮回调：以 Adventure 1.5 为例。
if travel.status == .running, data.model == "happyoyster-1.5-adventure" {
    travel.sendCommand(OysterAdventureCommand(translation: .front, interactionKey: "WAVE"))
}

// 文本按钮回调。supportsText 由应用按模型和创建方式确定。
if supportsText, travel.status == .running {
    let receipt = try await travel.sendInstruct(content: "镜头转向城堡，主角开始奔跑")
    if receipt.accepted { print("指令已受理") }
}
```

对于 Adventure 1.5，`accepted=true` 只表示指令已受理。执行结果请通过[查询 Travel 状态](happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md)查看 `userInstructions`。

`sendCommand` 内部按 42ms（24FPS）周期做 latest-wins 节流，宿主可以高频调用：

-   跳跃、攻击、蹲下、冲刺等单次动作只调用一次。
-   移动和视角在按住期间持续调用，松开时直接停止调用。
-   不需要在松开时发送 `none` 或调用 `flushCommands()`；SDK 也不会主动生成停止指令，服务端会在实时通道不再收到消息后自行结束动作。

<a id="step-8-暂停-恢复-回溯-按模式"></a>

<a id="ho-ios-bp-s3ih"></a>

### Step 8：暂停 / 恢复 / 回溯（按模式）

<a id="code-block-11"></a>

```swift
_ = try await travel.pause()          // directing / acting 支持
_ = try await travel.resume()         // 继续播放
// 仅 directing：若要回溯，用下面一行替代 resume()。
// _ = try await travel.rewind(toSec: 10)
```

> **说明**
>
> 暂停确认后，调用 `resume()` 继续播放，或在 `directing` 模式下调用 `rewind(toSec:)` 跳到指定位置。回溯成功后会自动恢复播放，无须再调用 `resume()`。
>
> `adventure` 不支持暂停、恢复或回溯；`acting` 仅支持暂停和恢复。请隐藏当前模式不支持的入口。无活跃体验时返回 `103001`，模式不支持时返回 `103003`，状态或版本不匹配、或已有暂停、恢复、回溯操作尚未完成时返回 `103002`。

<a id="step-9-结束体验"></a>

<a id="ho-ios-bp-s3hh"></a>

### Step 9：结束体验

断开实时连接、停止轮询、释放全部会话资源；本次 `ticket` 同时失效。幂等，**任意退出路径都要收口到它**。

<a id="code-block-12"></a>

```swift
_ = try? await travel.end()
eventTask.cancel()
```

> **说明**
>
> 彻底退出 SDK 并清除 token 时，调用 `await engine.cleanup()`。只切换网关或模型时，结束当前体验后重新初始化即可。

<a id="完整示例-swiftui"></a>

<a id="ho-ios-bp-s4h"></a>

## 完整示例（SwiftUI）

以下示例使用 Adventure 1.5。请实现 `fetchToken()` 和 `fetchTicket()`，从业务服务端分别获取临时 API Key 和该版本 World 的一次性凭证。如果改用 Adventure 1.0，请同时更换模型和凭证，并移除文本按钮。

<a id="code-block-13"></a>

```swift
import SwiftUI
import HappyOysterSDK

@main
struct MyApp: App {
    init() {
        HappyOysterEngine.shared.initialize(config: OysterConfig(   // Step 2
            apiHost: "[workspace-id].[region].maas.aliyuncs.com",
            model: "happyoyster-1.5-adventure"
        ))
    }
    var body: some Scene { WindowGroup { TravelScreen() } }
}

struct TravelScreen: View {
    @State private var travel: OysterTravel?
    @State private var isRunning = false
    @State private var eventTask: Task<Void, Never>?

    var body: some View {
        ZStack {
            if let travel {
                OysterVideoView(travel: travel)      // Step 5：SDK 出视图、宿主摆放
                    .ignoresSafeArea()
                HStack {
                    Button("前进") {
                        guard travel.status == .running else { return }
                        travel.sendCommand(OysterAdventureCommand(translation: .front))
                    }
                    Button("发送文本指令") {
                        Task {
                            guard travel.status == .running else { return }
                            do {
                                let receipt = try await travel.sendInstruct(content: "突然下起了大雨")
                                if receipt.accepted { print("指令已受理") }
                            } catch { print(error) }
                        }
                    }
                }
                .disabled(!isRunning)
            } else {
                Color.black.ignoresSafeArea()
            }
        }
        .task { await start() }
        .onDisappear { Task { await end() } }
    }

    @MainActor private func start() async {
        let engine = HappyOysterEngine.shared
        engine.updateToken(await fetchToken())                      // Step 3
        do {
            let ticket = await fetchTicket()                        // 由你的服务端下发
            let travel = try engine.createTravel(ticket: ticket)    // Step 4
            self.travel = travel

            let events = travel.events                             // Step 5
            eventTask = Task {
                for await event in events {
                    switch event {
                    case .statusChanged(let status): isRunning = status == .running
                    case .error(let error):          print("error: \(error.code)")
                    @unknown default: break
                    }
                }
            }

            _ = try await travel.start()                            // Step 6
            // Step 7 在上方按钮回调中执行，start() 返回不保证画面已就绪。
        } catch let error as OysterSDKError {
            print(error.code)
            await end()
        } catch {
            await end()
        }
    }

    @MainActor private func end() async {
        _ = try? await travel?.end()                                // Step 9
        eventTask?.cancel()
        isRunning = false
        travel = nil
    }
}
```

<a id="最佳实践"></a>

<a id="ho-ios-bp-s5h"></a>

## 最佳实践

-   **生命周期**：App 启动时尽早调用 `initialize()`；离开体验页时调用 `end()` 释放连接和资源。`OysterTravel` 是单次使用的，到达终态后需重新调用 `createTravel`。
-   **token 续期**：进体验前确保 HTTP token 新鲜；收到鉴权类错误（`101001` / `101002`）后重新获取并 `updateToken`（非致命，不终止体验）。
-   **错误分级**：致命错误 SDK 会自动终止本次体验，经 `events` 的 `.error` 透出、并以状态机终态（`failed`）收尾，你应回到“开始体验”前的界面；非致命错误仅透出，可重试。错误码总表见 [API Reference](../model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md)。
-   **模式与版本适配**：Adventure 1.0 和 1.5 都可展示操控控件，只有 1.5 可展示文本输入。实时导演的 `simple` 模式和角色演绎可展示文本输入；回溯入口只在实时导演模式展示。角色演绎世界按 `aspectRatio` 决定播放器方向（默认竖屏 `9:16`）。

<a id="下一步"></a>

<a id="ho-ios-bp-s6h"></a>

## 下一步

-   完整 API（`pause()` / `resume()` / `rewind(toSec:)`、数据模型、错误码）→ [iOS SDK API Reference](../model-api-reference/world-model-api-reference/happyoyster/client-sdk/ios-sdk-2/happyoyster-ios-sdk-api-reference.md)

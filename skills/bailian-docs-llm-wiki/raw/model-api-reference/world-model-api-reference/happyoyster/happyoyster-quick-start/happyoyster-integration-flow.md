---
source_url: https://help.aliyun.com/zh/model-studio/happyoyster-integration-flow
---

# 接入流程

服务端调用 HappyOyster Open API 准备世界与产物导出，客户端 SDK 完成 RTC 建连与实时互动。

HappyOyster 采用**服务端 + 客户端**分离的接入方式：服务端通过 Open API 管理世界与产物，客户端 SDK 完成实时体验。开始前请先完成[获取鉴权凭证](happyoyster-auth-setup.md)。

> **说明**
>
> -   服务端 Open API 按体验模式拆分为 Adventure（世界探索）/ Directing（实时导演）/ Acting（角色演绎）三套，请根据业务选择对应模式的接口。
> -   World、Travel 和体验凭证绑定创建时的模型和版本。跨模型访问 World 或 Travel 会分别返回 `403001` 或 `404000`。要在 Adventure 1.5 中体验已有的 1.0 世界，请使用原始输入重新创建世界并获取 1.5 体验凭证。
> -   SDK **不负责**世界的创建与管理，仅负责客户端实时体验。

<a id="一-准备世界-服务端-open-api"></a>

<a id="ho-flow-phase-prepare"></a>

## 一、准备世界（服务端 Open API）

1.  **创建世界**，按模式选择接口：[Adventure-创建世界](../../../../_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md) / [Directing-创建世界](../../../../_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md) / [Acting-创建世界](../../../../_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md)。Adventure 通过请求地址选择版本；使用 1.5 时，在这一步选择 `480p` 或 `720p`，不指定则进房时使用 `480p`。
2.  **轮询构建状态**（3–5 秒间隔）至 `ready`：[Adventure-查询世界构建状态](../../../../_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md) / [Directing-查询世界构建状态](../../../../_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md) / [Acting-查询世界构建状态](../../../../_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md)。
3.  **换取 ticket**：使用主 API Key 调用 [Adventure-获取体验凭证](../../../../_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md) / [Directing-获取体验凭证](../../../../_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md) / [Acting-获取体验凭证](../../../../_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md)，获得一次性 `ticket`。
4.  **下发凭证给客户端**：将 `ticket` 与[临时 API Key](happyoyster-auth-setup.md#ho-auth-temp-key)（作为 SDK 的 `token`）一并下发。

<a id="二-实时体验-客户端-sdk"></a>

<a id="ho-flow-phase-experience"></a>

## 二、实时体验（客户端 SDK）

SDK 封装 RTC 建连、视频播放与交互指令。

1.  **初始化 SDK**：`initialize` + `updateToken`，注入 API Host 与临时 API Key。SDK 的 `model` 必须与创建 World 和换取 `ticket` 所用的模型及版本一致。
    
2.  **开始体验**：`startTravel(ticket)`，SDK 自动进房并建连。Adventure 1.5 可在进房时指定 60–600 秒之间的任意整数时长；不指定时为 60 秒。分辨率沿用创建 World 时的设置，进房时不能修改。
    
3.  **挂载视频**：将 `attachVideo()` 返回的视图加入布局；Acting 依据进房回包的 `aspectRatio` 设置容器方向。
    
4.  **实时互动**：
    
    -   世界探索（Adventure）：进入 `running` 后，按进房返回的模型选择[控制指令](../client-sdk/happyoyster-adventure-control-commands.md)，通过 `sendCommand` 发送。使用 Android、Web 或 iOS SDK 接入 1.5 时，还可调用 `sendInstruct` 发送自由文本指令。已受理不代表已执行，执行结果可通过[查询 Travel 状态](../../../../_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md)返回的 `userInstructions` 查看。
    -   实时导演（Directing）：调用 `sendInstruct` 发送文本指令驱动剧情。
    -   角色演绎（Acting）：调用 `sendInstruct` 发送文本指令。
5.  **过程控制**：
    
    -   世界探索（Adventure）：不支持暂停、回溯。
    -   实时导演（Directing）：支持 `pause`、`rewind`、`resume`。
    -   角色演绎（Acting）：支持 `pause`、`resume`，不支持 `rewind`。
6.  **结束体验**：`endTravel`，释放 RTC 与资源。
    

<a id="三-获取产物-服务端-open-api"></a>

<a id="ho-flow-phase-artifact"></a>

## 三、获取产物（服务端 Open API）

Travel 结束后，使用主 API Key 轮询 [Adventure-查询Travel产物](../../../../_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md) / [Directing-查询Travel产物](../../../../_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md) / [Acting-查询Travel产物](../../../../_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md)，直至 `composeStatus = ready`。推荐对外交付 `video.withInstructionAndWatermark`（指令 + 水印合成版）。

<a id="接入示例-adventure-1-5"></a>

<a id="ho-flow-adventure-example"></a>

## 接入示例：Adventure 1.5

本例使用 `happyoyster-1.5-adventure`，无需重复调用 SDK 已封装的接口。

1.  **创建世界**：服务端用主 API Key 调用[创建世界](../../../../_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md)，传入 `model`、`perspective`、`prompt` 和 `firstFrameImage`，本例设 `resolution=720p`。
2.  **等待构建**：用返回的 `encryptedWorldId` 每 3–5 秒[查询世界构建状态](../../../../_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md)，`status` 为 `ready` 时继续，为 `failed` 时停止并排查原因。
3.  **下发凭证**：服务端用 `encryptedWorldId` [获取体验凭证](../../../../_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md)，将一次性 `ticket`（有效期 1800 秒）和[临时 API Key](happyoyster-auth-setup.md#ho-auth-temp-key)（SDK 的 `token`）安全下发给客户端。
4.  **进房**：客户端调用 `startTravel`（[进入房间](../../../../_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md)），传入 `ticket` 和 `maxExperienceTimeSec=120`，将 `encryptedTravelId` 回传给服务端。
5.  **实时互动**：客户端每 2–5 秒[查询 Travel 状态](../../../../_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md)，进入 `running` 后用 `sendCommand` 发送[控制指令](../client-sdk/happyoyster-adventure-control-commands.md)，或用 `sendInstruct` [发送自由文本指令](../../../../_short/happyoyster-adventure-instruct-travel-api-refere-ccf96f037fe5f95d.md)，通过 `data.userInstructions[]` 查看执行状态和预计生效时间。
6.  **结束体验**：客户端可调用 `endTravel` 提前[结束 Travel](../../../../_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md)，否则 120 秒后自动结束。
7.  **获取视频**：Travel 状态为 `completed` 后，服务端用主 API Key 和 `encryptedTravelId` 定期[查询 Travel 产物](../../../../_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md)，待 `composeStatus` 为 `ready` 时从 `video.withInstructionAndWatermark.url` 获取带交互贴图和水印的视频。

<a id="下一步"></a>

<a id="ho-flow-next"></a>

## 下一步

-   [下载 SDK 与 Demo](happyoyster-sdk-and-demo.md)：各端 SDK 包、接入指南、API 参考与开源 Demo。

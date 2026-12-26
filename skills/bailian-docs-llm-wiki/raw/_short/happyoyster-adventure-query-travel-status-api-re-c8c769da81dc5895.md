---
source_url: https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-status-api-reference
---

# HappyOyster-Adventure-查询Travel状态 API参考

查询 Adventure Travel 的运行状态和服务端推流状态，同时可上报客户端拉流或播放心跳。1.5 可查询自由文本指令的执行状态与预计生效时间区间，1.0 可查询当前世界的动作池。

<a id="适用范围"></a>

<a id="ho-adv-qts-scope-title"></a>

## 适用范围

查询 Adventure Travel 的运行状态和服务端推流状态，也可同时上报客户端拉流或播放心跳。1.5 可查询自由文本指令的执行状态与预计生效时间区间，1.0 可查询当前世界的动作池。调用前请确认以下事项：

-   **鉴权要求**：**不强制主 API Key**，主 API Key 或临时 API Key 均可调用。获取方式请参见[获取鉴权凭证](../model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md)。
-   **前置条件**：使用[客户端进入房间](happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md)接口返回的 `encryptedTravelId` 查询。
-   **调用方**：您的服务端或客户端均可调用。建议每 2–5 秒轮询。

<a id="http调用"></a>

<a id="ho-adv-qts-http-title"></a>

## HTTP调用

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

**Adventure 1.5**

`GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/happyoyster-1.5-adventure/openapi/v1/travels/status`

**Adventure 1.0**

`GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1/travels/status`

调用时请将`{WorkspaceId}`替换为真实的[Workspace ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

**Adventure 1.5**

`GET https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.5-adventure/openapi/v1/travels/status`

**Adventure 1.0**

`GET https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1/travels/status`

调用时请将`{WorkspaceId}`替换为真实的[Workspace ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

<a id="美国-弗吉尼亚"></a>

<a id="美国-弗吉尼亚-h4"></a>

#### 美国（弗吉尼亚）

**Adventure 1.5**

`GET https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.5-adventure/openapi/v1/travels/status`

**Adventure 1.0**

`GET https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1/travels/status`

调用时请将`{WorkspaceId}`替换为真实的[Workspace ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

<table><tbody><tr><td><a id="ho-adv-qts-req-title"></a><h4>请求参数</h4></td><td rowspan="7"><a id="sec-tabs-2"></a><section><a id="查询travel状态"></a><section><a id="查询travel状态-h4"></a><h4>查询Travel状态</h4><a id="code-block"></a><pre class="language-bash"><code>curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/happyoyster-1.5-adventure/openapi/v1/travels/status?encryptedTravelId={encryptedTravelId}&amp;clientStreamStatus=PLAYING&amp;clientStreamStatusTimeMs=1788940800000' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot;
</code></pre></section></section></td></tr><tr><td><p><strong>Authorization</strong> <code>string</code> <strong>（必选）</strong></p><p>API Key 鉴权。不强制主 API Key，主 API Key 或临时 API Key 均可调用。</p><ul><li><strong>主 API Key</strong>：以 <code>sk-</code> 开头，如 <code>sk-xxx</code>。</li><li><strong>临时 API Key</strong>：以 <code>st-</code> 开头，如 <code>st-xxx</code>。</li></ul></td></tr><tr><td><a id="ho-adv-qts-query-h5"></a><h5>Query 参数</h5></td></tr><tr><td><p><strong>encryptedTravelId</strong> <code>string</code> <strong>（必选）</strong></p><p>Adventure 加密 Travel ID。由<a href="happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md">客户端进入房间</a>接口返回。请使用与进房时相同版本的请求地址，跨版本查询返回 <code>404000</code>。</p></td></tr><tr><td><p><strong>clientStreamStatus</strong> <code>string</code> <strong>（可选）</strong></p><p>客户端 RTC 拉流或播放状态，大小写不敏感。无法识别的值会被忽略。可选值：</p><ul><li><code>DISCONNECTED</code>：未连接或已离开频道</li><li><code>CONNECTING</code>：正在连接 RTC 频道</li><li><code>CONNECTED</code>：已入会，尚未开始播放或首帧未到达</li><li><code>PLAYING</code>：已收到远端流并正在渲染</li><li><code>BUFFERING</code>：缓冲中</li><li><code>PAUSED</code>：客户端暂停播放，不表示 Adventure Travel 支持服务端暂停</li><li><code>RECONNECTING</code>：重连中</li></ul></td></tr><tr><td><p><strong>clientStreamStatusTimeMs</strong> <code>long</code> <strong>（可选）</strong></p><p>客户端状态变更的毫秒时间戳。与 <code>clientStreamStatus</code> 配套使用。</p></td></tr><tr><td><p><strong>userAgent</strong> <code>string</code> （可选）</p><p>客户端标识，传入时不能为空。调用 1.5 接口时，Android SDK 0.3.3 会自动在查询参数中携带该字段，并保留 HTTP <code>User-Agent</code> 请求头。</p></td></tr></tbody></table>

<table><tbody><tr><td><a id="ho-adv-qts-resp-header-h4"></a><h4>响应参数</h4><p>示例省略了百炼网关外层的 <code>request_id</code> 和 <code>output</code>。如果响应包含 <code>output</code> 对象，请从中读取 <code>code</code>、<code>message</code> 和 <code>data</code>。</p></td><td rowspan="4"><a id="sec-tabs-3"></a><section><a id="travel运行中"></a><section><a id="travel运行中-h4"></a><h4>Travel运行中</h4><a id="sec-tabs-4"></a><section><a id="1-5"></a><section><a id="1-5-h4"></a><h4>1.5</h4><a id="code-block-2"></a><pre class="language-json"><code>{
    &quot;code&quot;: 0,
    &quot;message&quot;: null,
    &quot;data&quot;: {
        &quot;encryptedTravelId&quot;: &quot;trvl_a1b2****&quot;,
        &quot;status&quot;: &quot;running&quot;,
        &quot;resolution&quot;: &quot;720p&quot;,
        &quot;rtcStatus&quot;: &quot;STREAMING&quot;,
        &quot;updateTime&quot;: &quot;2026-12-04T08:02:00Z&quot;,
        &quot;userInstructions&quot;: [
            {
                &quot;instruction&quot;: &quot;让天空变成傍晚&quot;,
                &quot;relativeStartTimeMs&quot;: 16667,
                &quot;relativeEndTimeMs&quot;: 17000,
                &quot;startTime&quot;: null,
                &quot;endTime&quot;: null,
                &quot;status&quot;: &quot;EXECUTED&quot;
            },
            {
                &quot;instruction&quot;: &quot;街边亮起彩色霓虹灯&quot;,
                &quot;relativeStartTimeMs&quot;: null,
                &quot;relativeEndTimeMs&quot;: null,
                &quot;startTime&quot;: null,
                &quot;endTime&quot;: null,
                &quot;status&quot;: &quot;UNEXECUTED&quot;
            }
        ],
        &quot;chapters&quot;: null,
        &quot;characterActions&quot;: [],
        &quot;environmentActions&quot;: []
    }
}
</code></pre></section><a id="1-0"></a><section><a id="1-0-h4"></a><h4>1.0</h4><a id="code-block-3"></a><pre class="language-json"><code>{
    &quot;code&quot;: 0,
    &quot;message&quot;: null,
    &quot;data&quot;: {
        &quot;encryptedTravelId&quot;: &quot;trvl_a1b2****&quot;,
        &quot;status&quot;: &quot;running&quot;,
        &quot;rtcStatus&quot;: &quot;PUSHING&quot;,
        &quot;updateTime&quot;: &quot;2026-06-04T00:02:00Z&quot;,
        &quot;userInstructions&quot;: null,
        &quot;chapters&quot;: null,
        &quot;characterActions&quot;: [
            &quot;dash&quot;,
            &quot;jump&quot;,
            &quot;crouch&quot;,
            &quot;attack&quot;
        ],
        &quot;environmentActions&quot;: [
            &quot;ride_motorcycle&quot;,
            &quot;enter_exit_car&quot;
        ]
    }
}
</code></pre></section></section></section><a id="travel失败"></a><section><a id="travel失败-h4"></a><h4>Travel失败</h4><p><code>errorCode</code> 取值见<a href="../model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md#ho-ec-travel-errorcode-title">错误码</a>。</p><a id="code-block-4"></a><pre class="language-json"><code>{
    &quot;code&quot;: 0,
    &quot;message&quot;: null,
    &quot;data&quot;: {
        &quot;encryptedTravelId&quot;: &quot;trvl_a1b2****&quot;,
        &quot;status&quot;: &quot;failed&quot;,
        &quot;resolution&quot;: &quot;720p&quot;,
        &quot;rtcStatus&quot;: null,
        &quot;updateTime&quot;: null,
        &quot;userInstructions&quot;: null,
        &quot;chapters&quot;: null,
        &quot;characterActions&quot;: null,
        &quot;environmentActions&quot;: null,
        &quot;errorCode&quot;: &quot;TRAVEL_SESSION_INIT_FAILED&quot;,
        &quot;errorMessage&quot;: &quot;Failed to allocate inference resources.&quot;
    }
}
</code></pre></section></section></td></tr><tr><td><p><strong>code</strong> <code>integer</code></p><p>返回码。<code>0</code> 表示成功，非 0 为错误码。</p></td></tr><tr><td><p><strong>message</strong> <code>string</code></p><p>错误信息。成功时为 <code>null</code>。</p></td></tr><tr><td><p><strong>data</strong> <code>object</code></p><p>响应数据。失败时为 <code>null</code>。</p><a id="accordion-属性"></a><section><p>属性</p><div><p><strong>encryptedTravelId</strong> <code>string</code></p><p>加密 Travel ID。</p><p><strong>status</strong> <code>string</code></p><p>Travel 生命周期状态：</p><ul><li><code>init</code>：正在初始化会话资源</li><li><code>pending</code>：排队或等待服务资源</li><li><code>running</code>：正在运行，可以通过 SDK <code>sendCommand</code> 实时操控</li><li><code>failed</code>：Travel 失败；原因见 <code>errorCode</code> / <code>errorMessage</code></li><li><code>completed</code>：Travel 已结束，可查询产物</li></ul><p>Adventure 产品能力没有 <code>paused</code> 状态，不要围绕暂停 / 恢复构建状态机。</p><p><strong>rtcStatus</strong> <code>string</code></p><p>服务端 RTC 推流状态；与客户端上报的 <code>clientStreamStatus</code> 不同。</p><p><strong>updateTime</strong> <code>string</code></p><p>最近更新时间，ISO 8601 格式。</p><p><strong>resolution</strong> <code>string | null</code></p><p>本局生效分辨率（<code>480p</code> / <code>720p</code>）。1.5 新增返回字段。</p><p><strong>userInstructions</strong> <code>null | array</code></p><p>通过<a href="happyoyster-adventure-instruct-travel-api-refere-ccf96f037fe5f95d.md">发送自由文本指令</a>提交的文本指令列表，按创建时间升序排列。1.5 支持；预设按键指令不写入本列表。1.0 不支持 HTTP <code>instruct</code>，通常为 <code>null</code> 或 <code>[]</code>。每项属性如下：</p><ul><li><code>instruction</code>：提交的原始文本指令</li><li><code>status</code>：指令处理状态，共 6 种枚举，见下表</li><li><code>relativeStartTimeMs</code> / <code>relativeEndTimeMs</code>：预计生效的起始 / 结束毫秒（相对本局时间轴）；确认发布且已取得轮次和媒体步长后写入，此前为 <code>null</code></li><li><code>startTime</code> / <code>endTime</code>：为兼容旧版本保留的秒级字段，通常为 <code>null</code>。请以 <code>relativeStartTimeMs</code> 和 <code>relativeEndTimeMs</code> 为准</li></ul><p>指令 <code>status</code> 枚举：</p><table><thead><tr><th>状态</th><th>含义与处理建议</th></tr></thead><tbody><tr><td><code>UNEXECUTED</code></td><td>尚未应用到本局；已受理、队列等待、解析中、等待发布均返回此值</td></tr><tr><td><code>EXECUTED</code></td><td>已确认发布到推理会话并写入预期生效时间区间；实际画面变化在对应时间段呈现</td></tr><tr><td><code>DEPRECATED</code></td><td>已作废。例如，指令在应用前因会话变化或结束而取消，或服务端判定无需改动场景而跳过</td></tr><tr><td><code>DELETED</code></td><td>已删除，客户端沿用隐藏逻辑</td></tr><tr><td><code>FAILED</code></td><td>处理明确失败（如文本解析报错、输出校验不通过、发布被拒或入队异常）</td></tr><tr><td><code>UNKNOWN</code></td><td>应用结果或生效时间尚未确认；原记录保留，可继续轮询</td></tr></tbody></table><p><strong>chapters</strong> <code>array</code></p><p>章节列表；未生成章节数据时为 <code>null</code>。</p><p><strong>characterActions</strong> <code>array&lt;string&gt; | null</code></p><p>1.5 由宿主应用提供预设动作，本字段返回 <code>[]</code>，<code>failed</code> 时为 <code>null</code>。1.0 通常返回 2–4 个当前角色或主体可用的动作 ID，无推荐时为 <code>[]</code>，<code>failed</code> 时为 <code>null</code>。1.0 常见动作：</p><ul><li><code>dash</code>：前冲</li><li><code>jump</code>：跳跃</li><li><code>crouch</code>：下蹲 / 下趴</li><li><code>attack</code>：攻击</li></ul><p><strong>environmentActions</strong> <code>array&lt;string&gt; | null</code></p><p>1.5 由宿主应用提供预设动作，本字段返回 <code>[]</code>，<code>failed</code> 时为 <code>null</code>。1.0 返回当前场景可用的环境交互动作 ID，服务端按场景从固定动作池中选择 0–3 个，无推荐时为 <code>[]</code>，<code>failed</code> 时为 <code>null</code>。1.0 常见动作：</p><ul><li><code>ride_horse</code>：骑马</li><li><code>ride_bicycle</code>：骑自行车</li><li><code>ride_motorcycle</code>：骑摩托</li><li><code>enter_exit_car</code>：上下车</li><li><code>open_close_door</code>：开 / 关门</li><li><code>take_cover</code>：躲避掩体</li><li><code>car_light</code>：开车灯；仅当同时返回 <code>enter_exit_car</code> 时可能出现</li><li><code>car_horn</code>：按车喇叭；仅当同时返回 <code>enter_exit_car</code> 时可能出现</li></ul><p><strong>errorCode</strong> <code>string</code></p><p>仅 <code>status=failed</code> 时返回；结构化失败原因代码，取值见<a href="../model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md#ho-ec-travel-errorcode-title">错误码</a>。</p><p><strong>errorMessage</strong> <code>string</code></p><p>与 <code>errorCode</code> 同时返回；英文失败说明。请按 <code>errorCode</code> 分支处理，不要匹配 <code>errorMessage</code> 文案。</p></div></section></td></tr></tbody></table>

<a id="前置状态与调用注意事项"></a>

<a id="ho-adv-qts-notes-title"></a>

## 前置状态与调用注意事项

-   建议每 2–5 秒轮询。
-   Adventure 产品能力没有 `paused` 状态，不要围绕暂停 / 恢复构建状态机。
-   `characterActions` 和 `environmentActions` 是 1.0 的可用动作提示；实际操控仍通过 SDK `sendCommand` 发送。1.5 由宿主应用根据[进入房间](happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md)返回的 `data.model` 启用预设按键。
-   本接口不返回 `mode`、`playUrl`、`bgmUrl` 或 `sessionId`；播流配置以[进入房间](happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md)响应为准。
-   `clientStreamStatus` 是客户端播放侧心跳，`rtcStatus` 是服务端推流侧状态，两者不可互相替代。
-   1.0 不支持 HTTP `instruct`（调用返回 `409000`）；1.5 可调用[发送自由文本指令](happyoyster-adventure-instruct-travel-api-refere-ccf96f037fe5f95d.md)，预设按键指令不会写入 `userInstructions`。两个版本均不支持 `pause`、`resume`、`rewind`、`update-script`，不要把以下路径作为可用 HTTP 能力集成：`/travels/pause`、`/travels/resume`、`/travels/rewind`、`/travels/update-script`。
-   `failed` 是终态，不会再产生成片；请按 `errorCode` 展示失败原因，不要展示为“尚未完成”。

<a id="错误码"></a>

<a id="ho-adv-qts-errorcode-title"></a>

## 错误码

如果模型调用失败并返回报错信息，请参见[HappyOyster 错误码](../model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md)进行解决。

<a id="下一步"></a>

<a id="ho-adv-qts-next-title"></a>

## 下一步

Travel 为 `running` 后：

-   客户端通过 SDK `sendCommand` 发送方向、视角和动作控制。1.5 使用宿主应用提供的预设按键，1.0 可先读取本接口返回的动作池。
-   1.5 可调用[发送自由文本指令](happyoyster-adventure-instruct-travel-api-refere-ccf96f037fe5f95d.md)，并通过本接口的 `userInstructions` 观察指令应用状态与预期生效时间区间。
-   [结束Travel](happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md)：结束会话并处理产物。

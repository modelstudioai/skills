---
source_url: https://help.aliyun.com/zh/model-studio/happyoyster-adventure-instruct-travel-api-reference
---

# HappyOyster-Adventure-发送自由文本指令 API参考

向 happyoyster-1.5-adventure 的运行中 Travel 提交自然语言文本指令，改变天气、光线、场景氛围或剧情事件。接口受理后异步执行，结果通过查询 Travel 状态的 userInstructions 轮询。

<a id="适用范围"></a>

<a id="ho-adv-in-scope-title"></a>

## 适用范围

向 Adventure Travel 提交自然语言文本指令（例如改变天气、光线、场景氛围或剧情事件），由服务端异步解析并应用到后续生成轮次。调用前请确认以下事项：

-   **模型要求**：仅 `happyoyster-1.5-adventure` 支持本接口。通过 1.0 地址调用返回 `409000`；通过 1.5 地址传入 1.0 的 Travel ID 返回 `404000`。
-   **鉴权要求**：**不强制主 API Key**，主 API Key 或临时 API Key 均可调用。获取方式请参见[获取鉴权凭证](../model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md)。
-   **前置条件**：Travel 状态需为 `running` 或 `pending`。可通过[查询Travel状态](happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md)接口确认。
-   **调用方**：您的服务端或客户端均可调用。

<a id="http调用"></a>

<a id="ho-adv-in-http-title"></a>

## HTTP调用

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

**Adventure 1.5**

`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/happyoyster-1.5-adventure/openapi/v1/travels/instruct`

调用时请将`{WorkspaceId}`替换为真实的[Workspace ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

**Adventure 1.5**

`POST https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.5-adventure/openapi/v1/travels/instruct`

调用时请将`{WorkspaceId}`替换为真实的[Workspace ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

<a id="美国-弗吉尼亚"></a>

<a id="美国-弗吉尼亚-h4"></a>

#### 美国（弗吉尼亚）

**Adventure 1.5**

`POST https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.5-adventure/openapi/v1/travels/instruct`

调用时请将`{WorkspaceId}`替换为真实的[Workspace ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

<table><tbody><tr><td><a id="ho-adv-in-req-title"></a><h4>请求参数</h4></td><td rowspan="8"><a id="sec-tabs-2"></a><section><a id="发送自由文本指令"></a><section><a id="发送自由文本指令-h4"></a><h4>发送自由文本指令</h4><a id="code-block"></a><pre class="language-bash"><code>curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/happyoyster-1.5-adventure/openapi/v1/travels/instruct' \
    -H &quot;Authorization: Bearer $DASHSCOPE_API_KEY&quot; \
    -H 'Content-Type: application/json' \
    -d '{
    &quot;encryptedTravelId&quot;: &quot;{encryptedTravelId}&quot;,
    &quot;content&quot;: &quot;让天空变成傍晚&quot;,
    &quot;clientRequestId&quot;: &quot;sky-01&quot;
}'
</code></pre></section></section></td></tr><tr><td><p><strong>Content-Type</strong><code>string</code><strong>（必选）</strong></p><p>请求内容类型。此参数必须设置为<code>application/json</code>。</p></td></tr><tr><td><p><strong>Authorization</strong> <code>string</code> <strong>（必选）</strong></p><p>API Key 鉴权。不强制主 API Key，主 API Key 或临时 API Key 均可调用。</p><ul><li><strong>主 API Key</strong>：以 <code>sk-</code> 开头，如 <code>sk-xxx</code>。</li><li><strong>临时 API Key</strong>：以 <code>st-</code> 开头，如 <code>st-xxx</code>。</li></ul></td></tr><tr><td><a id="ho-adv-in-req-body-h5"></a><h5>请求体（Request Body）</h5></td></tr><tr><td><p><strong>encryptedTravelId</strong> <code>string</code> <strong>（必选）</strong></p><p>要控制的 Adventure 加密 Travel ID。由<a href="happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md">客户端进入房间</a>接口返回。</p></td></tr><tr><td><p><strong>content</strong> <code>string</code> <strong>（必选）</strong></p><p>自由文本指令内容。非空白，最长 2000 个 Unicode 码点；为空白、超限或 Travel ID 无效返回 <code>400000</code>。</p></td></tr><tr><td><p><strong>clientRequestId</strong> <code>string</code> <strong>（可选）</strong></p><p>请求幂等键，用于在同一 Travel 内对重复请求去重。合法格式为 <code>[A-Za-z0-9_-]{1,32}</code>。</p><ul><li>未传入或格式不匹配时，不会报错。</li><li>请求幂等与指令内容去重相互独立。不同文本使用相同的 <code>clientRequestId</code> 不会触发业务冲突错误。</li></ul></td></tr><tr><td><p><strong>userAgent</strong> <code>string</code> <strong>（可选）</strong></p><p>SDK 或客户端版本标识。非空字符串，优先于 HTTP <code>User-Agent</code>。</p></td></tr></tbody></table>

<table><tbody><tr><td><a id="ho-adv-in-resp-header-h4"></a><h4>响应参数</h4><p>示例省略了百炼网关外层的 <code>request_id</code> 和 <code>output</code>。如果响应包含 <code>output</code> 对象，请从中读取 <code>code</code>、<code>message</code> 和 <code>data</code>。</p></td><td rowspan="4"><a id="sec-tabs-3"></a><section><a id="指令已受理"></a><section><a id="指令已受理-h4"></a><h4>指令已受理</h4><a id="code-block-2"></a><pre class="language-json"><code>{
    &quot;code&quot;: 0,
    &quot;message&quot;: null,
    &quot;data&quot;: {
        &quot;encryptedTravelId&quot;: &quot;trvl_a1b2****&quot;,
        &quot;content&quot;: &quot;让天空变成傍晚&quot;,
        &quot;accepted&quot;: true
    }
}
</code></pre></section></section></td></tr><tr><td><p><strong>code</strong> <code>integer</code></p><p>返回码。<code>0</code> 表示成功，非 0 为错误码。</p></td></tr><tr><td><p><strong>message</strong> <code>string</code></p><p>错误信息。成功时为 <code>null</code>。</p></td></tr><tr><td><p><strong>data</strong> <code>object</code></p><p>响应数据。失败时为 <code>null</code>。</p><a id="accordion-属性"></a><section><p>属性</p><div><p><strong>encryptedTravelId</strong> <code>string</code></p><p>加密的 Travel ID。</p><p><strong>content</strong> <code>string</code></p><p>本次提交的文本内容。</p><p><strong>accepted</strong> <code>boolean</code></p><p><code>true</code> 表示服务端已受理指令。重复提交时，服务端可能合并指令，不会重复入队。指令异步执行，请轮询<a href="happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md">查询Travel状态</a>，通过 <code>userInstructions</code> 获取最终结果。</p></div></section></td></tr></tbody></table>

<a id="重复提交与去重规则"></a>

<a id="ho-adv-in-dedup-title"></a>

## 重复提交与去重规则

-   **相同文本合并**：在同一 Travel 会话中，如果上一条同内容指令仍在排队、解析或生效后的冷却期内，且尚未超时，再次提交时服务端返回 `accepted=true`，不新建指令记录。比较 `content` 时忽略首尾空白。
-   **可重新提交的情形**：前一条指令已 `EXECUTED`、`FAILED`、`DEPRECATED` 或已超时，且冷却期结束后，再次提交相同文本会作为新指令受理。在新的 Travel 会话中也可重新提交。
-   **排队顺序**：不同文本的合法指令按提交顺序依次处理。
-   **预设按键不走本接口**：方向、视角和预设动作由 SDK `sendCommand` 经 RTC DataChannel 发送，无需与本接口合并提交，也不会写入 `userInstructions`。

<a id="前置状态与调用注意事项"></a>

<a id="ho-adv-in-notes-title"></a>

## 前置状态与调用注意事项

-   Travel 状态必须为 `running` 或 `pending`；已结束或不可受理时返回 `409000`。
-   本接口只做同步受理校验，`accepted=true` 不代表指令已生效；请以 `userInstructions` 中的 `status` 与生效时间区间为准。
-   指令文本未通过内容安全审核时返回 `403004`。
-   本接口不提供按单条指令 ID 查询、单条指令详细错误字段或异常回调；受理后的结果统一通过[查询Travel状态](happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md)轮询。

<a id="错误码"></a>

<a id="ho-adv-in-errorcode-title"></a>

## 错误码

指令未受理时，接口直接返回非零 `code` 和 `message`。具体取值和触发条件请参见[HappyOyster 错误码](../model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md)。

<a id="下一步"></a>

<a id="ho-adv-in-next-title"></a>

## 下一步

发送指令后：

-   [查询Travel状态](happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md)：通过 `userInstructions` 查看指令执行状态与预期生效时间区间。
-   [结束Travel](happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md)：结束会话并处理产物。

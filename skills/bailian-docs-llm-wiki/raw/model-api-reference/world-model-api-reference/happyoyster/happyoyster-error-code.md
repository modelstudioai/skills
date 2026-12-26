---
source_url: https://help.aliyun.com/zh/model-studio/happyoyster-error-code
---

# HappyOyster 错误码

HappyOyster Open API 响应结构与错误码说明，包括业务码、典型场景与处理建议。

本文说明 HappyOyster Open API 的响应结构和错误码，适用于 Adventure、Directing、Acting 三个模型的全部 Open API 接口。

<a id="响应结构"></a>

<a id="ho-ec-envelope-title"></a>

## 响应结构

请求通过网关鉴权后（含业务成功与业务错误），响应统一返回 HTTP 200，Body 为如下 JSON 结构体：

<a id="code-block"></a>

```json
{
  "code": 0,
  "message": null,
  "data": {}
}
```

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `code` | integer | 业务返回码。`0` 表示成功，非 `0` 表示业务错误，详见下文错误码列表。 |
| `message` | string \| null | 可读的错误信息；`code=0` 时为 `null`。 |
| `data` | object \| null | 业务数据。成功时为对应接口的返回对象；错误时通常为 `null`。 |

网关层的 AK、签名、时间戳等鉴权失败会直接被拦截，响应不遵循该结构，通常以 4xx / 5xx HTTP 状态码返回，详见[错误码](../../preparations/error-code.md)。

<a id="错误码列表"></a>

<a id="ho-ec-list-title"></a>

## 错误码列表

<a id="ho-ec-adventure-title"></a>

<a id="ho-ec-adventure-instruct-title"></a>

发送自由文本指令时，非零 `code` 表示指令未被受理。如果接口返回 `accepted=true`，请通过[查询 Travel 状态](../../../_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md)查看 `userInstructions`，确认指令的执行结果。

| code | 说明 | 典型场景与处理建议 |
| --- | --- | --- |
| `0` | 成功 | 请求成功，读取 `data`。 |
| `400000` | 请求参数无效 | `mode` 与当前模型不符；`prompt` 或 `firstFrameImage` 缺失；`prompt` 超长；`creationModel` / `uploadMode` / `resolution` / `aspectRatio` / `perspective` 等取值非法；图片或加密 ID 格式错误。按接口文档校正入参后重试。<br>创建 Adventure 1.5 World 时，若 `model` 与请求入口不匹配，请核对模型名后重试。<br>发送自由文本指令时，`content` 为空白或超过 2000 个 Unicode 码点，或 Travel ID 无效，也会返回该码。 |
| `400001` | 图片 URL 拉取或转存失败 | 首帧图或参考图 URL 不可访问或已过期。检查 URL 可访问性与有效期后重试创建 World。 |
| `400003` | `maxExperienceTimeSec` 不是整数 | Adventure 1.5 进房时，如果传入字符串、小数等非 JSON 整数，请修正后使用同一 `ticket` 重试。校验在占用 `ticket` 前执行。 |
| `400004` | `maxExperienceTimeSec` 超出范围 | Adventure 1.5 进房时，请将时长调整为 60–600 秒（含端点），再使用同一 `ticket` 重试。 |
| `400005` | `model` 未知或与当前模式不匹配 | 仅在未绑定版本的入口触发。核对公开模型名后重试。 |
| `401010` | `ticket` 无效或已过期 | 进房（`enter-travel`）时，请重新调用获取体验凭证接口换取新 `ticket`。 |
| `401011` | `ticket` 已使用 | 进房使用的 `ticket` 为一次性凭证，请换取新 `ticket` 后重试。 |
| `403001` | World 不存在、已删除、不归属或与当前模型版本不匹配 | 查询 World、获取体验凭证、进房或按 World 筛选列表时，确认 World 属于当前账号，且与请求的模型和版本匹配。<br>删除 World 时，跨账号、跨业务空间、跨模型或跨版本返回该码；同账号下已不存在的 ID 返回 `code=0, deleted=false`。 |
| `403002` | World 不是 `ready` 或不可用 | 获取体验凭证或进房前，先轮询构建状态至 `ready`。Adventure 1.5 的 World 创建产物不完整时也会返回该码。 |
| `403003` | 当前接口仅允许主 API Key | 调用 World 管理、Travel 列表、产物等接口时，请使用以 `sk-` 开头的主 API Key。 |
| `403004` | 输入内容未通过内容安全策略 | 创建 World 或发送自由文本指令（`instruct`）时，调整文本内容后重试。 |
| `403005` | 输入图片版权或 IP 校验不通过 | 更换合规图片后重试创建 World。 |
| `403007` | 功能或服务规格未开通 | 创建 World、获取体验凭证或进房前，确认已开通对应模型能力。 |
| `403008` | 容量配置暂不可用 | 创建 World、获取体验凭证或进房遇到此错误时，请稍后重试或联系服务方扩容。 |
| `404000` | Travel 不存在、不归属、与当前模型或版本不匹配，或无可用产物 | 查询状态、控制或结束 Travel、查询产物时，检查 Travel ID、归属和模型版本。<br>发送自由文本指令前，确认 Travel 属于当前开发者且为 Adventure 1.5 版本。 |
| `409000` | 请求与当前资源状态冲突 | 暂停、恢复、结束、发送指令等控制操作，以及调用模型不支持的接口时，可能返回该码。<br>发送自由文本指令时，Travel 已结束或不处于 `running` 或 `pending` 状态，或使用了不支持该指令的 Adventure 1.0 地址，也会返回该码。 |
| `409001` | World 产物与绑定模型不一致 | Adventure 1.5 不会自动切换模型或降级，请使用 World 绑定的模型进房。 |
| `409002` | World 保存的分辨率无效 | Adventure 1.5 进房遇到此错误时，请选择有效的分辨率档位重新创建 World。 |
| `429001` | 当前规格并发已满 | 进房遇到此错误时，请稍后重试或提升并发规格。 |
| `429002` | 进房时可用容量不足 | 稍后重试。 |
| `429003` | 当前账号在该模型上的并发已达上限 | 进房遇到此错误时，请稍后重试或提升账号并发规格。 |
| `429004` | Adventure 1.5 进房时，当前账号在该模型上的会话并发已达上限 | 等待已有会话结束后重试。 |
| `500000` | 系统内部错误 | 发送自由文本指令等操作发生未分类异常；调用不支持的接口（如部分模型的 `rewind`）也可能返回该码。 |
| `500001` | 推理会话或推流资源不可用 | 进房时，如果推理会话或推流资源分配失败，请稍后重试。<br>发送自由文本指令时，如果当前 Travel 的推理会话尚未建立或已失效，请确认会话有效后再发送。 |
| `500002` | 文本指令处理服务未启用或不可用 | 稍后重试。 |
| `500003` | 文本指令入队失败 | 稍后重试。 |

跨模型或跨版本访问不泄露资源是否存在，World 统一返回 `code=403001`，Travel 统一返回 `code=404000`。

<a id="travel-失败-errorcode"></a>

<a id="ho-ec-travel-errorcode-title"></a>

## Travel 失败 errorCode

查询 Travel 状态或列表时，`status=failed` 的条目会额外返回结构化字段 `errorCode` 与英文说明 `errorMessage`（失败响应结构见对应接口文档）。同一 `errorCode` 在查询接口和结束 Travel 响应中的 `errorMessage` 文案可能不同；请按 `errorCode` 分支处理，不要匹配 `errorMessage`。

| errorCode | errorMessage | 说明 |
| --- | --- | --- |
| `TRAVEL_SESSION_INIT_FAILED` | `Failed to allocate inference resources.` | 进房时推理会话初始化失败，多为推理资源不足 |
| `TRAVEL_NO_STREAM_AUTO_END` | `No video stream was received before timeout.` | 客户端超时未收到推流，通过结束 Travel 传入 `failCode` 结束 |
| `TRAVEL_STREAM_CREATE_FAILED` | `Failed to create the video stream.` | 推流通道创建失败 |
| `TRAVEL_NO_SESSION` | `Inference session is unavailable.` | 推理会话不可用 |
| `CONTENT_VIDEO_MODERATION_REJECTED` | `Something went wrong.` | 体验画面被内容安全策略中止 |
| `TRAVEL_RUNTIME_FAILED` | `The experience was interrupted by a runtime error.` | 其它运行期失败，或服务端未记录具体原因 |

未列出的 `errorCode` 按未知失败处理即可。

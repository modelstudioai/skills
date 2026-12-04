# video generation api

百炼平台的视频生成能力由多个模型系列组成，统一通过异步任务方式调用：提交生成任务获得 `task_id`，再轮询查询任务状态与结果视频地址。本页汇总视频生成 API 的模型入口、通用调用模式与注意事项，具体参数与计费口径以各模型系列的子文档为准。模型清单见 [视频生成](../../raw/model-api-reference/video-generation-api.md)。

## 支持的模型系列

[视频生成](../../raw/model-api-reference/video-generation-api.md) 索引页当前收录以下 7 个系列，每个系列有独立的 API 参考文档：

| 模型系列 | 参考文档路径（相对 `raw/model-api-reference/`） |
| --- | --- |
| HappyHorse | `video-generation-api/happyhorse-api-reference.md` |
| 万相（Wan） | `video-generation-api/wan-api-reference.md` |
| 人像驱动 | `video-generation-api/portrait-animation-api-reference.md` |
| 爱诗（PixVerse） | `video-generation-api/pixverse-api-reference.md` |
| 可灵（Kling） | `video-generation-api/kling-api-reference.md` |
| Vidu | `video-generation-api/vidu-api-reference.md` |
| MiniMax | `video-generation-api/minimax-video-api-reference.md` |

按输入形态选择系列：

- **文生视频 / 图生视频**：万相、爱诗、可灵、Vidu、MiniMax、HappyHorse 等通用视频生成系列。
- **人像驱动（图片 + 音频/动作驱动）**：使用人像驱动系列，输入约束与通用视频生成不同。

> **注意**：索引文档 [视频生成](../../raw/model-api-reference/video-generation-api.md) 只给出系列入口，未列出各系列的具体模型名（`model` 取值）、版本与支持的能力矩阵。集成前必须打开对应子文档确认，不要凭系列名推断模型 ID。

## 关键参数（通用约定）

各系列的字段命名不完全一致，但通常包含以下几类，实际取值范围以子文档为准：

- `model`：模型标识，决定能力、时长与分辨率上限。
- `input.prompt`：文本描述；图生视频类还需 `input.img_url`（首帧图，部分模型支持尾帧）。
- `input` 中的素材字段：人像驱动类需要人像图与音频/驱动素材 URL。
- `parameters`：分辨率或 `size`/`resolution`、时长 `duration`、`seed`、提示词智能改写开关、水印开关等。
- 异步相关：请求头 `X-DashScope-Async: enable`，响应中的 `output.task_id`、`output.task_status`。

> **注意**：第三方系列（爱诗、可灵、Vidu、MiniMax）的参数名与枚举值往往沿用各自厂商定义，不能把万相的参数结构直接套用到其他系列；同一能力（如时长、分辨率）在不同系列中的字段名和可选值可能不同。

## 使用方式

标准异步两步流程：

1. **创建任务**：`POST` 到对应模型的视频生成接口，携带 `Authorization: Bearer $DASHSCOPE_API_KEY`、`Content-Type: application/json` 与异步请求头，返回 `task_id`。
2. **查询结果**：`GET /api/v1/tasks/{task_id}`，直到 `task_status` 变为 `SUCCEEDED`（取结果视频 URL）或 `FAILED`/`UNKNOWN`（取错误码与错误信息）。

请求体骨架（字段需按所选系列子文档替换）：

```json
{
  "model": "<见对应系列子文档>",
  "input": {
    "prompt": "<视频内容描述>",
    "img_url": "<图生视频时提供>"
  },
  "parameters": {
    "resolution": "<见子文档>",
    "duration": "<见子文档>"
  }
}
```

工程建议：

- 轮询采用退避策略（如初始 3–5s，逐步放大间隔），并设置总超时；视频生成耗时通常在分钟级。
- 素材使用公网可访问的 URL，避免内网地址或需要登录鉴权的链接。
- 任务成功后立即下载或转存视频，不要长期依赖返回的临时地址。
- 以 `task_id` 作为业务侧幂等键，避免重试造成重复计费。

## 限制和注意事项

- **必须异步调用**：视频生成不提供同步返回结果的调用方式，缺少异步请求头会直接报错。
- **配额与并发**：各系列的限流（QPS、同时处理任务数）、免费额度与计费单位（按秒/按次/按分辨率）不同，需查子文档与控制台。
- **输入校验**：图片/音频的格式、分辨率、宽高比、文件大小与时长均有约束，超限会在任务创建或执行阶段失败。
- **结果时效**：任务记录与生成视频的下载链接均有有效期，过期后需重新生成。
- **内容安全**：prompt 与输入素材会经过安全审核，命中策略时任务失败并返回相应错误码。

> **注意**：本页的参数字段、轮询与时效说明属于视频生成 API 的通用模式，来源于对 [视频生成](../../raw/model-api-reference/video-generation-api.md) 所列各系列文档结构的归纳；索引文档本身未给出具体数值（如时长上限、链接有效期、限流阈值）。任何硬性数值请以对应系列子文档的最新版本为准。

## 来源文档

- [视频生成](../../raw/model-api-reference/video-generation-api.md)



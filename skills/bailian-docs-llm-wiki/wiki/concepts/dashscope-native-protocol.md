# DashScope 原生协议

DashScope 原生协议是百炼平台自有的 HTTP API 规范，以 `/api/v1/...` 为路径前缀，采用 `model` + `input` + `parameters` 三段式请求体，并通过 `X-DashScope-*` 系列请求头控制异步、业务空间等行为。它是平台覆盖面最广的调用方式：文本与多模态生成、图像/视频/3D 生成、文件管理、模型生产、智能体应用调用均以其为基础，部分能力（如 Qwen-Audio）仅支持该协议。

## 与其他协议的关系

| 协议 | 典型路径 | 定位 |
| --- | --- | --- |
| DashScope 原生 | `/api/v1/services/aigc/...`、`/api/v1/apps/...`、`/api/v1/files` | 功能最全，独有能力与异步任务的唯一入口 |
| OpenAI Chat Completions | `/compatible-mode/v1/chat/completions` | 已有 OpenAI 应用迁移，通用文本/多模态对话 |
| OpenAI Responses | `/compatible-mode/v1/responses` | 内置工具、服务端上下文管理 |
| Anthropic Messages | `/apps/anthropic/v1/messages` | 已有 Anthropic 应用迁移 |

选型原则：能用兼容协议满足的通用对话场景优先用兼容协议（生态成熟、迁移成本低）；需要 DashScope 独有能力、异步长任务或平台管理类接口时，必须使用原生协议。

## 接入地址与鉴权

推荐使用业务空间专属域名，`{WorkspaceId}` 取自控制台「业务空间详情」：

```
https://{WorkspaceId}.<region>.maas.aliyuncs.com
```

支持的 region：`cn-beijing`、`ap-southeast-1`、`us-east-1`、`eu-central-1`、`ap-northeast-1`、`cn-hokong` 中除笔误外的六个地域（北京、新加坡、弗吉尼亚、法兰克福、东京、中国香港）。各地域覆盖不一致，跨地域调用前先确认目标接口是否可用。

旧域名 `https://dashscope.aliyuncs.com` / `https://dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移到专属域名。注意 Flow Agent 的应用调用接口文档中实际 endpoint 仍为 `dashscope.aliyuncs.com`，与概览页给出的专属域名口径不同，以各接口文档为准。

鉴权统一为 Bearer Token：

```
Authorization: Bearer $DASHSCOPE_API_KEY
Content-Type: application/json
```

**各地域 API Key 不通用**，需分别获取；跨地域调用会鉴权失败。组件类接口（Prompt 模板、长期记忆等）走阿里云 OpenAPI 网关，使用 AccessKey 签名而非 Bearer Token，不属于本协议范畴。

## 请求结构

```json
{
  "model": "wan3.0-video-generation",
  "input": {
    "prompt": "描述文本",
    "image_url": "首帧图片URL"
  },
  "parameters": {
    "resolution": "720P",
    "duration": 5
  }
}
```

- `model`（必选）：模型标识符，第三方模型带厂商前缀，如 `kling/kling-v3-turbo-video-generation`、`Tripo/Tripo-H3.1`。
- `input`：业务输入，字段随能力而异（`prompt`、`messages`、`image_url`、`audio_url`、`fileUrl` 等）。
- `parameters`：生成控制参数（分辨率、时长、宽高比、质量档位等）。

响应通常包含 `request_id`、`output`、`usage`；异步任务的 `output` 中带 `task_id` 与 `task_status`。

## 关键请求头

| Header | 值 | 说明 |
| --- | --- | --- |
| `Authorization` | `Bearer sk-xxxx` | 对应地域的 API Key |
| `Content-Type` | `application/json` | 文件上传为 `multipart/form-data` |
| `X-DashScope-Async` | `enable` | 异步任务必选，缺失报 `current user api does not support synchronous calls` |
| `X-DashScope-OssResourceResolve` | `enable` | 使用平台临时存储的 `oss://` 前缀 URL 时必选 |
| `X-DashScope-WorkSpace` | 业务空间 ID | 应用调用位于子业务空间时传递 |

## 各场景中的使用

### 文本与多模态生成

- 纯文本：`POST /api/v1/services/aigc/text-generation/generation`
- 多模态：`POST /api/v1/services/aigc/multimodal-generation/generation`

Qwen-Audio **不支持 OpenAI 兼容协议**，只能走 DashScope 原生协议。Qwen-MT 系列翻译模型同样可通过原生协议调用，图像翻译与全模态翻译的输入放在 `input.image_url` / `input.fileUrl`，术语干预等扩展项放在 `input.ext` 下。

### 图像生成

分为 OpenAI 兼容、DashScope HTTP（同步/异步）、DashScope SDK 三类。耗时较长的创意工具（人像重绘、虚拟模特、海报排版）与部分第三方模型走异步模式。

### 视频与 3D 生成

统一采用「创建任务 → 轮询获取结果」两步式异步流程，单次任务通常 1–5 分钟。

- 视频：按模型家族区分端点，万相 2.7/3.0 使用新版协议，2.1–2.6 的旧版协议与之**不兼容**。
- 3D（Tripo）：`POST /api/v1/services/aigc/video-generation/3d-generation`，通过 `model` 区分生成、后处理、动画能力，仅北京地域。

任务状态枚举：`PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`CANCELED`、`UNKNOWN`。`task_id` 有效期 **24 小时**，创建成功后应轮询获取，不要重复创建任务。后处理类接口可用 `original_model_task_id` 引用前序任务的输出模型。

### 文件管理

`/api/v1/files` 提供上传（`POST`，multipart）、查询（`GET /{file_id}`）、列举（`GET`，`page_no`/`page_size`）、删除（`DELETE /{file_id}`）。上传时通过 `purpose` 声明用途（`fine-tune` / `file-extract` / `batch`），决定下游能力与大小上限。

多文件上传**部分失败不会导致整个请求报错**，需逐项检查返回体的 `uploaded_files` 与 `failed_uploads`。

> 该套原生文件接口主要用于兼容历史场景，新项目推荐优先使用 OpenAI 兼容的 `/compatible-mode/v1/files`。

### 模型生产

微调与部署全链路均以原生协议暴露：`/api/v1/fine-tunes`（创建、查询、取消、删除、日志）、`/api/v1/fine-tunes/{job_id}/checkpoints`、`/api/v1/custom-models/import`、`/api/v1/fine-tunes/compress/*`、`/api/v1/deployments`（含吞吐预留与智能路由）。

例外：强化学习（RL）与 OPD 蒸馏不走 REST API，需通过 DashScope SDK/CLI 提交（`dashscope rl run` 或 `AgenticRL().run()`）。

### 智能体与工作流应用

`POST /api/v1/apps/{APP_ID}/completion` 是功能最全的应用调用入口，支持新版智能体（Agent 2.0）及旧版智能体/工作流。核心参数：

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `app_id` | URL 路径 | 控制台应用卡片复制 |
| `prompt` | `input` 对象 | 用户输入指令 |
| `session_id` | `input` 对象 | 云端对话历史标识，连续 1 小时无请求后失效 |
| `stream` | — | 是否流式输出，默认 `false` |
| `workspace` | Header `X-DashScope-WorkSpace` | 子业务空间 ID |

工作流与旧版智能体额外支持 `messages` 数组手动传入多轮上下文。应用调用接口当前仅适用于华北2（北京）。

### 音视频（非实时）

语音识别、语音合成、音频打标、音频生成、音视频翻译等模块的具体协议约定见各自子文档；音频打标依赖 Qwen-Audio，因此必然走原生协议。

## 开发者注意事项

- **同步 vs 异步**：视频、3D 及部分图像接口 HTTP 仅支持异步，务必带上 `X-DashScope-Async: enable`；同一能力在不同模型上可能同步/异步不一致（如 `qwen-mt-image-2.0` 支持同步，`qwen-mt-image` 仅异步）。
- **地域先行**：三方直供模型、

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [image generation](../api/image-generation.md)
- [video generation api](../api/video-generation-api.md)
- [file management api](../api/file-management-api.md)
- [flow agent api](../api/flow-agent-api.md)
- [model production](../api/model-production.md)
- [audio api directory](../api/audio-api-directory.md)
- [qwen mt translation models](../api/qwen-mt-translation-models.md)
- [3d generation](../api/3d-generation.md)



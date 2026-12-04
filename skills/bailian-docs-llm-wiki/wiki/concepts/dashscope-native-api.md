# DashScope 原生协议与 SDK

DashScope 是阿里云百炼平台的原生模型服务协议，以 `/api/v1` 为路径前缀、`model` + `input` + `parameters` 为请求体骨架，并配套 Python / Java 等语言的 DashScope SDK。相比 OpenAI 兼容、Anthropic 兼容等"兼容层"接口，DashScope 原生协议覆盖百炼的全部模型与参数能力，是使用平台独有功能（多模态向量、稀疏向量、Qwen-Audio、图像/视频生成、调优后模型、异步任务与文件管理等）时的必经通道。

## 一、定位：原生协议 vs 兼容接口

百炼同一批模型资源可通过多套协议访问，路径与能力边界不同：

| 协议 | 路径（域名之后） | 定位 |
| --- | --- | --- |
| DashScope 原生 | `/api/v1` | 功能集与参数支持最完整，覆盖全部模态与平台配套能力 |
| OpenAI 兼容 | `/compatible-mode/v1` | 迁移成本最低，替换 `api_key` / `base_url` / `model` 即可复用 OpenAI 生态 |
| Anthropic 兼容 | `/apps/anthropic` | 兼容 Anthropic Messages，支持思考与工具调用 |

**选型原则**：已有 OpenAI / Anthropic 应用优先走兼容层；需要细粒度参数控制、百炼独有能力或平台管理类接口时走 DashScope。兼容 ≠ 等价——兼容层可能不暴露全部原生参数，部分参数会被忽略。

**必须使用 DashScope 的典型情况**：

- 在百炼调优并部署的模型**仅支持 DashScope 方式调用**，用 OpenAI SDK 的 `base_url` 调用会失败。
- Qwen-Audio、多模态向量、稀疏向量等无兼容层对应实现的能力。
- 图像/视频生成、图像翻译、全模态翻译等以 `input` / `parameters` 组织请求的模型。
- 原生文件管理、异步任务管理、临时 API Key 等平台侧接口。

## 二、接入要素

### 域名与路径

| 域名形态（北京示例） | 说明 |
| --- | --- |
| `https://dashscope.aliyuncs.com` | 中心化共享域名（新加坡为 `dashscope-intl.aliyuncs.com`），旧域名仍可用 |
| `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com` | 业务空间专属域名，官方推荐生产使用 |
| `https://trial.cn-beijing.maas.aliyuncs.com` | 试用域名，限流较小 |

- `{WorkspaceId}` 在控制台「业务空间详情」查看；地域片段如 `cn-beijing`、`ap-southeast-1`、`us-east-1`、`ap-northeast-1`、`eu-central-1`。
- 原生协议在域名后接 `/api/v1`，例如文件接口 `https://dashscope.aliyuncs.com/api/v1/files`。
- **模型、Endpoint、API Key 必须属于同一地域与计费方案**，否则返回 401。用北京 Key 调用其他地域 endpoint 会得到 `invalid_api_key`，这是地域不匹配而非 Key 失效。

### 鉴权

```bash
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'
```

HTTP 调用统一使用 `Authorization: Bearer ${DASHSCOPE_API_KEY}`；SDK 默认从环境变量读取。API Key 权限由归属业务空间决定，无需按模型类型分别创建；调优部署的模型只能用其所在空间的 Key 调用。

### 请求体骨架

DashScope 请求通常由三部分组成（具体字段以各模型子文档为准）：

- `model`：模型标识，生产环境建议锁定带日期的快照版本，避免别名切换导致效果漂移。
- `input`：输入内容，如文本 `messages`、图片 `image_url`、多模态 `contents`、文件 `fileUrl` 等。
- `parameters`：输出与行为控制，如尺寸、数量、维度、翻译扩展 `ext` 等。

> **注意**：不同模型系列的 `input` / `parameters` 字段命名与嵌套层级并不通用（例如翻译三条产品线的术语字段分别为 `terms`、`ext.terminologies`、`ext.glossary`）。**不要跨接口、跨模型套用参数名**，也不要把 OpenAI 兼容的扁平参数直接搬进原生请求体。

## 三、在百炼各场景中的使用

### 文本生成（Qwen）

DashScope 是四套文本生成接口之一，以 `messages` 组织多轮上下文，由调用方自行拼接历史；走标准 function call 回路（模型返回调用意图 → 客户端执行 → 回传结果）。需要最细粒度参数控制或百炼独有功能时选择它。

### 图像 / 视频生成

Qwen-Image、通义万相、Z-Image 及第三方模型均通过 DashScope HTTP/SDK 调用，

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [preparations](../api/preparations.md)
- [image generation](../api/image-generation.md)
- [audio api directory](../api/audio-api-directory.md)
- [vector and sort](../api/vector-and-sort.md)
- [file management api](../api/file-management-api.md)
- [qwen mt translation models](../api/qwen-mt-translation-models.md)
- [more about models](../api/more-about-models.md)
- [model training](../guides/model-training.md)



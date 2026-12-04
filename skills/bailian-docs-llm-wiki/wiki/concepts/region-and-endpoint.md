# 地域与接入地址

百炼平台按**地域（Region）**隔离服务资源，每个地域拥有独立的接入域名、API Key 和可用模型列表；**接入地址（Base URL / Endpoint）**则是调用具体 API 时使用的域名与路径前缀。三者必须匹配——模型、API Key 与 Base URL 属于同一地域（且计费方案一致），否则调用会失败或返回 401。

## 核心原则：地域隔离

- **不能跨地域混用**：北京地域的 API Key 无法调用新加坡的接入地址，反之亦然。
- **模型可用性因地域而异**：部分能力仅在特定地域开放（见下文"地域限制速查"）。
- **API Key 数量按"账号 + 地域"维度限制**（最多 50 个），而非按业务空间。
- 控制台创建 API Key、开通模型、获取业务空间 ID 时，都需先切换到目标地域。

## 常用地域与地域 ID

| 地域 | 地域 ID | 说明 |
| --- | --- | --- |
| 华北2（北京） | `cn-beijing` | 主力地域，模型与功能覆盖最全 |
| 新加坡 | `ap-southeast-1` | 国际站主要地域 |
| 弗吉尼亚 | `us-east-1` | 仅业务空间专属域名形态 |

## 两套接入体系

百炼存在两套独立的 API 体系，域名形态和鉴权方式完全不同，**不可混用**：

| 体系 | 域名形态 | 鉴权 | 典型用途 |
| --- | --- | --- | --- |
| DashScope 网关（模型 API） | `dashscope.aliyuncs.com` / `{WorkspaceId}.{region}.maas.aliyuncs.com` | `Authorization: Bearer <API-Key>` | 模型推理、图像/3D 生成、Knowledge API、应用调用、模型生产 |
| 阿里云 OpenAPI（组件类） | `bailian.{regionId}.aliyuncs.com` | AccessKey 签名（`ACS3-HMAC-SHA256`） | 数据连接、知识库管理、Prompt 模板、长期记忆等应用组件 |

> **注意**：不要将百炼 API Key 用于组件类接口，也不要对 DashScope 网关接口使用 AccessKey 签名。组件类接口建议使用阿里云 SDK 发起调用，免去自行计算签名。

## 模型 API 的 Base URL 选择

### 按域名类型（以北京、按量付费为例）

| 域名类型 | 形态 | 适用场景 |
| --- | --- | --- |
| DashScope 共享域名 | `https://dashscope.aliyuncs.com/...` | 存量调用，支持跨业务空间 Key |
| 业务空间专属域名 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/...` | **生产推荐**：更高吞吐、更低时延、空间级流量隔离；仅限本空间 Key |
| 试用域名 | `https://trial.cn-beijing.maas.aliyuncs.com/...` | 临时测试，限流值较小 |

其他地域的共享域名：新加坡为 `https://dashscope-intl.aliyuncs.com`；弗吉尼亚仅提供专属域名 `https://{workspaceId}.us-east-1.maas.aliyuncs.com`。

### 按协议后缀

同一域名下，路径后缀决定兼容协议：

| 后缀 | 协议 |
| --- | --- |
| `/compatible-mode/v1` | OpenAI 兼容 |
| `/apps/anthropic` | Anthropic 兼容 |
| `/api/v1` | DashScope 原生 |

例如 OpenAI SDK 的 `base_url` 应设为 `https://dashscope.aliyuncs.com/compatible-mode/v1`，而 DashScope 原生 HTTP 调用（如 3D 生成、模型调优）使用 `/api/v1` 下的具体服务路径。

### 强制使用专属域名的场景

- **DTU（独占吞吐）部署**：必须使用业务空间专属域名及该空间的 API Key，不能用共享域名；普通 MU / LoRA / 后付费部署两类域名均可。
- **Tripo 3D 生成**：端点固定为 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation`。
- **Knowledge API 与 Flow Agent 应用调用**：Base URL 均为 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`。

## 组件类 OpenAPI 的服务接入点

应用组件 API（产品代码 `bailian/2023-12-29`）提供公网与 VPC 两种接入地址：

| 地域 | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- |
| 华北2（北京） | `bailian.cn-beijing.aliyuncs.com` | `bailian-vpc.cn-beijing.aliyuncs.com` |
| 新加坡 | `bailian.ap-southeast-1.aliyuncs.com` | `bailian-vpc.ap-southeast-1.aliyuncs.com` |

VPC 地址适用于同地域阿里云内网环境，可降低时延并避免公网出口依赖。接口路径中普遍包含 `WorkspaceId`（形如 `llm-xxxxxxxxxxxx`），需在控制台获取。

## 关键参数与配置

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `DASHSCOPE_API_KEY` | 环境变量 | 目标地域创建的 API Key，DashScope SDK 自动读取 |
| `base_url` / Endpoint | SDK 初始化或 HTTP 请求 | 必须与 API Key 同地域、同计费方案 |
| `{WorkspaceId}` | 域名或路径 | 业务空间 ID，专属域名与组件类接口均需要 |
| `X-DashScope-WorkSpace` | 请求头 | 通过共享域名调用子业务空间资源时携带（模型生产等场景） |
| `Authorization: Bearer <key>` | 请求头 | DashScope 网关鉴权 |

## 各场景的地域限制速查

| 场景 | 地域限制 |
| --- | --- |
| Token Plan 团队版 | 仅北京 |
| Tripo 3D 生成全系列 | 仅北京，须用北京 API Key |
| 万相旧版模型（`wanx-v1`、涂鸦作画、局部重绘）、通用图像编辑 2.1、Vidu | 仅北京 |
| 视频生成 / 语音合成微调 | 仅北京 |
| 文本生成微调 | 北京、新加坡 |
| 图像生成微调 | 北京为主，`qwen-image-2.0` 系列另支持新加坡 |
| IP 白名单中的 IPv6 | 仅北京支持 |

## 常见坑点

1. **401 错误**：优先检查 Base URL 与 API Key 是否同地域、同计费方案，其次检查协议后缀是否正确。
2. **模型不存在 / 无权限**：确认模型在目标地域已上线并在业务空间授权，第三方模型（可灵、Vidu、Tripo）还需在模型市场单独开通。
3. **专属域名 + 其他空间 Key**：专属域名仅接受本业务空间的 API Key，跨空间调用请改用共享域名。
4. **多地域部署**：为每个地域分别创建 API Key 并维护对应的 Base URL 配置，不要复用同一套凭证。

## 关联主题页

- [preparations](../api/preparations.md)
- [image generation](../api/image-generation.md)
- [3d generation](../api/3d-generation.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [application component api reference](../api/application-component-api-reference.md)
- [flow agent api](../api/flow-agent-api.md)
- [rag api](../api/rag-api.md)
- [model production](../api/model-production.md)



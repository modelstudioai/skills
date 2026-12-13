# API Key 与鉴权方式

API Key 是百炼平台调用模型与应用推理接口的身份凭证（形如 `sk-xxx`），通过 HTTP 头 `Authorization: Bearer <api-key>` 传递；而管理类 OpenAPI（应用组件、Token Plan 管理、席位计费等）不使用 API Key，改用阿里云 AccessKey 签名。理解「哪类接口用哪种鉴权、Key 的权限边界由什么决定」是接入百炼的第一步。

## 两套鉴权体系

| 维度 | API Key（Bearer） | AccessKey 签名 |
| --- | --- | --- |
| 凭证形态 | `sk-xxx`（长期）、`st-xxx`（临时） | `ALIBABA_CLOUD_ACCESS_KEY_ID` / `..._SECRET` |
| 传递方式 | `Authorization: Bearer <api-key>` | `Authorization: ACS3-HMAC-SHA256 Credential=...,SignedHeaders=...,Signature=...`（ROA）；BssOpenApi 为 RPC `HMAC-SHA1` |
| 典型域名 | `dashscope.aliyuncs.com`、`{WorkspaceId}.{region}.maas.aliyuncs.com` | `bailian.{regionId}.aliyuncs.com`、`modelstudio.cn-beijing.aliyuncs.com`、`business.aliyuncs.com` |
| 权限来源 | 控制台配置（归属业务空间 + 模型范围 + IP 白名单 + 预算） | RAM 策略（如 `AliyunBailianDataFullAccess`、`sfm:CreateIndex`、`bssapi:CreateCreditSeat`） |
| 错误结构 | 错误码 + message + `request_id` | 阿里云统一结构 `Code` / `Message` |

**组件类 OpenAPI 明确不支持 `Authorization: Bearer`**，必须用 SDK 或 OpenAPI Explorer 生成签名；反之，推理接口不接受 AccessKey 签名。

## 各场景中的使用方式

| 场景 | 鉴权 | 要点 |
| --- | --- | --- |
| 模型推理（DashScope 原生 / OpenAI 兼容 / Anthropic 兼容） | API Key | Base URL 必须与 Key 的计费方案、地域匹配 |
| 应用调用（智能体 / 工作流，DashScope 应用网关） | API Key | 默认空间只需 APP ID；子空间应用需额外传 `X-DashScope-WorkSpace` |
| Responses API（应用 OpenAI 兼容） | API Key | 同上，路径为 `/api/v2/apps/agent/{APP_ID}/compatible-mode/v1` |
| Managed Agents API | API Key | Endpoint 含 `workspace_id`，当前仅 `cn-beijing` |
| Skill API | API Key | Endpoint 含 `workspace_id`；身份缺失/无效返回 `401 WORKSPACE_ID_ILLEGAL` |
| 异步任务查询 / 取消、临时文件上传 | API Key | 可查同一主账号下任意 Key 提交的任务，不能跨主账号 |
| 知识库检索（RAG API、Spring AI Alibaba SDK） | API Key | 走 `maas` 域名 |
| 知识库/数据管理 OpenAPI（`bailian/2023-12-29`，含 Retrieve） | AccessKey（ROA） | RAM 用户还需**加入目标业务空间** |
| Prompt 模板、长期记忆等组件接口 | AccessKey | 与应用调用接口域名、错误结构均不同 |
| Token Plan 团队版管理（组织/成员/席位/API Key/用量） | AccessKey | ModelStudio `2026-02-10`；席位购买走 BssOpenApi |
| 浏览器 / App / 小程序 | 临时 API Key | 由后端用长期 Key 签发，见下文 |

## API Key 的权限边界

Key 的可调用范围由三层叠加决定，任一层不满足即失败：

1. **地域**：每个地域有独立域名、Key 与模型列表，**不能跨地域混用**（北京、新加坡、弗吉尼亚、中国香港互不通用）。
2. **业务空间**：默认业务空间的 Key 可调用该空间部署范围内所有标准模型；子业务空间的 Key 只能调用已授权模型。**调优后部署的模型只能用其所在业务空间的 Key 调用**；子空间模型调用必须使用该空间的 Key。
3. **Key 自身权限**：创建时选 `全部`（默认）或 `自定义`（IP 白名单 + 可访问模型范围）。

此外，Base URL 需与**同一计费方案**的 Key 配套，否则返回 401：

| 方案 | 域名形态（北京为例） |
| --- | --- |
| DashScope 共享域名 | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| 业务空间专属域名（生产推荐） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| 试用域名 | `https://trial.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` |

路径规则：OpenAI 兼容 `/compatible-mode/v1`（Coding Plan 为 `/v1`）、Anthropic 兼容 `/apps/anthropic`。

## 关键参数与配置

### 请求侧

| 参数 / 头 | 位置 | 说明 |
| --- | --- | --- |
| `Authorization: Bearer <api-key>` | Header | 所有 API Key 类接口的鉴权头 |
| `X-DashScope-WorkSpace` | Header | 子业务空间应用调用必传（SDK 对应 `workspace`） |
| `workspace_id` / `WorkspaceId` | URL 路径 | 专属域名、Managed Agents、Skill、组件 OpenAPI 的作用域 |
| `DASHSCOPE_API_KEY` | 环境变量 | DashScope SDK 默认读取的 Key 变量名 |
| `ALIBABA_CLOUD_ACCESS_KEY_ID` / `_SECRET` | 环境变量 | OpenAPI SDK 默认凭证链 |
| `x-acs-action` / `x-acs-version` / `x-acs-date` / `x-acs-content-sha256` / `x-acs-signature-nonce` | Header | ModelStudio ROA 接口公共头，版本号混用会返回 `InvalidAction.NotFound` |

### 配置示例

```bash
# Linux / macOS 会话级
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'
# 永久生效（macOS 改 ~/.zshrc 或 ~/.bash_profile）
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
```

```powershell
# Windows 当前用户永久（需新开窗口）
[Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", "<YOUR_API_KEY>", [EnvironmentVariableTarget]::User)
```

Windows CMD 用 `setx`（永久）或 `set`（会话）。后台服务建议用 systemd `EnvironmentFile` 加载密钥文件并 `chmod 600`。

### 临时 API Key

由**后端**持长期 Key 调用 tokens 接口签发，下发给不可信客户端：

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `expire_in_seconds`（Query） | Number | TTL，`[1, 1800]` 秒，默认 60 秒 |
| `token`（响应） | String | 临时 Key，前缀 `st-` |
| `expires_at`（响应） | Number | 过期时间，UNIX 秒级时间戳 |

约束：

- **继承签发它的长期 Key 的全部权限**（含模型、知识库访问限制），不是降权手段；要更小权限必须先收窄长期 Key。
- **无法手动删除或提前吊销**，只能等到期，因此 TTL 尽量短，并显式传参而非依赖默认值。
- 签发接口需自行校验调用方身份并限频，避免成为公开凭证发放入口。
- 失败返回 `code`（如 `InvalidApiKey`）、`message`、`request_id`。

## 配额与生命周期

| 项目 | 限制 |
| --- | --- |
| API Key 数量 | 账号 + 地域维度最多 50 个（不按业务空间限制） |
| 业务空间数量 | 单主账号最多 20 个（含默认空间） |
| 自定义权限可选模型 | 最多 30 个，且限于该空间已授权模型 |
| IP 白名单 | 最多 50 个地址/网段，英文逗号分隔；IPv6 仅华北2（北京）支持 |
| 有效期 | 长期 Key 无失效时间；临时 Key 最长 1800 秒 |

- **明文只显示一次**：新版 Key 仅在创建成功弹窗完整展示，关闭后只能重置或重建。
- 主动删除立即失效且不可恢复；**已提交的异步任务仍会继续执行并计费**，需手动终止。
- RAM 用户移出业务空间后 Key 失效，重新加入后恢复。
- **2026 年 3 月 25 日之前**由 RAM 用户创建的 Key 与该用户绑定，删除 RAM 用户会级联删除且不可恢复；**该日期及之后**创建的 Key 不再级联，删除 RAM 用户后仍可用。迁移账号体系前先确认 Key 创建时间。
- 轮换：新建 Key **不会**使旧 Key 失效，也不继承旧 Key 的权限与预算配置。流程为「建新 Key → 更新引用 → 验证 → 删旧 Key → 更新台账」。
- 自动化管理：ModelStudio OpenAPI `CreateApiKey` / `ListApiKeys`，调用方需 `AliyunBailianFullAccess` 或含 `modelstudio:CreateApiKey` 的自定义策略；该 RAM 权限与控制台角色（超级管理员 / 业务空间管理员）相互独立。

## 安全实践

- 一业务一 Key，生产 / 测试 / 调试分离；按最小权限原则分发。
- 长期 Key 只存服务端密钥管理服务或 Secret 注入，禁止进入前端产物、代码仓库、Prompt / 知识库 / Agent 上下文、请求 URL、日志与第三方中转服务。
- IP 白名单填百炼实际看到的**公网出口 IP**（NAT / 代理场景不是内网地址），默认放通全部 IPv4。
- 预算控制支持账号 / 空间 / 单 Key 三级；开启「达到预算后立即停止」后耗尽返回 **429**。
- OpenAPI 侧不要使用主账号 AK，创建仅有 API 访问权限的 RAM 用户；组件类接口 RAM 用户还需加入目标业务空间。

## 常见失败与排查

| 现象 | 常见原因 |
| --- | --- |
| 401 | Key 与 Base URL 的计费方案 / 地域不匹配；跨地域使用 Key |
| `InvalidApiKey` | Key 错误、已删除、RAM 用户已移出空间 |
| `401 WORKSPACE_ID_ILLEGAL`（Skill API） | 身份缺失或无效、workspace_id 不匹配 |
| 模型不可见 / 无权限 | 子业务空间未授权该模型；调优部署模型用了其他空间的 Key |
| 429 | 触发空间限流，或预算耗尽且开启立即停止 |
| `InvalidAction.NotFound`（OpenAPI） | `x-acs-version` 与接口不匹配 |

## 文档口径差异提示

- Managed Agents 认证文档同时出现「Key 可访问其归属工作空间下全部资源」与「Key 具有账号级权限」两种表述，实际范围以控制台配置为准。
- 临时 Key 文档正文称默认 60 秒，示例却用 `expire_in_seconds=1800`；应用侧临时 Key 文档声明使用新加坡 Endpoint，但示例 URL 与北京相同。集成时显式传参并使用对应地域的官方 Endpoint。
- 权限管理页把「OpenAPI 接口权限」标为三种角色均不支持，实际含义是该权限不由百炼页面授权体系分配，OpenAPI 调用权限由 RAM 策略决定。

## 关联主题页

- [preparations](../api/preparations.md)
- [more](../api/more.md)
- [more about models](../api/more-about-models.md)
- [token plan api](../guides/token-plan-api.md)
- [application component api reference](../api/application-component-api-reference.md)
- [security and compliance](../guides/security-and-compliance.md)
- [flow agent api](../api/flow-agent-api.md)
- [managed agents api](../api/managed-agents-api.md)
- [skill api overview](../api/skill-api-overview.md)



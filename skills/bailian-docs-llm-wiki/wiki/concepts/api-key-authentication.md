# API Key 与鉴权

API Key 是百炼平台调用模型与应用服务的身份凭证，通过 HTTP `Authorization: Bearer <key>` 请求头完成鉴权。它同时承载了归属账号、地域、业务空间三层边界以及模型访问范围、IP 白名单等权限约束，是计费分账、限流和用量审计的最小追踪单元。

## 凭证体系：四类凭证不要混用

百炼的"鉴权"并非只有一种密钥，不同接口族使用不同凭证：

| 凭证类型 | 形态 | 适用接口 | 获取方式 |
| --- | --- | --- | --- |
| 模型/应用 API Key | `sk-` 前缀长期 Key | DashScope 原生、OpenAI 兼容、Anthropic 兼容、Agents API | 控制台 API Key 页面创建 |
| 临时 API Key | `st-` 前缀短期 Key | 同上（客户端直连场景） | 后端用长期 Key 换取 |
| Token Plan 专属 Key | `sk-sp-` 前缀 | Token Plan / Coding Plan 专属域名 | 订阅后由控制台或席位分配生成 |
| AccessKey（AK/SK）/ STS | 阿里云主账号或 RAM 用户凭证 | ModelStudio OpenAPI、BssOpenApi 等管控接口 | RAM 控制台 |

关键区分：**API Key 用于数据面（调模型），AK/SK 用于管控面（建 Key、管席位、查订阅）**。用 API Key 调 `CreateApiKey` 或用 AK/SK 直接调模型都会失败。

## 各场景中的使用方式

### 1. 模型与应用 API 调用

所有推理类接口统一使用 Bearer Token：

```bash
curl -X POST "$BASE_URL/compatible-mode/v1/chat/completions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "qwen-plus", "messages": [{"role":"user","content":"你好"}]}'
```

**Base URL 必须与 API Key 属于同一计费方案**，否则返回 401：

| 计费方案 | Base URL 形态 | Key 来源 |
| --- | --- | --- |
| 按量付费 · 共享域名 | `dashscope.aliyuncs.com` | 支持跨业务空间 Key（历史域名，建议迁移） |
| 按量付费 · 空间专属域名 | `{WorkspaceId}.{region}.maas.aliyuncs.com` | 仅限本空间 Key，生产推荐 |
| 按量付费 · 试用域名 | `trial.{region}.maas.aliyuncs.com` | 临时验证，限流较小 |
| Token Plan | `token-plan.cn-beijing.maas.aliyuncs.com` | Token Plan 专属 Key |
| Coding Plan | `coding.dashscope.aliyuncs.com` | Coding Plan 专属 Key |

Token Plan / Coding Plan 的 Key **仅限 Claude Code、Codex 等 AI 工具交互式使用，不能用于后端服务**。

DashScope Python SDK 2.0 通过 `Client` 构造参数注入鉴权，读取优先级为：**构造参数 > `dashscope.settings` > 环境变量 > `~/.dashscope/config.toml`**。

### 2. 子业务空间调用与分账

在子业务空间创建 Key → 为该空间授予模型调用权限 → 用该空间的 Key 发起调用，即可实现权限隔离与费用分账。注意：

- 调用标准模型（如 `qwen-plus`）需要显式授权；调优后部署的模型无需额外授权。
- 调优后的模型**仅支持 DashScope 原生方式**，不支持 OpenAI 兼容方式。
- **默认业务空间无法设置模型调用限制与限流**，需要隔离时必须新建非默认空间。

### 3. 不可信客户端：临时 API Key

浏览器、移动 App、小程序不应持有长期 Key，由可信后端换取临时凭证下发：

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

响应：`{"token": "st-****", "expires_at": 1744080369}`

> **重要**：临时 Key **完整继承签发它的长期 Key 的全部权限**（含模型/知识库访问限制）。临时化 ≠ 降权，需要更小权限必须先收窄长期 Key。到期自动失效，**无法提前删除或吊销**。

### 4. Agents API 与 Vault/Credential

Managed Agents API 及 OpenAI 兼容 Agents API 的 Vault、Credential 管理接口同样使用 `Authorization: Bearer $DASHSCOPE_API_KEY`，Base URL 为 `$AGENTSTUDIO_URL`。

这里存在两层密钥概念，容易混淆：

- **平台鉴权层**：调用 Vault/Credential 接口用的百炼 API Key。
- **业务凭据层**：Vault 内托管的第三方密钥（`environment_variable` 静态密钥或 `env_oauth` OAuth Token），以环境变量形式注入 Agent 会话，供 Agent 访问外部服务。

业务凭据的敏感值（`secret_value`、`access_token`、`refresh_token`、`client_secret`）**仅写入时传入，任何响应都不回显**；且只在发往 `networking.allowed_hosts` 列表内域名的**请求头**中被替换，请求体与查询参数中的占位符不生效。

### 5. CLI 鉴权

`bl` / `bailian` CLI 按命令族区分所需凭证，多种凭证可共存：

| 方式 | 命令 | 覆盖范围 | 有效期 |
| --- | --- | --- | --- |
| OAuth（推荐，≥2.16.0） | `bl auth login --oauth` | 控制台类 + OpenAPI 管控类 | 多天，自动续期 |
| 普通 API Key | `bl auth login --api-key <key>` | 模型调用类 | 长期，手动轮转 |
| Token Plan Key | `bl auth login --config token-plan --api-key <sk-sp-key>` | 模型调用类 | 长期 |
| OpenAPI AK/SK | `bl auth login --open-api` | 管控类，可自动换控制台票 | 长期 |
| 控制台登录 | `bl auth login --console` | 控制台类 + 模型调用类（自动建一个 Key） | 仅 1 天 |

无浏览器环境（SSH / 容器 / CI）统一加 `--no-browser`；CI 推荐纯环境变量方式，不落盘。校验用 `bl auth status --output json`（脱敏输出），退出用 `bl auth logout`。

### 6. Token Plan 团队版：席位即 Key

团队版以坐席为单位，**分配席位时系统自动生成该成员的独立 API Key**，Credits 按席位独立计量、不跨席位共享。生命周期规则：

- **回收席位**：成员无法使用 Credits，但重新分配后原 Key 仍可用。
- **重置 Key**：原 Key 立即失效，需把新值发给成员。
- **移出成员**：Key 立即失效；若该成员已消耗 Credits，席位不会回到资源池。

管控侧对应 `CreateTokenPlanKey`（创建）与 `RotateTokenPlanKey`（重置，ID 不变、Key 值变化）两个 ModelStudio 接口。

### 7. 自动化管理 API Key

通过 ModelStudio OpenAPI（`CreateApiKey`、`ListApiKeys` 等）批量创建与管理，使用主账号或 RAM 用户 AK/SK 调用。RAM 用户需 `AliyunBailianFullAccess` 或包含 `modelstudio:CreateApiKey` 的自定义策略。注意 OpenAPI 接口权限**不属于业务空间权限体系**，需单独授权。

## 关键参数与配置

### 环境变量

| 变量名 | 用途 |
| --- | --- |
| `DASHSCOPE_API_KEY` | 模型/应用调用凭证（Linux/macOS/Windows 通用） |
| `BAILIAN_BASE_URL` | CLI 中覆盖接入地址 |
| `BAILIAN_ACCESS_KEY_ID` / `BAILIAN_ACCESS_KEY_SECRET` | CLI OpenAPI/控制台凭证 |
| `BAILIAN_SECURITY_TOKEN` | 可选，STS 临时凭证 |

```bash
# Linux / macOS 临时生效
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'

# Windows CMD 永久生效（需新开窗口）
setx DASHSCOPE_API_KEY "<YOUR_API_KEY>"
```

后台服务建议用 systemd `EnvironmentFile` 加载密钥文件，文件权限设为 `600`。CLI 的 AK/SK 按「命令参数 → 百炼环境变量 → 百炼配置 → 阿里云环境变量」**整组解析，不跨来源拼接字段**。

### Key 属性与权限参数

| 项目 | 说明 |
| --- | --- |
| 归属维度 | 账号 + 地域 + 业务空间，**各地域 Key、域名、模型列表互相独立，不能跨地域混用** |
|

## 关联主题页

- [preparations](../api/preparations.md)
- [security and compliance](../guides/security-and-compliance.md)
- [more](../api/more.md)
- [more about models](../api/more-about-models.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [token plan api](../guides/token-plan-api.md)
- [managed agents api vault api](../api/managed-agents-api-vault-api.md)
- [managed agents api credential api](../api/managed-agents-api-credential-api.md)
- [openai compatible agents api openai compatible agents api vault](../api/openai-compatible-agents-api-openai-compatible-agents-api-vault.md)
- [cli getting started](../guides/cli-getting-started.md)



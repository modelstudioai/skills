# API Key 与鉴权

API Key 是调用百炼（Model Studio）模型与应用 API 的身份凭证，请求通过 HTTP 头 `Authorization: Bearer <API Key>` 完成鉴权。一个 Key 唯一绑定「一个地域 + 一个业务空间 + 一个归属账号」，其可调用的模型范围、限流与计费口径均由归属业务空间决定。

## 凭证类型

| 类型 | 前缀 | 获取方式 | 适用场景 |
| --- | --- | --- | --- |
| 长期 API Key | `sk-` | 控制台密钥管理页面创建 | 后端服务、SDK 调用 |
| 订阅专属 Key | `sk-sp-`（Coding Plan） | 对应订阅页面获取 | AI 编码工具 / 交互式工具 |
| 临时 API Key | `st-` | 后端调用 `/api/v1/tokens` 签发 | 浏览器、App、小程序等不可信客户端 |
| 阿里云 AccessKey | — | RAM 控制台 | 调用 ModelStudio OpenAPI 管理 Key、空间、授权 |

> 长期 Key **仅在创建成功时完整显示一次**，关闭弹窗后只能看到脱敏值；未保存只能重置或重建。

## 各场景中的使用方式

### 1. 模型 API 调用（准备工作）

API Key 必须与**同一地域、同一计费方案**的 Base URL 配套，否则返回 `401`。

- OpenAI 兼容：`/compatible-mode/v1`
- Anthropic 兼容：`/apps/anthropic`
- DashScope 原生：`/api/v1`

域名形态包括 DashScope 共享域名（`dashscope.aliyuncs.com`，支持跨业务空间 Key）、业务空间专属域名（`{WorkspaceId}.{region}.maas.aliyuncs.com`，生产推荐，仅限本空间 Key）、试用域名。新接入优先使用专属域名。

推荐将 Key 写入环境变量而非硬编码：

```bash
export DASHSCOPE_API_KEY='sk-xxx'
```

Windows 可用 `setx` 或 `[Environment]::SetEnvironmentVariable(...)`；后台服务建议用 systemd `EnvironmentFile` 加载密钥文件（权限 `600`）。配置后需重启终端 / IDE。

### 2. 订阅套餐（Coding Plan / Token Plan）

订阅体系与按量计费**完全隔离**，必须使用订阅页面下发的专属 Key 与专属 Base URL，普通 `sk-` Key 不通用。

- Coding Plan：`sk-sp-` + `https://coding.dashscope.aliyuncs.com/v1`（OpenAI 协议）或 `/apps/anthropic`（Claude Code 等）。
- Token Plan：`https://token-plan.{region}.maas.aliyuncs.com/compatible-mode/v1`；团队版按**席位**分配，一席位一成员一 Key，不可共享，Key 与 Base URL 一并下发。

> 这两类 Base URL 仅限工具交互式使用，**不能用于后端服务**。

### 3. 不可信客户端：临时 API Key

由可信后端持长期 Key 签发短期令牌，前端只持有 `st-` 令牌：

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

临时 Key **继承签发它的全部权限**（含模型、知识库访问限制），因此签发用的长期 Key 应先做权限最小化。到期自动失效，**不支持提前删除**；客户端应在临近 `expires_at` 时向后端重新申领。各地域 Key 不通用。

### 4. 业务空间与权限隔离

- Key 的可调用能力**跟随归属业务空间**，不受该 RAM 用户控制台页面权限影响；无需为文生文 / 文生图 / 语音分别建 Key。
- 子业务空间调用必须使用**该空间创建的 Key**；标准模型需先为空间授予模型调用权限。
- 调优后部署的模型只能用其所在空间的 Key 调用，且**仅支持 DashScope 原生方式**，不支持 OpenAI 兼容方式。
- 默认业务空间无法设置模型限制与限流，需要隔离或分账时须新建自定义空间。

### 5. 异步任务与文件接口

任务查询、临时文件上传等接口使用同一套 Bearer 鉴权：

```http
GET /api/v1/tasks/{task_id}
Authorization: Bearer sk-xxx
```

可查询同一主账号下**任意 Key** 提交的任务，但不能跨主账号查询。

### 6. Agents API：托管第三方密钥（Vault / Credential）

与「调用百炼所需的 Key」不同，Vault / Credential 解决的是「Agent 调用外部服务所需的密钥」：

- 管理接口本身仍用 `Authorization: Bearer $DASHSCOPE_API_KEY` 鉴权。
- Credential 以环境变量形式注入 Agent 会话，`auth.secret_value` **只写不回传**，响应一律脱敏。
- `auth.networking.allowed_hosts` 限定可替换真实密钥的目标域名（最多 10 个，支持 `*.example.com`）；注入位置仅支持请求头。
- OpenAI 兼容层的 Credential 仅支持 `environment_variable`；Managed Agents Credential API 额外支持 `env_oauth`（OAuth Token 托管与自动刷新）。

### 7. 自动化管理 Key

通过 ModelStudio OpenAPI（`CreateApiKey`、`ListApiKeys` 等）管理，使用阿里云 AccessKey 鉴权，需 `AliyunBailianFullAccess` 或含 `modelstudio:CreateApiKey` 的自定义策略。注意：百炼空间内的权限管理**不能授予 OpenAPI 权限**，应用类 OpenAPI 需由主账号在 RAM 控制台附加 `AliyunBailianDataFullAccess` / `AliyunBailianDataReadOnlyAccess`。

## 关键参数与配置

### 临时 Key 接口

| 参数 / 字段 | 位置 | 说明 |
| --- | --- | --- |
| `Authorization` | Header | `Bearer <长期 API Key>` |
| `expire_in_seconds` | Query | TTL，`[1, 1800]` 秒，默认 **60 秒** |
| `token` | 响应 | 临时 Key，形如 `st-****` |
| `expires_at` | 响应 | 过期时间，UNIX 秒级时间戳 |

失败返回 `code` / `message` / `request_id`，如 `InvalidApiKey`。

### 创建 Key 时的选项

| 配置项 | 说明 |
| --- | --- |
| 归属账号 | 主账号或 RAM 用户 |
| 归属业务空间 | 决定可调用模型与计费归属，创建后不可转移 |
| 权限 | 全部 / 自定义 |
| IP 白名单 | 自定义权限下最多 50 个，默认放通全部 IPv4，需填公网出口地址（文档标注仅华北2·北京支持） |
| 可访问模型范围 | 自定义权限下最多 30 个，受空间已授权模型约束 |

创建 Key 需超级管理员或业务空间管理员角色。

### Credential 关键字段（Agents API）

| 字段 | 约束 |
| --- | --- |
| `auth.type` | `environment_variable` / `env_oauth`，创建后不可改 |
| `auth.secret_name` | 环境变量名，`^[a-zA-Z][a-zA-Z0-9_]*$`，Vault 内唯一，创建后不可改 |
| `auth.secret_value` | 只写不回传，1–1048576 字符，不含换行与 NUL |
| `auth.networking.allowed_hosts` | 最多 10 个，`*` 表示全部域名 |

## 生命周期与安全基线

**轮换**：新建 → 更新引用 → 验证 → 删除旧 Key。**新 Key 不继承旧 Key 的权限与预算配置**。重置会换发新值并使旧值立即失效；删除不可恢复。

**归属规则时间分界**：2026-03-25 起（华北2·北京）新建 Key 归属主账号，删除 RAM 用户不再级联删除 Key；该日期前由 RAM 用户创建的 Key 仍与用户绑定。人员离岗必须单独盘点并删除 / 轮换其名下 Key。将 RAM 用户移出业务空间会使其 Key 失效，重新加入后恢复。

**防泄漏**：Key 不得出现在前端产物、代码仓库、Notebook 输出、Prompt / 知识库 / Agent 上下文、URL 查询参数与日志中；客户端场景一律改用临时 Key；高安全场景叠加 PrivateLink 私网调用。

**止损**：可为账号 / 空间 / 单个 Key 设置月度预算，开启「达到预算后立即停止」后耗尽返回 `429`（存在生效延迟，PTU 溢出与应用调用不支持自动停止）。

## 排障速查

| 现象 | 优先排查 |
| --- | --- |
| `401` / `InvalidApiKey` | Key 与 Base URL 的地域、计费方案是否匹配；是否误用订阅 Key 或过期临时 Key |
| 模型无权限 | 业务空间模型授权 → 该 Key 的模型范围 → IP 白名单 |
| 调优模型调用失败 | 是否用了非归属空间的 Key；是否误用 OpenAI 兼容方式 |
| `429` | 空间 / 账号限流，或预算止损已触发 |
| 疑似泄漏 | 重置或删除 Key → 模型用量按 API Key 分组查费用 → 审计日志（默认开启，最长 30 天，不含输入输出）→ 推理日志（需提前开启投递 SLS，仅对未来数据生效） |

## 关联主题页

- [preparations](../api/preparations.md)
- [more about models](../api/more-about-models.md)
- [more](../api/more.md)
- [security and compliance](../guides/security-and-compliance.md)
- [application permission management](../guides/application-permission-management.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [managed agents api credential api](../api/managed-agents-api-credential-api.md)
- [openai compatible agents api openai compatible agents api vault](../api/openai-compatible-agents-api-openai-compatible-agents-api-vault.md)



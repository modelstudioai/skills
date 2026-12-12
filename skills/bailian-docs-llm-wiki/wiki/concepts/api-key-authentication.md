# API Key 鉴权与凭证管理

API Key 是百炼平台调用模型与应用服务的身份凭证，以 `Authorization: Bearer <key>` 形式在 HTTP 请求头中传递，其可访问范围由**归属地域、归属业务空间、权限配置**三者共同决定。它与用于管控类 OpenAPI 签名的阿里云 AccessKey 属于两套独立体系，凭证管理即围绕"选对凭证类型、收窄权限、安全注入、可轮换可追溯"展开。

## 凭证类型与适用边界

| 凭证 | 形态 | 用途 | 有效期 |
| --- | --- | --- | --- |
| 长期 API Key | `sk-` 前缀 | 模型调用、应用/Agent API、异步任务管理 | 长期，手动重置/删除 |
| 临时 API Key | `st-` 前缀 | 浏览器、移动 App 等不可信环境直连 | 1~1800 秒，到期自动失效 |
| Token Plan Key | `sk-sp-` 前缀 | 订阅额度下的 AI 工具交互式调用 | 长期 |
| Coding Plan Key | 专属 Key | 编程工具交互式调用 | 长期 |
| 阿里云 AK/SK、STS | AccessKeyId + Secret（+ SecurityToken） | 管控类 OpenAPI 签名（Key 管理、席位管理等） | AK/SK 长期；STS 短期 |
| 控制台票 / OAuth 登录态 | CLI 内部持有 | 控制台类命令（应用列表、用量、业务空间） | 控制台登录 1 天；OAuth 多天自动续期 |

**关键边界**：管控类 OpenAPI（ModelStudio、Token Plan API、BssOpenApi）**不支持** `Bearer {API_KEY}`，必须用 AccessKey 签名；反过来，模型推理接口不接受 AK/SK。Token Plan / Coding Plan 的 Key 与域名**仅限 AI 工具交互式使用，不能用于后端服务**，且与按量付费 Key 不可混用。

## 创建与配置

在**目标地域**的 API Key 页面创建，需超级管理员或业务空间管理员权限。创建时确认三项：

- **归属账号**：主账号或 RAM 用户（`username@<AccountAlias>.onaliyun.com`）。
- **归属业务空间**：默认空间或子空间，决定可调用的模型范围。默认空间无法做模型授权限制与限流，需要隔离时必须新建子空间。
- **权限**：`全部`（默认，可调用该空间已授权模型）或 `自定义`。

自定义权限的可收窄项：

| 项 | 上限 | 说明 |
| --- | --- | --- |
| IP 白名单 | 50 个 IP/网段 | 默认放通全部 IPv4；须填百炼看到的**公网出口地址**（NAT/代理场景不是内网地址） |
| 访问模型范围 | 30 个模型 | 受业务空间已授权模型约束，防止泄漏后被用于高成本模型 |

> 新版 API Key **仅在创建成功时完整显示一次**，关闭弹窗后只能重置或重建。也可用 ModelStudio OpenAPI 的 `CreateApiKey` / `ListApiKeys` 自动化管理，此时改用阿里云 AccessKey 鉴权，RAM 权限体系与控制台角色相互独立。

## 在各场景中的使用

### 1. 模型 API 调用

三种协议共用同一个 Key，只换 Base URL 路径：DashScope 原生 `/api/v1`、OpenAI 兼容 `/compatible-mode/v1`、Anthropic 兼容 `/apps/anthropic`。

**Base URL 必须与同一计费方案、同一地域的 Key 配套，否则返回 401。** 按量付费下有三类域名：共享域名（`dashscope.aliyuncs.com`，支持跨业务空间 Key）、业务空间专属域名（`{WorkspaceId}.{region}.maas.aliyuncs.com`，推荐生产使用，仅限本空间 Key）、试用域名（限流值较小）。各地域 Key 不通用。

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)
```

### 2. 第三方客户端与 CLI

Chatbox、Cline、Claude Code 等填入 **API Key + Base URL + 模型名** 即可。百炼 CLI（`bl`）按命令类型区分所需凭证：模型调用类需 API Key，控制台类需控制台票，OpenAPI 管控类需 AK/SK 或 STS。

```bash
bl auth login --api-key <key>                              # 模型调用类
bl auth login --oauth                                      # 控制台 + 管控，不含模型 Key（需 ≥ 2.16.0）
bl auth login --console                                    # 控制台 + 自动创建一个普通 API Key，登录态 1 天
bl auth login --config token-plan --api-key <sk-sp-key>    # Token Plan
bl auth status --output json                               # 脱敏查看各凭证来源
```

AK/SK 按「命令参数 → 百炼环境变量 → 百炼配置 → 阿里云环境变量」**整组**解析，不跨来源拼接字段。无浏览器环境加 `--no-browser`，把完整回调 URL（含 `code`、`state`）粘回同一会话。

### 3. 子业务空间调用与分账

限制 RAM 用户可调用模型范围、或按业务独立出账时，**必须使用该子空间自己的 Key**（默认空间 Key 权限过大）。调用标准模型前需为该空间设置模型调用权限；在百炼调优并部署的模型无需授权，但只能由所在空间的 Key 调用，且**仅支持 DashScope 方式**。

### 4. 不可信客户端：临时 API Key

由可信后端持长期 Key 换取短期 token 下发给前端，避免长期 Key 落到客户端。

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

- `expire_in_seconds`：取值 `[1, 1800]`，**默认仅 60 秒**，客户端需按 `expires_at`（UNIX 秒）提前续签。
- 响应含 `token`（`st-****`）与 `expires_at`。
- 临时 Key **继承签发它的长期 Key 的全部权限**（含模型/知识库限制），因此后端应使用最小权限 Key 签发。
- **无法手动删除**，只能等待到期。
- 该接口在不同文档中分别使用共享域名与 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，集成时以目标接口所属文档为准。

### 5. 应用与 Managed Agents

Managed Agents 等应用 API 同样用 `Authorization: Bearer <api-key>`，Endpoint 为 `https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio`（当前仅 `cn-beijing`）。一个 Key 可访问其归属工作空间下的全部资源，属账号级权限，禁止入库或公开分享。异步任务查询接口用 Key 可查该 Key 所属**主账号下的全部任务**（含其他 Key 提交的），不能跨主账号。

### 6. 管控类操作

Key 的创建/重置、Token Plan 席位与成员管理等走 OpenAPI，使用 `ACS3-HMAC-SHA256`（ModelStudio）或 RPC `HMAC-SHA1`（BssOpenApi）签名，AK/SK 建议放在 `ALIBABA_CLOUD_ACCESS_KEY_ID` / `ALIBABA_CLOUD_ACCESS_KEY_SECRET`。

## 存储与注入

推荐环境变量或 KMS/Secret 注入，**禁止硬编码**：

```bash
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'          # 模型调用
export TOKEN_PLAN_API_KEY='sk-sp-xxxx'             # Token Plan
```

```powershell
[Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", "<KEY>", [EnvironmentVariableTarget]::User)
```

其他常用变量：`BAILIAN_BASE_URL`（覆盖接入地址）、`BAILIAN_ACCESS_KEY_ID` / `BAILIAN_ACCESS_KEY_SECRET` / `BAILIAN_SECURITY_TOKEN`（CLI 管控）。后台服务可用 systemd `EnvironmentFile` 加载密钥文件并 `chmod 600`；CI/CD 接入 gitleaks 等凭证扫描。

## 轮换与泄漏处置

- **一业务一 Key**，生产与测试分离；维护含 Key ID、用途、负责人、最近轮换时间的台账（台账不存完整 Key）。
- **轮换**：新 Key 不继承旧 Key 的权限与预算，也不会自动使旧 Key 失效，必须单独删除旧 Key 并验证其无法调用。
- **预算与告警**：可按账号/业务空间/单 Key 设置，开启「达到预算后立即停止」后耗尽返回 **429**；该开关有生效延迟，PTU 溢出与应用调用暂不支持自动停止，生产建议预警 + 人工处置。
- **私网连接（PrivateLink）**：Key 泄漏后外部网络不连通即无法调用。
- **泄漏五步**：重置/删除 Key 止损 → 用量与费用锁定异常时段 → 调用日志确认行为 → ActionTrail 核对管理操作 → 定损、轮换、修复泄漏源。审计日志默认开启、最长 30 天且不含输入输出内容；推理日志需预先开启，只对未来数据生效。

> **注意**：2026 年 3 月 25 日及之后创建的 API Key，**不会因归属 RAM 用户被删除而级联删除**。人员离岗必须显式清点并删除/轮换该用户名下的 Key。

## 常见错误排查

| 现象 | 优先检查 |
| --- | --- |
| 401 | Key 与 Base URL 的地域/计费方案是否配套；是否把 Token Plan Key 用于按量域名（或反之）；Key 是否已被重置 |
| 403 / 模型不可用 | Key 归属业务空间是否已授权该模型；自定义权限的模型范围是否包含目标模型 |
| 请求被拒但 Key 正确 | IP 白名单是否填了真实公网出口地址 |
| 429 | 是否触发单 Key/空间预算停止，或空间限流配置 |
| 管控接口报签名错误 | 是否误用 `Bearer API_KEY` 调用 OpenAPI；应改用 AK/SK 签名 |

## 关联主题页

- [preparations](../api/preparations.md)
- [cli getting started](../guides/cli-getting-started.md)
- [token plan guide](../guides/token-plan-guide.md)
- [token plan api](../guides/token-plan-api.md)
- [more about models](../api/more-about-models.md)
- [more](../api/more.md)
- [security and compliance](../guides/security-and-compliance.md)
- [managed agents api](../api/managed-agents-api.md)



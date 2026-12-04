# API Key 鉴权与管理

API Key 是百炼平台调用模型推理接口的身份凭证，通过 HTTP `Authorization: Bearer <API_KEY>` 请求头完成鉴权，同时承载地域、业务空间、可调用模型范围与计费方案的归属信息。一个 API Key 只归属**一个地域内的一个业务空间和一个用户**，不可转移，其权限跟随归属业务空间的配置而非用户的控制台页面权限。

---

## 一、三类凭证体系：先分清再配置

百炼存在三套互不相通的凭证，混用会直接导致 401/403 或走错计费通道。

| 维度 | 通用 API Key（按量付费） | Token Plan / Coding Plan 专属 Key | 管理类 OpenAPI |
| --- | --- | --- | --- |
| 前缀 | `sk-` | `sk-sp-` | 阿里云 AccessKey（AK/SK） |
| 用途 | 模型推理调用 | 在编程工具 / 智能体工具中交互式调用 | 创建、重置、查询 API Key 等资源管理 |
| 鉴权方式 | `Authorization: Bearer sk-xxx` | `Authorization: Bearer sk-sp-xxx` | `ACS3-HMAC-SHA256` / RPC `HMAC-SHA1` 签名 |
| Base URL | `dashscope.aliyuncs.com` 或 `{WorkspaceId}.<region>.maas.aliyuncs.com` | Token Plan 专用地址；Coding Plan 为 `coding.dashscope.aliyuncs.com` | `modelstudio.cn-beijing.aliyuncs.com/tokenplan/*`、`business.aliyuncs.com` |
| 环境变量 | `DASHSCOPE_API_KEY` | `TOKEN_PLAN_API_KEY` | `ALIBABA_CLOUD_ACCESS_KEY_ID` / `..._SECRET` |

要点：

- **Base URL 必须与同一计费方案的 Key 配套**。用 `sk-sp-` Key 打通用域名，或用 `sk-` Key 打 Coding Plan 域名，都会鉴权失败或意外走按量计费。
- **个人版与团队版 Token Plan 的 Key 不可混用**，额度也不共享。
- 管理 API **不支持** `Bearer {API_KEY}`；反过来，模型推理接口也不接受 AK/SK 签名。
- 路径后缀决定协议：`/compatible-mode/v1`（OpenAI 兼容）、`/apps/anthropic`（Anthropic 兼容）、`/api/v1`（DashScope 原生）。

---

## 二、不同场景中的使用方式

### 1. 模型 API 调用准备

获取 Key → 写入环境变量 → 选择匹配的 Base URL → 安装 SDK。DashScope SDK 与 OpenAI SDK 均会自动读取 `DASHSCOPE_API_KEY`，无需在代码中硬编码。

```bash
# Linux / macOS 临时生效
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'

# Linux 永久生效
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
```

```powershell
# Windows PowerShell 永久生效（需新开窗口）
[Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", "<YOUR_API_KEY>", [EnvironmentVariableTarget]::User)
```

Windows CMD 用 `setx`（永久）/ `set`（当前会话）；后台服务建议用 systemd `EnvironmentFile`，文件权限设为 `600`。

生产环境推荐使用**业务空间专属域名** `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`，吞吐更高、时延更低、空间级流量隔离，但**仅限本空间的 Key**；共享域名 `dashscope.aliyuncs.com` 支持跨业务空间 Key，适合存量调用。

### 2. 子业务空间调用与分账

- 必须使用**该子业务空间的 API Key** 发起调用。
- 调用标准模型前需由超级管理员为该空间开启模型调用授权；调优并部署的模型无需额外授权，但只能由其所在空间的 Key 调用（且仅支持 DashScope 原生方式）。
- 默认业务空间无法设置模型白名单与限流，需要隔离时必须创建自定义业务空间。
- **同一业务空间内的 Key 权限相同**，无需为文生文、文生图、语音合成分别建 Key。

### 3. 客户端与不可信环境：临时 API Key

浏览器、移动 App、小程序等禁止内置长期 Key，改由后端签发临时 Key（`st-` 前缀）。

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

- 有效期 `expire_in_seconds` ∈ [1, 1800]，默认 60 秒。
- 临时 Key **继承签发它的主 Key 的全部权限**（含模型 / 知识库访问限制），因此主 Key 应先收窄权限。
- 到期自动失效，**无法提前手动删除**；各地域 Key 不互通。

### 4. AI 编程工具接入（Token Plan / Coding Plan）

一键接入：

```bash
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

手动配置时，在 Claude Code、Qwen Code、OpenCode、Codex、OpenClaw 等工具中填入 `sk-sp-` Key 与对应协议的 Base URL。同一个 Key 可配置到本人多台设备；**重置后旧 Key 立即失效，需在所有设备同步更新**。

注意：Coding Plan 明确**禁止 API 直接调用**（自动化脚本、应用后端、批量调用），违规将暂停订阅或封禁 Key。

### 5. 团队版席位与 Key 生命周期

每个席位绑定一名成员并自动生成独立 Key：

| 操作 | 对 API Key 的影响 |
| --- | --- |
| 分配席位 | 系统自动生成 API Key |
| 回收席位 | 成员无法使用 Credits；重新分配后原 Key 仍可用 |
| 移出成员 | Key 立即失效；若已消耗 Credits，席位不回资源池 |
| 重置 Key | 原 Key 立即失效，新 Key 需重新分发 |

成员可通过手动添加、SSO（SAML 2.0）或钉钉登录加入组织；成员角色只能使用 Key 调用模型，无法查看订阅与额度。

### 6. 程序化管理 API Key

- **通用 Key**：ModelStudio OpenAPI 的 `CreateApiKey`、`ListApiKeys`，走 RAM 策略（如 `AliyunBailianFullAccess`），与控制台角色相互独立。
- **Token Plan 团队版 Key**：Token Plan API 的「创建 API Key」「重置 API Key」接口，使用 AK/SK 签名认证。
- 控制台侧创建 / 删除 Key 需**超级管理员或业务空间管理员**角色。

### 7. 异步任务与用量归因

- 删除 API Key **不会终止已提交的异步任务**，任务仍会执行并计费，需手动终止。
- 任务查询接口可查询同一主账号下**所有 Key** 提交的任务（限流 20 QPS，账号维度）。
- 模型用量页面支持按 API Key 分组查看调用量曲线（小时粒度最多 7 天），是泄漏排查与成本归因的主要抓手。

---

## 三、关键参数与限制

### 权限配置项

| 配置 | 说明 |
| --- | --- |
| 权限模式 | 「全部」或「自定义」（IP 白名单 + 可访问模型范围） |
| IP 白名单 | 最多 50 个公网出口 IP / 网段，英文逗号分隔，默认放通全部 IPv4；IPv6 及白名单设置目前仅**华北2（北京）**支持 |
| 可访问模型 | 最多 30 个，且限于该业务空间已授权的模型 |
| 预算与告警 | 可按账号 / 业务空间 / 单个 Key 设置月度预算；开启「达到预算后立即停止」后耗尽返回 HTTP 429 |

> **注意**：「达到预算后立即停止」存在生效延迟，延迟期间费用仍会计取；PTU 溢出部分与应用产生的调用暂不支持自动停止。生产关键业务应以预警 + 受控处置为主。

### 数量与时效

| 项 | 限制 |
| --- | --- |
| API Key 数量 | 账号 + 地域维度最多 50 个（不按业务空间限制） |
| 业务空间数量 | 单主账号最多 20 个（含默认空间） |
| 长期 Key 有效期 | 长期有效，无失效时间 |
| 临时 Key 有效期 | 1–1800 秒，默认 60 秒 |

### 生命周期规则

- **明文只显示一次**：

## 关联主题页

- [preparations](../api/preparations.md)
- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [more about models](../api/more-about-models.md)
- [application permission management](../guides/application-permission-management.md)
- [security and compliance](../guides/security-and-compliance.md)
- [token plan api](../guides/token-plan-api.md)



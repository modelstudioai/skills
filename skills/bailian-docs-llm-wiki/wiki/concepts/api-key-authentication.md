# API Key 鉴权与凭证管理

API Key 是百炼平台模型调用的身份凭证，用于在 HTTP 请求中完成鉴权（`Authorization: Bearer {API_KEY}`）。凭证管理的核心是：让 Key 的**归属地域、业务空间、计费方案**与调用入口严格匹配，并通过环境变量存储、临时 Key、权限收窄和定期轮换控制泄漏风险。

---

## 一、凭证类型与适用范围

百炼存在多种形态的凭证，用途和认证方式不同，不可混用。

| 凭证类型 | 前缀/形式 | 有效期 | 典型场景 |
| --- | --- | --- | --- |
| 长期 API Key | `sk-` | 无失效时间 | 后端服务、CLI、AI 编程工具 |
| 临时 API Key | `st-` | 1～1800 秒（默认 60 秒） | 浏览器、移动 App、小程序等不可信环境 |
| Token Plan / Coding Plan 专属 Key | `sk-` | 随订阅周期 | Claude Code、Codex 等 AI 工具**交互式使用**，禁止用于后端服务 |
| 阿里云 AccessKey | AK/SK | 长期 | Token Plan 管理类 OpenAPI（组织、成员、席位、Key 管理），**不支持 Bearer 认证** |

关键约束：

- **地域隔离**：各地域的接入域名、API Key、模型列表相互独立，不能跨地域混用。
- **计费方案隔离**：按量计费、Token Plan（个人版/团队版）、Coding Plan 的 Key 互不通用，必须与 Base URL、模型 ID 属于同一方案，否则返回 401 或"模型不存在"。
- **权限来源**：Key 的权限由**归属业务空间**决定，同空间内 Key 权限相同，无需按模型类型分别创建；控制台页面权限不影响 API Key 调用。调优并部署的模型只能用其所在空间的 Key 调用（且仅支持 DashScope 方式）。

---

## 二、各场景中的使用方式

### 1. 模型 API 调用（SDK / HTTP）

获取 Key 后写入环境变量，再选择匹配的 Base URL：

```bash
# Linux / macOS 临时生效
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'

# Linux 永久生效
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
```

Windows 使用 `setx DASHSCOPE_API_KEY "<YOUR_API_KEY>"`（新会话生效）或 PowerShell 的 `[Environment]::SetEnvironmentVariable(...)`。**修改永久环境变量后需重启 IDE、终端或应用**。

Base URL 三类域名（按量付费）：

| 域名类型 | 形式 | Key 兼容范围 |
| --- | --- | --- |
| DashScope 共享域名 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 跨业务空间 Key，可继续用但建议迁移 |
| 业务空间专属域名 | `https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1` | 仅本空间 Key，生产推荐（更高吞吐、流量隔离） |
| 试用域名 | `https://trial.{region}.maas.aliyuncs.com/compatible-mode/v1` | 限流值小，仅临时验证 |

路径规则：OpenAI 兼容 `/compatible-mode/v1`，Anthropic 兼容 `/apps/anthropic`，DashScope 原生 `/api/v1`。

### 2. DashScope SDK 2.0 的鉴权配置

模块级全局变量 `dashscope.api_key`（1.x 用法）已改为客户端实例：

```python
client = dashscope.Client(api_key=..., workspace=..., region=...)
```

**优先级**：构造参数 > `dashscope.settings` > 环境变量 > `~/.dashscope/config.toml`。

其他 SDK 的凭证入口：

- **C# 语音 SDK**（NuGet `Bailian.DashScope`）：通过 `ApiKey`、`WorkspaceId`、`Url` 三个公共参数配置连接。
- **移动端 NUI SDK**：V2.7.3 及以前不支持新版工作空间域名，需用旧版通用地址（如 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`）；V2.7.4+ 已支持。
- **AOQ SDK**（实时多模态）：同样依赖 API Key 鉴权，Web 端要求 HTTPS 上下文。

### 3. CLI 工具

安装后在「安装与鉴权」环节配置 API Key / Token，先用简单命令验证连通性，再执行首次调用。凭据不要硬编码进版本控制。

### 4. 第三方聊天客户端与 AI 编程工具

多数工具只需填 **API Key + Base URL**（不要追加 `/chat/completions`；VS Code Custom Endpoint 的 `models[].url` 例外，需完整路径）。以华北2（北京）为例：

| 方案 | OpenAI 兼容 Base URL |
| --- | --- |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| 按量计费 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` |

内置 provider 的工具（Qwen Code、Qoder、OpenCode / Kilo CLI、Hermes Agent 等）只需选择方案并粘贴 Key。

### 5. Token Plan 团队版

以坐席为最小单位，**分配席位后系统自动为成员生成独立 API Key**，成员用自己的 Key + Base URL 调用。成员无法查看订阅与额度余量，需联系管理员。

### 6. Token Plan 管理 API（凭证的管理面）

组织、成员、席位、API Key 管理类接口走阿里云 AccessKey 签名，而非 Bearer：

```bash
export ALIBABA_CLOUD_ACCESS_KEY_ID='...'
export ALIBABA_CLOUD_ACCESS_KEY_SECRET='...'
```

- ModelStudio（`2026-02-10`）：`ACS3-HMAC-SHA256`，Endpoint `https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/*`
- BssOpenApi（`2023-09-30`）：RPC `HMAC-SHA1`，Endpoint `https://business.aliyuncs.com/`

---

## 三、关键参数与配额限制

| 项目 | 限制 |
| --- | --- |
| API Key 数量 | 账号 + 地域维度最多 50 个（不按业务空间计） |
| 业务空间数量 | 单主账号最多 20 个（含默认业务空间） |
| 自定义权限可选模型 | 最多 30 个，限于该业务空间已授权模型 |
| IP 白名单 | 最多 50 个地址/网段，默认放通全部 IPv4；IPv6 仅华北2（北京）支持 |
| 长期 Key 有效期 | 无失效时间 |
| 临时 Key 有效期 | `expire_in_seconds`，1～1800 秒，默认 60 秒 |

### 临时 API Key

由后端服务持长期 Key 调用生成接口签发，**继承签发它的全部权限**，到期自动失效，**无法提前删除**。这是客户端场景的标准做法——长期 Key 只保存在服务端。

---

## 四、安全最佳实践

围绕三条主线：**缩短暴露时间、收窄权限范围、预警与止损**。

**缩短暴露时间**
- 客户端一律用临时 Key（`st-`）。
- 定期轮换：创建新 Key → 更新引用 → 验证 → 删除旧 Key。注意**新 Key 不自动继承旧 Key 的权限与预算配置**。
- 新版 Key 仅在创建成功时完整显示一次，关闭对话框后无法再查看明文，请立即保存。
- 生产环境用 KMS 或 Secret 注入，禁止硬编码、截图、聊天工具中转。

**收窄权限范围**
- 一业务一 Key，配合非默认业务空间实现权限与成本隔离（默认业务空间无法设置模型调用限制和限流）。
- 开启 IP 白名单、模型范围限制。
- 使用私网连接（PrivateLink），流量不经公网，Key 泄漏后外部攻击者也无法调用。

**预警与止损**
- 为账号/业务空间/单个 Key 设置月度预算，开启"达到预算后立即停止"后耗尽返回 429（存在生效延迟，PTU 溢出与应用调用暂不支持自动停止）。
- 按 Key 维度监控调用量与失败率，分钟级发现异常。

---

## 五、常见坑与排障

| 现象 | 排查方向 |
| --- | --- |
| 401 | Key 与 Base URL 的地域、计费方案、业务空间不匹配；专属域名用了其他空间的 Key |
| "模型不存在" | Key 所属方案不支持该模型 ID；模型

## 关联主题页

- [preparations](../api/preparations.md)
- [getting started](../guides/getting-started.md)
- [more about models](../api/more-about-models.md)
- [security and compliance](../guides/security-and-compliance.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [token plan api](../guides/token-plan-api.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)



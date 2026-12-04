# API Key 鉴权与凭证管理

API Key 是调用百炼平台模型服务的身份凭证，请求通过 `Authorization: Bearer {API_KEY}` 完成鉴权。凭证管理涵盖 Key 的创建、权限范围控制、安全存储、轮换与泄漏处置，是接入百炼所有服务的前置环节。

## 凭证类型与适用场景

百炼存在多套相互隔离的凭证体系，**Key 与 Base URL 必须配套使用**，混搭会导致鉴权失败或意外扣费。

| 凭证类型 | 前缀 / 形式 | 用途 | 对应 Base URL |
| --- | --- | --- | --- |
| 按量付费 API Key | `sk-` | 通用模型调用（DashScope / OpenAI 兼容） | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| Token Plan API Key | `sk-sp-` | Token Plan 订阅额度调用 | `https://token-plan.cn-beijing.maas.aliyuncs.com/...` |
| Coding Plan API Key | Coding Plan Key | Coding Plan 通道 | `https://coding.dashscope.aliyuncs.com/v1` |
| 临时 API Key | `st-` | 客户端等不可信环境的短期凭证 | 继承签发它的长期 Key |
| 阿里云 AccessKey | AK/SK | 管控类 OpenAPI（如 Token Plan 管理接口） | 各服务 Endpoint，签名认证 |

关键边界：

- **百炼 API Key ≠ 阿里云 AccessKey**。Token Plan 管理类接口（ModelStudio / BssOpenApi）只支持 AccessKey 签名认证，不支持 Bearer 方式；泄漏 AK 应走 RAM 处理流程。
- `sk-` 通用 Key 在 Token Plan 场景下仅能抵扣 Harness 权益额度，不能抵扣模型调用额度；免费额度、资源包、账户余额与 Token Plan Credits 互不相通。
- 个人版与团队版的 Token Plan Key 不可混用，额度不共享。
- 新加坡地域的 OpenAI 兼容地址格式不同：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1`。

## 在不同场景中的使用

### SDK 与 HTTP 调用

在控制台创建 API Key 后，推荐写入环境变量 `DASHSCOPE_API_KEY`，由 DashScope SDK 自动读取并完成鉴权头注入。避免将 Key 硬编码到源码或提交至公开仓库。

### CLI 与 AI 编程工具

CLI 安装后需先完成凭证配置才能发起调用。Token Plan 支持一键接入：

```bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxx"
bl config agent --agent claude-code --region cn-beijing \
  --api-key $TOKEN_PLAN_API_KEY --model auto
```

Claude Code、Codex、Cursor 等工具按协议手动填写 Base URL 与 Key：Anthropic 协议工具使用 `/apps/anthropic` 端点，其余使用 `/compatible-mode/v1`。**Key 仅在生成时完整显示一次**，请立即保存。

### 客户端场景（浏览器 / App / 小程序）

长期 Key 不下发到任何客户端，由后端签发临时 Key：

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 业务空间与权限管控

API Key 归属于业务空间，其可调用模型由该空间的模型授权决定，与控制台页面权限无关。默认业务空间无法设置模型授权与限流；需要隔离时应新建非默认空间。调优部署的模型仅能由其所在空间的 Key 调用。

### 管控类 OpenAPI

Token Plan 组织、成员、席位、Key 管理接口使用 AccessKey 认证，建议配置环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` / `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，并通过阿里云 SDK 自动计算签名。RAM 用户需单独授予接口级权限（如 `bssapi:CreateCreditSeat`）。

## 关键参数与配置

| 参数 / 配置 | 取值与规则 |
| --- | --- |
| `expire_in_seconds`（临时 Key） | 1–1800 秒，默认 60 秒；到期自动失效，不可提前删除；继承签发 Key 的全部权限 |
| IP 白名单 | 每个 Key 最多 50 个公网 IP/网段；默认放通全部 IPv4，创建 Key 不等于启用来源限制 |
| 访问模型范围 | 每个 Key 最多勾选 30 个模型，受所属空间已授权模型约束 |
| 预算告警与止损 | 可按账号 / 业务空间 / 单个 Key 设月度预算；开启"达到预算后立即停止"后耗尽返回 429 |
| `DASHSCOPE_API_KEY` | 按量付费 Key 的标准环境变量名 |
| `TOKEN_PLAN_API_KEY` | Token Plan 接入示例中使用的环境变量名 |

## 安全最佳实践

- **缩短暴露时间**：客户端只用临时 Key；定期轮换长期 Key。注意新 Key **不会自动继承**旧 Key 的权限与预算配置，需重新设置。
- **收窄权限范围**：配置 IP 白名单、限定模型范围、按业务空间隔离；生产环境可通过 PrivateLink 私网调用，使外部持有 Key 也无法访问。
- **预警与止损**：设置预算告警；CI/CD 集成凭证扫描（如 gitleaks）；维护不含完整 Key 的密钥台账。
- **人员离岗**：2026-03-25 及之后创建的 Key **不会因删除归属 RAM 用户而级联删除**，必须单独清点并删除或轮换其名下 Key。

## 泄漏处置与常见错误

确认泄漏后先在管理页面**重置或删除** Key 止损（重置换发新值、旧值立即失效；删除不可恢复），再排查用量费用（延迟约 1–10 分钟）、审计日志（最长 30 天，不含输入输出内容）与 ActionTrail 管理操作记录。

易踩的坑：

- 仅创建新 Key 不会使旧 Key 自动失效。
- 删除 Key 不会取消已提交的异步任务，未执行完的任务仍继续计费，需另行终止。
- Key 与 Base URL 不匹配返回 `401` / `403`；排查时优先核对前缀（`sk-sp-` vs `sk-`）与域名是否属于同一计费模式。
- 买了 Token Plan 却配置 `sk-` Key，调用会走按量通道产生意外扣费；切换计费模式必须同时更换 Key 和 Base URL。
- "达到预算后立即停止"存在生效延迟，PTU 溢出与应用调用暂不支持自动停止，生产关键业务不建议开启。

## 关联主题页

- [preparations](../api/preparations.md)
- [getting started](../guides/getting-started.md)
- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [security and compliance](../guides/security-and-compliance.md)
- [more about models](../api/more-about-models.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [token plan api](../guides/token-plan-api.md)



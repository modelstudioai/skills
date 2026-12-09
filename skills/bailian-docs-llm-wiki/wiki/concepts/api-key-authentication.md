# API Key 鉴权与接入配置

API Key 是百炼平台调用模型与应用接口的身份凭证，以 `Authorization: Bearer <key>` 形式随请求发送；它绑定**一个地域内的一个业务空间和一个用户**，其可调用范围由归属业务空间的授权决定。API Key 必须与同地域、同计费方案的 Base URL 配套使用，两者任一不匹配都会导致鉴权失败或意外计费。

## 一、凭证体系：三套计费方案互不通用

| 计费方案 | Key 前缀 | OpenAI 兼容 Base URL | Anthropic 兼容 Base URL |
| --- | --- | --- | --- |
| 按量付费 | `sk-` | `https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1` | `.../apps/anthropic` |
| Token Plan | `sk-sp-` | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `.../apps/anthropic` |
| Coding Plan | `sk-sp-`（专属） | `https://coding.dashscope.aliyuncs.com/v1` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |
| 临时 Key | `st-` | 与签发它的长期 Key 同域 | 同上 |

要点：

- **混用后果**：Key 与 Base URL 不匹配报 `401`/`403`；用通用 `sk-` Key 走 `dashscope.aliyuncs.com` 调用订阅套餐模型会走按量通道扣费，且无法事后用 Credits 抵扣或退款。
- **地域隔离**：华北2（北京）、新加坡、美国（弗吉尼亚）、德国（法兰克福）、日本（东京）、中国香港的 API Key、模型列表、域名均不可跨地域混用。
- **协议路径**：OpenAI 兼容 `/compatible-mode/v1`、Anthropic 兼容 `/apps/anthropic`、DashScope 原生 `/api/v1`。
- **使用场景限制**：Token Plan 与 Coding Plan 的专属 Key **仅限 Claude Code、Codex、Qwen Code 等工具交互式使用**，禁止用于自动化脚本、应用后端或批量调用，违规将暂停订阅或封禁 Key。后端服务请使用按量付费 Key。
- Token Plan 个人版附赠的 Harness 权益（MCP 图像/视频生成等）例外地使用 `sk-` Key + `dashscope.aliyuncs.com`，与上述规则并不冲突——按调用类型选择凭证。

## 二、按量付费的三类接入域名

| 类型 | 形态 | 适用场景 |
| --- | --- | --- |
| 业务空间专属域名 | `{WorkspaceId}.{region}.maas.aliyuncs.com` | **生产推荐**：更高吞吐、更低时延、空间级流量隔离；超时 3600 秒；仅限本空间 Key |
| DashScope 共享域名 | `dashscope.aliyuncs.com` | 存量调用，支持跨业务空间 Key；超时 600 秒 |
| 试用域名 | `trial.{region}.maas.aliyuncs.com` | 临时验证，限流值小、无 SLA |

> DashScope 共享域名自 2026 年 9 月 30 日起不再支持新特性。迁移只需替换 Base URL 中的域名部分，无需改动业务逻辑。

## 三、创建与权限配置

在目标地域的 API Key 页面创建，需**超级管理员**或**业务空间管理员**角色。三个创建选项：

- **归属账号**：主账号或 RAM 用户（用于权责独立）。
- **归属业务空间**：默认空间可调用全部标准模型；子业务空间仅能调用已授权模型。**调优后部署的模型只能用其所在空间的 Key 调用，且仅支持 DashScope 原生方式**。
- **权限**：`全部`（推荐起步）或 `自定义`（IP 白名单 + 访问模型范围）。

关键限制：

| 项 | 限制 |
| --- | --- |
| API Key 数量 | 账号 + 地域维度最多 50 个 |
| 业务空间数量 | 单主账号最多 20 个（含默认空间） |
| 自定义可选模型 | 最多 30 个，限于该空间已授权模型 |
| IP 白名单 | 最多 50 个地址/网段，英文逗号分隔；填公网出口地址；IPv6 仅北京支持 |
| 有效期 | 长期 Key 无失效时间；临时 Key 最长 1800 秒 |

补充规则：

- 新版 Key **仅在创建成功时完整显示一次**，之后只能重置或重建（部分旧版 Key 仍可在列表复制明文，以是否有复制入口为准）。
- Key 的可调用功能与限流跟随**归属业务空间**，不受用户控制台页面权限影响；无需为文生文、文生图、语音等不同模型分别建 Key。
- 自动化管理可用 ModelStudio OpenAPI（`CreateApiKey`、`ListApiKeys`），走 AccessKey 鉴权，RAM 用户需 `AliyunBailianFullAccess` 或含 `modelstudio:CreateApiKey` 的自定义策略——该路径与控制台创建所需的管理员角色相互独立。

## 四、配置到运行环境

统一使用环境变量 `DASHSCOPE_API_KEY`：

```bash
# Linux / macOS 当前会话
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'
# Linux 永久
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
```

```powershell
# Windows PowerShell（当前用户永久，需重开窗口）
[Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", "<YOUR_API_KEY>", [EnvironmentVariableTarget]::User)
```

Windows CMD 用 `setx`（永久）/ `set`（会话）；systemd 服务建议用 `EnvironmentFile` 加载权限 `600` 的密钥文件。

调用示例（OpenAI 兼容）：

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
resp = client.chat.completions.create(
    model="qwen4-max", messages=[{"role": "user", "content": "你好"}]
)
```

Managed Agents 等应用类 API 同样通过 `Authorization: Bearer <key>` 鉴权，基地址为 `https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio`（当前仅 `cn-beijing`），一个 Key 可访问其归属工作空间下的全部资源。

## 五、临时 API Key（不可信环境）

浏览器、App、小程序禁止内置长期 Key，改由后端持长期 Key 签发短期凭证：

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

- `expire_in_seconds`：取值 `[1, 1800]`，默认 **60 秒**。
- 响应：`token`（`st-` 前缀）、`expires_at`（UNIX 秒级时间戳）。
- **临时 Key 继承签发它的全部权限**（含模型/知识库限制），因此签发用的长期 Key 应先做权限最小化。
- 无法手动删除，只能等待到期自动失效。

## 六、生命周期与安全运维

**失效与恢复**

| 触发操作 | 结果 |
| --- | --- |
| 主动删除 Key | 立即失效、不可恢复；**已关联的异步任务仍继续执行并计费**，需手动终止 |
| RAM 用户移出业务空间 | Key 失效，重新加入后恢复 |
| RAM 控制台删除账号/角色 | **2026-03-25 之前**创建的 Key 级联删除且不可恢复；**该日期及之后**创建的 Key 不受影响 |

> 由于上述时间分界，人员离岗不能以"RAM 用户已删除"认定凭证已回收，必须单独清点并删除其名下 Key。创建新 Key 也不会使旧 Key 自动失效。

**防泄漏三层实践**

1. **缩短暴露时间**：创建后直接写入 KMS 或部署平台 Secret；禁止经截图、聊天工具、Notebook 输出、Prompt/知识库上下文、URL 查询参数、访问日志中转。定期轮换：新建 → 更新引用 → 验证 → 删除旧 Key → 更新台账（新 Key 不继承旧 Key 的权限与预算配置）。
2. **收窄权限范围**：自定义权限下配置 IP 白名单与模型范围；一业务一 Key，生产/测试/调试分离；高安全场景叠加 PrivateLink，使外部即使拿到 Key

## 关联主题页

- [preparations](../api/preparations.md)
- [get started with models](../guides/get-started-with-models.md)
- [more about models](../api/more-about-models.md)
- [application permission management](../guides/application-permission-management.md)
- [security and compliance](../guides/security-and-compliance.md)
- [token plan guide](../guides/token-plan-guide.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [managed agents api](../api/managed-agents-api.md)



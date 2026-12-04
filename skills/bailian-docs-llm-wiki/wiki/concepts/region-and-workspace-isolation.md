# 地域与业务空间隔离

百炼平台以**地域（Region）**为物理资源边界、以**业务空间（Workspace）**为逻辑权限与计费单元，实现双层隔离。各地域的接入域名、API Key 和模型列表相互独立，不能跨地域混用；单个业务空间不能跨地域存在，是权限管理的最小粒度。

---

## 隔离模型概览

```
阿里云主账号
├── 华北2（北京）
│   ├── 默认业务空间（所有模型可用，不可设限流）
│   ├── 业务空间 A（自定义模型授权 + 限流 + 预算）
│   └── 业务空间 B
├── 新加坡
│   └── ...
└── 美国（弗吉尼亚）
    └── ...
```

- **地域层**：决定 Base URL、可用模型集合、部分功能的地域限制（如推理日志仅北京/新加坡支持）。
- **业务空间层**：决定 API Key 的模型调用权限、QPM/TPM 配额、费用归属和监控数据范围。

---

## 各场景中的使用方式

### 1. API 接入与鉴权

| 要素 | 隔离规则 |
|------|----------|
| API Key | 创建时绑定地域 + 业务空间，只能调用该空间已授权的模型 |
| Base URL | 必须与 Key 同地域、同计费方案，否则返回 401 |
| 调优模型 | 仅能由其所在业务空间的 Key 调用，不支持跨空间 |

**Base URL 三种形态（按量付费）：**

```
# DashScope 共享域名（兼容旧用法，可跨空间 Key）
https://dashscope.aliyuncs.com/compatible-mode/v1

# 业务空间专属域名（生产推荐，流量隔离、更高吞吐）
https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1

# 试用域名（低限流，仅临时验证）
https://trial.{region}.maas.aliyuncs.com/compatible-mode/v1
```

> 美国弗吉尼亚地域例外，使用 `dashscope-us.aliyuncs.com`。

### 2. 权限与角色体系

| 角色 | 作用范围 |
|------|----------|
| 超级管理员 | 跨空间管理用户、模型授权、限流、安全护栏 |
| 业务空间管理员 | 本空间内的用户权限、页面访问、API Key |
| 普通用户 | 使用被授权的资源 |

- 控制台页面权限不影响 API Key 调用——Key 的能力由所属空间的模型授权决定。
- 默认业务空间无法设置模型调用限制和限流；需要精细化管控时应创建非默认空间。

### 3. 限流配额管理

通过模型管理 API 可为每个业务空间单独设置 QPM/TPM：

- **账号级配额**（`model_limit`）：该模型在当前账号下的总上限。
- **空间级配额**（`workspace_limit`）：各空间之和不能超过账号级上限；值为 `null` 表示未设置，共享账号总池。

```python
# 查询当前空间的模型限额
client = dashscope.Client(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1",
)
resp = client.models.limits(model="qwen-plus")
```

### 4. 监控与用量统计

所有监控指标、告警规则、审计/推理日志和用量数据均**按业务空间维度统计**，不支持按账号维度聚合。筛选 API Key 时仅展示当前空间下已存在的 Key。

### 5. 特定功能的地域限制

| 功能 | 地域要求 |
|------|----------|
| Tripo 3D 生成全系列 | 仅华北2（北京） |
| Token Plan 团队版 | 仅华北2（北京） |
| 文件上传临时 URL | 仅北京、新加坡 |
| 推理日志投递 SLS | 仅北京、新加坡 |
| IPv6 白名单 | 仅华北2（北京） |
| 模型用量查看 | 美国（弗吉尼亚）暂不支持 |

### 6. 子业务空间的费用分账

通过子业务空间实现调用权限管控和费用归属分离。不同应用/环境分配独立空间 + 独立 Key，配合预算告警实现成本隔离。

---

## 关键参数与配置速查

| 参数/限制 | 值 |
|-----------|-----|
| 单主账号最大业务空间数 | 20（含默认空间） |
| 单账号+地域最大 API Key 数 | 50（不按空间计） |
| 自定义权限可选模型数 | ≤ 30，受空间授权约束 |
| IP 白名单条目 | ≤ 50 个地址/网段 |
| 临时 Key 有效期 | 1–1800 秒（默认 60） |
| 空间级限流时间窗口 | 1s–60s |
| SDK 初始化关键字段 | `api_key`, `workspace`(WorkspaceId), `region` |

**SDK 初始化示例（Python 2.x）：**

```python
import dashscope, os

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="ws-xxxxxxxxxxxx",       # 业务空间 ID
    region="cn-beijing",               # 地域标识
)
```

优先级：构造参数 > `dashscope.settings` > 环境变量 > `~/.dashscope/config.toml`。

---

## 开发者实践建议

1. **一业务一空间一 Key**：不同应用/环境使用独立业务空间和 Key，便于权限收窄、费用追踪和泄漏止损。
2. **生产用专属域名**：`{WorkspaceId}.{region}.maas.aliyuncs.com` 提供流量隔离和更高吞吐，避免共享域名的邻居效应。
3. **不要跨地域复用凭证**：切换地域时必须同步更换 Base URL 和 API Key，否则一律 401。
4. **默认空间仅用于快速验证**：正式项目创建非默认空间，开启模型授权白名单和限流，防止意外超支。
5. **关注地域可用性**：接入新功能前确认目标地域是否支持（参见上表），避免因区域限制导致集成失败。

## 关联主题页

- [preparations](../api/preparations.md)
- [security and compliance](../guides/security-and-compliance.md)
- [model management](../api/model-management.md)
- [3d generation](../api/3d-generation.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [more about models](../api/more-about-models.md)
- [model monitoring](../guides/model-monitoring.md)



# 业务空间隔离

业务空间（Workspace）是百炼平台进行权限管理、资源隔离和账单分账的最小单元。每个业务空间绑定单一地域，拥有独立的模型授权、限流配额、API Key 和用户权限体系，不同空间之间的资源和配置互不影响。

## 核心特性

- **地域绑定**：业务空间不能跨地域存在。北京、新加坡、弗吉尼亚等地域各自拥有独立的默认业务空间。
- **默认空间 vs 自定义空间**：每个地域自动创建一个默认业务空间，默认空间内所有模型均可调用且无法设置限流或模型白名单。需要精细化控制时，必须创建自定义业务空间。
- **三层隔离机制**：RAM 用户 → 业务空间 → API Key，实现环境隔离、模型调用限流和成本分账。

## 在不同场景中的作用

### 权限与角色管理

业务空间是权限分配的核心边界。平台定义三种角色：

| 角色 | 作用范围 |
|------|----------|
| 超级管理员（主账号或 `AliyunBailianFullAccess`） | 跨空间全局管理用户、模型授权、限流和 API Key |
| 业务空间管理员 | 管理本空间内的用户权限、页面可见性和 API Key |
| 普通用户 | 使用被授权的资源和页面 |

超级管理员可在自定义空间中按模型粒度设置调用授权与限流（请求数/Token，时间窗口 1s~60s）、训练授权和部署授权。用户的控制台页面权限与其 API Key 的调用权限是独立维度——页面权限不能限制 API 调用行为。

### API 调用的 Endpoint 路由

百炼的应用类 API（Knowledge API、MCP API、Skill API、Security API、模型管理 API）均以业务空间 ID 作为 Endpoint 的一部分：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/...
```

这意味着每次 API 调用天然限定在一个业务空间内，返回的数据（知识库列表、MCP 服务、Skill、安全告警等）也仅属于该空间。API Key 归属一个地域内的一个业务空间和一个用户，其可调用模型和限流跟随归属空间的配置。

### 模型监控与用量统计

模型用量数据按业务空间统计，支持按空间维度分组筛选。监控指标（调用次数、失败率、延时等）、告警规则和日志均在「运维管理」下按空间隔离展示。不支持账号维度的用量汇总，需导出账单合并。

### 安全合规

API Key 防泄漏的最佳实践建议"一业务一 Key"——不同应用和环境分配独立 Key，结合业务空间隔离收窄影响面。预算告警可按账号、业务空间或单个 Key 三个层级设置。PrivateLink 私网连接进一步保障即使 Key 泄漏，外部也无法通过公网调用。

## 关键参数与配置

### 获取业务空间 ID

登录百炼控制台，在右上角工作空间下拉菜单中复制当前空间 ID。该 ID 用于拼装 API Endpoint。

### 限流配额分配

自定义空间支持按模型设置 RPM（每分钟请求数）和 TPM（每分钟 Token 数）。未设限流时共享账号级总配额。推荐按比例分配并预留缓冲：

```
账号总配额 1000 QPM 示例：
  生产空间  600 (60%)
  测试空间  200 (20%)
  开发空间  100 (10%)
  缓冲预留  100 (10%)
```

通过模型管理 API 可编程查询和更新限流：

```bash
# 查询当前空间的模型限额
curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 更新指定模型的限流
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "qwen-plus", "rpm": 600, "tpm": 100000}'
```

### 模型授权控制

在自定义空间中，超级管理员可逐模型开关推理、微调和部署权限，也可一键授权全部推理模型：

```bash
# 查询已授权模型
curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/models/permissions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### API Key 与空间的绑定规则

- 单个 API Key 只归属一个地域内的一个业务空间，不可转移。
- 将 RAM 用户移出空间后其 API Key 失效，重新加入后恢复。
- 2026 年 3 月 25 日起，北京地域新建 API Key 归属主账号，删除 RAM 用户不再级联删除 Key。此前创建的 Key 仍与 RAM 用户绑定，删除用户会同步删除 Key 且不可恢复。

## 生产环境实践建议

**按环境划分空间**是最常见的隔离模式：

```
project-dev-workspace   → 开发环境，宽松限流，全模型可用
project-test-workspace  → 测试环境，中等限流
project-prod-workspace  → 生产环境，严格限流 + 模型白名单
```

也可按业务线划分，便于独立核算成本和权限管控。无论哪种方式，生产环境务必使用自定义空间而非默认空间，以获得限流和模型白名单能力。

## 关联主题页

- [application permission management](../guides/application-permission-management.md)
- [security and compliance](../guides/security-and-compliance.md)
- [model monitoring](../guides/model-monitoring.md)
- [rag api](../api/rag-api.md)
- [mcp api overview](../api/mcp-api-overview.md)
- [skill api overview](../api/skill-api-overview.md)
- [security api guide](../api/security-api-guide.md)
- [model management](../api/model-management.md)



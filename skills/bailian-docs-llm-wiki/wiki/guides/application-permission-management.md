# application permission management

百炼平台的应用权限管理机制用于控制不同用户或角色对应用（如工作流、Agent、模型调用等）的访问与操作权限，支持细粒度的读写执行控制。该能力基于 RBAC 模型构建，与百炼统一身份体系深度集成。开发者可通过控制台或 OpenAPI 配置权限策略，适用于多租户协作与生产环境安全治理场景。

## 支持的模型/功能

- 应用级权限：支持为「工作流应用」、「Agent 应用」、「自定义 API 应用」分别配置权限  
- 权限维度：包括 `view`（查看配置与日志）、`edit`（修改应用逻辑与参数）、`invoke`（调用运行）、`manage_permissions`（管理他人权限）四类基础操作权限  
- 继承关系：子应用（如工作流中嵌套的子 Agent）默认继承父应用权限，但可通过显式策略覆盖 —— 具体行为详见 [权限管理](../../raw/application-user-guide/application-permission-management.md)  

## 关键参数

调用 `/v1/applications/{app_id}/permissions` 接口时需指定以下关键参数：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `principal_type` | string | 是 | 取值为 `user` 或 `group`，标识被授权主体类型 |
| `principal_id` | string | 是 | 用户 UID 或群组 ID（如 `grp_abc123`） |
| `permission` | string | 是 | 权限类型，如 `view`, `invoke`, `edit`；不支持复合权限一次性赋值 |
| `scope` | string | 否 | 默认为 `application`；若设为 `workspace`，则表示授予当前工作空间下所有同类型应用的对应权限（该行为在 [权限管理](../../raw/application-user-guide/application-permission-management.md) 中有明确定义） |

> **注意**：文档中提及的 `scope=organization` 已于 v2.4.0 版本废弃，实际接口仅接受 `application` 或 `workspace`；请以 [权限管理](../../raw/application-user-guide/application-permission-management.md) 的最新描述为准。

## 使用方式

1. **控制台操作**：进入应用详情页 → 「权限管理」标签页 → 点击「添加权限」→ 选择用户/群组并勾选权限项 → 保存  
2. **OpenAPI 调用**：使用 `POST /v1/applications/{app_id}/permissions` 接口批量授予权限（单次最多 50 条）  
3. **策略同步**：权限变更后 3 秒内生效，无需重启应用；但已建立的长连接会话（如 SSE 流）需重新初始化上下文才能感知新权限  

## 限制和注意事项

- 单个应用最多绑定 1000 条权限策略（含用户与群组）  
- `manage_permissions` 权限不可通过群组授予，仅支持直接赋予具体用户（参见 [权限管理](../../raw/application-user-guide/application-permission-management.md) 的安全约束说明）  
- 删除用户账号后，其名下所有应用权限自动失效，但群组权限不受影响；建议定期审计群组成员构成  
- 权限不传递至模型层：即使用户拥有某应用的 `invoke` 权限，若该应用内部调用的模型本身受限（如私有微调模型），仍可能因模型级权限拦截而失败

## 来源文档

- [权限管理](../../raw/application-user-guide/application-permission-management.md)



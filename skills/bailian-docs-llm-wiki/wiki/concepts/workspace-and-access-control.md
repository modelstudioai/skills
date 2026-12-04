# 业务空间与权限隔离

业务空间（Workspace）是百炼平台进行精细化权限管理、资源隔离与账单分账的最小单元。每个业务空间拥有独立的模型授权、限流配额、API Key 和数据资产，**不能跨地域存在**——各地域的默认业务空间彼此独立。开发者通过业务空间实现多团队/多项目之间的调用权限管控、费用归属划分与安全边界隔离。

---

## 核心机制

### 空间层级与角色体系

| 角色 | 能力范围 | 获取方式 |
|------|----------|----------|
| **超级管理员** | 跨空间管理模型授权（调用/调优/部署）、模型限流、用户、API Key | 阿里云主账号，或拥有 `AliyunBailianFullAccess` 策略的 RAM 用户 |
| **业务空间管理员** | 仅管理本空间的用户、页面权限、API Key；**不能**设置模型授权与限流 | 在「编辑权限 → 其他」中勾选管理员 |
| **普通用户** | 使用被授权的资源 | 加入业务空间并分配权限 |

关键约束：
- **默认业务空间无法设置模型授权与限流**，所有模型均可调用/调优/部署。需要隔离时必须新建非默认业务空间。
- 控制台页面权限**不影响** API Key 调用；API Key 的实际权限由所属业务空间的模型授权决定。
- OpenAPI 接口权限需单独处理，三类角色默认均不具备。

### 地域隔离

业务空间与地域强绑定。北京和新加坡各有独立的默认空间、独立的 API Key 和 Endpoint，不可混用。

---

## 在不同场景中的使用

### 1. 模型调用与子业务空间

通过子业务空间实现模型调用权限管控和费用分账：

- 必须使用**该子业务空间的 API Key** 进行调用。
- 调用标准模型前需为空间设置模型调用权限（推理/微调/部署）。
- 调优后部署的模型无需额外授权，但仅能由其所在空间的 Key 调用。
- Endpoint 格式：`https://{WorkspaceId}.{region}.maas.aliyuncs.com/...`

### 2. 应用组件 API（知识库与数据连接）

所有应用组件 OpenAPI 均以 `WorkspaceId` 为作用域：

```
POST /{WorkspaceId}/datacenter/category/
PUT  /{WorkspaceId}/datacenter/file
```

RAM 用户调用前需满足两个条件：
1. 授予系统策略 `AliyunBailianDataFullAccess`（写）或 `AliyunBailianDataReadOnlyAccess`（只读）
2. **加入目标业务空间**

`WorkspaceId`（形如 `llm-xxxxxxxx`）需在控制台获取，当前无枚举 API。

### 3. 模型管理 API（限流与授权）

限流结构分为两层：

| 层级 | 字段 | 说明 |
|------|------|------|
| 账号级 | `model_limit` | 全局上限 |
| 业务空间级 | `workspace_limit` | 不能超过账号级上限 |

授权管理支持逐模型授权（`inference`/`finetune`/`deploy`）和一键授权（`access_all_entities: OPEN/CLOSE`）。未设置限流时共享账号级总配额。

### 4. 模型监控与日志

监控数据按业务空间隔离：
- 模型监控、审计日志、推理日志均以业务空间为维度统计。
- 用量页仅支持业务空间维度统计；账号级 Token 总用量需通过账单详情导出。
- 告警内容支持业务空间变量，便于多空间运维区分。

### 5. Security API（Agent 安全防护）

安全防护接口通过工作空间级 Endpoint 访问：

```
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/security
```

防护概况、Agent 资产统计、安全策略和告警均按业务空间隔离查询。

### 6. API Key 安全与预算止损

API Key 归属于特定业务空间，其权限受该空间已授权模型约束：
- IP 白名单：最多 50 个 IP/网段
- 访问模型范围：最多 30 个模型，受业务空间已授权模型约束
- 预算告警/达预算即停：支持账号、**业务空间**、单 Key 三个维度

### 7. Token Plan 团队版

团队版以席位为单位，每个席位绑定成员并生成独立 API Key。团队内的角色（所有者/管理员/成员）权限限于本组织内部，不涉及跨阿里云账号授权，与业务空间的角色体系互补。

---

## 关键参数速查

| 参数/配置 | 说明 |
|-----------|------|
| `WorkspaceId` | 业务空间标识，形如 `llm-xxxxxxxx`，控制台右上角获取 |
| `region` | 地域 ID，如 `cn-beijing`、`ap-southeast-1` |
| Endpoint 模板 | `https://{WorkspaceId}.{region}.maas.aliyuncs.com/...` |
| `request_limit` / `request_limit_period` | 请求频率限制及周期（秒），周期 60 = RPM，1 = QPS |
| `usage_limit` / `usage_limit_period` | Token 用量限制及周期 |
| `inference` / `finetune` / `deploy` | 模型授权三维度（Boolean） |
| `access_all_entities` | 一键授权开关：`OPEN`（全部推理模型含后续新增）/ `CLOSE` |
| 限流时间单位 | 可选 1/2/3/5/10/30/60 秒 |
| RAM 策略 | `AliyunBailianFullAccess`（全量）/ `AliyunBailianDataFullAccess`（数据写）/ `AliyunBailianDataReadOnlyAccess`（数据只读） |

---

## 开发者实践要点

1. **隔离优先**：生产环境按团队或项目创建独立业务空间，避免使用默认空间（无法设限流和授权）。
2. **最小权限**：为每个空间仅授权所需模型，配合 API Key 的模型范围和 IP 白名单进一步收窄。
3. **Key 归属明确**：调用时确保 API Key 属于目标业务空间，跨空间 Key 无法访问未授权资源。
4. **分账可追溯**：利用业务空间维度的用量统计和预算告警实现费用归属与成本管控。
5. **地域不混用**：不同地域的空间、Key、Endpoint 完全独立，切换地域时需同步切换全部配置。

## 关联主题页

- [security and compliance](../guides/security-and-compliance.md)
- [application component api reference](../api/application-component-api-reference.md)
- [model management](../api/model-management.md)
- [more about models](../api/more-about-models.md)
- [model monitoring](../guides/model-monitoring.md)
- [security api guide](../api/security-api-guide.md)
- [more](../api/more.md)
- [token plan team edition](../guides/token-plan-team-edition.md)



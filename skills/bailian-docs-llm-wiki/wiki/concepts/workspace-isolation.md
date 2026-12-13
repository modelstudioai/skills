# 业务空间与资源隔离

业务空间（Workspace）是百炼平台进行权限管控、模型授权、流量限流与账单分账的最小单元，模型、知识库、Skill、API Key、监控日志等资源都归属于某个业务空间。业务空间**不能跨地域**——各地域的「默认业务空间」彼此独立，资源与凭证均不通用。

## 隔离维度一览

| 维度 | 隔离粒度 | 说明 |
| --- | --- | --- |
| 地域 | 强隔离 | 接入域名、API Key、模型列表按地域独立，不能跨地域混用 |
| 模型授权 | 业务空间 | 子空间需逐个开启「模型调用/调优/部署」；默认空间放通部署范围内全部模型 |
| 限流 | 业务空间 | 「当前空间限流」按请求数与 Token 设置；未设置则共享账号级总配额 |
| API Key | 归属业务空间 | 子空间 Key 只能调用该空间已授权模型 |
| 调用流量 | 业务空间专属域名 | 专属 Endpoint 提供空间级流量隔离、更高吞吐与更低时延 |
| 数据（知识库/文件/Skill） | 业务空间 | 接口路径或 Endpoint 中携带空间标识，跨空间不可见 |
| 监控与日志 | 业务空间 | 用量、监控、告警、日志数据均按空间隔离 |
| 费用 | 账号 / 空间 / 单 Key 三级预算 | 账单与用量支持按 `WORKSPACE_ID` 分组分账 |

## 在不同场景中如何使用

### 模型调用与 Base URL 选择

- **共享域名** `https://dashscope.aliyuncs.com/compatible-mode/v1`：存量调用方式，支持跨业务空间的 Key。
- **业务空间专属域名** `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`：生产推荐，**仅限本空间的 Key**，提供空间级流量隔离。
- Base URL 必须与同一计费方案的 API Key 配套，否则返回 401。
- **调优后部署的模型，只能用其所在业务空间的 API Key 调用**，这是最常见的跨空间调用失败原因。
- 子业务空间调用流程：在目标子空间创建 Key → 配置 `DASHSCOPE_API_KEY` → 使用该空间对应的 Base URL 发起请求。

### 知识库与数据管理（两套 API，作用域相同、凭证不同）

| API | 空间标识位置 | 鉴权 |
| --- | --- | --- |
| Knowledge（原 RAG）API | Endpoint 中的 `{workspace_id}`，如 `https://llm-xxxxxxxxxxxx.cn-beijing.maas.aliyuncs.com/api/v1/indices/...` | DashScope API Key（`Authorization: Bearer`） |
| 应用组件 OpenAPI（`bailian 2023-12-29`） | URL 路径首段 `/{WorkspaceId}/datacenter/...`、`/{WorkspaceId}/index/...` | 阿里云 AccessKey + ROA 签名 |

两者凭证不可混用。RAM 用户调用 OpenAPI 需**同时**满足：① 具备 `AliyunBailianDataFullAccess`（部分只读接口 `AliyunBailianDataReadOnlyAccess` 即可）；② **已加入目标业务空间**。该套 API 的 RAM 授权粒度为操作级（RamCode `sfm`），不支持资源级授权，因此空间归属是实际的数据边界。

### Skill API

Endpoint 形如 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/skills`，使用百炼 API Key 鉴权。创建版本时 `skill_id` 必须属于**当前主账号 + 当前工作空间**下的自定义 Skill；空间标识缺失或非法返回 `401 WORKSPACE_ID_ILLEGAL`。

### 临时 API Key 与异步任务

- 临时 Key 通过空间专属域名签发：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800`，**继承签发它的长期 Key 的全部权限（含空间与模型约束）**，不能当作降权手段。
- 异步任务查询 `GET /api/v1/tasks/{task_id}` 的边界是**阿里云主账号**而非业务空间：可查同主账号下任意 Key 提交的任务，不能跨主账号。

### AI 妙笔（AiMiaoBi 2023-08-01）

该套 OpenAPI 用 `AgentKey` 表示业务空间唯一标识，`CreateToken`、`ListDialogues`、`ListVersions`、`GetProperties` 均以其为必填参数。形态与 `llm-` 前缀的 WorkspaceId 不同（如 `2daaa2e0c209xb26acb97009ea77bd4b_p_efm`），不同业务空间后缀不同，需从对应产品控制台获取。

### 监控、用量与账单分账

- 模型用量支持按**业务空间**分组与筛选（同时支持模型、API Key、地域、服务区域等维度）。
- 模型监控、告警、日志数据按业务空间隔离；告警内容变量可引用业务空间。
- 账单 API（ModelStudio `2026-02-10`）中 `WORKSPACE_ID` 是标准维度 Code，可用于 `groupBy[].code` 或 `filter.dimensions[].code`：

```http
GET /modelstudio/billing/overview?billMonth=2026-08
  &groupBy=[{"code":"WORKSPACE_ID"}]&topNum=20&locale=zh-CN
```

`groupBy` 必须且只能含 1 个元素；配合 `filter` 的 `selectType`（`IN`/`NOT`）可只看某几个空间的费用。

### 安全存储业务空间

将知识库等数据落到自有 OSS/ADB/ES 的特殊空间形态，仅华北2（北京）支持且需商务开通，属于数据落地层面的隔离方案。

## 关键参数与配额

| 项目 | 限制 / 取值 |
| --- | --- |
| 业务空间数量 | 单主账号最多 20 个（含默认业务空间） |
| WorkspaceId 形态 | `llm-xxxxxxxxxxxx`（控制台「业务空间管理」或右上角工作空间菜单复制） |
| API Key 数量 | 账号 + 地域维度最多 50 个，**不按业务空间限制** |
| Key 自定义权限 | 可选模型最多 30 个，且限于该空间已授权模型；IP 白名单最多 50 个 |
| 空间限流时间单位 | 1、2、3、5、10、30、60 秒 |
| 预算层级 | 账号 / 业务空间 / 单 Key；开启「达到预算后立即停止」后耗尽返回 **429** |
| 临时 Key TTL | `expire_in_seconds` 取 1~1800 秒，默认 60 秒 |

## 角色与配置权限

| 角色 | 判定 | 空间相关能力 |
| --- | --- | --- |
| 超级管理员 | 主账号，或持 `AliyunBailianFullAccess` 的 RAM 用户 | 跨地域跨空间管理；**模型调用/调优/部署授权与限流仅其可配置** |
| 业务空间管理员 | 「编辑权限 → 其他」勾选管理员的 RAM 用户 | 仅管理本空间的用户、页面与 API Key |
| 普通用户 | 按授权使用 | 使用被授权资源 |

创建业务空间、配置模型授权与限流也可通过 ModelStudio OpenAPI 完成，调用方需 `AliyunBailianFullAccess` 或含 `modelstudio:CreateApiKey` 等 Action 的自定义策略——**该权限由 RAM 策略决定，与百炼控制台角色体系相互独立**。

## 开发者实践要点

1. **默认空间不做隔离**：默认业务空间无法设置模型授权与限流，部署范围内模型全部可调用。需要权限收窄、限流或分账时，必须新建非默认业务空间。
2. **一业务一空间、一应用一 Key**：生产/测试/调试分离，便于按空间出账和按 Key 定位问题。
3. **凭证与 Endpoint 必须同空间**：专属域名 + 本空间 Key 是硬约束；调优模型、Skill、知识库都受此限制。
4. **人员变动**：RAM 用户移出业务空间后其 Key 失效，重新加入就恢复；2026 年 3 月 25 日及之后创建的 Key 不再随 RAM 用户删除而级联删除，离岗回收需显式删除 Key。
5. **删除 Key 不终止异步任务**：已提交任务仍会执行并计费，需手动取消（仅对排队中任务有效）。

## 常见错误对照

| 现象 | 常见原因 |
| --- | --- |
| 401 | Key 与 Base URL 计费方案不匹配；跨地域使用 Key；用其他空间 Key 访问专属域名 |
| `401 WORKSPACE_ID_ILLEGAL` | Endpoint 中空间 ID 缺失/非法，或身份无该空间权限 |
| 403 / 模型不可用 | 目标模型未在该业务空间授权，或 Key 自定义权限未包含该模型 |
| 429 | 触发空间限流或账号配额；或预算耗尽且开启「达到预算后立即停止」 |
| OpenAPI 无权限 | RAM 策略缺失，或 RAM 用户未加入目标业务空间（两者需同时满足） |

## 关联主题页

- [preparations](../api/preparations.md)
- [application component api reference](../api/application-component-api-reference.md)
- [skill api overview](../api/skill-api-overview.md)
- [rag api](../api/rag-api.md)
- [security and compliance](../guides/security-and-compliance.md)
- [model monitoring](../guides/model-monitoring.md)
- [billing api](../api/billing-api.md)
- [more about models](../api/more-about-models.md)
- [agent development api aimiaobi 2023 08 01 dir universal interface](../guides/agent-development-api-aimiaobi-2023-08-01-dir-universal-interface.md)



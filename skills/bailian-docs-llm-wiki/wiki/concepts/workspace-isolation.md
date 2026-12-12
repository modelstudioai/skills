# 业务空间（Workspace）与资源隔离

业务空间（Workspace）是百炼平台组织资源、划分权限和拆分账单的最小单元，模型授权、限流配额、知识库与文件、Agent 运行环境、用量与日志数据都以业务空间为边界相互隔离。一个业务空间只属于一个地域，跨空间访问需要显式授权，因此它既是多业务/多环境隔离的容器，也是 API 调用时必须携带的作用域参数。

## 隔离边界

| 维度 | 是否按业务空间隔离 | 说明 |
| --- | --- | --- |
| 模型授权（推理/微调/部署） | 是 | 空间内未授权的模型不可调用 |
| 限流配额 RPM/TPM | 是（非默认空间） | 未设置时共享账号级总配额 |
| API Key | 是 | Key 在特定地域、特定空间下签发，不可跨地域混用 |
| 知识库、类目、文件、连接器、表格 | 是 | 资源 ID 仅在本空间内有效 |
| Agents Environment / 模板 / 文件 | 是 | 模板必须属于当前工作空间才能被引用 |
| 妙笔素材库 | 是（可选共享） | `ShareAttr` 控制私有或空间内共享 |
| 用量、监控、告警、日志 | 是 | 控制台仅展示当前选中空间的数据 |
| 地域 | 空间不跨地域 | 各地域的默认业务空间彼此独立 |
| RAM 资源级授权 | 否 | 百炼 RamCode `sfm`、妙笔 `aimiaobi` 均为操作级授权，资源为 `*` |

> **注意**：RAM 策略无法按资源 ID 收窄到某个知识库或某个空间，隔离实际由「RAM 系统策略 + 业务空间成员身份」两层共同实现。只授 RAM 策略但不加入空间，调用仍会 403。

## 空间标识的几种形态

同一个业务空间在不同 API 体系中的参数名和取值格式不同，不要互相套用：

| 场景 | 参数名 | 形态示例 | 获取方式 |
| --- | --- | --- | --- |
| RAG API / 模型管理（REST） | 域名前缀 `{workspace_id}` / `{WorkspaceId}` | 拼在 Endpoint 中 | 控制台业务空间列表 |
| 应用组件 OpenAPI（`bailian` 2023-12-29，ROA） | 路径前缀 `WorkspaceId` | `llm-xxxxxxxx` | 控制台获取，该版本**无枚举空间的 API** |
| 全妙轻应用 | `workspaceId`（SDK `.workspaceId()`） | `ws_cpgCvmBeG...` | 控制台「业务空间详情」对话框 |
| 全妙轻应用配套标识 | `agentKey` | 与 `workspaceId` 成对获取 | 同上 |
| 妙笔 AiMiaoBi 2023-08-01 | `AgentKey`（必填） | `c160c841c8e54295bf2f441432785944_p_efm` | 控制台业务空间信息 |

## 在不同场景中如何使用

### 1. 作为 Endpoint 前缀（模型管理、RAG 知识库）

业务空间级 REST 接口把空间 ID 编入域名：

```
https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/...
Authorization: Bearer $DASHSCOPE_API_KEY
```

- 模型管理查询类接口已列出的地域：`cn-beijing`、`ap-southeast-1`、`cn-hongkong`、`ap-northeast-1`、`eu-central-1`。
- 美国（弗吉尼亚）为独立域名 `https://dashscope-us.aliyuncs.com/api/v1/...`，**不带 WorkspaceId 前缀**。
- RAG 知识库全部接口（create_v2 / list / update / delete / monitor）走 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，用 `BAILIAN_API_KEY` 鉴权。
- 模型限流/授权的**写接口**文档仅列北京，示例却用旧域名 `dashscope.aliyuncs.com`；集成时优先用带 `{WorkspaceId}` 的 `maas.aliyuncs.com`，并确认目标地域是否支持写操作。

### 2. 作为 ROA 路径前缀（数据连接与知识库 OpenAPI）

应用组件 OpenAPI 的所有路径以空间 ID 开头，例如：

```
POST   /{WorkspaceId}/datacenter/category/
GET    /{WorkspaceId}/datacenter/files
PUT    /{WorkspaceId}/datacenter/parser/settings
POST   /{WorkspaceId}/datacenter/connector
```

这类接口用**阿里云 AccessKey**（不是 DashScope API Key）签名，建议直接用官方 SDK；RAM 用户除授权（写操作 `AliyunBailianDataFullAccess`，部分只读接口 `AliyunBailianDataReadOnlyAccess`）外，还必须加入目标业务空间。

### 3. 作为配额与授权治理单元（模型管理）

- `GET /api/v1/models/limits` 同时返回**账号级**与**业务空间级**限流；`POST /api/v1/models/limits` 合并覆盖或删除指定模型限流。
- `GET/POST /api/v1/models/permissions` 管理逐模型授权或一键授权（推理/微调/部署）。
- 控制台侧在「模型列表 → 当前空间限流」分别设置请求数与 Token 数，时间单位支持 1、2、3、5、10、30、60 秒；**未设置即共享账号级总配额**，无法起到隔离作用。
- 典型用法：为每个业务线/环境建独立空间，按空间分配 RPM/TPM，避免测试流量挤占生产配额。

### 4. 作为权限与分账单元（安全合规）

- **默认业务空间无法做模型调用/训练/部署限制，也无法限流**。需要隔离时必须新建非默认业务空间。
- 角色三层：超级管理员（主账号或 `AliyunBailianFullAccess`，可跨地域跨空间管理，并通过 ModelStudio OpenAPI 管理业务空间）→ 业务空间管理员（空间「编辑权限 → 其他」勾选管理员，可管本空间用户/页面权限/API Key，**不能改模型授权与限流**）→ 普通用户。
- API Key 的「访问模型范围」（最多 30 个模型）受**本空间已授权模型**约束；预算与告警支持账号 / 业务空间 / 单 Key 三个维度，开启「达到预算后立即停止」后耗尽返回 429。
- PrivateLink 私网调用需在控制台网络配置中**关联业务空间**；「安全存储业务空间」（数据落到自有 OSS/ADB/ES）仅华北2（北京）且需商务开通；AI 安全护栏可按业务空间开关或请求头启用。

### 5. 作为数据可见范围（监控与日志）

模型用量、模型监控、模型告警、模型日志四个模块的数据均按业务空间隔离，只能查看当前选中空间的曲线与账单。排查跨空间问题时先确认控制台空间选择器；告警内容变量支持业务空间名，便于区分来源。注意各地域 Key 与数据独立，推理日志仅北京、新加坡支持。

### 6. 作为 Agents 资源的归属域

OpenAI 兼容 Agents API 的 Environment、Environment template、源文件/环境文件均在工作空间维度隔离，请求需带 `Authorization: Bearer $DASHSCOPE_API_KEY` 与 `OpenAI-Beta: agents=v1`。创建环境时 `environment_template_id` 引用的模板**必须属于当前工作空间**，跨空间引用不可用。

> **注意**：环境文件写入的容器目录 `/workspace/` 是运行时文件系统路径，与业务空间（Workspace）不是同一概念，不要混淆。

### 7. 作为租户参数（官方轻应用与妙笔）

- 全妙轻应用：`workspaceId` + `agentKey` 必填，且 `workspaceId` 必须是**当前 RAM 用户/角色所属**空间的 ID。需同时具备 `AliyunQuanMiaoLightAppFullAccess` 系统策略与该空间访问权限，缺一即 403。
- 妙笔素材库 5 个接口（Save/Update/Delete/Get/List）均以 `AgentKey` 为必填隔离参数；`ShareAttr=0` 个人私有、`1` 业务空间内共享，`BothSavePrivateAndShare` 可同时写入私有库与共享库（仅 Save 支持）。读取侧 `ShareAttr` 按位存储（第一位空间内共享、第二位租户内共享、第三位系统范围共享），跨接口比较时按位解析。

## 关键参数速查

| 参数 / 配置 | 位置 | 约束 |
| --- | --- | --- |
| `{WorkspaceId}` | Endpoint 域名或 ROA 路径 | 与 API Key 所属地域、空间一致 |
| `workspaceId` / `agentKey` | 全妙轻应用请求参数 | 从「业务空间详情」对话框复制 |
| `AgentKey` | 妙笔所有接口 | 必填，决定素材可见范围 |
| `ShareAttr` | 妙笔素材写入 | `0` 私有 / `1` 空间共享；读取侧按位解析 |
| 当前空间限流 | 模型列表 / `POST /api/v1/models/limits` | 请求数 + Token 数，单位 1/2/3/5/10/30/60 秒 |
| 模型授权 | `POST /api/v1/models/permissions` | 推理 / 微调 / 部署，逐模型或一键 |
| API Key 模型范围 | Key 编辑面板 | ≤ 30 个模型，且限于本空间已授权模型 |
| IP 白名单 | Key 权限设为「自定义」 | ≤ 50 个 IP/网段，填公网出口地址 |
| 临时 Key `expire_in_seconds` | 签发接口 | 1~1800，默认 60，继承长期 Key 权限 |
| 环境模板引用 | `environment_template_id` | 模板须属于当前工作空间 |

## 常见坑

- **403 权限错误**：先查 RAM 系统策略，再查是否加入目标业务空间，最后核对 `workspaceId` 是否误填了主账号或其他空间的 ID。
- **限流不生效**：在默认业务空间设置限流无效；未设置限流的空间共享账号总配额。
- **跨地域复用凭证**：各地域 API Key 与默认空间独立，Key 不可跨地域使用；美国（弗吉尼亚）域名不带空间前缀。
- **ID 格式混用**：`llm-xxxxxxxx`、`ws_xxx`、`xxx_p_efm` 分属不同 API 体系，不能互换。
- **权限回收不彻底**：2026 年 3 月 25 日及之后创建的 API Key，不会因归属 RAM 用户被删除而级联删除；离岗需显式清点并删除/轮换该用户名下 Key，同时移除空间成员身份。
- **仅看 HTTP 状态码判定成功**：全妙轻应用存在 HTTP 200 + `success: true` 但 `data.status=FAILED` 的形态，需解析业务体。

## 实践建议

1. 按「业务线 × 环境（生产/测试）」建非默认业务空间，一业务一 Key，生产与测试分离。
2. 每个空间显式设置模型授权与 RPM/TPM，把配额治理下沉到空间而非账号。
3. 凭证从环境变量或 KMS/Secret 注入，禁止硬编码；维护含 Key ID、所属空间、用途、负责人、轮换时间的台账（不存完整 Key）。
4. 需要网络层隔离时叠加 PrivateLink 并关联对应空间；需要数据落自有存储时评估「安全存储业务空间」的地域与开通限制。
5. 提交工单时同时提供 `request_id` / `requestId` 与业务空间 ID，便于快速定位。

## 关联主题页

- [rag api rag api knowledge base](../api/rag-api-rag-api-knowledge-base.md)
- [model management](../api/model-management.md)
- [model monitoring](../guides/model-monitoring.md)
- [application component api reference](../api/application-component-api-reference.md)
- [security and compliance](../guides/security-and-compliance.md)
- [openai compatible agents api openai compatible agents api environment](../api/openai-compatible-agents-api-openai-compatible-agents-api-environment.md)
- [agent development quanmiao light application series](../guides/agent-development-quanmiao-light-application-series.md)
- [agent development api aimiaobi 2023 08 01 dir wonderful pen material library](../guides/agent-development-api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library.md)



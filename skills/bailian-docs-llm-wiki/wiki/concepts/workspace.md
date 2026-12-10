# 业务空间（Workspace）

业务空间是百炼平台进行资源隔离、权限管理和账单分账的最小管理单元，每个空间归属于一个地域，容纳该空间下的用户、API Key、模型授权、知识库、应用与 Agent 等资源。对开发者而言，业务空间既是 API 调用的作用域（体现在 Endpoint 的 `{workspace_id}` 前缀中），也是模型可调用范围与费用归属的边界。

## 核心特性

| 特性 | 说明 |
| --- | --- |
| 地域绑定 | 业务空间**不能跨地域**；各地域的「默认业务空间」彼此独立，API Key 也不跨地域通用 |
| 默认空间 vs 自定义空间 | 每个地域自带默认业务空间；**默认空间无法设置模型限制**（全部模型可调用、可微调、可部署）。需要模型级管控时必须新建自定义业务空间（子业务空间） |
| 权限最小单元 | 控制台页面权限、模型调用/调优/部署授权、用户管理、API Key 管理均以空间为粒度配置 |
| 分账最小单元 | 账单 API 支持按 `WORKSPACE_ID` 分组与筛选，实现按业务/团队分摊成本 |
| 资源命名边界 | 如知识库名称要求在**业务空间内唯一**（1–20 字符） |

## 标识与获取

- **Workspace ID**：形如 `llm-xxxxxxxxxxxx`，在控制台「业务空间管理」页面查看或创建，也可从控制台右上角下拉菜单读取（部分文档称「工作空间 ID」，与业务空间同义）。
- **AgentKey**：全妙（妙笔／妙搜／妙策）与 AiMiaoBi `2023-08-01` OpenAPI 中标识业务空间的字段，形如 `2daaa2e0c209xb26acb97009ea77bd4b_p_efm`。开通产品后进入全妙 SaaS 页面，鼠标悬浮至账号处即可读取。它是历史接口的必填入参，与 `llm-` 形式的 Workspace ID 不是同一套取值。

## 在各场景中的使用

### 1. 权限管理

百炼权限体系以业务空间为最小单元，结合 RAM 账号体系形成三类角色：

| 角色 | 与业务空间的关系 |
| --- | --- |
| 超级管理员（主账号或具备 `AliyunBailianFullAccess` 的 RAM 用户） | 通过控制台「全局管理」跨地域、跨空间管理空间、模型授权、限流、用户与 API Key |
| 业务空间管理员 | 在某空间「权限管理」页被授予管理员，隐含该空间全部页面访问权限；可管理用户与 API Key，但**不能**做模型调用/调优/部署授权 |
| 普通用户 | 需被加入空间，按分配的页面与资源权限使用 |

空间内可配置的维度：模型调用（含 QPM 请求数限流与 Token 限流）、模型调优、模型部署、用户页面权限、API Key 管理。注意**页面权限不影响该用户 API Key 的调用能力**；OpenAPI 权限也不在空间内配置，需由主账号在 RAM 控制台附加 `AliyunBailianDataFullAccess` / `AliyunBailianDataReadOnlyAccess`。

### 2. 模型管理与配额治理

模型管理类接口全部以业务空间为作用域，适合自建控制台与多空间配额治理：

| 能力 | 接口 |
| --- | --- |
| 查询账号级与空间级限流配额 | `GET /api/v1/models/limits` |
| 合并覆盖/删除某模型限流（QPM/TPM） | `POST /api/v1/models/limits` |
| 查询可授权/已授权模型 | `GET /api/v1/models/permissions` |
| 逐模型授权或一键授权（推理/微调/部署） | `POST /api/v1/models/permissions` |

### 3. 模型调用与子业务空间

使用子业务空间调用模型的两类典型场景：限制 RAM 用户可调用模型范围、按业务分账。要点：

1. 必须使用**该子业务空间创建的 API Key**（环境变量仍为 `DASHSCOPE_API_KEY`）。
2. 调用标准模型（如 `qwen-plus`）前需为该空间授予模型调用权限。
3. 在百炼调优并部署的模型无需授权，但**只能由其所在空间的 Key 调用**，且仅支持 DashScope 方式，不支持 OpenAI 兼容方式。
4. 临时 API Key 签发接口同样按空间寻址：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens`，临时 Key 继承签发它的全部权限（含模型/知识库限制），因此签发用的永久 Key 应先做权限最小化。

### 4. 知识库与 Knowledge（原 RAG）API

知识库、文档、切片、检索、Knowledge Agent 等接口均落在业务空间下，`{workspace_id}` 直接写入 Endpoint：

```text
https://llm-xxxxxxxxxxxx.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve
```

RAM 子账号需具备 `AliyunBailianDataFullAccess` **并加入目标业务空间**才能调用。

### 5. Security API（Agent 安全防护）

`/api/v1/agentstudio/security` 下的接口按业务空间统计与查询：`GET /asset_summary` 按业务空间统计 Agent 及挂载资源数（去重），防护总览、策略、告警列表与导出同样限定在空间与地域内，当前仅支持 `cn-beijing`。

### 6. 账单分账

账单 API（`modelstudio 2026-02-10`）的 `GetBillingOverview` / `GetBillingTrend` 共用维度 Code，其中 `WORKSPACE_ID` 可用于分组或筛选：

```text
GET /modelstudio/billing/overview
  ?billMonth=2026-08
  &groupBy=[{"code":"WORKSPACE_ID"}]
  &topNum=20&locale=zh-CN
```

`groupBy` 必须且只能含一个元素；筛选可用 `filter.dimensions[].code=WORKSPACE_ID` 配合 `values` 与 `selectType`（`IN` / `NOT`）。取值以实际账单数据为准。

### 7. 全妙 / AiMiaoBi 通用接口

`CreateToken`、`ListDialogues`、`ListVersions`、`GetProperties` 四个通用接口均以 `AgentKey`（业务空间标识）为必填入参，且不支持资源级授权（资源类型为「全部资源」）。

## 关键参数与配置

### Endpoint 拼装

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/...
```

| 地域 | Endpoint 前缀 |
| --- | --- |
| 华北2（北京） | `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` |
| 新加坡 | `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` |
| 中国香港 | `{WorkspaceId}.cn-hongkong.maas.aliyuncs.com` |
| 日本（东京） | `{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com` |
| 德国（法兰克福） | `{WorkspaceId}.eu-central-1.maas.aliyuncs.com` |
| 美国（弗吉尼亚） | `dashscope-us.aliyuncs.com`（**不带 WorkspaceId 前缀**） |

- 模型限流/授权的写入接口（POST）文档中仅列出华北2（北京）Endpoint。
- 北京地域标准模型的 OpenAI 兼容入口为 `https://dashscope.aliyuncs.com/compatible-mode/v1`；新加坡为 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1`。
- 部分文档 curl 示例仍写作 `https://dashscope.aliyuncs.com`，与「请求说明」中的空间级 Endpoint 不一致，**以业务空间级 Endpoint 为准**。

### 认证

所有空间级 HTTP 接口统一使用 `Authorization: Bearer <API-Key>`，POST 另需 `Content-Type: application/json`；API Key 需在**目标地域**的 API Key 管理页选择业务空间后获取。这与使用 AccessKey 签名的阿里云 OpenAPI（bailian 2023-12-29、modelstudio、AiMiaoBi）是两套独立体系。

### API Key 与空间的绑定关系

- 单个 API Key 只归属**一个地域 + 一个业务空间 + 一个用户**，不可转移；无需为文生文、文生图、语音合成分别建 Key。
- Key 的可调用功能与限流**跟随归属业务空间**。
- 将 RAM 用户移出空间，其 Key 失效，重新加入后恢复；主动删除 Key 立即失效且不可恢复。
- 自 **2026-03-25** 起，华北2（北京）新建 Key 一律归属主账号，不再随 RAM 用户级联删除；该日期前由 RAM 用户创建的 Key 仍与用户绑定，删除 RAM 用户会不可恢复地删除这些 Key。清理离职账号前先盘点 Key 的创建时间与线上使用情况。

## 实践建议

1. **按业务/团队/环境建自定义空间**：默认空间无法做模型级管控，需要限制可调用模型、独立限流或独立分账时，一律新建子业务空间。
2. **一空间一 Key，配置化管理 Endpoint**：把 `workspace_id`、`region`、API Key 作为一组配置项管理，切换空间时三者必须同步切换，避免「Key 与空间不匹配」类调用失败。
3. **先授权再调用**：新空间调用标准模型前，先通过控制台或 `POST /api/v1/models/permissions` 授权，并按需设置 QPM/TPM。
4. **权限双轨检查**：空间内加入用户 + RAM 侧附加 Data 类策略，两者缺一都会导致 OpenAPI 调用失败。
5. **分账落地**：建空间时即规划命名与业务映射，后续用账单 API 的 `WORKSPACE_ID` 维度做成本看板。

## 关联主题页

- [application permission management](../guides/application-permission-management.md)
- [model management](../api/model-management.md)
- [rag api](../api/rag-api.md)
- [rag api rag api knowledge base](../api/rag-api-rag-api-knowledge-base.md)
- [security api guide](../api/security-api-guide.md)
- [billing api](../api/billing-api.md)
- [more about models](../api/more-about-models.md)
- [agent development quanmiao more](../guides/agent-development-quanmiao-more.md)
- [agent development api aimiaobi 2023 08 01 dir universal interface](../guides/agent-development-api-aimiaobi-2023-08-01-dir-universal-interface.md)



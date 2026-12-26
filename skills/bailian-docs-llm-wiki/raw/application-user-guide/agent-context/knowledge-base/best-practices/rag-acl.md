---
source_url: https://help.aliyun.com/zh/model-studio/rag-acl
---

# 企业版知识库 ACL

企业版知识库（enterprise-pro）的文档级权限过滤：检索与问答时按调用方传入的身份标签过滤结果，无权文档不进入召回与问答上下文。

<a id="acl-与普通检索的区别"></a>

<a id="h-ragacl-diff"></a>

## ACL 与普通检索的区别

-   **普通知识库检索**：任何持有 API Key 的调用方，检索或问答时会返回知识库内全部命中文档。
-   **企业版知识库 ACL 检索**：文档导入时携带权限标签（支持从钉钉、飞书、SharePoint 源端采集并归一化，或对本地上传/OSS 文件通过 API 手动设置 `bailian` 标签），检索时按调用方传入的用户身份标签做行级过滤，只返回该用户有权查看的文档。对企业版知识库，问答链路中的检索召回、引用（citations）、工具输出（tool outputs）与生成内容（generated content）均在 ACL 过滤保障范围内，无权文档不会进入模型上下文或泄露到上述任一环节。

<a id="使用场景"></a>

<a id="h-ragacl-scenes"></a>

## 使用场景

-   企业知识库沉淀了全员文档，但薪酬、人事、财务等文档只允许特定部门或人员检索到。
-   多租户 SaaS 应用：按调用方传入的身份标签隔离检索结果，不同用户互相不可见对方的授权文档。
-   源端（钉钉、飞书、SharePoint）已有权限体系，希望在检索侧延续源端权限，而不是重建一套。

<a id="前置条件"></a>

<a id="h-ragacl-prereq"></a>

## 前置条件

| 条件 | 说明 |
| --- | --- |
| 企业版知识库 | 知识库规格为 enterprise-pro（企业版）。创建或升级为企业版后，ACL 能力自动启用，无需额外开启。 |
| 文档来自已启用 ACL 的数据集 | 权限标签由数据集侧采集。数据集需在数据中心侧启用 ACL；未启用 ACL 的数据集文档按公开处理，全员可检索。 |
| 身份标签（可选） | 检索或问答请求可通过请求头传入用户身份标签，由业务服务端从自身身份体系构造并注入。对企业版知识库，不传时按公开身份处理，只能命中公开文档。 |
| 标准版或旗舰版知识库 | 不支持 ACL。单库直接调用非企业版知识库，或服务仅绑定非企业版知识库时，传入身份标签会报错，返回 `AclNotEnabled`。 |

> **说明**
>
> 仅企业版知识库可使用已开启 ACL 的数据集。

> **警告**
>
> **多规格知识库混绑**：同一检索服务（Search）或问答服务（Chat）同时绑定企业版与标准版或旗舰版知识库时，系统按知识库规格区分处理。仅企业版知识库执行 ACL 权限过滤，标准版或旗舰版知识库不执行过滤，其资料仍可能返回。如需全范围严格按身份隔离，请勿在同一服务中混绑非企业版知识库。

<a id="企业版规格与计费"></a>

<a id="h-ragacl-edition"></a>

## 企业版规格与计费

**企业版**（`enterprise-pro`）在旗舰版能力的基础上增加文档读取 ACL 与身份标签过滤：

-   **ACL 按权限预过滤**：检索时先按身份标签过滤文档，再进入召回与重排。
-   **文件读取继承来源与自定义标签**：同步自钉钉、飞书、SharePoint 的文档自动继承源端授权关系，无需在知识库侧重建；本地上传与 OSS 文件可通过 API 批量写入 `bailian` 权限标签。
-   **企业知识读取权限**：按用户、部门、群组标签控制可读范围。
-   **Wiki**：Wiki 仅旗舰版和企业版可用。

| 计费项 | 说明 |
| --- | --- |
| 知识库规格 | 10 元/小时起，基础含 1 RCU，支持 1～200 RCU |
| 额外 RCU | 5 元/RCU/小时，1 RCU = 50 QPS |
| 平台向量存储 | 0.0015 元/GB/小时（含 ACL 索引） |

> **警告**
>
> 企业版知识库不支持降配到标准版或旗舰版。升级时控制台会提示：该变化将改变知识库结构，变更后将无法返回到之前的版本，且存在瞬时的服务中断。业务不能中断时，请直接新建企业版知识库，不要升级已有知识库。

<a id="权限标签"></a>

<a id="h-ragacl-tags"></a>

## 权限标签

标签是权限判定的最小单元，格式为 `<前缀>:<来源>:<ID>`。来源段表示权限来源：

| 来源段 | 含义 | 示例 |
| --- | --- | --- |
| `dtalk` | 钉钉源端采集 | `u:dtalk:10086`、`d:dtalk:4521`、`g:dtalk:cidABC` |
| `feishu` | 飞书源端采集 | `u:feishu:on_9f2c`、`g:feishu:cidABC` |
| `sharepoint` | SharePoint 源端采集 | `u:sharepoint:10086` |
| `bailian` | 手动设置的标签 | `u:bailian:10086`、`d:bailian:4521`、`g:bailian:group123` |

前缀含义：

| 前缀 | 含义 | 示例 |
| --- | --- | --- |
| `u:` | 用户 | `u:bailian:10086` |
| `d:` | 部门 | `d:bailian:4521` |
| `g:` | 群组或空间 | `g:bailian:group123` |
| `s:public` | 全员可见 | `s:public`（系统保留，检索时自动附加，无需传入） |

> **说明**
>
> 手动设置标签（通过数据集侧 `aclScope` 写入）时，用户、部门和群组均使用 `bailian` 来源；源端同步的标签沿用源端标识。检索时传入的标签必须与文档上的标签完全一致。

约束：

-   检索与问答请求：单次请求身份标签最多 100 个，单个标签最长 512 个字符，超出会报错。
-   数据集文件 `aclScope`：每次最多 2000 个标签，单个标签最长 512 个字符；追加后超过 2000 个标签的文件返回单项失败。
-   主体 ID 不能含空白或冒号。
-   标签大小写敏感，通常使用小写。
-   ID 不做归一化，请使用源端原始 ID。

<a id="判定规则"></a>

<a id="h-ragacl-rule"></a>

## 判定规则

一篇文档对当前用户可见，需满足以下任一条件：

-   文档未设置权限标签（标签为空）：按公开处理，全员可检索。
-   文档已设置权限标签：文档的 `acl_tags` 与用户身份标签（含自动附加的 `s:public`）至少有一个相同。

<a id="开启与生效过程"></a>

<a id="h-ragacl-enable"></a>

## 开启与生效过程

1.  **数据集侧启用 ACL**：在符合开启条件的业务空间内，为文件数据集开启 ACL，触发源端权限采集和历史存量补采。开启条件及操作见[准备 ACL 文件数据集](acl-best-practice.md#h-aclbp-dataset)。
2.  **创建企业版知识库并导入数据集**：选择企业版（`enterprise-pro`）或使用已有企业版知识库。ACL 随规格自动启用。导入时，系统将权限标签逐步物化到检索索引；索引构建和权限回填完成前，部分文档暂不可见。
3.  **按身份检索与问答**：业务服务端为每次请求注入员工身份标签，分别验证有权和无权员工能看到的文档范围。
4.  **存量升级**：标准版或旗舰版升级为企业版时，系统自动触发存量文档权限回填；升级后立即启用权限过滤，回填完成前部分文档暂不可见，属于预期行为。企业版不支持降级回标准版或旗舰版。升级过程中可能出现短暂闪断，建议在业务低峰期升级；如果业务不能中断，请直接创建新的企业版知识库，而不是升级已有知识库。

<a id="传入用户身份"></a>

<a id="h-ragacl-identity"></a>

## 传入用户身份

身份通过请求头 `X-DashScope-Rag-IdentityTags` 传入，值为 JSON 数组字符串：

| Header | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `X-DashScope-Rag-IdentityTags` | JSON 数组字符串 | 否 | 用户身份标签，例如 `["u:dtalk:10086","d:dtalk:4521"]`。对企业版知识库，不传时按公开身份处理，只能命中公开文档。 |

> **说明**
>
> 请求头值为 JSON 数组字符串。标签中含中文时，需要对整个 JSON 串做转义后再传入，避免编码问题。

> **警告**
>
> 身份标签必须由业务服务端构造并注入，即服务端从自身登录态或权限体系取数。禁止把标签拼装逻辑暴露给终端（浏览器或 App），否则等同于任何用户都可以声明任意身份。

<a id="检索与问答接入"></a>

<a id="h-ragacl-integration"></a>

## 检索与问答接入

单库检索（Retrieve）、知识检索（Search）与知识问答（Chat）均通过可选请求头 `X-DashScope-Rag-IdentityTags` 传递用户身份，请求体保持原有参数不变。对企业版知识库，省略该请求头时按公开身份处理，仅返回公开文档。

<a id="单库检索-retrieve"></a>

<a id="h-ragacl-retrieve"></a>

### 单库检索（Retrieve）

`POST /api/v1/indices/rag/index/retrieve`，详见[单库检索](../../../../application-api-reference/rag-api/knowledge/rag-api-retrieve.md)。无需发布检索服务。设置 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`，将 `YOUR_INDEX_ID` 换成企业版知识库 ID。

<a id="code-block"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- \
    -H "Content-Type: application/json" \
    -H 'X-DashScope-Rag-IdentityTags: ["u:dtalk:10086","d:dtalk:4521"]' \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve" \
    --data '{
  "index_id": "YOUR_INDEX_ID",
  "query": "星野A17手机的价格是多少？",
  "rerank_top_n": 2
}'
```

<a id="知识检索"></a>

<a id="h-ragacl-search"></a>

### 知识检索

`POST /api/v1/indices/knowledge/search`，详见[知识检索](../../../../application-api-reference/rag-api/knowledge/knowledgesearch.md)。

<a id="code-block-2"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H 'X-DashScope-Rag-IdentityTags: ["u:dtalk:10086","d:dtalk:4521","g:dtalk:cidABC"]' \
  -d '{"agent_id": "aid-xxxx", "query": "报销流程"}'
```

<a id="验证检索权限"></a>

<a id="verify-search-acl"></a>

### 验证检索权限

在开启 ACL 的文件数据集中准备两份包含同一关键词的测试文档。文档 A 公开，文档 B 的 `aclScope` 设为 `["u:bailian:10086"]`。将两份文档导入企业版知识库（`enterprise-pro`），等待索引构建和权限回填完成。

使用单库检索（Retrieve）查询该关键词，或用同一个向量检索服务（Search）查询。保持请求体不变，只调整 `X-DashScope-Rag-IdentityTags`。对照 `data.nodes[].metadata.doc_id`，检查结果中有哪些文档。

| 请求头的值 | 预期结果 |
| --- | --- |
| `["u:bailian:10086"]` | 确认能检索到 A 和 B，再进行以下两项测试。 |
| `["u:bailian:10087"]` | 可检索 A，不能返回 B。 |
| 不传该请求头 | 可检索 A，不能返回 B。 |

如果第一组未命中 B，先检查索引、权限标签和检索条件。只有确认 B 能被有权用户检索到，才能用后两组结果判断过滤是否生效。

<a id="知识问答"></a>

<a id="h-ragacl-chat"></a>

### 知识问答

`POST /api/v2/apps/knowledge/chat`，详见[知识问答](../../../../application-api-reference/rag-api/knowledge/knowledgechat.md)。支持绑定企业版知识库的单库和多库问答服务。对企业版知识库，Agent 的每次知识召回都按同一身份过滤，引用（citations）、工具输出（tool outputs）与生成内容（generated content）也在 ACL 过滤保障范围内，无权文档不会进入模型上下文或泄露到上述任一环节。

<a id="code-block-3"></a>

```bash
curl -N -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/knowledge/chat" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -H 'X-DashScope-Rag-IdentityTags: ["u:dtalk:10086","d:dtalk:4521"]' \
  -d '{"input":{"messages":[{"role":"user","content":"报销流程"}]},"parameters":{"agent_options":{"agent_id":"aid-xxxx"}},"stream":true}'
```

<a id="控制台功能"></a>

<a id="h-ragacl-console"></a>

## 控制台功能

<a id="文档列表"></a>

<a id="h-ragacl-doclist"></a>

### 文档列表

企业版知识库的文档列表新增 `acl_status` 与 `acl_source` 两个字段，分别表示文档的 ACL 状态与权限来源，取值为小写标识：`acl_status` 取 `explicit`（已设置）或 `unset`（未设置），`acl_source` 取 `bailian` 等来源标识。控制台在文档列表展示 ACL 权限来源，点击可查看权限详情，包含权限状态、身份标签与权限来源。文件在所属数据集中已被删除时，控制台提示 ACL 权限详情暂不可查看。

<a id="检索调试"></a>

<a id="h-ragacl-playground"></a>

### 检索调试

在控制台的检索调试面板可以按 ACL 标签模拟调用方身份，所选标签以 `X-DashScope-Rag-IdentityTags` 请求头透传。

-   标签支持搜索后多选，检索词仅支持前缀匹配。
-   单次可选标签数量有上限，面板提示“最多可选择 N 个 ACL 标签”。

<a id="分片查看"></a>

<a id="h-ragacl-chunklist"></a>

### 分片查看

控制台的文档分片列表与 OpenAPI 的 chunklist、chunk\_info 接口是文档管理视图，不执行 ACL 过滤，管理侧可以查看知识库的全部内容与分片，无论权限标签如何。请勿将 chunklist 用作业务检索入口，业务检索请调用 Retrieve、Search 或 Chat 接口。

<a id="错误码"></a>

<a id="h-ragacl-errors"></a>

## 错误码

| 错误码 | HTTP | 触发场景 | 处理建议 |
| --- | --- | --- | --- |
| `AclNotEnabled` | 400 | 单库直接调用标准版或旗舰版等非企业版知识库，或检索、问答服务仅绑定非企业版知识库时，传入了身份标签 | 需要按身份限制访问时，停止本次请求并核对企业版配置和身份来源。仅当资料可对所有调用者公开时，才可省略身份标签。 |
| `InvalidParameter` | 400 | 标签格式非法，包括含 `x:` 前缀、`s:` 非 `public`、未知前缀、通配符、超出数量或长度限制 | 按权限标签规范修正 |

<a id="使用建议"></a>

<a id="h-ragacl-tips"></a>

## 使用建议

1.  **身份注入放在服务端**：标签由业务服务端从登录态构造并随请求注入，切勿由前端拼接。
2.  **标签宁多勿漏**：判定是任一命中即可见，请把用户所属的部门与群组标签传全，避免漏传导致召回缺失。
3.  **公开文档用源端全员可见表达**：不要试图用伪造标签放行，源端设置为公开的文档会自动物化为 `s:public`。
4.  **验证撤权**。源端撤权后立即使用原身份检索。若仍可见，先暂停该用户访问受影响的内容，核查身份映射和同步状态，在对账周期（不超过 24 小时）后复测，必要时联系平台。详见[钉钉权限同步实践](acl-best-practice.md)。
5.  **chunklist 不是检索**：管理视图无权限过滤，业务检索一律调用 Retrieve、Search 或 Chat。
6.  **升级前评估**：升级企业版后立即启用权限过滤，回填窗口内部分文档暂不可见。请在业务低峰期升级，并提前完成身份标签接入。

<a id="faq"></a>

<a id="h-ragacl-faq"></a>

## FAQ

**文档导入完成但检索不到？**

企业版知识库的文档导入完成后还需权限回填，通常分钟内完成，可以在知识检索页面验证。

**用户明明有权限却搜不到文档？**

依次检查：身份标签是否传全（用户、部门、群组）；标签 ID 是否与源端一致（大小写敏感、使用原始 ID）；文档是否已设置权限标签。

**分片列表会返回无权限的文档吗？**

分片列表是文档管理视图，不执行 ACL 过滤，会返回知识库内的全部内容与分片；业务检索请调用 Retrieve、Search 或 Chat 接口。

**请求或响应里含中文怎么处理？**

含中文的 JSON 串（包括身份标签）需要整体转义后再传入或解析，避免编码问题。

**标准版或旗舰版知识库传入身份标签会怎样？**

非企业版知识库不支持 ACL。单库直接调用非企业版知识库或服务仅绑定非企业版知识库时，传入身份标签会返回 `AclNotEnabled`。需要按身份限制访问时，停止本次请求并核对企业版配置和身份来源。仅当资料可对所有调用者公开时，才可省略身份标签。

**检索或问答服务混绑不同规格的知识库时如何过滤？**

同一 Search 或 Chat 服务同时绑定企业版与标准版或旗舰版知识库时，仅企业版知识库执行 ACL 权限过滤，标准版或旗舰版知识库不执行过滤，其资料仍可能返回。如需全范围严格按身份隔离，请勿在同一服务中混绑非企业版知识库。

**混合导入（部分数据集启用 ACL、部分未启用）如何表现？**

逐文档按其所属数据集独立判定：已启用 ACL 的数据集文档按标签过滤，未启用的按公开处理，全员可见。

**删除知识库后数据集 ACL 会被关闭吗？**

不会自动关闭。数据集 ACL 状态由数据集管理，删除知识库不影响数据集配置；如需关闭请在数据集侧操作，关闭后相关文档在其余引用库中转为公开可见，分钟级生效。

<a id="相关文档"></a>

<a id="h-ragacl-related"></a>

## 相关文档

-   [ACL 端到端实践](acl-best-practice.md)
-   [单库检索（Retrieve）](../../../../application-api-reference/rag-api/knowledge/rag-api-retrieve.md)
-   [知识检索](../../../../application-api-reference/rag-api/knowledge/knowledgesearch.md)
-   [知识问答](../../../../application-api-reference/rag-api/knowledge/knowledgechat.md)
-   [查询切片列表](../../../../application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md)、[API 错误码](../../../../application-api-reference/rag-api/rag-api-errors.md)
-   [创建与管理知识库](../data-connection-overview/rag-knowledge-base.md)、[知识库计费](../../../agent-billing/billing-for-knowledge-base.md)、[创建知识库 API](../../../../application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)
-   数据集侧 ACL 字段：[新增数据集](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md)、[更新数据集 ACL](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md)、[查询文件详情](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md)、[批量更新文件 ACL](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-file-acl.md)

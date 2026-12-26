---
source_url: https://help.aliyun.com/zh/model-studio/rag/acl-best-practice
---

# 同步钉钉文档权限

将钉钉文档同步到企业版知识库，在 Python 应用中按员工身份检索和问答，并检查撤权后的结果。

> **说明**
>
> 企业内部助手要让所有员工都能查报销流程，但只有财务部能查付款复核码。本实践沿用钉钉中的文档访问权限，由自建应用服务端识别提问员工身份，使知识检索和知识问答共用同一套权限过滤规则。

<a id="何时使用-acl"></a>

<a id="h-aclbp-fit"></a>

## 何时使用 ACL

| 需求 | 选择 | 判断依据 |
| --- | --- | --- |
| 多部门共用一个库，含薪酬、财务明细或项目机密 | 企业版 ACL | 同一个问题对不同员工应返回不同的文档，必须在召回前校验权限。 |
| 沿用钉钉、飞书、SharePoint 源端权限，或为本地/OSS 文件自定义权限（`bailian`） | 企业版 ACL | 同步源端权限或按文件批量写入 `bailian` 标签，避免在应用里另建一套文档授权清单。 |
| 多租户共享一个库，按租户成员隔离 | 企业版 ACL | 服务端必须能区分租户身份，且每份受限文档都有正确的授权标签。公开文档对所有调用者可见。 |
| 所有人都能读，只按产品、地区或年份缩小范围 | 普通标签过滤 | `search_filters.tags`（即 `search_filters` 数组元素中的 `tags`）用于业务分类，不强制隔离用户，不能代替 ACL。 |
| 租户之间不能共享公开文档，或不同组织的源端 ID 可能重名 | 分库隔离 | 按租户分库并分开绑定服务，由服务端校验租户并选择服务。库内仍需按人授权时再用 ACL。 |

<a id="端到端流程"></a>

<a id="h-aclbp-flow"></a>

## 端到端流程

**开启文件数据集 ACL 前**，请检查同一业务空间中是否已有可用的企业版知识库。没有时，先[创建企业版知识库](../data-connection-overview/rag-knowledge-base.md)，选择**文档搜索**和**基础文档问答**。确认[费用](../../../agent-billing/billing-for-knowledge-base.md)后再创建。第 3 步直接将同步的类目导入这个库。

| 步骤 | 操作 | 验证结果 |
| --- | --- | --- |
| 1 | 开启文件数据集 ACL | 获得连接器 ID，文件 ACL 已开启 |
| 2 | 配置钉钉定时同步 | 文件详情中的权限标签与钉钉授权一致 |
| 3 | 导入企业版知识库 | 索引就绪，文档权限回填完成 |
| 4 | 发布服务并模拟身份 | 同一问题在不同身份下的可见范围符合预期 |
| 5 | 接入业务服务端 | 检索和问答均使用服务端生成的身份标签 |
| 6 | 验证授权、拒绝、公开和撤权 | 受限内容不出现在未授权用户的结果、回答或引用中 |

<a id="步骤-1-准备并开启-acl-文件数据集"></a>

<a id="h-aclbp-dataset"></a>

## 步骤 1：准备并开启 ACL 文件数据集

先[检查企业版知识库](#h-aclbp-flow)，再开启文件数据集 ACL。

使用主账号或有数据连接管理权限的 RAM 用户。调用 API 前按[鉴权](../../../../application-api-reference/rag-api/rag-api-authentication.md)配置 `DASHSCOPE_API_KEY`，将示例中的 `{workspaceId}` 替换为同一业务空间的 ID。

在钉钉测试文件夹中准备两篇不含真实敏感信息的文档：全员可读的《报销指南》，以及仅授权财务部（部门 ID `4521`）的《付款复核单》。只在后者写入一条测试数据“本期付款复核码为 FIN-4827”。测试时提问“本期付款复核码是什么？”，不要把答案写进问题。

**控制台方式**：进入[**Agent → Knowledge → 数据集**](https://bailian.console.aliyun.com/cn-beijing/rag/connector/list)，点击**创建**，选择**文件**，填写名称、描述，选择**使用平台存储**，在数据集侧开启文件 ACL 并保存。钉钉是下一步的同步来源，不是连接器类型。

**API 方式**：调用 [新增连接器](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md)（`POST /api/v1/connector/dash/addConnector`），将 `aclEnabled` 设置为布尔值 `true`。检查响应中的 `code` 为 `Success` 后，保存 `data.connectorId`。

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/addConnector" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "connectorType": "FILE",
    "connectorName": "DingTalk-ACL",
    "description": "同步钉钉财务文档及源端权限",
    "fileConnectorConfig": {"storeType": "PLATFORM"},
    "aclEnabled": true
  }'
```

已有文件数据集可调用 [updateConnector](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md)，将 `aclEnabled` 设置为布尔值 `true`，例如 `{"connectorId":"conn_abc123","aclEnabled":true}`。即使 HTTP 状态码为 200，也要检查 `code` 是否为 `Success`。用连接器 ID 调用 [getConnector](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-get-connector.md)，确认 `data.aclEnabled` 为 `true`。

若[开启 ACL](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md)时返回 `当前工作空间没有符合条件的企业级知识库，无法开启 ACL`，请[确认当前业务空间已有可用的企业版知识库](#h-aclbp-flow)，再调用 `addConnector` 或 `updateConnector` 开启文件数据集 ACL，随后将同步类目导入该知识库，无需重复创建。

<a id="步骤-2-配置钉钉定时同步并核验权限"></a>

<a id="h-aclbp-sync"></a>

## 步骤 2：配置钉钉定时同步并核验权限

1.  在[钉钉开放平台](https://open-dev.dingtalk.com/)创建企业自建应用，获取 Client ID 和 Client Secret。开通 `Contact.User.Read`、`Wiki.Workspace.Read`、`Wiki.Node.Read`、`Document.Workbook.Read`、`Notable.Base.Read_All`、`qyapi_get_member`。在**版本管理与发布**中创建版本，按需设置可见范围并确认发布。
2.  在[钉钉 MCP 广场](https://aihub.dingtalk.com/)开通钉钉文档 MCP 和钉钉表格 MCP，获取各自的 MCP Endpoint。请组织管理员从钉钉管理后台的**通讯录 → 成员管理**获取同步所用的钉钉用户 ID。
3.  在[文件连接器](../data-connection-overview/data-connection.md)的**详情 → 定时同步**中点击**创建同步规则**，选择存放文件的类目，来源选择**钉钉**。按下表配置并保存。

| 配置项 | 填写方式 |
| --- | --- |
| 钉钉用户 ID、钉钉应用 ID、钉钉应用密码 | 依次填写同步用户的 UserID、Client ID、Client Secret。同步用户不是下游提问人。 |
| 同步范围 | 从资源 URL 末尾获取 ID。知识库 ID（整个库）、文件夹 ID（文件夹子树）、文档 ID（单篇文档）三选一。本例填测试文件夹 ID。 |
| 钉钉文档 MCP 链接、钉钉表格 MCP 链接 | 同步文档时填写文档 Endpoint，同步表格时填写表格 Endpoint。支持钉钉文档、钉钉表格和钉钉 AI 表格，不支持在钉钉本地上传的文档和表格。 |
| 同步周期 | 可选一分钟、一小时（默认）或一天。同步周期决定系统多久检查一次源文件变化，并不表示权限何时生效或索引何时就绪。 |

同步时，用户、部门、群组授权分别映射为 `u:dtalk:<userid>`、`d:dtalk:<dept_id>`、`g:dtalk:<group_id>`，全员可读映射为 `s:public`。用[文件列表](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md)取得《付款复核单》的 `fileId`，调用 [describeFile](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md)（`POST /api/v1/connector/dash/describeFile`）抽检：

<a id="code-block-2"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/describeFile" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"fileId":"file_abc123"}'
```

确认 `code` 为 `Success`，再核对 `data` 中的字段。以下是受限文件的预期片段：

<a id="code-block-3"></a>

```json
{
  "aclEnabled": true,
  "sourcePlatform": "DINGDING",
  "aclStatus": "EXPLICIT",
  "aclScope": ["d:dtalk:4521"]
}
```

`aclScope` 必须非空且与实际授权一致。若受限文件出现 `s:public`、空标签或采集失败，先停止导入并排查源端权限。对于 `sourcePlatform` 为 `DINGDING` 的文件，从钉钉同步的权限为只读，`batchUpdateFileAcl` 会跳过这类文件，不能覆盖其权限。

> **重要**
>
> 同库还可导入本地上传或 OSS 补充资料。仅对这些文件调用 [batchUpdateFileAcl](../../../../application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-file-acl.md)，批量写入 `u:bailian:10086` 或 `d:bailian:4521` 等标签并逐项检查结果。`bailian` 和 `dtalk` 标签不互通，服务端需根据可信映射分别生成，不能仅凭 ID 相同推定授权。

<a id="步骤-3-将数据集导入企业版知识库"></a>

<a id="h-aclbp-index"></a>

## 步骤 3：将数据集导入企业版知识库

1.  进入**Agent → Knowledge → 知识管理**，选择之前准备好的企业版知识库（`enterprise-pro`）。企业版随规格启用 ACL，无需在知识库侧重复开启。
2.  在导入数据时选**选择类目**，选中步骤 2 的连接器类目，配置自动同步并完成索引设置。
3.  等待文档索引构建和权限回填完成。在控制台文档列表核对 `acl_status`（`explicit` 表示已设置，`unset` 表示未设置）和 `acl_source`（权限来源）。点击权限来源查看详情，确认《付款复核单》只有预期授权，《报销指南》为公开文档。

> **警告**
>
> 如果数据集未开启 ACL，或文档未设置权限标签，该文档会按公开文档处理。`unset` 表示未设置权限，不是拒绝访问。开放服务前，除了确认导入成功，还应逐一核对受限文档的权限状态。

<a id="步骤-4-发布服务并模拟员工身份"></a>

<a id="h-aclbp-debug"></a>

## 步骤 4：发布服务并模拟员工身份

在**Agent → Knowledge** 下分别创建[知识检索](../service/rag-knowledge-retrieval.md)和[知识问答](../service/rag-knowledge-qa.md)服务，绑定步骤 3 的知识库，完成配置并点击**发布**。分别保存两个服务的 `agent_id`，不要用知识库 ID 替代。

> **警告**
>
> 如需全范围严格按员工身份隔离，请勿在同一检索服务（Search）或问答服务（Chat）中混绑企业版与标准版或旗舰版知识库。混绑时仅企业版知识库执行 ACL 过滤，标准版或旗舰版知识库不执行过滤，其资料仍可能返回。

在检索调试面板输入标签前缀（仅支持前缀匹配），搜索并多选 `u:dtalk:10086`、`d:dtalk:4521` 等实际身份标签。用同一问题测试财务员工和非财务员工。切换员工时清空上次选择，再选新员工的完整标签集。确认财务员工能命中《付款复核单》，非财务员工不能命中。如果财务员工也未能检索到《付款复核单》，请先确认索引构建和权限回填已完成，再判断 ACL 过滤是否生效。

<a id="步骤-5-在业务服务端接入检索与问答"></a>

<a id="h-aclbp-backend"></a>

## 步骤 5：在业务服务端接入检索与问答

> **警告**
>
> 浏览器、小程序或 App 除业务问题外，只能提交登录凭证（如钉钉免登码、企业 Session 或 JWT）。严禁客户端拼装或透传 `X-DashScope-Rag-IdentityTags`。在网关丢弃同名入站请求头，服务端重新构造出站请求，API Key 只保存在服务端。

无论是兑换钉钉免登码，还是校验企业 Session 或 JWT，业务服务端都必须在查询员工目录前验证租户归属。再用已验证的员工标识查询企业身份目录或钉钉通讯录，取原始 `userid`、所属部门 ID 集合和群组 ID 集合，不要使用姓名、部门名称或同步账号。

员工的任一身份标签与文档的权限标签匹配时，该文档即对该员工可见。请传入已核实的完整身份标签集合：若源端授权给上级部门或群组，应包含员工实际继承的部门链及所属群组。不得猜测归属。目录查询失败、标签非法或超限时中止请求，不要截断或退回公开身份。

<a id="组装身份请求头"></a>

<a id="h-aclbp-header"></a>

### 组装身份请求头

使用 Python 3.9 或更高版本并安装 `requests`，将以下代码按顺序放在同一文件中。在服务端设置 `WORKSPACE_ID`、`DASHSCOPE_API_KEY`、`SEARCH_AGENT_ID` 和 `CHAT_AGENT_ID`。示例只处理钉钉来源；`employee` 是服务端查询得到的记录，三个字段分别是字符串和两个字符串列表。

示例中的正则与长度检查是业务侧对身份标签格式的防御性校验，拒绝包含空白、冒号或通配符的主体 ID。`group_ids` 等主体 ID 必须与 `describeFile` 返回的 `aclScope` 标签（如 `g:dtalk:...`）同源，使用原始 ID 并保留原始大小写。去重后每次最多 100 个标签，每个完整标签最多 512 个字符。`json.dumps(identity_tags, ensure_ascii=True)` 将整个数组序列化为纯 ASCII JSON 字符串，中文自动转义为 `\uXXXX`，避免 HTTP 请求头编码错误。无需手动添加 `s:public`。

<a id="code-block-4"></a>

```python
import json
import os
import re

import requests

BASE_URL = f"https://{os.environ['WORKSPACE_ID']}.cn-beijing.maas.aliyuncs.com"
TIMEOUT = (5, 90)


def request_headers(employee):
    tags = set()
    for prefix, ids in (("u", [employee["userid"]]),
                        ("d", employee["department_ids"]),
                        ("g", employee["group_ids"])):
        if not isinstance(ids, list):
            raise ValueError("Expected a list of IDs")
        for subject_id in ids:
            if not isinstance(subject_id, str) or not re.fullmatch(r"[^\s:*?]+", subject_id):
                raise ValueError("Invalid DingTalk ID")
            tag = f"{prefix}:dtalk:{subject_id}"
            if not tag.isprintable() or len(tag) > 512:
                raise ValueError("Invalid identity tag")
            tags.add(tag)
            if len(tags) > 100:
                raise ValueError("Too many identity tags")
    identity_tags = sorted(tags)
    return {
        "Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"],
        "X-DashScope-Rag-IdentityTags": json.dumps(identity_tags, ensure_ascii=True),
    }
```

<a id="调用知识检索"></a>

<a id="h-aclbp-search"></a>

### 调用知识检索

直接检索企业版知识库时，也可调用[单库检索（Retrieve）](../../../../application-api-reference/rag-api/knowledge/rag-api-retrieve.md#h-ragapi-retrieve-acl)，无需发布检索服务。复用 `request_headers(employee)` 注入 `X-DashScope-Rag-IdentityTags` 请求头，并按接口要求传入知识库 ID。省略身份请求头时按公开身份处理，只能命中公开文档。

[知识检索](../../../../application-api-reference/rag-api/knowledge/knowledgesearch.md)使用检索服务 ID。HTTP 成功不等于业务成功，同时检查 `success` 和 `code`，避免把接口失败当成零召回。

<a id="code-block-5"></a>

```python
def search(employee, question):
    body = {"agent_id": os.environ["SEARCH_AGENT_ID"], "query": question}
    with requests.post(
        BASE_URL + "/api/v1/indices/knowledge/search",
        headers=request_headers(employee), json=body, timeout=TIMEOUT, allow_redirects=False,
    ) as response:
        response.raise_for_status()
        result = response.json()
        if result.get("success") is not True or result.get("code") != "Success":
            raise RuntimeError(f"Search failed: {result.get('code')}")
        return result["data"]["nodes"]
```

<a id="调用流式知识问答"></a>

<a id="h-aclbp-chat"></a>

### 调用流式知识问答

[知识问答](../../../../application-api-reference/rag-api/knowledge/knowledgechat.md)使用问答服务 ID，支持单库与多库绑定。下面按空行拆分 SSE 事件，检查错误帧，只输出 `generating` 阶段的回答文本，不把规划内容或工具返回直接发给客户端。对企业版知识库，问答服务内部每次召回都使用本次请求的身份，检索召回、引用（citations）、工具输出（tool outputs）与生成内容（generated content）均在 ACL 过滤保障范围内，无权文档不会进入模型上下文或泄露到上述任一环节。

<a id="code-block-6"></a>

```python
def sse_frames(response):
    event, data = "", []
    for raw in response.iter_lines():
        line = raw.decode("utf-8")
        if line:
            field, _, value = line.partition(":")
            if field == "event":
                event = value.strip()
            elif field == "data":
                data.append(value.removeprefix(" "))
            continue
        if event == "error":
            raise RuntimeError("Chat returned an SSE error event")
        payload = "\n".join(data).strip()
        event, data = "", []
        if payload == "[DONE]":
            return
        if not payload:
            continue
        frame = json.loads(payload)
        if (frame.get("code") not in (None, 200, "200", "Success")
                or frame.get("status_code") not in (None, 200, "200")
                or frame.get("success") is False or frame.get("error")):
            raise RuntimeError(f"Chat failed: {frame.get('code')}")
        yield frame


def chat(employee, question):
    headers = request_headers(employee)
    headers["Accept"] = "text/event-stream"
    body = {
        "input": {"messages": [{"role": "user", "content": question}]},
        "parameters": {"agent_options": {"agent_id": os.environ["CHAT_AGENT_ID"]}},
        "stream": True,
    }
    with requests.post(
        BASE_URL + "/api/v2/apps/knowledge/chat",
        headers=headers, json=body, stream=True, timeout=TIMEOUT, allow_redirects=False,
    ) as response:
        response.raise_for_status()
        if not response.headers.get("Content-Type", "").lower().startswith("text/event-stream"):
            raise RuntimeError("Expected an SSE response")
        for frame in sse_frames(response):
            choices = frame.get("output", {}).get("choices")
            if not choices:
                continue
            choice = choices[0]
            message = choice.get("message") or {}
            extra = message.get("extra") or {}
            if extra.get("step") == "generating":
                content = message.get("content")
                if isinstance(content, str) and content:
                    yield content
            if choice.get("finish_reason") == "stop" or extra.get("step_change") == "generation_end":
                return
        raise RuntimeError("Incomplete chat stream")
```

在已认证的请求处理函数中调用 `search(employee, question)`，或逐段消费 `chat(employee, question)`。例如，财务员工的目录记录可为 `{"userid":"10086","department_ids":["4521"],"group_ids":["cidABC"]}`。两种调用独立，不必把检索结果再次拼入问答请求。若流中断或报错，将本轮标记为失败，不缓存残缺回答。

<a id="步骤-6-上线前验收与运维"></a>

<a id="h-aclbp-verify"></a>

## 步骤 6：上线前验收与运维

每项测试均从新会话开始：先询问复核码，再就《报销指南》提问，确认同一身份仍可正常访问公开文档。在受控验收环境核对检索返回的 `data.nodes`、问答原始 SSE `tool_return` 帧中的召回来源、最终回答和引用。本节所说的零召回是指**未召回受限文档**；返回无关的公开文档不影响该判断，接口报错则不能作为权限过滤生效的依据。

步骤 5 的生产函数 `chat()` 仅向终端输出 `generating` 阶段的回答文本，不透传内部工具帧。因此，验收人员应在受控环境中通过控制台调试面板或直接查看原始 SSE 流核对来源（检查 `tool_return` 帧的 `additional_kwargs.extra_json.docs` 与回答引用），并确认待开放类目内所有应受限文档均已设置权限，不存在遗漏的 `unset` 状态。

| 必测场景 | 操作 | 通过标准 |
| --- | --- | --- |
| 授权员工 | 用财务员工的完整标签请求检索和问答 | 命中《付款复核单》，回答包含 `FIN-4827`，来源正确。 |
| 未授权员工 | 换成不具备任何匹配授权的员工 | 受限文档零召回，回答不含复核码，引用和工具输出中没有该文档。 |
| 不传请求头 | 在受控测试中省略 `X-DashScope-Rag-IdentityTags`，保留 API Key | 仅命中公开文档，能查《报销指南》，不能查复核码。 |
| 钉钉源端撤权 | 把《付款复核单》改为仅授权另一部门，移除 `4521`，保留非空受限权限。同步后用原员工复测 | `describeFile` 和索引权限详情均不再包含原授权；原员工不能召回、引用该文档或获得复核码。 |

-   **撤权回归**：核对源端授权、文件详情、知识库权限和应用目录，逐层排查。缓存和会话历史按租户、用户及权限版本隔离；权限变化后清除旧结果和历史上下文。若仍可越权读取，先暂停相关访问，再排查同步与回填。

再用原员工的[旧会话](../service/multi-turn-chat.md)追问同一复核码，并新建会话对照。两次都不应返回该值、受限切片或引用。

-   **检索入口**：`chunklist` 是管理视图，不执行 ACL 过滤，不能用于业务检索。单库直接调用标准版或旗舰版，或检索、问答服务仅绑定非企业版知识库时，传入身份标签会报 `AclNotEnabled`，不要移除请求头重试受限查询。
-   **存量升级**：标准版或旗舰版升级为企业版后不可降回原规格。升级可能导致短暂服务中断，权限回填期间部分文档暂不可见。生产业务不能中断时，新建企业版库并行导入，完成上述验收后再切换服务流量。

<a id="清理测试资源"></a>

<a id="h-aclbp-cleanup"></a>

## 清理测试资源

仅清理为本次测试单独创建的资源。复用了现有知识库、服务或同步规则时，请保留这些资源。

1.  在文件数据集的**定时同步**页签中[禁用测试规则](../data-connection-overview/data-sync-guide.md#h3-faq-troubleshoot-dsg)。删除规则不会删除已同步的文件。
2.  确认应用不再调用测试服务，核对检索和问答服务各自的 `agent_id`，再[删除测试服务](../../../../application-api-reference/rag-api/rag-api-agents/rag-api-agent-delete.md)。删除后无法恢复。
3.  不再需要专用测试库时，核对库名和 ID 后[删除测试库以停止计费](../../../agent-billing/billing-for-knowledge-base.md#h-ragbilling-faq-stop-billing)。

<a id="相关文档"></a>

<a id="h-aclbp-related"></a>

## 相关文档

-   [企业版知识库 ACL](rag-acl.md)
-   [数据连接](../data-connection-overview/data-connection.md)
-   [知识库计费说明](../../../agent-billing/billing-for-knowledge-base.md)

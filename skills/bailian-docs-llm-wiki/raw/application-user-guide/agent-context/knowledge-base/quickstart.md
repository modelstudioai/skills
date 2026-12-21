---
source_url: https://help.aliyun.com/zh/model-studio/rag/quickstart
---

# 创建第一个知识库

用一份商品说明创建知识库，在控制台询问商品价格，查看回答引用的原文。

<a id="准备示例文件"></a>

<a id="h-ragqs-prereq"></a>

## 准备示例文件

将下面的内容保存为 `a17.md`。也可以使用自己的 PDF、Word 或 Markdown 文件。

<a id="code-block"></a>

```markdown
# 星野 A17 手机
官方售价为 2399 元，电池容量为 5000 毫安时。
```

<a id="在控制台试用"></a>

<a id="h-ragqs-steps"></a>

## 在控制台试用

使用[阿里云账号](https://account.aliyun.com)登录[知识管理](https://bailian.console.aliyun.com/cn-beijing/rag/knowledge/list)。控制台操作无需 API Key。

> **重要**
>
> 首次登录控制台时，系统自动开通知识库服务。[720 小时免费额度](../../agent-billing/billing-for-knowledge-base.md#h-ragbilling-free-quota)仅抵扣标准版知识库的规格费用。建索引、检索和问答产生的模型调用费用另计。在知识库页面单击**查看账单**，可查看剩余额度和有效期。

<a id="1-创建知识库"></a>

<a id="h-ragqs-create"></a>

### 1\. 创建知识库

1.  单击**创建**，选择**标准版**。本例使用虚构的商品资料。如果要按员工权限限制文档访问，请参见[企业版访问控制](best-practices/acl-best-practice.md)。
2.  填写**知识库名称**和描述，选择**文档搜索**和**基础文档问答**。
3.  在**选择数据**区域选择文件数据集，单击**选择文件**。在弹窗中单击**添加数据**，通过**本地上传**上传 `a17.md` 并确认。也可以选择已解析的文件。
4.  保留默认索引设置，查看右侧的**费用**，单击**创建知识库**。

系统会解析文档、切片、生成向量并构建索引。等状态变为**已就绪**，就可以提问了。有关知识库类型、使用场景和切片策略，请参见[创建知识库](data-connection-overview/rag-knowledge-base.md)。

<a id="2-查看回答和引用"></a>

<a id="h-ragqs-playground"></a>

### 2\. 查看回答和引用

在左侧单击 **Playground**，选择刚创建的知识库，切换到**知识问答**，输入下面的问题。

> 星野A17手机的价格是多少？

回答中应包含 **2399 元**。打开引用，查看来源是否为 `a17.md`，并找到写有售价的原文。

如果价格不对或缺少引用，在 [Playground](service/playground.md) 切换到**知识检索**，输入同一个问题。

-   **没有检索到售价**时，检查当前选择的知识库和[文档解析状态](data-connection-overview/documents.md)。
-   **切片中有售价，回答却有误**。切回**知识问答**，保持问题不变，换一个可用模型（如 qwen3.6-plus 或 qwen3.7-plus）再试。对照引用原文检查回答中的价格。

<a id="在应用中检索原文-可选"></a>

<a id="h-ragqs-retrieve"></a>

## 在应用中检索原文（可选）

用刚才创建的文档搜索类知识库 ID 即可检索，无需发布服务。以下示例使用华北 2（北京）地域。

1.  在[业务空间管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)中复制知识库所在的业务空间 ID，获取同一空间的 [API Key](../../../application-api-reference/rag-api/rag-api-authentication.md)。有关请求地址，请参见 [API 服务地址](../../../application-api-reference/rag-api/rag-api-overview.md#h-ragapi-overview-endpoint)。
2.  在**知识管理**页面单击已就绪的知识库，复制知识库 ID。
3.  将下方的 `YOUR_WORKSPACE_ID`、`YOUR_API_KEY` 和 `YOUR_INDEX_ID` 替换为实际值，在 Bash 中运行。

<a id="code-block-2"></a>

```bash
export WORKSPACE_ID="YOUR_WORKSPACE_ID"
export DASHSCOPE_API_KEY="YOUR_API_KEY"

printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -fsS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve" \
    --data '{"index_id":"YOUR_INDEX_ID","query":"星野A17手机的价格是多少？","rerank_top_n":2}'
```

查看响应中的 `data.nodes`。返回的切片按相关性分数从高到低排列，其中应有一段包含“2399 元”的原文。要获取带有引用的流式回答，请[创建问答服务](service/rag-knowledge-qa.md)。

<a id="试用结束后"></a>

<a id="h-ragqs-next"></a>

## 试用结束后

如果只想试用一次，请核对库名和 ID，仅删除本次创建的测试库。[仅删除库内文件无法停止知识库计费](../../agent-billing/billing-for-knowledge-base.md#h-ragbilling-faq-stop-billing)。 如需核对模型费用，请查看[账单中的 Token 用量和金额](../../agent-billing/billing-for-knowledge-base.md#h-ragbilling-view-token)。

<a id="继续使用知识库"></a>

<a id="h-ragqs-more"></a>

### 继续使用知识库

-   [知识库 API 指南](integration/rag-knowledge-base-api-guide.md)提供 Python、cURL 和 Node.js 示例，涵盖建库、导入和检索。
-   需要联合检索多个知识库时，可以[发布检索服务](service.md)。从 [CLI](integration/cli.md) 2.5.0 起，`bl knowledge search` 使用检索服务 ID。
-   阅读[核心概念](concepts.md)，了解文档如何变成可检索的切片，或通过[数据集](data-connection-overview/data-connection.md)接入其他文件。
-   按员工身份限制检索和问答范围，请参见[文档权限（ACL）](best-practices/rag-acl.md)和[钉钉权限同步](best-practices/acl-best-practice.md)。

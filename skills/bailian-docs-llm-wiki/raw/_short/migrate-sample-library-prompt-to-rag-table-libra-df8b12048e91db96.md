---
source_url: https://help.aliyun.com/zh/model-studio/migrate-sample-library-prompt-to-rag-table-library
---

# Prompt 样例库迁移到 Knowledge（原RAG） 表格库

为了提供更强大、更灵活的知识增强能力，Prompt 样例库将由功能更全面的RAG 表格库取代。本文档将指导您完成从 Prompt 样例库到 RAG 表格库的整个迁移过程。

<a id="工作流程"></a>

<a id="aced0998d5cnd"></a>

## 工作流程

整个过程包含四个主要步骤：

1.  **导出数据**：从样例库中将数据导出到本地。
2.  **创建与导入**：创建新的 Knowledge（原RAG） 表格库，并将导出的文件导入。
3.  **更新应用配置**：在**智能体应用**中添加 Knowledge（原RAG） 表格库知识。
4.  **验证与发布**：调试并测试问答效果，**发布**应用。

<a id="如何使用"></a>

<a id="1aabbfe0be4jg"></a>

## 如何使用

<a id="步骤-1-导出样例库数据"></a>

<a id="fff3e0bd04uhs"></a>

### 步骤 1：导出样例库数据

访问**样例库**页面，选择需要迁移的样例库，点击**导出数据**，数据表将被保存到本地。

> **警告**
>
> Prompt 样例库的控制台入口已下线：原样例库地址会跳转到提示词管理页面，左侧导航不再提供样例库菜单项，因此本步骤中的**导出数据**操作已无法在控制台完成。样例库中的既有数据仍可在提示词管理的反馈优化中通过**从样例库选择**使用。如需将数据迁移到 Knowledge（原RAG） 表格库，请先联系阿里云获取样例库数据。

<a id="步骤-2-创建-knowledge-原rag-表格库并导入数据"></a>

<a id="fc4720345czo9"></a>

### 步骤 2：创建 Knowledge（原RAG） 表格库并导入数据

> 相关文档：[创建和使用知识库](../application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md)。

1.  **填写基础信息**
    
    访问[知识库](https://bailian.console.aliyun.com/?tab=app#/knowledge-base)页面，创建**数据查询**类型的知识库：
    
    在**知识库名称**中填写名称，**知识库类型**选择**数据查询**，单击**下一步**。
    
2.  **导入数据**
    
    上传步骤一中导出到本地的数据表，填写名称信息。
    
    选择**上传数据表**页签，在**数据表名称**中输入`知识内容表`，完成文件上传后单击**下一步**。
    
3.  **索引设置**
    
    -   为了达到与旧版样例库最接近的检索效果（即仅基于问题列进行匹配），可**关闭** `answer` 字段的**参与检索**开关。
    -   确认配置无误后，点击**完成**。
    
    默认配置中，**多轮对话改写**为开启状态，**向量模型**选择**官方向量v4(新版)**，**排序模型**选择**官方排序**，**相似度阈值**设为`0.20`，**最大召回数量**设为`5`。
    

<a id="步骤-3-更新智能体配置"></a>

<a id="eedb11fe5a5hu"></a>

### 步骤 3：更新智能体配置

1.  在应用内关闭**样例库**开关，移除提示词中的样例库变量。
2.  点击**表格**处右侧的加号，添加上一步创建的 Knowledge（原RAG） 表格库。在**知识**配置面板的**表格**区域，单击 **+** 添加表格类知识库（如"技术知识内容"），可配置相似度阈值和权重等参数。

（可选）优化检索策略。点击**调试**，可根据业务需求修改策略调整召回流程，在右侧输入问题进行调试。

> 如果对响应时长有要求，可取消选中**多轮对话改写**、关闭**重排策略**，并调整**拼装策略**。

**拼装策略**区域可选择**按召回数量**，并通过**召回片段数**和**最大拼装长度(token)**滑块调整参数。

<a id="步骤-4-测试与发布"></a>

<a id="9199900272vj4"></a>

### 步骤 4：测试与发布

在右侧的调试窗口中，输入一个与表格库相关的内容进行测试，确认模型能够检索召回 Knowledge（原RAG） 表格库内容进行回答。

测试通过后发布应用，使配置变更在线上生效。

<a id="api调用"></a>

<a id="b06801f3b05m1"></a>

## API调用

在调用应用时，将请求参数 `has_thoughts` 设置为 `true`，响应中的 `thoughts` 字段将包含详细的检索过程信息，便于调试和验证。

调用示例可参考[应用调用-检索知识库](https://help.aliyun.com/zh/model-studio/application-calling-guide)。

<a id="计费说明"></a>

<a id="86c6785ed20na"></a>

## 计费说明

知识库采用**按量付费（后付费）**，按**小时**统计下方计费项的用量，并从您的阿里云账户自动扣费。请确保账户余额充足（可前往[费用与成本](https://usercenter2.aliyun.com/home)充值），以免因[欠费](../application-user-guide/agent-billing/billing-for-knowledge-base.md#ece89cd5852lm)导致服务中断。

| 计费项 | 说明 |
| --- | --- |
| **规格费用** | `标准版` 或 `旗舰版` 知识库的实际运行时长费用，价格详见[知识库计费说明](../application-user-guide/agent-billing/billing-for-knowledge-base.md)。变更配置按变更时间点[分段计费](../application-user-guide/agent-billing/billing-for-knowledge-base.md#d90304901atdb)。 |
| **向量、排序模型调用费用** | 创建、更新或检索知识库时会调用向量（embedding）、排序（rerank）模型，会产生费用。按输入 Token 用量计费，价格以[模型调用计费](../model-user-guide/test-1/model-pricing.md)页为准。 |

**账单查询：**[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)

<a id="常见问题"></a>

<a id="cd4490c34cg0k"></a>

## 常见问题

<a id="accordion-为什么要迁移到-knowledge-原rag-表格库"></a>

为什么要迁移到 Knowledge（原RAG） 表格库？

容量和格式：Knowledge（原RAG） 表格库无数量上限，不再局限于样例库的 300 条问答。

检索召回：样例库不支持设置召回策略。而Knowledge（原RAG） 表格库可实现样例库功能，且可配置检索召回策略，可满足更加丰富的使用场景。

<a id="accordion-迁移到-knowledge-原rag-表格库后-模型的回答效果会和之前一样吗"></a>

迁移到 Knowledge（原RAG） 表格库后，模型的回答效果会和之前一样吗？

通常会更好。Knowledge（原RAG） 表格库采用了检索算法，并提供了丰富的配置选项。可以通过调试来调整 Knowledge（原RAG） 表格库的检索配置，以达到最佳效果。

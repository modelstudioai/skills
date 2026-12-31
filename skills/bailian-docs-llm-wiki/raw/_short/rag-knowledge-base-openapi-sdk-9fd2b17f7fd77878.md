---
source_url: https://help.aliyun.com/zh/model-studio/rag-knowledge-base-openapi-sdk
---

# 知识库 OpenAPI SDK 示例

使用阿里云 OpenAPI SDK 和 AccessKey 管理文档搜索类知识库，包含 Python、Java、PHP、Node.js、C# 和 Go 示例。

用阿里云 AccessKey 签名调用知识库 OpenAPI（`bailian 2023-12-29`）。第一次使用，请先[配置 SDK 和业务空间](#71fcfbd434agq)。已有文档搜索类知识库时，可直接[检索文档](sdk-retrieve-07166703b922bb79.md#example-retrieve)。

如果只有百炼 API Key，可直接[检索单个知识库](../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md#fa1aa9ede9zck)，无需发布服务。分步说明中的 `Search` 也用 API Key，但需要已发布的检索服务。两种 `Retrieve` 的区别、DashScope 接口地址和限流规则见 [Knowledge API 概览](../application-api-reference/rag-api/rag-api-overview.md#h-ragapi-overview-openapi)。

<a id="选择任务"></a>

<a id="complete-examples"></a>

## 选择任务

| 示例 | 需要准备 | 运行结果 |
| --- | --- | --- |
| <a id="example-create"></a><br><br>[建库与索引](sdk-create-a4857e0f5751242b.md#example-create) | 本地文件、知识库名称 | 新建知识库并等待索引就绪 |
| <a id="4b4a1236aalno"></a><br><br>[上传与解析](sdk-upload-41fd1d2aa87aeab1.md#4b4a1236aalno) | 本地文件或文件 URL | 只上传文件，取得 `FileId` 并确认解析成功 |
| <a id="example-retrieve"></a><br><br>[检索文档](sdk-retrieve-07166703b922bb79.md#example-retrieve) | 知识库 ID、查询语句 | 按相关性返回原文切片 |
| [追加文档](sdk-update-09d63da4265050ed.md#append-only) | 知识库 ID、新文件 | 旧文件 ID 留空，只追加新文件 |
| [替换文档](sdk-update-09d63da4265050ed.md#replace-document) | 知识库 ID、新文件和旧文件 ID | 追加新版成功后移除旧版 |
| <a id="example-chunks"></a><br><br>[管理切片](sdk-chunks-49a742be14a22e84.md#example-chunks) | 知识库 ID、文件 ID | 查看切片，修订或删除指定内容 |
| [清理源文件](sdk-manage-8237ccc05031a4cb.md#source-file) | 测试文件的 `FileId` | 先检查跨库引用，再单独确认是否删除源文件 |
| <a id="example-manage"></a><br><br>[查询与删除](sdk-manage-8237ccc05031a4cb.md#example-manage) | 业务空间 ID，删除时还需知识库 ID | 查找知识库 ID 或永久删除知识库 |

[常见问题](#cc11fcfa1479f) · [计费说明](#7ea6dace3ej4u) · [错误码](#890d73dcdfn92)

本文以**华北2（北京）**地域为例介绍知识库 API。**新加坡**地域的知识库及其 API 仅限 **2025 年 4 月 21 日**前在新加坡地域创建过阿里云百炼应用的用户使用。德国（法兰克福）等其他地域不支持知识库功能。

<a id="前置步骤"></a>

<a id="71fcfbd434agq"></a>

## 前置步骤

1.  [子账号](../model-user-guide/security-and-compliance/permission-management-overview.md)需获得[AliyunBailianDataFullAccess](../model-user-guide/security-and-compliance/permission-management-overview.md#4adcb2854f9rv) 策略授权，并[加入一个业务空间](../model-user-guide/security-and-compliance/permission-management-overview.md#dac6676deelh2)，然后才能通过阿里云 API 操作知识库。
    
    > 子账号只能操作已加入业务空间中的知识库；主账号可操作所有业务空间下的知识库。
    
2.  安装最新版[阿里云百炼 SDK](https://api.aliyun.com/api-tools/sdk/bailian?version=2023-12-29&language=python-tea&tab=primer-doc)，以调用知识库相关的阿里云 API。如何安装请参考[阿里云 SDK 开发参考](https://help.aliyun.com/sdk/developer-reference/)目录下文档。
    
    > 如果 SDK 不能满足需求，可在 HTTP 请求中使用[签名机制](https://help.aliyun.com/zh/sdk/product-overview/v3-request-structure-and-signature)调用知识库接口。具体对接方式请参见[API 概览](../application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md)。
    
3.  [获取 AccessKey ID 和 AccessKey Secret](https://help.aliyun.com/zh/sdk/developer-reference/configure-the-alibaba-cloud-accesskey-environment-variable-on-linux-macos-and-windows-systems)以及[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将它们配置到系统环境变量，以运行示例代码。以 Linux 操作系统为例：
    
    > 如果您使用了 IDE 或其他辅助开发插件，需自行将 ALIBABA\_CLOUD\_ACCESS\_KEY\_ID、ALIBABA\_CLOUD\_ACCESS\_KEY\_SECRET 和 WORKSPACE\_ID 变量配置到相应的开发环境中。
    

<a id="code-block"></a>

```bash
export ALIBABA_CLOUD_ACCESS_KEY_ID='您的阿里云访问密钥ID'
export ALIBABA_CLOUD_ACCESS_KEY_SECRET='您的阿里云访问密钥密码'
export WORKSPACE_ID='您的阿里云百炼业务空间ID'
```

<a id="示例依赖"></a>

### 示例依赖

| 语言 | 示例依赖 |
| --- | --- |
| Python | `python3 -m pip install alibabacloud_bailian20231229 requests` |
| Java | 用 Maven 引入 `com.aliyun:bailian20231229` 和 `com.fasterxml.jackson.core:jackson-databind`。文件名与示例的公共类名保持一致。 |
| PHP | `composer require alibabacloud/bailian-20231229`。启用 cURL 扩展，将示例保存到 `vendor` 所在目录。 |
| Node.js | `npm install @alicloud/bailian20231229 @alicloud/openapi-client @alicloud/tea-typescript @alicloud/tea-util axios`。示例使用 CommonJS，可保存为 `.cjs` 文件。 |
| C# | 在控制台项目中通过 NuGet 添加 `AlibabaCloud.SDK.Bailian20231229` 和 `Newtonsoft.Json`。 |
| Go | 在新目录中执行 `go mod init example.com/kb`，将示例保存为 `main.go`，再执行 `go mod tidy` 和 `go run .`。 |

<a id="按步骤查阅"></a>

## 按步骤查阅

-   **建库与索引**　
    
    <a id="f5b417e92ajyd"></a>
    
    [分步建库](sdk-create-a4857e0f5751242b.md#f5b417e92ajyd) · 
    
    <a id="a8ce8e7788gmh"></a>
    
    [初始化客户端](sdk-create-a4857e0f5751242b.md#a8ce8e7788gmh) · 
    
    <a id="64381d8463c79"></a>
    
    [构建索引](sdk-create-a4857e0f5751242b.md#64381d8463c79) · 
    
    <a id="8b13d5395ftzn"></a>
    
    [初始化知识库](sdk-create-a4857e0f5751242b.md#8b13d5395ftzn) · 
    
    <a id="80bd94fddaky3"></a>
    
    [提交任务](sdk-create-a4857e0f5751242b.md#80bd94fddaky3) · 
    
    <a id="d10e2d1ab03wa"></a>
    
    [查询进度](sdk-create-a4857e0f5751242b.md#d10e2d1ab03wa)
-   **上传与解析**　
    
    <a id="30d77d8d0a9n1"></a>
    
    [申请租约](sdk-upload-41fd1d2aa87aeab1.md#30d77d8d0a9n1) · 
    
    <a id="b02222f5a73qq"></a>
    
    [上传文件](sdk-upload-41fd1d2aa87aeab1.md#b02222f5a73qq) · 
    
    <a id="50a3954544lxk"></a>
    
    [注册文件](sdk-upload-41fd1d2aa87aeab1.md#50a3954544lxk) · 
    
    <a id="42b2686d1d0jz"></a>
    
    [查询解析状态](sdk-upload-41fd1d2aa87aeab1.md#42b2686d1d0jz)
-   **检索文档**　
    
    <a id="fa1aa9ede9zck"></a>
    
    [检索服务与应用](sdk-retrieve-07166703b922bb79.md#fa1aa9ede9zck) · 
    
    <a id="h2-structured-output"></a>
    
    [结构化输出](sdk-retrieve-07166703b922bb79.md#h2-structured-output) · 
    
    <a id="h3-structured-output-example"></a>
    
    [Python 示例](sdk-retrieve-07166703b922bb79.md#h3-structured-output-example)
-   **追加与替换**　
    
    <a id="example-update"></a>
    
    [运行前准备](sdk-update-09d63da4265050ed.md#example-update) · [完整程序](sdk-update-09d63da4265050ed.md#run-update) · 
    
    <a id="f75fa46eb7r1i"></a>
    
    [分步更新](sdk-update-09d63da4265050ed.md#f75fa46eb7r1i) · 
    
    <a id="8e00a8be1860o"></a>
    
    [上传新版](sdk-update-09d63da4265050ed.md#8e00a8be1860o) · 
    
    <a id="f78d5993d3uig"></a>
    
    [追加文件](sdk-update-09d63da4265050ed.md#f78d5993d3uig) · 
    
    <a id="ca254fff3dtxo"></a>
    
    [提交任务](sdk-update-09d63da4265050ed.md#ca254fff3dtxo) · 
    
    <a id="92c470208d1dy"></a>
    
    [查询进度](sdk-update-09d63da4265050ed.md#92c470208d1dy) · 
    
    <a id="ac0f070aafg2y"></a>
    
    [移除旧版](sdk-update-09d63da4265050ed.md#ac0f070aafg2y)
-   **管理切片**　
    
    <a id="b8d3f0g52n9rl"></a>
    
    [分步管理](sdk-chunks-49a742be14a22e84.md#b8d3f0g52n9rl) · 
    
    <a id="i5k0m7n29u6ys"></a>
    
    [查询切片](sdk-chunks-49a742be14a22e84.md#i5k0m7n29u6ys) · 
    
    <a id="u3w8y5z07g4ke"></a>
    
    [编辑切片](sdk-chunks-49a742be14a22e84.md#u3w8y5z07g4ke) · 
    
    <a id="i3k8m5n07u4ys"></a>
    
    [删除切片](sdk-chunks-49a742be14a22e84.md#i3k8m5n07u4ys)
-   **查询与删除**　
    
    <a id="52dedfee39zza"></a>
    
    [分步操作](sdk-manage-8237ccc05031a4cb.md#52dedfee39zza) · 
    
    <a id="33ab40c8b7zdy"></a>
    
    [查询知识库](sdk-manage-8237ccc05031a4cb.md#33ab40c8b7zdy) · 
    
    <a id="3fb0970bd7enw"></a>
    
    [删除知识库](sdk-manage-8237ccc05031a4cb.md#3fb0970bd7enw)

<a id="api-参考"></a>

<a id="edab6f57121zt"></a>

## API 参考

请参阅[API目录（知识库）](api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md)获取最新完整的知识库 API列表及输入输出参数。

<a id="常见问题"></a>

<a id="cc11fcfa1479f"></a>

## 常见问题

1.  **如何实现知识库的自动更新/同步？**
    
    <a id="sec-tabs"></a>
    
    <a id="文档搜索类知识库"></a>
    
    <a id="文档搜索类知识库-h4"></a>
    
    #### 文档搜索类知识库
    
    文件保存在 OSS 时，可[设置定时同步](../application-user-guide/agent-context/knowledge-base/data-connection-overview/data-sync-guide.md#daede64826nqe)。如果需要在文件变更时触发更新，可用函数计算（FC）监听 OSS 事件。具体做法见[告别手动操作，让 AI 知识库自动更新](https://www.aliyun.com/solution/tech-solution/auto-updated-knowledge-base)。
    
    <a id="数据查询-图片问答类知识库"></a>
    
    <a id="数据查询-图片问答类知识库-h4"></a>
    
    #### 数据查询/图片问答类知识库
    
    若要实现数据查询/图片问答类知识库的自动更新，可基于RDS数据表构建知识库。具体操作请参见[创建知识库](../application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md)。
    
    如果从 RDS MySQL 或自建 MySQL 同步数据，系统会在创建知识库时自动创建 EventBridge 事件流。运行事件流可能产生额外费用，详见[知识库费用构成](../application-user-guide/agent-billing/billing-for-knowledge-base.md#h-ragbilling-cost)。
    
    <a id="音视频搜索类知识库"></a>
    
    <a id="音视频搜索类知识库-h4"></a>
    
    #### 音视频搜索类知识库
    
    不支持。
    
2.  **为什么我新建的知识库里没有内容？**
    
    一般是由于没有执行或未能成功执行[提交索引任务](sdk-create-a4857e0f5751242b.md#80bd94fddaky3)这一步导致。若调用[CreateIndex](api-bailian-2023-12-29-createindex-8bc613c75f8af371.md)接口后未成功调用[SubmitIndexJob](api-bailian-2023-12-29-submitindexjob-63b38294171880d4.md)接口，您将得到一个空知识库。此时，您只需重新执行[提交索引任务](sdk-create-a4857e0f5751242b.md#80bd94fddaky3)并[等待索引任务完成](sdk-create-a4857e0f5751242b.md#d10e2d1ab03wa)即可。
    
3.  **遇到报错Access your uploaded file failed. Please check if your upload action was successful，应该如何处理？**
    
    一般是由于没有执行或未能成功执行[上传文件到临时存储](sdk-upload-41fd1d2aa87aeab1.md#b02222f5a73qq)这一步导致。请在确认该步骤成功执行后，再调用[AddFile](api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md)接口。
    
4.  **遇到报错Access denied: Either you are not authorized to access this workspace, or the workspace does not exist，应该如何处理？**
    
    一般是由于：
    
    -   **服务地址有误：**请使用知识库所在地域的[服务接入点](../application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md)。例如，通过公网访问本文示例中的知识库时，请使用华北2（北京）的公网接入地址，并在[在线调试](https://api.aliyun.com/api/bailian/2023-12-29/CreateIndex)时选择**华北2（北京）**。
        
    -   **您传入的WorkspaceId值不正确，或者您还不是该业务空间的成员导致：**请确认`WorkspaceId`值无误且您是该业务空间的成员后，再调用接口。[如何被添加为指定业务空间的成员](../model-user-guide/security-and-compliance/permission-management-overview.md#dac6676deelh2)
        
5.  **遇到报错Specified access key is not found or invalid，应该如何处理？**
    
    一般是由于您传入的`access_key_id`或`access_key_secret`值不正确，或者该`access_key_id`已被[禁用](https://help.aliyun.com/zh/ram/user-guide/disable-an-accesskey-pair-of-a-ram-user)导致。请确认`access_key_id`值无误且未被禁用后，再调用接口。
    
6.  **遇到报错Category is mismatched，应该如何处理？**
    
    一般是由于在调用`ApplyFileUploadLease`接口申请文件上传租约时使用的`CategoryId`，与后续调用`AddFile`接口时传入的`CategoryId`不一致导致。
    
    请确保在整个文件上传流程中（从`ApplyFileUploadLease`到`AddFile`），使用同一个`CategoryId`。您可以通过`ListCategory`接口获取当前业务空间下的类目列表，确认所使用的`CategoryId`正确无误。
    
7.  **调用知识库应用时，为什么 API 返回结果与控制台调试窗口不一致？**
    
    按以下维度排查：
    
    -   **多轮对话上下文**：**控制台调试窗口**默认保留多轮对话历史；API 调用若不传`session_id`，每次都是无上下文的单次调用，依赖上文指代的追问会丢失指代对象，可能返回与调试窗口完全不同的答案。需要多轮对话能力时，从首次调用的响应中取回`session_id`，并在后续调用中传入同一个`session_id`，以保持会话连续性。
    -   **应用发布状态**：应用配置修改后需单击**发布**才会生效，API 调用的始终是**已发布**版本。若调试窗口中验证的是尚未发布的改动，API 返回不会体现这些改动。请先确认应用状态为**已发布**。
    -   **参数对齐**：通过应用调用（App API）时使用应用中配置的默认参数（如`temperature`、`top_p`等），与调试窗口一致；若直接调用模型服务 DashScope 的 API，这些参数需自行显式指定，取值可能与调试环境不同，从而导致回答风格与内容差异。
    -   **知识库 ID**。App API 使用应用已关联的知识库，无需另传 ID。直接检索时，先核对业务空间和知识库 ID。[OpenAPI Retrieve](api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md#api-detail-36) 的参数名为 `IndexId`，在 Python SDK 中写作 `index_id`。使用 API Key 调用 [Knowledge API](../application-api-reference/rag-api/knowledge/rag-api-retrieve.md#request) 时，在 JSON 请求体中传入 `index_id`。

<a id="计费说明"></a>

<a id="7ea6dace3ej4u"></a>

## 计费说明

知识库采用**按量付费（后付费）**模式，按**小时**统计各计费项用量并自动扣费。请保持阿里云账户余额充足（可前往[费用与成本](https://usercenter2.aliyun.com/home)充值），避免因[欠费](../application-user-guide/agent-billing/billing-for-knowledge-base.md#ece89cd5852lm)导致服务中断。

-   标准版、旗舰版和企业版按规格和实际运行时长收取[规格费用](../application-user-guide/agent-billing/billing-for-knowledge-base.md)。变更规格时按变更时间[分段计费](../application-user-guide/agent-billing/billing-for-knowledge-base.md#d90304901atdb)。企业版的平台向量存储另行计费。
-   创建、更新或检索知识库时，向量和排序模型按实际输入的 Token 数计费。单价见[模型调用计费](../model-user-guide/test-1/model-pricing.md)。

从 RDS MySQL 或自建 MySQL 同步数据时，运行事件流可能产生额外费用，由 EventBridge 单独计费。详情请参见[知识库费用构成](../application-user-guide/agent-billing/billing-for-knowledge-base.md#h-ragbilling-cost)。

**账单查询：**[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)

<a id="错误码"></a>

<a id="890d73dcdfn92"></a>

## 错误码

如果调用本文中的API失败并收到错误信息，请参见[错误中心](https://api.aliyun.com/document/bailian/2023-12-29/errorCode)进行解决。

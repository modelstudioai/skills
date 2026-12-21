---
source_url: https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applyfileuploadlease
---

# ApplyFileUploadLease - 申请文件上传租约

请求一个上传租约用于上传知识库文件，或智能体应用会话交互的文件。

使用租约将文件上传到签名地址后，调用 [AddFile](api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md) 注册。见[SDK 上传示例](sdk-upload-41fd1d2aa87aeab1.md#b02222f5a73qq)。

<a id="接口说明"></a>

<a id="api-detail-51"></a>

## 接口说明

-   RAM 用户（子账号）需要首先获取阿里云百炼的 [API 权限](https://help.aliyun.com/zh/model-studio/grant-data-access-permission-to-ram-user)（需要`AliyunBailianDataFullAccess`，已包括 sfm:ApplyFileUploadLease 权限点），并[加入一个业务空间](https://help.aliyun.com/zh/model-studio/grant-the-business-space-permission-to-ram-users)后，方可调用本接口。阿里云账号（主账号）可直接调用无须授权。建议您通过最新版[阿里云百炼 SDK](https://api.aliyun.com/api-tools/sdk/bailian?version=2023-12-29)来调用本接口。
-   本接口不具备幂等性。

**限流说明：** 本接口频繁调用会被限流，频率请勿超过 10 次/秒。如遇限流，请稍后重试。

<a id="调试"></a>

<a id="api-doc-debug"></a>

## 调试

您可以在OpenAPI Explorer中直接运行该接口，免去您计算签名的困扰。运行成功后，OpenAPI Explorer可以自动生成SDK代码示例。

<a id="授权信息"></a>

<a id="api-detail-32"></a>

## 授权信息

下表是API对应的授权信息，可以在RAM权限策略语句的`Action`元素中使用，用来给RAM用户或RAM角色授予调用此API的权限。具体说明如下：

-   操作：是指具体的权限点。
    
-   访问级别：是指每个操作的访问级别，取值为写入（Write）、读取（Read）或列出（List）。
    
-   资源类型：是指操作中支持授权的资源类型。具体说明如下：
    
    -   对于必选的资源类型，用前面加 \* 表示。
    -   对于不支持资源级授权的操作，用`全部资源`表示。
-   条件关键字：是指云产品自身定义的条件关键字。
    
-   关联操作：是指成功执行操作所需要的其他权限。操作者必须同时具备关联操作的权限，操作才能成功。
    

| 操作 | 访问级别 | 资源类型 | 条件关键字 | 关联操作 |
| --- | --- | --- | --- | --- |
| sfm:ApplyFileUploadLease | none | \*全部资源<br><br>`*` | 无 | 无 |

<a id="请求语法"></a>

<a id="api-detail-53"></a>

## 请求语法

<a id="code-block"></a>

```text
POST /{WorkspaceId}/datacenter/category/{CategoryId} HTTP/1.1
```

<a id="路径参数"></a>

<a id="api-doc-request-path-parameters"></a>

## 路径参数

<table><thead><tr><th><p><strong>名称</strong></p></th><th><p><strong>类型</strong></p></th><th><p><strong>必填</strong></p></th><th><p><strong>描述</strong></p></th><th><p><strong>示例值</strong></p></th></tr></thead><tbody><tr><td>CategoryId</td><td><p>string</p></td><td><p>是</p></td><td><div><p>上传用于构建<a href="../application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md">知识库</a>的文件时：</p><ul><li><p>该字段代表上传文件所属类目 ID，即 <strong>AddCategory</strong> 接口返回的<code>CategoryId</code>。<br>1. 打开<a href="https://bailian.console.aliyun.com/cn-beijing/rag/connector/list"><strong>数据集</strong></a>，在目标文件数据集上单击<strong>详情</strong>。<br>2. 单击目标类目的 <strong>ID</strong> 图标，再单击提示中的复制图标，复制类目 ID。此处允许传入 default，即使用系统创建的“默认类目”。</p></li></ul><div><p>如需新增数据表并上传数据，请使用阿里云百炼控制台，API 不支持。</p></div><ul><li><p>用于智能体应用<a href="https://help.aliyun.com/zh/model-studio/user-guide/file-interaction">会话交互</a>的文件时：</p></li><li><p>此处传入 default 即可，系统会自动创建或者匹配默认类目，后续会开放动态文件类目接口及控制台管理页面。</p></li></ul></div></td><td><p>cate_cdd11b1b79a74e8bbd675c356a91ee35xxxxxxxx</p></td></tr><tr><td>WorkspaceId</td><td><p>string</p></td><td><p>是</p></td><td><div><p>上传文件所属的业务空间 ID。获取方式请参见<a href="https://help.aliyun.com/zh/model-studio/use-workspace">如何使用业务空间</a>。</p></div></td><td><p>llm-3z7uw7fwz0vexxxx</p></td></tr></tbody></table>

<a id="请求参数"></a>

<a id="api-detail-36"></a>

## 请求参数

<table><thead><tr><th><p><strong>名称</strong></p></th><th><p><strong>类型</strong></p></th><th><p><strong>必填</strong></p></th><th><p><strong>描述</strong></p></th><th><p><strong>示例值</strong></p></th></tr></thead><tbody><tr><td>FileName</td><td><p>string</p></td><td><p>是</p></td><td><div><p>上传用于构建<a href="../application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md">知识库</a>的文件：</p><ul><li>该字段代表上传文件的名称，注意后缀需要带上文件格式类型，支持格式：<ul><li><p>文档（小于 150MB）：doc、docx、wps、ppt、pptx、xls、xlsx、md、txt、pdf、epub、mobi。</p></li><li><p>表格（建议 10MB 以内，10 万行以内）：xls、xlsx。</p></li><li><p>纯文本（建议不要超过 10MB）：md、txt。</p></li><li><p>图片（小于 20MB，最短边 &gt; 15px， 长边 &lt; 8192px，长宽比 &lt; 50）：png、jpg、jpeg、bmp、gif。</p></li><li><p>音频：aac、amr、flac、flv、m4a、mp3、mpeg、ogg、opus、wav、webm、wma。</p></li><li><p>视频：mp4、mkv、avi、mov、wmv。</p></li></ul></li><li><p>文件名称长度限制 4-128 个字符。其它限制请参考<a href="../application-user-guide/agent-context/knowledge-base/reference/rag-knowledge-base-specifications.md">知识库配额与限制</a>。</p></li></ul><div><p>如需新增数据表并上传数据，请使用阿里云百炼控制台，API 不支持。</p></div><div><p>上传用于智能体应用<a href="https://help.aliyun.com/zh/model-studio/user-guide/file-interaction">会话交互</a>的文件：</p><ul><li>该字段代表上传文件的名称，注意后缀需要带上文件格式类型。支持格式：<ul><li><p>文档：doc、docx、ppt、pptx、xls、xlsx、md、txt、pdf、epub、mobi。</p></li><li><p>图片：png、jpg、jpeg、bmp、gif。</p></li><li><p>音频：aac、amr、flac、flv、m4a、mp3、mpeg、ogg、opus、wav、webm、wma。</p></li><li><p>视频：mp4、mkv、avi、mov、wmv。</p></li></ul></li><li><p>文件名称长度限制 4-128 个字符。</p></li></ul></div></div></td><td><p>XXXX产品清单.pdf</p></td></tr><tr><td>Md5</td><td><p>string</p></td><td><p>是</p></td><td><div><p>上传文件的 MD5 值，服务端会验证该字段（当前暂未开启），请正确填写。</p></div></td><td><p>19657c391f6c70bcea63c154d8606bb3</p></td></tr><tr><td>SizeInBytes</td><td><p>string</p></td><td><p>是</p></td><td><div><p>上传文件的大小，单位字节，服务端会验证该字段（当前暂未开启），请正确填写。取值范围：1B-100M。</p></div></td><td><p>1000</p></td></tr><tr><td>CategoryType</td><td><p>string</p></td><td><p>否</p></td><td><div><p>类目类型，不传入该参数时，默认值为 UNSTRUCTURED。取值范围：</p><p>UNSTRUCTURED：类目，用于构建<a href="../application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md">知识库</a>场景。</p><p>SESSION_FILE：上传用于智能体应用<a href="https://help.aliyun.com/zh/model-studio/user-guide/file-interaction">会话交互</a>的文件。</p><div><p>如需新增数据表并上传数据，请使用阿里云百炼控制台，API 不支持。</p></div></div></td><td><p>UNSTRUCTURED</p></td></tr><tr><td>UseInternalEndpoint</td><td><p>boolean</p></td><td><p>否</p></td><td><div><div><p>若您使用了<a href="../model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md">阿里云百炼安全存储空间</a>，需要生成仅阿里云同地域内网可访问的租约 URL 链接时，此处可传入 true，以提高安全性。不传入该参数时，默认值为 false，即生成公网可访问的租约 URL。</p><div><p>若您未开通阿里云百炼安全存储空间，或不确定是否在使用，此处请勿传入 true（会上传失败）。</p></div></div></div></td><td><p>false</p></td></tr></tbody></table>

<a id="返回参数"></a>

<a id="api-detail-41"></a>

## 返回参数

<table><thead><tr><th><p><strong>名称</strong></p></th><th><p><strong>类型</strong></p></th><th><p><strong>描述</strong></p></th><th><p><strong>示例值</strong></p></th></tr></thead><tbody><tr><td></td><td><p>object</p></td><td><div><p>Schema of Response</p></div></td><td></td></tr><tr><td>Code</td><td><p>string</p></td><td><div><p>错误状态码。</p></div></td><td><p>DataCenter.FileTooLarge</p></td></tr><tr><td>Data</td><td><p>object</p></td><td><div><p>接口业务数据字段。</p></div></td><td></td></tr><tr><td>FileUploadLeaseId</td><td><p>string</p></td><td><div><p>租约唯一 ID，后续调用 <strong>AddFile</strong> 接口时，需要使用该参数。</p></div></td><td><p>1e6a159107384782be5e45ac4759b247.1719325231035</p></td></tr><tr><td>Param</td><td><p>object</p></td><td><div><p>用于上传文件的 HTTP 请求参数。</p></div></td><td></td></tr><tr><td>Headers</td><td><p>any</p></td><td><div><p>需要放到 Header 中的 K-V 字段，K 和 V 均为字符串。</p><div><p>返回的 Content-Type 可能为空值，后续按照空值上传即可。</p></div></div></td><td><p>&quot;X-bailian-extra&quot;:&quot;MTAwNTQyNjQ5NTE2OTE3OA==&quot;, &quot;Content-Type&quot;:&quot;application/pdf&quot;</p></td></tr><tr><td>Method</td><td><p>string</p></td><td><div><p>HTTP 调用方法，可能值为：</p><ul><li><p>PUT</p></li><li><p>POST</p></li></ul></div></td><td><p>PUT</p></td></tr><tr><td>Url</td><td><p>string</p></td><td><div><p>文件的上传 URL 地址。</p><div><p>该 URL 为预签名 URL，不支持 FormData 方式上传，需使用二进制方式上传。</p></div></div></td><td><p><a href="https://bailian-datahub-data-origin-prod.oss-cn-hangzhou.aliyuncs.com/1005426495169178/10024405/68abd1dea7b6404d8f7d7b9f7fbd332d.1716698936847.pdf?Expires=1716699536&amp;OSSAccessKeyId=YOUR_ACCESS_KEY_ID&amp;Signature=YOUR_SIGNATURE">https://bailian-datahub-data-origin-prod.oss-cn-hangzhou.aliyuncs.com/1005426495169178/10024405/68abd1dea7b6404d8f7d7b9f7fbd332d.1716698936847.pdf?Expires=1716699536&amp;OSSAccessKeyId=YOUR_ACCESS_KEY_ID&amp;Signature=YOUR_SIGNATURE</a></p></td></tr><tr><td>Type</td><td><p>string</p></td><td><div><p>文件的上传方式，可能值为：</p><ul><li><p>OSS.PreSignedURL</p></li><li><p>HTTP</p></li></ul></div></td><td><p>HTTP</p></td></tr><tr><td>Message</td><td><p>string</p></td><td><div><p>错误信息。</p></div></td><td><p>User not authorized to operate on the specified resource</p></td></tr><tr><td>RequestId</td><td><p>string</p></td><td><div><p>请求 ID。</p></div></td><td><p>778C0B3B-xxxx-5FC1-A947-36EDD13606AB</p></td></tr><tr><td>Status</td><td><p>string</p></td><td><div><p>接口返回的状态码。</p></div></td><td><p>200</p></td></tr><tr><td>Success</td><td><p>boolean</p></td><td><div><p>接口调用是否成功，可能值为：</p><ul><li><p>true：成功。</p></li><li><p>false：失败。</p></li></ul></div></td><td><p>true</p></td></tr></tbody></table>

<a id="示例"></a>

<a id="api-detail-1"></a>

## 示例

正常返回示例

`JSON`格式

<a id="code-block-2"></a>

```json
{
  "Code": "DataCenter.FileTooLarge",
  "Data": {
    "FileUploadLeaseId": "1e6a159107384782be5e45ac4759b247.1719325231035",
    "Param": {
      "Headers": "\"X-bailian-extra\":\"MTAwNTQyNjQ5NTE2OTE3OA==\",\n\"Content-Type\":\"application/pdf\"",
      "Method": "PUT",
      "Url": "https://bailian-datahub-data-origin-prod.oss-cn-hangzhou.aliyuncs.com/1005426495169178/10024405/68abd1dea7b6404d8f7d7b9f7fbd332d.1716698936847.pdf?Expires=1716699536&OSSAccessKeyId=YOUR_ACCESS_KEY_ID&Signature=YOUR_SIGNATURE"
    },
    "Type": "HTTP"
  },
  "Message": "User not authorized to operate on the specified resource",
  "RequestId": "778C0B3B-xxxx-5FC1-A947-36EDD13606AB",
  "Status": "200",
  "Success": true
}
```

<a id="错误码"></a>

<a id="h2-url-6"></a>

## 错误码

访问[错误中心](https://api.aliyun.com/document/bailian/2023-12-29/errorCode)查看更多错误码。

<a id="变更历史"></a>

<a id="workbench-doc-change-demo"></a>

## 变更历史

更多信息，参考[变更详情](https://api.aliyun.com/document/bailian/2023-12-29/ApplyFileUploadLease#workbench-doc-change-demo)。

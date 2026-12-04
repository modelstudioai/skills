---
source_url: https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listchunks
---

# ListChunks - 查询索引下的分片列表

查看文本切片列表及信息。

<a id="接口说明"></a>

<a id="api-detail-51"></a>

## 接口说明

-   对于文档搜索或音视频搜索类知识库，本接口可查询指定文件的所有切片内容；而对于数据查询或图片问答类知识库，则可获取全部文本切片的信息。
-   RAM 用户（子账号）需要首先获取阿里云百炼的 API 权限（需要AliyunBailianDataFullAccess，已包括 sfm:ChunkList 权限点），并加入一个业务空间后，方可调用本接口。阿里云账号（主账号）可直接调用无须授权。建议您通过最新版阿里云百炼 SDK来调用本接口。
-   调用本接口前，请确保您的知识库已经创建完成且未被删除（即知识库 IDIndexId有效）。
-   本接口具有幂等性。

**限流说明：** 本接口频繁调用会被限流，频率请勿超过 10 次/秒。如遇限流，请稍后重试。

<a id="调试"></a>

<a id="api-detail-23"></a>

## 调试

您可以在OpenAPI Explorer中直接运行该接口，免去您计算签名的困扰。运行成功后，OpenAPI Explorer可以自动生成SDK代码示例。

[调试](https://api.aliyun.com/api/bailian/2023-12-29/ListChunks)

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
    

<table><thead><tr><th>操作</th><th>访问级别</th><th>资源类型</th><th>条件关键字</th><th>关联操作</th></tr></thead><tbody><tr><td>sfm:ChunkList</td><td>list</td><td><div><div>*全部资源</div><div><code>*</code></div></div></td><td><ul>无</ul></td><td>无</td></tr></tbody></table>

<a id="请求语法"></a>

<a id="api-detail-53"></a>

## 请求语法

<a id="code-block"></a>

```text
POST /{WorkspaceId}/index/list_chunks HTTP/1.1
```

<a id="请求参数"></a>

<a id="api-detail-36"></a>

## 请求参数

<table><thead><tr><th>名称</th><th>类型</th><th>必填</th><th>描述</th><th>示例值</th></tr></thead><tbody><tr><td>WorkspaceId</td><td>string</td><td>是</td><td><div><p>知识库所属的业务空间 ID。获取方式请参见<a href="https://help.aliyun.com/zh/model-studio/use-workspace">如何使用业务空间</a>。</p></div></td><td>llm-3z7uw7fwz0vxxxx</td></tr><tr><td>body</td><td>object</td><td>否</td><td><div><p>请求参数的主体信息。</p></div></td><td></td></tr><tr><td>Fields</td><td>array</td><td>否</td><td><div><p>Fields 是一个字段名数组，用于对本接口返回的 Metadata 字段中的非私有 Field（以_下划线为前缀）进行过滤。默认 Fields 为空时，Metadata 字段中的所有非私有的 Field 都会返回。若您希望返回的 Metadata 字段只包含指定的非私有 Field，比如只包含 title，则此处传入 title 即可。</p><p>默认值为空。</p></div></td><td></td></tr><tr><td></td><td>string</td><td>否</td><td><div><p>字段名。</p></div></td><td>name</td></tr><tr><td>Filed</td><td>string</td><td>否</td><td><div><p>本字段为阿里云百炼旧版 SDK 中的文件 ID 字段。具体用法和默认值与<code>FileId</code>字段完全一致。如果您使用的阿里云百炼 SDK 是以下版本（或更新版本），推荐改用 <code>FileId</code> 字段指定文件 ID。如果您使用的是 SWIFT 语言的阿里云百炼 SDK，请继续使用本字段。</p><ul><li>Java（异步）：1.0.18</li><li>Java：1.10.2</li><li>TypeScript：1.10.2</li><li>Go：1.10.2</li><li>PHP：1.10.2</li><li>Python：1.10.2</li><li>C#：1.10.2</li><li>C++：1.10.17</li></ul><div><div><strong>说明</strong> <strong>如何查看阿里云百炼 SDK 版本</strong>：访问<a href="https://api.aliyun.com/api-tools/sdk/bailian?version=2023-12-29">阿里云百炼 SDK 中心</a>，单击左侧导航栏中的“<strong>安装</strong>”，API 版本选择“<strong>2023-12-29</strong>”，然后选择您的开发语言，再单击“<strong>历史版本</strong>”即可查看。</div></div></div></td><td>file_5f03dfea56da4050ab68d61871fc4cb3_xxxxxxxx</td></tr><tr><td>FileId</td><td>string</td><td>否</td><td><div><p>文件 ID，即 <strong>AddFile</strong> 接口返回的<code>FileId</code>。数据查询/图片问答类知识库不用传入此字段；文档搜索类知识库必须传入此字段。<br>1. 打开<a href="https://bailian.console.aliyun.com/cn-beijing/rag/connector/list"><strong>数据集</strong></a>，在目标文件数据集上单击<strong>详情</strong>。<br>2. 单击目标文件的 <strong>ID</strong> 图标，再单击提示中的复制图标，复制文件 ID。可以通过文件 ID 筛选返回的切片。默认值为空。</p></div></td><td>file_5f03dfea56da4050ab68d61871fc4cb3_xxxxxxxx</td></tr><tr><td>IndexId</td><td>string</td><td>是</td><td><div><p>知识库 ID，即 <strong>CreateIndex</strong> 接口返回的<code>Data.Id</code>。</p></div></td><td>otoru9xxxx</td></tr><tr><td>PageNum</td><td>integer</td><td>否</td><td><div><p>指定要查询的页码。起始值为 1，默认值为 1。</p></div></td><td>1</td></tr><tr><td>PageSize</td><td>integer</td><td>否</td><td><div><p>指定分页查询时每页展示的文本切片数量。最大为 100。默认值为 10。</p></div></td><td>10</td></tr></tbody></table>

<a id="返回参数"></a>

<a id="api-detail-41"></a>

## 返回参数

<table><thead><tr><th>名称</th><th>类型</th><th>描述</th><th>示例值</th></tr></thead><tbody><tr><td></td><td>object</td><td></td><td></td></tr><tr><td>Code</td><td>string</td><td><div><p>错误状态码。</p></div></td><td>Index.InvalidParameter</td></tr><tr><td>Data</td><td>object</td><td><div><p>接口返回的业务字段。</p></div></td><td></td></tr><tr><td>Nodes</td><td>array&lt;object&gt;</td><td><div><p>文本切片列表。</p></div></td><td></td></tr><tr><td>nodes</td><td>object</td><td><div><p>文本切片对象。</p></div></td><td></td></tr><tr><td>Metadata</td><td>any</td><td><div><p>文本切片的元数据 Map。</p><div><div><strong>说明</strong> 文档搜索类知识库的元数据 Map 中<code>file_path</code>字段无意义，请勿在业务代码中使用。</div></div><div><div><strong>说明</strong> 检索文档搜索类知识库时，若切片包含图片，将通过元数据 Map 中<code>image_url</code>字段透出，并附有过期时间。</div></div></div></td><td>{ &quot;file_path&quot;: &quot;https://bailian-***&quot;, &quot;parent&quot;: &quot;阿里云百炼是一站式的大模型开发及应用构建平台。不论是开发者还是业务人员，都能深入参与大模型应用的设计和构建。您可以通过简单的界面操作，在 5分钟内开发出一款大模型应用，或在几小时内训练出一个专属模型，从而将更多精力专注于应用创新。&quot;, &quot;is_displayed_chunk_content&quot;: &quot;true&quot;, &quot;image_url&quot;: [], &quot;nid&quot;: &quot;83***&quot;, &quot;source&quot;: &quot;0&quot;, &quot;_score&quot;: 0, &quot;title&quot;: &quot;&quot;, &quot;doc_id&quot;: &quot;file_24e***&quot;, &quot;content&quot;: &quot;阿里云百炼是一站式的大模型开发及应用构建平台。不论是开发者还是业务人员，都能深入参与大模型应用的设计和构建。您可以通过简单的界面操作，在 5分钟内开发出一款大模型应用，或在几小时内训练出一个专属模型，从而将更多精力专注于应用创新。&quot;, &quot;_rc_score&quot;: 0, &quot;workspace_id&quot;: &quot;llm-zna***&quot;, &quot;hier_title&quot;: &quot;&quot;, &quot;doc_name&quot;: &quot;什么是阿里云百炼&quot;, &quot;pipeline_id&quot;: &quot;j6b***&quot;, &quot;_id&quot;: &quot;llm-zna5***&quot; }</td></tr><tr><td>Score</td><td>double</td><td><div><p>文本切片的相似度得分。</p></div></td><td>0</td></tr><tr><td>Text</td><td>string</td><td><div><p>文本切片内容。</p></div></td><td>阿里云百炼是一站式的大模型开发及应用构建平台。不论是开发者还是业务人员，都能深入参与大模型应用的设计和构建。您可以通过简单的界面操作，在 5分钟内开发出一款大模型应用，或在几小时内训练出一个专属模型，从而将更多精力专注于应用创新。</td></tr><tr><td>Total</td><td>long</td><td><div><p>返回结果的总条数。</p></div></td><td>1</td></tr><tr><td>Message</td><td>string</td><td><div><p>错误信息。</p></div></td><td>Required parameter(%s) missing or invalid, please check the request parameters.</td></tr><tr><td>RequestId</td><td>string</td><td><div><p>请求 ID。</p></div></td><td>8F97A63B-xxxx-527F-9D6E-467B6A7E8CF1</td></tr><tr><td>Status</td><td>string</td><td><div><p>接口返回的状态码。</p></div></td><td>200</td></tr><tr><td>Success</td><td>boolean</td><td><div><p>接口调用是否成功，可能值：</p><ul><li>true：成功。</li><li>false：失败。</li></ul></div></td><td>true</td></tr></tbody></table>

<a id="示例"></a>

<a id="api-detail-1"></a>

## 示例

正常返回示例

`JSON`格式

<a id="code-block-2"></a>

```text
{
  "Code": "Index.InvalidParameter",
  "Data": {
    "Nodes": [
      {
        "Metadata": {
          "file_path": "https://bailian-***",
          "parent": "阿里云百炼是一站式的大模型开发及应用构建平台。不论是开发者还是业务人员，都能深入参与大模型应用的设计和构建。您可以通过简单的界面操作，在 5分钟内开发出一款大模型应用，或在几小时内训练出一个专属模型，从而将更多精力专注于应用创新。",
          "is_displayed_chunk_content": true,
          "image_url": [],
          "nid": "83***",
          "source": 0,
          "_score": 0,
          "title": "",
          "doc_id": "file_24e***",
          "content": "阿里云百炼是一站式的大模型开发及应用构建平台。不论是开发者还是业务人员，都能深入参与大模型应用的设计和构建。您可以通过简单的界面操作，在 5分钟内开发出一款大模型应用，或在几小时内训练出一个专属模型，从而将更多精力专注于应用创新。",
          "_rc_score": 0,
          "workspace_id": "llm-zna***",
          "hier_title": "",
          "doc_name": "什么是阿里云百炼",
          "pipeline_id": "j6b***",
          "_id": "llm-zna5***"
        },
        "Score": 0,
        "Text": "阿里云百炼是一站式的大模型开发及应用构建平台。不论是开发者还是业务人员，都能深入参与大模型应用的设计和构建。您可以通过简单的界面操作，在 5分钟内开发出一款大模型应用，或在几小时内训练出一个专属模型，从而将更多精力专注于应用创新。"
      }
    ],
    "Total": 1
  },
  "Message": "Required parameter(%s) missing or invalid, please check the request parameters.",
  "RequestId": "8F97A63B-xxxx-527F-9D6E-467B6A7E8CF1",
  "Status": 200,
  "Success": true
}
```

<a id="错误码"></a>

<a id="h2-url-6"></a>

## 错误码

访问[错误中心](https://api.aliyun.com/document/bailian/2023-12-29/errorCode)查看更多错误码。

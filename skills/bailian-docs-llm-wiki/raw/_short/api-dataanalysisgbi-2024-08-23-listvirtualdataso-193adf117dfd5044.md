---
source_url: https://help.aliyun.com/zh/model-studio/api-dataanalysisgbi-2024-08-23-listvirtualdatasourceinstance
---

# ListVirtualDatasourceInstance - 虚拟数据源实例列表

获取当前业务空间下的数据源实例列表。

<a id="调试"></a>

<a id="api-detail-23"></a>

## 调试

您可以在OpenAPI Explorer中直接运行该接口，免去您计算签名的困扰。运行成功后，OpenAPI Explorer可以自动生成SDK代码示例。

[调试](https://api.aliyun.com/api/DataAnalysisGBI/2024-08-23/ListVirtualDatasourceInstance)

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
    

<table><thead><tr><th>操作</th><th>访问级别</th><th>资源类型</th><th>条件关键字</th><th>关联操作</th></tr></thead><tbody><tr><td>dataanalysisgbi:ListVirtualDatasourceInstance</td><td>none</td><td><div><div>*全部资源</div><div><code>*</code></div></div></td><td><ul>无</ul></td><td>无</td></tr></tbody></table>

<a id="请求语法"></a>

<a id="api-detail-53"></a>

## 请求语法

<a id="code-block"></a>

```text
POST /gbi/virtualDatasource/listVirtualDatasourceInstance HTTP/1.1
```

<a id="请求参数"></a>

<a id="api-detail-36"></a>

## 请求参数

<table><thead><tr><th>名称</th><th>类型</th><th>必填</th><th>描述</th><th>示例值</th></tr></thead><tbody><tr><td>workspaceId</td><td>string</td><td>是</td><td><div><p>当前请求所使用的阿里云百炼业务空间 id</p></div></td><td>llm-2v3934xtp49esw64</td></tr><tr><td>body</td><td>object</td><td>否</td><td><div><p>请求体参数</p></div></td><td></td></tr><tr><td>nextToken</td><td>string</td><td>否</td><td><div><p>分页游标。</p><ul><li><p>如果是首次调用，该参数不传。</p></li><li><p>如果是非首次调用，该参数传上传调用时返回的 nextToken。</p></li></ul></div></td><td>e8Z0nRyY51ZQmYljqGNK</td></tr><tr><td>maxResults</td><td>integer</td><td>否</td><td><div><p>每页最大条目数</p></div></td><td>100</td></tr></tbody></table>

<a id="返回参数"></a>

<a id="api-detail-41"></a>

## 返回参数

| 名称 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
|  | object | Result |  |
| data | any | 数据列表。 | { "data": \[ { "gmtModified": 1732708238000, "vdbId": "vdb-0380ee25-2f49-4ee1-8de4-419a16da5904", "name": "测试创建虚拟数据源实例", "description": "通过sdk创建的虚拟数据源实例", "id": 9, "gmtCreate": 1732708238000, "workspaceId": "10021406" } \], "nextToken": "jN4HsrkljlksnWgb8u5mWQ\\u003d\\u003d", "totalCount": 0 } |
| errorMsg | string | 错误描述信息。 | NoAuth |
| code | string | 错误码 | NoAuth |
| success | boolean | 调用是否成功。 true，表示成功； false，表示失败。 | true |
| requestId | string | 请求 id，每次请求都是唯一值，便于后续排查问题 | 45390C6D-016D-5030-BF65-031ED1F65003 |

<a id="示例"></a>

<a id="api-detail-1"></a>

## 示例

正常返回示例

`JSON`格式

<a id="code-block-2"></a>

```text
{
  "data": {
    "data": [
      {
        "gmtModified": 1732708238000,
        "vdbId": "vdb-0380ee25-2f49-4ee1-8de4-419a16da5904",
        "name": "测试创建虚拟数据源实例",
        "description": "通过sdk创建的虚拟数据源实例",
        "id": 9,
        "gmtCreate": 1732708238000,
        "workspaceId": 10021406
      }
    ],
    "nextToken": "jN4HsrkljlksnWgb8u5mWQ==",
    "totalCount": 0
  },
  "errorMsg": "NoAuth",
  "code": "NoAuth",
  "success": true,
  "requestId": "45390C6D-016D-5030-BF65-031ED1F65003"
}
```

<a id="错误码"></a>

<a id="h2-url-6"></a>

## 错误码

| HTTP status code | 错误码 | 错误信息 | 描述 |
| --- | --- | --- | --- |
| 401 | NoAuth | Bad Request: Workspace.Illegal.Auth. | 当前所使用的账号无所指定业务空间的权限 |
| 401 | Internal.Error | Bad Request: Internal Error. | 内部错误，请联系客服人员排查 |

访问[错误中心](https://api.aliyun.com/document/DataAnalysisGBI/2024-08-23/errorCode)查看更多错误码。

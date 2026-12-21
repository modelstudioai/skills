---
source_url: https://help.aliyun.com/zh/model-studio/rag/sdk-chunks
---

# 查询、编辑和删除切片

用阿里云 OpenAPI SDK 查询、编辑和删除切片。

要查看文档如何切分，只需执行[查询切片列表](#i5k0m7n29u6ys)。文档搜索类知识库需要知识库 ID 和 `AddFile` 返回的 `FileId`。

<a id="完整示例"></a>

<a id="example-chunks"></a>

## 完整示例

运行前，先[安装 SDK 并配置 AccessKey 和业务空间](rag-knowledge-base-openapi-sdk-9fd2b17f7fd77878.md#71fcfbd434agq)。

先设置测试库的 `INDEX_ID` 和文件的 `FILE_ID`。程序默认只读，列出第一页的切片（最多 10 条），从每条切片的 `metadata` 中读取 `_id` 和 `doc_id`。确认返回的内容属于测试文件后，再选择一个操作。

| 本次运行的 `CHUNK_ACTION` | 操作 |
| --- | --- |
| 不设置 | 只查询 |
| `update-first` | 修改本页第一条切片的内容并允许检索 |
| `delete-last` | 删除本页最后一条切片 |

仅在可丢弃的测试库中使用写操作。每次运行都会重新查询，排序可能变化。只有一条时，两个选项指向同一条。请只为本次进程设置变量，例如 `CHUNK_ACTION=update-first python3 chunks.py`。要操作指定切片，请按下方[编辑](#u3w8y5z07g4ke)或[删除](#i3k8m5n07u4ys)步骤传入目标 ID。

完整程序只打印切片 ID 和文档 ID。要核对正文，先[查询切片列表](#i5k0m7n29u6ys)，按 `Data.Nodes[].Text` 找到目标切片，再用同一条记录的 `Metadata._id` 和 `Metadata.doc_id` 运行分步示例。

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
# 示例代码仅供参考，请勿在生产环境中直接使用
import os
from alibabacloud_bailian20231229.client import Client as bailian20231229Client
from alibabacloud_bailian20231229 import models as bailian_models
from alibabacloud_tea_openapi.models import Config
from alibabacloud_tea_util.models import RuntimeOptions

def create_client():
    config = Config(
        access_key_id=os.environ.get("ALIBABA_CLOUD_ACCESS_KEY_ID"),
        access_key_secret=os.environ.get("ALIBABA_CLOUD_ACCESS_KEY_SECRET"),
        endpoint="bailian.cn-beijing.aliyuncs.com"
    )
    return bailian20231229Client(config)

def list_chunks(client, workspace_id, index_id, file_id, page_num=1, page_size=10):
    """列出切片"""
    request = bailian_models.ListChunksRequest(
        index_id=index_id,
        file_id=file_id,
        page_num=page_num,
        page_size=page_size,
    )
    runtime = RuntimeOptions()
    response = client.list_chunks_with_options(workspace_id, request, {}, runtime)
    return response.body

def update_chunk(client, workspace_id, pipeline_id, data_id, chunk_id, content, title=None):
    """更新切片内容"""
    request = bailian_models.UpdateChunkRequest(
        pipeline_id=pipeline_id,
        data_id=data_id,
        chunk_id=chunk_id,
        is_displayed_chunk_content=True,
        content=content,
    )
    if title is not None:
        request.title = title
    runtime = RuntimeOptions()
    response = client.update_chunk_with_options(workspace_id, request, {}, runtime)
    return response.body

def delete_chunk(client, workspace_id, pipeline_id, chunk_ids):
    """删除切片"""
    request = bailian_models.DeleteChunkRequest(
        pipeline_id=pipeline_id,
        chunk_ids=chunk_ids,
    )
    runtime = RuntimeOptions()
    response = client.delete_chunk_with_options(workspace_id, request, {}, runtime)
    return response.body

def main():
    workspace_id = os.environ.get("WORKSPACE_ID")
    index_id = os.environ["INDEX_ID"]
    file_id = os.environ["FILE_ID"]  # 文档搜索类知识库必传 AddFile 返回的 FileId。
    pipeline_id = index_id

    client = create_client()

    # 列出切片
    result = list_chunks(client, workspace_id, index_id, file_id)
    print(f"Total chunks: {result.data.total}")
    nodes = result.data.nodes or []
    for i, node in enumerate(nodes):
        meta = node.metadata or {}
        chunk_id = meta.get("_id", "")
        doc_id = meta.get("doc_id", "")
        print(f"  [{i}] chunk_id={chunk_id}, doc_id={doc_id}")

    if not nodes:
        print("No chunks found.")
        return

    action = os.getenv("CHUNK_ACTION")
    if action == "update-first":
        # 更新切片
        target = nodes[0]
        target_meta = target.metadata or {}
        target_chunk_id = target_meta.get("_id")
        target_data_id = target_meta.get("doc_id")
        if not target_chunk_id or not target_data_id:
            raise ValueError("Missing chunk metadata")
        update_result = update_chunk(
            client, workspace_id, pipeline_id,
            data_id=target_data_id,
            chunk_id=target_chunk_id,
            content="更新后的示例文本切片内容",
        )
        print(f"Update success: {update_result.success}")
    elif action == "delete-last":
        # 删除切片
        last_chunk_id = (nodes[-1].metadata or {}).get("_id")
        if not last_chunk_id:
            raise ValueError("Missing chunk ID")
        delete_result = delete_chunk(
            client, workspace_id, pipeline_id,
            chunk_ids=[last_chunk_id],
        )
        print(f"Delete success: {delete_result.success}")


if __name__ == "__main__":
    main()
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
// 示例代码仅供参考，请勿在生产环境中直接使用
package com.example;

import com.aliyun.bailian20231229.Client;
import com.aliyun.bailian20231229.models.*;
import com.aliyun.teaopenapi.models.Config;
import com.aliyun.teautil.models.RuntimeOptions;

import java.util.Arrays;
import java.util.List;
import java.util.Map;

public class ChunkManagement {

    public static Client createClient() throws Exception {
        Config config = new Config()
                .setAccessKeyId(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_ID"))
                .setAccessKeySecret(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET"))
                .setEndpoint("bailian.cn-beijing.aliyuncs.com");
        return new Client(config);
    }

    /**
     * 列出切片
     */
    public static ListChunksResponse listChunks(Client client, String workspaceId,
                                                 String indexId, String fileId, Integer pageNum, Integer pageSize) throws Exception {
        ListChunksRequest request = new ListChunksRequest()
                .setIndexId(indexId)
                .setFileId(fileId)
                .setPageNum(pageNum)
                .setPageSize(pageSize);
        RuntimeOptions runtime = new RuntimeOptions();
        return client.listChunksWithOptions(workspaceId, request, new java.util.HashMap<>(), runtime);
    }

    /**
     * 更新切片
     */
    public static UpdateChunkResponse updateChunk(Client client, String workspaceId,
                                                   String pipelineId, String dataId,
                                                   String chunkId, String content) throws Exception {
        UpdateChunkRequest request = new UpdateChunkRequest()
                .setPipelineId(pipelineId)
                .setDataId(dataId)
                .setChunkId(chunkId)
                .setIsDisplayedChunkContent(true)
                .setContent(content);
        RuntimeOptions runtime = new RuntimeOptions();
        return client.updateChunkWithOptions(workspaceId, request, new java.util.HashMap<>(), runtime);
    }

    /**
     * 删除切片
     */
    public static DeleteChunkResponse deleteChunk(Client client, String workspaceId,
                                                   String pipelineId, List<String> chunkIds) throws Exception {
        DeleteChunkRequest request = new DeleteChunkRequest()
                .setPipelineId(pipelineId)
                .setChunkIds(chunkIds);
        RuntimeOptions runtime = new RuntimeOptions();
        return client.deleteChunkWithOptions(workspaceId, request, new java.util.HashMap<>(), runtime);
    }

    @SuppressWarnings("unchecked")
    public static void main(String[] args) throws Exception {
        String workspaceId = System.getenv("WORKSPACE_ID");
        String indexId = System.getenv("INDEX_ID");
        String fileId = System.getenv("FILE_ID"); // 文档搜索类知识库必传 AddFile 返回的 FileId。
        String pipelineId = indexId;

        Client client = createClient();

        // 列出切片
        ListChunksResponse listResp = listChunks(client, workspaceId, indexId, fileId, 1, 10);
        ListChunksResponseBody body = listResp.getBody();
        ListChunksResponseBody.ListChunksResponseBodyData data = body.getData();
        System.out.println("Total chunks: " + data.getTotal());

        List<ListChunksResponseBody.ListChunksResponseBodyDataNodes> nodes = data.getNodes();
        if (nodes == null || nodes.isEmpty()) {
            System.out.println("No chunks found.");
            return;
        }

        for (int i = 0; i < nodes.size(); i++) {
            ListChunksResponseBody.ListChunksResponseBodyDataNodes node = nodes.get(i);
            Map<String, Object> metadata = (Map<String, Object>) node.getMetadata();
            String chunkId = metadata != null ? String.valueOf(metadata.get("_id")) : "";
            String docId = metadata != null ? String.valueOf(metadata.get("doc_id")) : "";
            System.out.printf("  [%d] chunk_id=%s, doc_id=%s%n", i, chunkId, docId);
        }

        String action = System.getenv("CHUNK_ACTION");
        if ("update-first".equals(action)) {
            // 更新切片
            ListChunksResponseBody.ListChunksResponseBodyDataNodes target = nodes.get(0);
            Map<String, Object> targetMeta = (Map<String, Object>) target.getMetadata();
            String targetChunkId = (String) targetMeta.get("_id");
            String targetDataId = (String) targetMeta.get("doc_id");
            if (targetChunkId == null || targetChunkId.isEmpty() || targetDataId == null || targetDataId.isEmpty())
                throw new IllegalStateException("Missing chunk metadata");

            UpdateChunkResponse updateResp = updateChunk(client, workspaceId, pipelineId,
                    targetDataId, targetChunkId, "更新后的示例文本切片内容");
            System.out.println("Update success: " + updateResp.getBody().getSuccess());
        } else if ("delete-last".equals(action)) {
            // 删除切片
            ListChunksResponseBody.ListChunksResponseBodyDataNodes lastNode = nodes.get(nodes.size() - 1);
            Map<String, Object> lastMeta = (Map<String, Object>) lastNode.getMetadata();
            String lastChunkId = (String) lastMeta.get("_id");
            if (lastChunkId == null || lastChunkId.isEmpty()) throw new IllegalStateException("Missing chunk ID");

            DeleteChunkResponse deleteResp = deleteChunk(client, workspaceId, pipelineId,
                    Arrays.asList(lastChunkId));
            System.out.println("Delete success: " + deleteResp.getBody().getSuccess());
        }
    }
}
```

<a id="fig-code-group-php-tab"></a>

PHP

<a id="code-code-group-php"></a>

```php
<?php
// 示例代码仅供参考，请勿在生产环境中直接使用
require_once __DIR__ . '/vendor/autoload.php';

use AlibabaCloud\SDK\Bailian\V20231229\Bailian;
use AlibabaCloud\SDK\Bailian\V20231229\Models\ListChunksRequest;
use AlibabaCloud\SDK\Bailian\V20231229\Models\UpdateChunkRequest;
use AlibabaCloud\SDK\Bailian\V20231229\Models\DeleteChunkRequest;
use Darabonba\OpenApi\Models\Config;
use AlibabaCloud\Dara\Models\RuntimeOptions;

$accessKeyId = getenv('ALIBABA_CLOUD_ACCESS_KEY_ID');
$accessKeySecret = getenv('ALIBABA_CLOUD_ACCESS_KEY_SECRET');
$workspaceId = getenv('WORKSPACE_ID');
$indexId = getenv('INDEX_ID');
$fileId = getenv('FILE_ID'); // 文档搜索类知识库必传 AddFile 返回的 FileId。

// 初始化客户端
$config = new Config([
    'accessKeyId' => $accessKeyId,
    'accessKeySecret' => $accessKeySecret,
    'endpoint' => 'bailian.cn-beijing.aliyuncs.com'
]);
$client = new Bailian($config);
$runtime = new RuntimeOptions([]);
$headers = [];

// 列出切片
$request = new ListChunksRequest([
    'indexId' => $indexId,
    'fileId' => $fileId,
    'pageNum' => 1,
    'pageSize' => 10
]);
$response = $client->listChunksWithOptions($workspaceId, $request, $headers, $runtime);
$body = $response->body;
echo "Total: " . $body->data->total . "\n";

if ($body->data->nodes && count($body->data->nodes) > 0) {
    foreach ($body->data->nodes as $i => $node) {
        $metadata = (array) $node->metadata;
        printf("  [%d] chunk_id=%s, doc_id=%s\n", $i, $metadata['_id'] ?? '', $metadata['doc_id'] ?? '');
    }

    $action = getenv("CHUNK_ACTION");
    if ($action === "update-first") {
        $first = (array) $body->data->nodes[0]->metadata;
        $docId = $first['doc_id'] ?? '';
        $chunkFullId = $first['_id'] ?? '';
        if (!$docId || !$chunkFullId) throw new \RuntimeException("Missing chunk metadata");
        // 更新切片
        $updateReq = new UpdateChunkRequest([
            'pipelineId' => $indexId,
            'dataId' => $docId,
            'chunkId' => $chunkFullId,
            'isDisplayedChunkContent' => true,
            'content' => '更新后的示例文本切片内容'
        ]);
        $updateResp = $client->updateChunkWithOptions($workspaceId, $updateReq, $headers, $runtime);
        echo "Update success: " . ($updateResp->body->success ? 'true' : 'false') . "\n";
    } elseif ($action === "delete-last") {
        // 删除切片
        $lastNode = $body->data->nodes[count($body->data->nodes) - 1];
        $lastId = ((array) $lastNode->metadata)['_id'] ?? '';
        if (!$lastId) throw new \RuntimeException('Missing chunk ID');
        $delReq = new DeleteChunkRequest([
            'pipelineId' => $indexId,
            'chunkIds' => [$lastId]
        ]);
        $delResp = $client->deleteChunkWithOptions($workspaceId, $delReq, $headers, $runtime);
        echo "Delete success: " . ($delResp->body->success ? 'true' : 'false') . "\n";
    }
}
```

<a id="fig-code-group-node-js-tab"></a>

Node.js

<a id="code-code-group-node-js"></a>

```javascript
// 示例代码仅供参考，请勿在生产环境中直接使用
const bailian20231229 = require('@alicloud/bailian20231229');
const OpenApi = require('@alicloud/openapi-client');
const Util = require('@alicloud/tea-util');

const WORKSPACE_ID = process.env.WORKSPACE_ID;
const INDEX_ID = process.env.INDEX_ID;
const FILE_ID = process.env.FILE_ID; // 文档搜索类知识库必传 AddFile 返回的 FileId。

function createClient() {
    const config = new OpenApi.Config({
        accessKeyId: process.env.ALIBABA_CLOUD_ACCESS_KEY_ID,
        accessKeySecret: process.env.ALIBABA_CLOUD_ACCESS_KEY_SECRET,
        endpoint: 'bailian.cn-beijing.aliyuncs.com'
    });
    return new bailian20231229.default(config);
}

async function listChunks(client, fileId) {
    const request = new bailian20231229.ListChunksRequest({
        indexId: INDEX_ID,
        fileId,
        pageNum: 1,
        pageSize: 10
    });
    const runtime = new Util.RuntimeOptions({});
    const response = await client.listChunksWithOptions(WORKSPACE_ID, request, {}, runtime);
    return response.body;
}

async function updateChunk(client, chunkId, dataId, content) {
    const request = new bailian20231229.UpdateChunkRequest({
        pipelineId: INDEX_ID,
        dataId: dataId,
        chunkId: chunkId,
        isDisplayedChunkContent: true,
        content: content
    });
    const runtime = new Util.RuntimeOptions({});
    const response = await client.updateChunkWithOptions(WORKSPACE_ID, request, {}, runtime);
    return response.body;
}

async function deleteChunk(client, chunkId) {
    const request = new bailian20231229.DeleteChunkRequest({
        pipelineId: INDEX_ID,
        chunkIds: [chunkId]
    });
    const runtime = new Util.RuntimeOptions({});
    const response = await client.deleteChunkWithOptions(WORKSPACE_ID, request, {}, runtime);
    return response.body;
}

async function main() {
    const client = createClient();

    // 列出切片
    const listBody = await listChunks(client, FILE_ID);
    console.log('Total:', listBody.data?.total);
    const nodes = listBody.data?.nodes || [];

    if (nodes.length === 0) {
        console.log('No chunks found.');
        return;
    }

    for (let i = 0; i < nodes.length; i++) {
        const metadata = nodes[i].metadata || {};
        console.log(`  [${i}] chunk_id=${metadata._id}, doc_id=${metadata.doc_id}`);
    }

    const action = process.env.CHUNK_ACTION;
    if (action === "update-first") {
        // 更新切片
        const firstMeta = nodes[0].metadata || {};
        if (!firstMeta._id || !firstMeta.doc_id) throw new Error("Missing chunk metadata");
        const updateResult = await updateChunk(client, firstMeta._id, firstMeta.doc_id, '更新后的示例文本切片内容');
        console.log('Update success:', updateResult.success);
    } else if (action === "delete-last") {
        // 删除切片
        const lastMeta = nodes[nodes.length - 1].metadata || {};
        if (!lastMeta._id) throw new Error("Missing chunk ID");
        const deleteResult = await deleteChunk(client, lastMeta._id);
        console.log('Delete success:', deleteResult.success);
    }
}

main().catch(err => {
    console.error('Error:', err.message);
    process.exit(1);
});
```

<a id="fig-code-group-c-tab"></a>

C#

<a id="code-code-group-c"></a>

```csharp
// 示例代码仅供参考，请勿在生产环境中直接使用
using System;
using System.Collections.Generic;
using AlibabaCloud.SDK.Bailian20231229;
using AlibabaCloud.SDK.Bailian20231229.Models;
using AlibabaCloud.OpenApiClient.Models;
using AlibabaCloud.TeaUtil.Models;

class Program
{
    static Client CreateClient()
    {
        var config = new Config
        {
            AccessKeyId = Environment.GetEnvironmentVariable("ALIBABA_CLOUD_ACCESS_KEY_ID"),
            AccessKeySecret = Environment.GetEnvironmentVariable("ALIBABA_CLOUD_ACCESS_KEY_SECRET"),
            Endpoint = "bailian.cn-beijing.aliyuncs.com"
        };
        return new Client(config);
    }

    static void Main(string[] args)
    {
        var client = CreateClient();
        var workspaceId = Environment.GetEnvironmentVariable("WORKSPACE_ID");
        var indexId = Environment.GetEnvironmentVariable("INDEX_ID");
        var fileId = Environment.GetEnvironmentVariable("FILE_ID"); // 文档搜索类知识库必传 AddFile 返回的 FileId。
        var headers = new Dictionary<string, string>();
        var runtime = new RuntimeOptions();

        // 列出切片
        var listReq = new ListChunksRequest
        {
            IndexId = indexId,
            FileId = fileId,
            PageNum = 1,
            PageSize = 10
        };
        var listResp = client.ListChunksWithOptions(workspaceId, listReq, headers, runtime);
        Console.WriteLine($"Total: {listResp.Body.Data?.Total}");

        if (listResp.Body.Data?.Nodes == null || listResp.Body.Data.Nodes.Count == 0)
        {
            Console.WriteLine("No chunks found.");
            return;
        }

        for (int i = 0; i < listResp.Body.Data.Nodes.Count; i++)
        {
            var node = listResp.Body.Data.Nodes[i];
            var metadata = Newtonsoft.Json.Linq.JObject.FromObject(node.Metadata ?? new object());
            var chunkId = (string)metadata["_id"];
            var docId = (string)metadata["doc_id"];
            Console.WriteLine($"  [{i}] chunk_id={chunkId}, doc_id={docId}");
        }

        var action = Environment.GetEnvironmentVariable("CHUNK_ACTION");
        if (action == "update-first")
        {
            // 更新切片
            var firstNode = listResp.Body.Data.Nodes[0];
            var firstMeta = Newtonsoft.Json.Linq.JObject.FromObject(firstNode.Metadata ?? new object());
            var targetChunkId = firstMeta?["_id"]?.ToString() ?? "";
            var targetDataId = firstMeta?["doc_id"]?.ToString() ?? "";

            if (targetChunkId == "" || targetDataId == "") throw new Exception("Missing chunk metadata");
            var updateReq = new UpdateChunkRequest
            {
                PipelineId = indexId,
                DataId = targetDataId,
                ChunkId = targetChunkId,
                IsDisplayedChunkContent = true,
                Content = "更新后的示例文本切片内容"
            };
            var updateResp = client.UpdateChunkWithOptions(workspaceId, updateReq, headers, runtime);
            Console.WriteLine($"Update success: {updateResp.Body.Success}");
        }
        else if (action == "delete-last")
        {
            // 删除切片
            var lastNode = listResp.Body.Data.Nodes[listResp.Body.Data.Nodes.Count - 1];
            var lastMeta = Newtonsoft.Json.Linq.JObject.FromObject(lastNode.Metadata ?? new object());
            var lastChunkId = lastMeta?["_id"]?.ToString() ?? "";

            if (lastChunkId == "") throw new Exception("Missing chunk ID");
            var delReq = new DeleteChunkRequest
            {
                PipelineId = indexId,
                ChunkIds = new List<string> { lastChunkId }
            };
            var delResp = client.DeleteChunkWithOptions(workspaceId, delReq, headers, runtime);
            Console.WriteLine($"Delete success: {delResp.Body.Success}");
        }
    }
}
```

<a id="fig-code-group-go-tab"></a>

Go

<a id="code-code-group-go"></a>

```go
// 示例代码仅供参考，请勿在生产环境中直接使用
package main

import (
	"fmt"
	"os"

	openapi "github.com/alibabacloud-go/darabonba-openapi/v2/client"
	bailian20231229 "github.com/alibabacloud-go/bailian-20231229/v2/client"
	util "github.com/alibabacloud-go/tea-utils/v2/service"
	"github.com/alibabacloud-go/tea/tea"
)

func CreateClient() (*bailian20231229.Client, error) {
	config := &openapi.Config{
		AccessKeyId:     tea.String(os.Getenv("ALIBABA_CLOUD_ACCESS_KEY_ID")),
		AccessKeySecret: tea.String(os.Getenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET")),
		Endpoint:        tea.String("bailian.cn-beijing.aliyuncs.com"),
	}
	return bailian20231229.NewClient(config)
}

func ListChunks(client *bailian20231229.Client, workspaceId string, indexId, fileId string) (*bailian20231229.ListChunksResponseBody, error) {
	req := &bailian20231229.ListChunksRequest{
		IndexId:  tea.String(indexId),
		FileId:   tea.String(fileId),
		PageNum:  tea.Int32(1),
		PageSize: tea.Int32(10),
	}
	headers := make(map[string]*string)
	runtime := &util.RuntimeOptions{}
	resp, err := client.ListChunksWithOptions(tea.String(workspaceId), req, headers, runtime)
	if err != nil {
		return nil, err
	}
	return resp.Body, nil
}

func UpdateChunk(client *bailian20231229.Client, workspaceId string, pipelineId string, chunkId string, dataId string, content string) error {
	req := &bailian20231229.UpdateChunkRequest{
		PipelineId:              tea.String(pipelineId),
		DataId:                  tea.String(dataId),
		ChunkId:                 tea.String(chunkId),
		IsDisplayedChunkContent: tea.Bool(true),
		Content:                 tea.String(content),
	}
	headers := make(map[string]*string)
	runtime := &util.RuntimeOptions{}
	resp, err := client.UpdateChunkWithOptions(tea.String(workspaceId), req, headers, runtime)
	if err != nil {
		return err
	}
	fmt.Printf("Update success: %v\n", tea.BoolValue(resp.Body.Success))
	return nil
}

func DeleteChunk(client *bailian20231229.Client, workspaceId string, pipelineId string, chunkIds []*string) error {
	req := &bailian20231229.DeleteChunkRequest{
		PipelineId: tea.String(pipelineId),
		ChunkIds:   chunkIds,
	}
	headers := make(map[string]*string)
	runtime := &util.RuntimeOptions{}
	resp, err := client.DeleteChunkWithOptions(tea.String(workspaceId), req, headers, runtime)
	if err != nil {
		return err
	}
	fmt.Printf("Delete success: %v\n", tea.BoolValue(resp.Body.Success))
	return nil
}

func main() {
	client, err := CreateClient()
	if err != nil {
		fmt.Printf("Error creating client: %v\n", err)
		os.Exit(1)
	}
	workspaceId := os.Getenv("WORKSPACE_ID")
	indexId := os.Getenv("INDEX_ID")
	fileId := os.Getenv("FILE_ID") // 文档搜索类知识库必传 AddFile 返回的 FileId。

	// 列出切片
	body, err := ListChunks(client, workspaceId, indexId, fileId)
	if err != nil {
		fmt.Printf("Error listing chunks: %v\n", err)
		os.Exit(1)
	}
	if body.Data == nil || len(body.Data.Nodes) == 0 {
		fmt.Println("No chunks found.")
		return
	}
	nodes := body.Data.Nodes
	fmt.Printf("Total chunks: %d\n", tea.Int64Value(body.Data.Total))
	for i, node := range nodes {
		meta, _ := node.Metadata.(map[string]interface{})
		fmt.Printf("  [%d] chunk_id=%v, doc_id=%v\n", i, meta["_id"], meta["doc_id"])
	}

	switch os.Getenv("CHUNK_ACTION") {
	case "update-first":
		meta, _ := nodes[0].Metadata.(map[string]interface{})
		chunkID, _ := meta["_id"].(string)
		docID, _ := meta["doc_id"].(string)
		if chunkID == "" || docID == "" {
			fmt.Println("Missing chunk metadata")
			return
		}
		err = UpdateChunk(client, workspaceId, indexId, chunkID, docID, "更新后的示例文本切片内容")
	case "delete-last":
		meta, _ := nodes[len(nodes)-1].Metadata.(map[string]interface{})
		chunkID, _ := meta["_id"].(string)
		if chunkID == "" {
			fmt.Println("Missing chunk ID")
			return
		}
		err = DeleteChunk(client, workspaceId, indexId, []*string{tea.String(chunkID)})
	}
	if err != nil {
		fmt.Println("Chunk operation failed:", err)
	}
}
```

[查看分步说明](#b8d3f0g52n9rl)

<a id="管理切片"></a>

<a id="b8d3f0g52n9rl"></a>

## 管理切片

对知识库中的切片进行查询、编辑和删除操作。编辑切片所有类型知识库均支持；新增和删除方面，文档搜索类、数据查询类、图片问答类知识库均支持，音视频搜索类知识库仅支持删除。

<a id="查询切片列表"></a>

<a id="i5k0m7n29u6ys"></a>

### 查询切片列表

调用ListChunks接口查询知识库的切片列表。

-   **client：**[如何获取client](sdk-create-a4857e0f5751242b.md#a8ce8e7788gmh)
-   **workspace\_id：**[如何获取业务空间ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)
-   **index\_id：**知识库ID，即创建知识库时返回的`Data.Id`。
-   **page\_num：**页码，从1开始（可选，默认1）。
-   **page\_size：**每页数量（可选，默认10）。
-   **file\_id：**文档搜索类知识库必传 `AddFile` 返回的 `FileId`（右侧代码示例演示文档搜索类知识库传参方式）；数据查询和图片问答类知识库无需传入，构造 `ListChunksRequest` 时省略该字段即可。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
def list_chunks(client, workspace_id, index_id, file_id, page_num=1, page_size=10):
    """查询切片列表"""
    headers = {}
    request = bailian_20231229_models.ListChunksRequest(
        index_id=index_id,
        page_num=page_num,
        page_size=page_size,
        file_id=file_id
    )
    runtime = util_models.RuntimeOptions()
    return client.list_chunks_with_options(workspace_id, request, headers, runtime)
```

<a id="fig-code-group-2-java-tab"></a>

Java

<a id="code-code-group-2-java"></a>

```java
public static ListChunksResponse listChunks(Client client, String workspaceId, String indexId, String fileId, Integer pageNum, Integer pageSize) throws Exception {
    Map<String, String> headers = new HashMap<>();
    ListChunksRequest request = new ListChunksRequest()
        .setIndexId(indexId)
        .setFileId(fileId)
        .setPageNum(pageNum)
        .setPageSize(pageSize);
    RuntimeOptions runtime = new RuntimeOptions();
    return client.listChunksWithOptions(workspaceId, request, headers, runtime);
}
```

<a id="fig-code-group-2-php-tab"></a>

PHP

<a id="code-code-group-2-php"></a>

```php
function listChunks($client, $workspaceId, $indexId, $fileId, $pageNum = 1, $pageSize = 10) {
    $request = new ListChunksRequest([
        "indexId" => $indexId,
        "fileId" => $fileId,
        "pageNum" => $pageNum,
        "pageSize" => $pageSize
    ]);
    $runtime = new RuntimeOptions([]);
    return $client->listChunksWithOptions($workspaceId, $request, [], $runtime);
}
```

<a id="fig-code-group-2-node-js-tab"></a>

Node.js

<a id="code-code-group-2-node-js"></a>

```javascript
async function listChunks(client, workspaceId, indexId, fileId, pageNum = 1, pageSize = 10) {
    const request = new bailian20231229.ListChunksRequest({ indexId, fileId, pageNum, pageSize });
    const runtime = new Util.RuntimeOptions({});
    return await client.listChunksWithOptions(workspaceId, request, {}, runtime);
}
```

<a id="fig-code-group-2-c-tab"></a>

C#

<a id="code-code-group-2-c"></a>

```csharp
public static ListChunksResponse ListChunks(Client client, string workspaceId, string indexId, string fileId, int pageNum = 1, int pageSize = 10)
{
    var headers = new Dictionary<string, string>();
    var request = new ListChunksRequest
    {
        IndexId = indexId,
        FileId = fileId,
        PageNum = pageNum,
        PageSize = pageSize
    };
    var runtime = new RuntimeOptions();
    return client.ListChunksWithOptions(workspaceId, request, headers, runtime);
}
```

<a id="fig-code-group-2-go-tab"></a>

Go

<a id="code-code-group-2-go"></a>

```go
func listChunks(client *bailian20231229.Client, workspaceId, indexId, fileId string, pageNum, pageSize int32) (*bailian20231229.ListChunksResponse, error) {
	headers := make(map[string]*string)
	request := &bailian20231229.ListChunksRequest{
		IndexId:  tea.String(indexId),
		FileId:   tea.String(fileId),
		PageNum:  tea.Int32(pageNum),
		PageSize: tea.Int32(pageSize),
	}
	runtime := &util.RuntimeOptions{}
	return client.ListChunksWithOptions(tea.String(workspaceId), request, headers, runtime)
}
```

<a id="编辑切片"></a>

<a id="u3w8y5z07g4ke"></a>

### 编辑切片

调用UpdateChunk接口修改指定切片的内容。所有类型的知识库均支持此操作。

-   **client：**[如何获取client](sdk-create-a4857e0f5751242b.md#a8ce8e7788gmh)
-   **workspace\_id：**[如何获取业务空间ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)
-   **pipeline\_id：**知识库ID，即创建知识库时返回的`Data.Id`。
-   **data\_id：**文档ID（切片所属文档，可从ListChunks响应的`metadata.doc_id`获取）。
-   **chunk\_id：**切片的完整\_id值（可从ListChunks响应的`metadata._id`获取）。
-   **content：**新的切片内容（10-6000字符）。
-   **is\_displayed\_chunk\_content：**切片的检索标记（必填，布尔值）。要排除标记为 `false` 的切片，请在 [Retrieve 的过滤条件](sdk-retrieve-07166703b922bb79.md#sdk-filters)中显式指定字符串 `"true"`。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-python-tab"></a>

Python

<a id="code-code-group-3-python"></a>

```python
def update_chunk(client, workspace_id, pipeline_id, data_id, chunk_id, content):
    """编辑切片"""
    headers = {}
    request = bailian_20231229_models.UpdateChunkRequest(
        pipeline_id=pipeline_id,
        data_id=data_id,
        chunk_id=chunk_id,
        is_displayed_chunk_content=True,
        content=content
    )
    runtime = util_models.RuntimeOptions()
    return client.update_chunk_with_options(workspace_id, request, headers, runtime)
```

<a id="fig-code-group-3-java-tab"></a>

Java

<a id="code-code-group-3-java"></a>

```java
public static UpdateChunkResponse updateChunk(Client client, String workspaceId, String pipelineId, String dataId, String chunkId, String content) throws Exception {
    Map<String, String> headers = new HashMap<>();
    UpdateChunkRequest request = new UpdateChunkRequest()
        .setPipelineId(pipelineId)
        .setDataId(dataId)
        .setChunkId(chunkId)
        .setIsDisplayedChunkContent(true)
        .setContent(content);
    RuntimeOptions runtime = new RuntimeOptions();
    return client.updateChunkWithOptions(workspaceId, request, headers, runtime);
}
```

<a id="fig-code-group-3-php-tab"></a>

PHP

<a id="code-code-group-3-php"></a>

```php
function updateChunk($client, $workspaceId, $pipelineId, $dataId, $chunkId, $content) {
    $request = new UpdateChunkRequest([
        "pipelineId" => $pipelineId,
        "dataId" => $dataId,
        "chunkId" => $chunkId,
        "isDisplayedChunkContent" => true,
        "content" => $content
    ]);
    $runtime = new RuntimeOptions([]);
    return $client->updateChunkWithOptions($workspaceId, $request, [], $runtime);
}
```

<a id="fig-code-group-3-node-js-tab"></a>

Node.js

<a id="code-code-group-3-node-js"></a>

```javascript
async function updateChunk(client, workspaceId, pipelineId, dataId, chunkId, content) {
    const request = new bailian20231229.UpdateChunkRequest({ pipelineId, dataId, chunkId, isDisplayedChunkContent: true, content });
    const runtime = new Util.RuntimeOptions({});
    return await client.updateChunkWithOptions(workspaceId, request, {}, runtime);
}
```

<a id="fig-code-group-3-c-tab"></a>

C#

<a id="code-code-group-3-c"></a>

```csharp
public static UpdateChunkResponse UpdateChunk(Client client, string workspaceId, string pipelineId, string dataId, string chunkId, string content)
{
    var headers = new Dictionary<string, string>();
    var request = new UpdateChunkRequest
    {
        PipelineId = pipelineId,
        DataId = dataId,
        ChunkId = chunkId,
        IsDisplayedChunkContent = true,
        Content = content
    };
    var runtime = new RuntimeOptions();
    return client.UpdateChunkWithOptions(workspaceId, request, headers, runtime);
}
```

<a id="fig-code-group-3-go-tab"></a>

Go

<a id="code-code-group-3-go"></a>

```go
func updateChunk(client *bailian20231229.Client, workspaceId, pipelineId, dataId, chunkId, content string) (*bailian20231229.UpdateChunkResponse, error) {
	headers := make(map[string]*string)
	request := &bailian20231229.UpdateChunkRequest{
		PipelineId:              tea.String(pipelineId),
		DataId:                  tea.String(dataId),
		ChunkId:                 tea.String(chunkId),
		IsDisplayedChunkContent: tea.Bool(true),
		Content:                 tea.String(content),
	}
	runtime := &util.RuntimeOptions{}
	return client.UpdateChunkWithOptions(tea.String(workspaceId), request, headers, runtime)
}
```

<a id="删除切片"></a>

<a id="i3k8m5n07u4ys"></a>

### 删除切片

调用DeleteChunk接口删除一个或多个切片。单次最多删除10个。

-   **client：**[如何获取client](sdk-create-a4857e0f5751242b.md#a8ce8e7788gmh)
-   **workspace\_id：**[如何获取业务空间ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)
-   **pipeline\_id：**知识库ID，即创建知识库时返回的`Data.Id`。
-   **chunk\_ids：**要删除的切片\_id列表（从ListChunks响应的`metadata._id`获取）。

<a id="fig-code-group-4"></a>

<a id="fig-code-group-4-python-tab"></a>

Python

<a id="code-code-group-4-python"></a>

```python
def delete_chunk(client, workspace_id, pipeline_id, chunk_ids):
    """删除切片"""
    headers = {}
    request = bailian_20231229_models.DeleteChunkRequest(
        pipeline_id=pipeline_id,
        chunk_ids=chunk_ids
    )
    runtime = util_models.RuntimeOptions()
    return client.delete_chunk_with_options(workspace_id, request, headers, runtime)
```

<a id="fig-code-group-4-java-tab"></a>

Java

<a id="code-code-group-4-java"></a>

```java
public static DeleteChunkResponse deleteChunk(Client client, String workspaceId, String pipelineId, java.util.List<String> chunkIds) throws Exception {
    Map<String, String> headers = new HashMap<>();
    DeleteChunkRequest request = new DeleteChunkRequest()
        .setPipelineId(pipelineId)
        .setChunkIds(chunkIds);
    RuntimeOptions runtime = new RuntimeOptions();
    return client.deleteChunkWithOptions(workspaceId, request, headers, runtime);
}
```

<a id="fig-code-group-4-php-tab"></a>

PHP

<a id="code-code-group-4-php"></a>

```php
function deleteChunk($client, $workspaceId, $pipelineId, $chunkIds) {
    $request = new DeleteChunkRequest([
        "pipelineId" => $pipelineId,
        "chunkIds" => $chunkIds
    ]);
    $runtime = new RuntimeOptions([]);
    return $client->deleteChunkWithOptions($workspaceId, $request, [], $runtime);
}
```

<a id="fig-code-group-4-node-js-tab"></a>

Node.js

<a id="code-code-group-4-node-js"></a>

```javascript
async function deleteChunk(client, workspaceId, pipelineId, chunkIds) {
    const request = new bailian20231229.DeleteChunkRequest({ pipelineId, chunkIds });
    const runtime = new Util.RuntimeOptions({});
    return await client.deleteChunkWithOptions(workspaceId, request, {}, runtime);
}
```

<a id="fig-code-group-4-c-tab"></a>

C#

<a id="code-code-group-4-c"></a>

```csharp
public static DeleteChunkResponse DeleteChunk(Client client, string workspaceId, string pipelineId, List<string> chunkIds)
{
    var headers = new Dictionary<string, string>();
    var request = new DeleteChunkRequest
    {
        PipelineId = pipelineId,
        ChunkIds = chunkIds
    };
    var runtime = new RuntimeOptions();
    return client.DeleteChunkWithOptions(workspaceId, request, headers, runtime);
}
```

<a id="fig-code-group-4-go-tab"></a>

Go

<a id="code-code-group-4-go"></a>

```go
func deleteChunk(client *bailian20231229.Client, workspaceId, pipelineId string, chunkIds []*string) (*bailian20231229.DeleteChunkResponse, error) {
	headers := make(map[string]*string)
	request := &bailian20231229.DeleteChunkRequest{
		PipelineId: tea.String(pipelineId),
		ChunkIds:   chunkIds,
	}
	runtime := &util.RuntimeOptions{}
	return client.DeleteChunkWithOptions(tea.String(workspaceId), request, headers, runtime)
}
```

测试结束后，按需[删除测试知识库](sdk-manage-8237ccc05031a4cb.md#3fb0970bd7enw)。

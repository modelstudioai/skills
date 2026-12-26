---
source_url: https://help.aliyun.com/zh/model-studio/vocabulary-go-sdk
---

# 定制热词 Go SDK

使用 Go SDK 创建和管理定制热词列表，提升语音识别准确率。

<a id="前提条件"></a>

## 前提条件

按[安装说明](../../../more-about-models/audio-go-sdk.md)安装 Go SDK，设置 `DASHSCOPE_API_KEY` 和 `DASHSCOPE_WORKSPACE_ID`。

新加坡地域的子业务空间暂不支持热词功能。

<a id="接口地址"></a>

<a id="endpoints"></a>

## 接口地址

> **说明**
>
> 将 `{WorkspaceId}` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。各模型支持地域请参见[提升识别准确率](../../../../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md#supported-models)。
>
> `WithURL` 只需填写基础地址（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），SDK 自动拼接接口路径。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

POST`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/customization`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

POST`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/asr/customization`

<a id="快速开始"></a>

## 快速开始

以下示例使用华北2（北京）地域的[接口地址](#endpoints)。

将示例保存为 `main.go`，运行 `go run .`。示例创建热词列表并查询状态，输出的 `vocabulary_id` 用于后续识别调用。

<a id="code-block"></a>

```go
package main

import (
	"context"
	"fmt"
	"os"
	"time"

	"github.com/dashscope/dashscope-sdk-audio-go/dashscope"
)

func main() {
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Minute)
	defer cancel()
	svc, err := dashscope.NewVocabularyService(os.Getenv("DASHSCOPE_API_KEY"),
		dashscope.WithURL("https://"+os.Getenv("DASHSCOPE_WORKSPACE_ID")+".cn-beijing.maas.aliyuncs.com"),
		dashscope.WithWorkspaceID(os.Getenv("DASHSCOPE_WORKSPACE_ID")))
	must(err)
	created, err := svc.Create(ctx, &dashscope.VocabularyRequest{
		TargetModel: "fun-asr",
		Prefix:      "example",
		Vocabulary: []map[string]interface{}{
			{"text": "百炼", "weight": 4},
		},
	})
	must(err)
	fmt.Println("热词列表 ID：", created.ID)
	for {
		queried, err := svc.Query(ctx, created.ID)
		must(err)
		if queried.Status == "OK" {
			fmt.Println("状态：", queried.Status, "词条：", queried.Vocabulary)
			break
		}
		select {
		case <-ctx.Done():
			must(ctx.Err())
		case <-time.After(2 * time.Second):
		}
	}
}

func must(err error) {
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
```

<a id="请求参数"></a>

## 请求参数

<a id="newvocabularyservice"></a>

### NewVocabularyService

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `apiKey` | `string` | — | 所选地域的 API Key。 |
| `WithURL` | `string` | — | [接口地址](#endpoints)中的 HTTPS 基础 URL，不含接口路径。 |
| `WithWorkspaceID` | `string` | `""` | 业务空间 ID（`X-DashScope-WorkSpace` 请求头）。 |

<a id="vocabularyrequest"></a>

### VocabularyRequest

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `Model` | `string` | speech-biasing | 热词管理模型。如需指定其他模型，每次操作都应传入相同的值。 |
| `TargetModel` | `string` | — | 必填。使用热词列表的语音识别模型，须与后续识别调用的模型一致，且由服务端支持。 |
| `Prefix` | `string` | — | 必填。热词列表自定义前缀，仅允许数字和小写字母，长度不超过 10 个字符。 |
| `Vocabulary` | `[]map[string]interface{}` | — | 必填。词条数组，每项含 `text`、`weight`，可选 `lang`。 |

`text` 为热词文本，`weight` 为权重。普通热词的权重为 1～5，常用值为 4。可通过 `lang` 指定语种。

热词对象结构、取值范围和管理协议见[接口参考](vocabulary-http-api.md)。

<a id="list"></a>

### List

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `pageIndex` | `int` | — | 页码，从 0 开始。 |
| `pageSize` | `int` | — | 每页返回的热词列表数量。 |
| `VocabularyOperationOptions.Prefix` | `string` | `""` | 仅返回指定前缀的热词列表。 |

<a id="关键接口"></a>

## 关键接口

`dashscope.NewVocabularyService(apiKey, opts...)`

| 方法 | 说明 |
| --- | --- |
| `Create(ctx, req)` | 创建热词列表，`TargetModel` 必填。 |
| `List(ctx, pageIndex, pageSize, opts...)` | 分页查询热词列表，`pageIndex` 从 0 开始。 |
| `Query(ctx, id, opts...)` | 查询指定热词列表的内容与状态。 |
| `Update(ctx, id, vocabulary, opts...)` | 用新词条替换整个热词列表。 |
| `Delete(ctx, id, opts...)` | 删除指定热词列表。 |

如需保留已有词条，先通过 `Query` 获取词表，合并新词条后再调用 `Update`。`Query` 返回的 `Status` 为 `OK` 时才可调用。实时识别通过 `RecognitionParams.VocabularyID` 使用热词列表；HTTP 与异步转写的词表参数按模型协议放入 `Extra` 或 `Parameters`。

<a id="结果对象"></a>

## 结果对象

<a id="vocabularyresult"></a>

### VocabularyResult

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `ID` | `string` | 热词列表 ID，对应 `vocabulary_id`。 |
| `Status` | `string` | `OK` 表示可调用，`UNDEPLOYED` 表示不可调用。 |
| `Vocabulary` | `[]map[string]interface{}` | `Query` 返回的热词条目。 |
| `List` | `[]map[string]interface{}` | `List` 返回的热词列表摘要。 |
| `RequestID` | `string` | 请求 ID。 |

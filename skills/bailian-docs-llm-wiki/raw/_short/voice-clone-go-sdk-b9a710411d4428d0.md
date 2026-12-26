---
source_url: https://help.aliyun.com/zh/model-studio/voice-clone-go-sdk
---

# Qwen-Audio 与 CosyVoice 音色复刻 Go SDK 参考

使用 Go SDK 创建和管理 Qwen-Audio 与 CosyVoice 复刻音色。

<a id="前提条件"></a>

## 前提条件

按[安装说明](../model-api-reference/more-about-models/audio-go-sdk.md)安装 Go SDK，设置 `DASHSCOPE_API_KEY` 和 `DASHSCOPE_WORKSPACE_ID`。

复刻音色的音频要求、支持模型和配额见[声音复刻用户指南](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md)。

<a id="接口地址"></a>

<a id="endpoints"></a>

## 接口地址

> **说明**
>
> 将 `{WorkspaceId}` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。各模型支持地域请参见[音色复刻](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md#vc01_scope_h2)。
>
> `WithURL` 只需填写基础地址（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），SDK 自动拼接接口路径。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

POST`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

POST`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/customization`

<a id="快速开始"></a>

## 快速开始

以下示例使用华北2（北京）地域的[接口地址](#endpoints)。

> **说明**
>
> 避免频繁调用。每次 `Create` 都会创建新音色并消耗配额，达到上限后将无法创建。
>
> 创建音色免费。使用复刻音色合成语音时按目标模型计费。详情请参见[计费说明](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md#vc07_billing_h3)。

将以下代码保存为 `main.go`。设置 `VOICE_SAMPLE_URL` 后运行 `go run . create`，保存返回的音色 ID。

<a id="code-block"></a>

```bash
export VOICE_SAMPLE_URL="https://dashscope.oss-cn-beijing.aliyuncs.com/samples/audio/cosyvoice/cosyvoice-zeroshot-sample.wav"
```

<a id="code-block-2"></a>

```go
package main

import (
	"context"
	"encoding/base64"
	"fmt"
	"os"
	"strings"
	"time"

	"github.com/dashscope/dashscope-sdk-audio-go/dashscope"
)

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
func run() error {
	if len(os.Args) < 2 {
		return fmt.Errorf("create | file sample.wav | list | query | update | delete")
	}
	workspace := os.Getenv("DASHSCOPE_WORKSPACE_ID")
	s, err := dashscope.NewVoiceEnrollment(os.Getenv("DASHSCOPE_API_KEY"),
		dashscope.WithURL("https://"+workspace+".cn-beijing.maas.aliyuncs.com"),
		dashscope.WithWorkspaceID(workspace))
	if err != nil {
		return err
	}
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Minute)
	defer cancel()
	const prefix = "myvoice"
	const model = "qwen-audio-3.1-tts-plus"
	id := os.Getenv("VOICE_ID")
	url := os.Getenv("VOICE_SAMPLE_URL")
	switch os.Args[1] {
	case "create", "file":
		maxLength := 10.0
		req := &dashscope.VoiceRequest{TargetModel: model, Prefix: prefix, MaxPromptAudioLength: &maxLength}
		if os.Args[1] == "file" {
			if len(os.Args) != 3 {
				return fmt.Errorf("go run . file sample.wav")
			}
			audio, err := os.ReadFile(os.Args[2])
			if err != nil {
				return err
			}
			req.Audio = "data:audio/wav;base64," + base64.StdEncoding.EncodeToString(audio)
		} else {
			if url == "" {
				return fmt.Errorf("请设置 VOICE_SAMPLE_URL")
			}
			req.URL = url
		}
		created, err := s.Create(ctx, req)
		if err != nil {
			return err
		}
		fmt.Println(created.VoiceID)
	case "list":
		result, err := s.List(ctx, 0, 10, &dashscope.VoiceOperationOptions{Prefix: prefix})
		if err != nil {
			return err
		}
		for _, v := range result.Voices {
			fmt.Println(v["voice_id"], v["target_model"], v["status"])
		}
	case "query":
		result, err := s.Query(ctx, id)
		if err != nil {
			return err
		}
		fmt.Println(id, result.Status, result.TargetModel)
	case "update", "delete":
		if !strings.HasPrefix(id, model+"-"+prefix+"-") {
			return fmt.Errorf("VOICE_ID: %s-%s-...", model, prefix)
		}
		if os.Args[1] == "update" {
			if url == "" {
				return fmt.Errorf("请设置 VOICE_SAMPLE_URL")
			}
			updated, err := s.Update(ctx, id, url)
			if err != nil {
				return err
			}
			fmt.Println(updated.RequestID)
		} else {
			deleted, err := s.Delete(ctx, id)
			if err != nil {
				return err
			}
			fmt.Println(deleted.RequestID)
		}
	default:
		return fmt.Errorf("未知操作 %q", os.Args[1])
	}
	return nil
}
```

也可运行 `go run . file sample.wav`，将本地 WAV 文件编码为 Base64 Data URI 后创建音色。

<a id="管理音色"></a>

## 管理音色

沿用上面的 `main.go`。将 `VOICE_ID` 设置为本例创建的音色 ID。更新前，将 `VOICE_SAMPLE_URL` 设为新音频的 URL。删除仅用于清理不再需要的示例音色。

<a id="查询音色列表"></a>

### 查询音色列表

<a id="code-block-3"></a>

```bash
go run . list
```

<a id="查询特定音色"></a>

### 查询特定音色

<a id="code-block-4"></a>

```bash
go run . query
```

`DEPLOYING` 表示正在处理，`OK` 表示可以使用，`UNDEPLOYED` 表示审核未通过。

<a id="更新音色"></a>

### 更新音色

<a id="code-block-5"></a>

```bash
go run . update
```

<a id="删除音色"></a>

### 删除音色

<a id="code-block-6"></a>

```bash
go run . delete
```

<a id="请求参数"></a>

## 请求参数

复刻音色只能用于 `TargetModel` 指定的模型，跨模型使用会失败。参数取值、音频时长与格式要求见[接口参考](voice-clone-design-http-api-b6a5abbe2d5d2730.md)，音色设计的接口说明见[音色设计 API 参考](../model-api-reference/voice-customization-api-directory/voice-design-api-references.md)。

<a id="voicerequest"></a>

### VoiceRequest

创建时仅指定 `URL` 和 `Audio` 中的一项。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `Model` | `string` | voice-enrollment | 音色服务模型，为空时使用 voice-enrollment。 |
| `TargetModel` | `string` | — | 必填。后续合成时使用的模型 ID。 |
| `Prefix` | `string` | — | 创建时必填。`Prefix` 仅允许数字和英文字母，不超过 10 个字符；生成的音色 ID 格式为 `{target_model}-{prefix}-{唯一标识}`。 |
| `URL` | `string` | — | 参考音频的公网 URL。 |
| `Audio` | `string` | — | 传入参考音频的公网 URL 或 Base64 Data URI，例如 `data:audio/wav;base64,...`。 |
| `LanguageHints` | `[]string` | `nil` | 参考音频的语种提示。指定时传入一个语种代码。 |
| `MaxPromptAudioLength` | `*float64` | `nil` | 预处理后用于复刻的参考音频最大时长，取值为 3～30 秒。设为 `nil` 时，服务端默认使用 10 秒。 |
| `Extra` | `map[string]interface{}` | `nil` | 向 `input` 添加额外字段。 |
| `Extra["enable_preprocess"]` | `bool` | `false` | 预处理参考音频，适用型号见接口参考。 |
| `Extra["enable_volume_normalization"]` | `string` | `"false"` | 设为 `"true"` 可对参考音频进行音量归一化，设为 `"false"` 可关闭此功能。 |
| `Parameters` | `map[string]interface{}` | `nil` | 向 `parameters` 添加额外字段。 |
| `ExtraBody` | `map[string]interface{}` | `nil` | 向请求体添加额外字段。 |
| `Headers` | `map[string]string` | `nil` | 设置额外的 HTTP 请求头。 |

`Extra` 与具名字段使用相同的键时，优先使用具名字段的值。

<a id="voiceoperationoptions"></a>

### VoiceOperationOptions

`List`/`Query`/`Update`/`Delete` 的可选参数，`Prefix` 仅在 `List` 中用于筛选。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `Model` | `string` | voice-enrollment | 音色服务模型，为空时使用 voice-enrollment。 |
| `Prefix` | `string` | `""` | 按前缀查询音色。省略 `Prefix` 时查询全部音色。 |
| `Extra` | `map[string]interface{}` | `nil` | 向 `input` 添加额外字段。 |
| `Parameters` | `map[string]interface{}` | `nil` | 向 `parameters` 添加额外字段。 |
| `ExtraBody` | `map[string]interface{}` | `nil` | 向请求体添加额外字段。 |
| `Headers` | `map[string]string` | `nil` | 设置额外的 HTTP 请求头。 |

<a id="关键接口"></a>

## 关键接口

| 方法 | 说明 |
| --- | --- |
| `NewVoiceEnrollment(apiKey string, opts ...Option) (*VoiceService, error)` | 创建音色服务客户端。 |
| `WithURL(url)` | 仅填[接口地址](#endpoints)中的 `https://` 和域名，省略路径。 |
| `WithWorkspaceID(id)` | 使用与[接口地址](#endpoints)对应的业务空间 ID 和 API Key。 |
| `Create(ctx, req) (*VoiceResult, error)` | 根据参考音频创建音色。 |
| `List(ctx, pageIndex, pageSize, opts...) (*VoiceListResult, error)` | 按前缀查询音色。省略 `Prefix` 时查询全部音色。 |
| `Query(ctx, id, opts...) (*VoiceResult, error)` | 查询特定音色。 |
| `Update(ctx, id, audioURL, opts...) (*VoiceResult, error)` | 将新参考音频的公网 URL 传给 `audioURL`，更新指定音色。 |
| `Delete(ctx, id, opts...) (*VoiceResult, error)` | 删除音色。 |

<a id="结果对象"></a>

## 结果对象

<a id="voiceresult"></a>

### VoiceResult

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `VoiceID` | `string` | 音色 ID。 |
| `Status` | `string` | `DEPLOYING` 表示正在处理，`OK` 表示可以使用，`UNDEPLOYED` 表示审核未通过。 |
| `TargetModel` | `string` | 后续合成时使用的模型 ID。 |
| `GMTCreate, GMTModified` | `string` | 创建和更新时间。 |
| `RequestID` | `string` | 本次请求的唯一标识。 |
| `Raw` | `map[string]interface{}` | 原始响应数据。 |

<a id="voicelistresult"></a>

### VoiceListResult

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `Voices` | `[]map[string]interface{}` | 音色列表。每项包含音色 ID（`voice_id`）、目标模型（`target_model`）和状态（`status`）。 |
| `RequestID` | `string` | 本次请求的唯一标识。 |
| `Raw` | `map[string]interface{}` | 原始响应数据。 |

<a id="音色设计"></a>

### 音色设计

调用 `Design` 设计音色时，须通过 `VoicePrompt` 描述音色，并通过 `PreviewText` 提供试听文本。

返回的 `VoiceResult` 中，`VoiceID` 为新音色的 ID，`PreviewAudio` 为试听音频。

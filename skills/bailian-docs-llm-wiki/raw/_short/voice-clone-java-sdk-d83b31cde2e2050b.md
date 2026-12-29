---
source_url: https://help.aliyun.com/zh/model-studio/voice-clone-java-sdk
---

# Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考

使用 DashScope Java SDK 创建和管理 Qwen-Audio 与 CosyVoice 复刻音色。

<a id="接口地址"></a>

<a id="h2-vj8k5l1m"></a>

## 接口地址

Java SDK 3.x 通过 `DashScopeClient` 的 `workspace("{WorkspaceId}")` 与 `region(...)` 配置业务空间与地域，SDK 将自动使用对应地域的接口地址（包含WorkspaceId）。如需切换到其他地域，请修改 `region(...)` 为对应地域。

> **说明**
>
> -   不同地域的 API Key 不同，调用时需使用对应地域的 API Key。
> -   地域通过 `region(...)` 配置，作用于当前 `DashScopeClient` 实例的所有 API 调用。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1`

调用时请将`{WorkspaceId}`替换为真实的[Workspace ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1`

调用时请将`{WorkspaceId}`替换为真实的[Workspace ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

> **重要**
>
> 阿里云百炼为华北2（北京）、新加坡地域推出了业务空间专属域名，能够为推理请求提供卓越的性能和更高的稳定性，建议迁移至新域名：
>
> -   华北2（北京）地域：从 `dashscope.aliyuncs.com` 迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
> -   新加坡地域：从 `dashscope-intl.aliyuncs.com` 迁移至 `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`

<a id="voicesservice-类"></a>

<a id="h3-vj8o5p1q"></a>

## VoicesService 类

**获取方式**：通过 `DashScopeClient` 实例的 `audio().voices()` 方法获取（类路径：`com.alibaba.dashscope.resources.audio.VoicesService`）

**功能**：管理 Qwen-Audio-TTS、Qwen-Audio-Realtime 和 CosyVoice 复刻音色的生命周期（创建、查询、更新、删除）。

<a id="客户端创建"></a>

<a id="h4-vj4d1e6f"></a>

### 客户端创建

<a id="code-block"></a>

```java
import com.alibaba.dashscope.DashScopeClient;

// SDK 版本需不低于 3.0.0
// 未配置环境变量时，将下行替换为：.apiKey("sk-xxx")，即替换为实际的API Key
try (DashScopeClient client = DashScopeClient.builder()
        .workspace("{WorkspaceId}")
        .region("cn-beijing")
        .apiKey(System.getenv("DASHSCOPE_API_KEY"))
        .build()) {
    // 通过 client.audio().voices() 获取 VoicesService 实例后即可调用下方各接口
}
```

`DashScopeClient` 是 SDK 3.x 的同步客户端入口，实现了 `AutoCloseable`，建议配合 try-with-resources 使用。SDK 会自动从环境变量 `DASHSCOPE_API_KEY` 获取 API Key，也可通过 `apiKey(...)` 显式指定；`region(...)` 指定地域（默认为 `cn-beijing`），使用业务空间专属域名时通过 `workspace("{WorkspaceId}")` 指定业务空间 ID。

<a id="create-创建音色"></a>

<a id="h4-vj5i2j7k"></a>

### create() - 创建音色

**方法签名**：

<a id="code-block-2"></a>

```java
public Voice create(VoiceCreateParams params)
```

**参数说明**：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| targetModel | String | 是 | 驱动音色的目标模型。必须与后续使用该音色的模型一致，否则调用失败。 |
| prefix | String | 是 | 音色名称前缀，仅允许数字和英文字母，不超过10个字符。生成的音色名格式：`{target_model}-{prefix}-{唯一标识}`。 |
| url | String | 是 | 用于复刻音色的参考音频，支持公网可访问的 URL 或 Base64 Data URI，例如 `data:audio/wav;base64,...`。 |
| languageHints | List<String> | 否 | language\_hints 参数，对应 `VoiceCreateParams.builder().languageHints(...)`。 |
| maxPromptAudioLength | Double | 否 | max\_prompt\_audio\_length 参数，对应 `VoiceCreateParams.builder().maxPromptAudioLength(...)`。 |
| 其他字段 | [VoiceCreateParams](voice-clone-java-sdk-d83b31cde2e2050b.md#h3-vj1s7t3u) | 否 | 其余可选参数（如 enable\_preprocess、enable\_volume\_normalization）通过 Builder 的 extraInput 等方法设置，详见 [VoiceCreateParams 类](voice-clone-java-sdk-d83b31cde2e2050b.md#h3-vj1s7t3u)。 |

**返回值**：`Voice` 对象，通过 `getVoiceId()` 方法获取音色ID，通过 `getRequestId()` 获取请求ID。

<a id="list-查询音色列表"></a>

<a id="h4-vj7u4v9w"></a>

### list() - 查询音色列表

**方法签名**：

<a id="code-block-3"></a>

```java
public VoiceList list(String prefix, int pageIndex, int pageSize)
```

**参数说明**：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| prefix | String | 否 | 按音色名称前缀筛选。 |
| pageIndex | int | 否 | 页码索引，从0开始。 |
| pageSize | int | 否 | 每页数据条数。 |

**返回值**：`VoiceList` 对象，通过 `getVoices()` 获取 `List<Map<String, Object>>` 音色列表，通过 `getRequestId()` 获取请求ID。列表项为字段 Map，可通过 `get("target_model")` 读取目标模型 ID。

<a id="get-查询音色详情"></a>

<a id="h4-vj8c5d1e"></a>

### get() - 查询音色详情

**方法签名**：

<a id="code-block-4"></a>

```java
public Voice get(String voiceId)
```

**参数说明**：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| voiceId | String | 是 | 要查询的音色ID。 |

**返回值**：`Voice` 对象。通过 `getTargetModel()` 获取目标模型 ID，通过 `getRequestId()` 获取请求ID。

<a id="update-更新音色"></a>

<a id="h4-vj7c4d9e"></a>

### update() - 更新音色

**方法签名**：

<a id="code-block-5"></a>

```java
public VoiceOperationResult update(String voiceId, String url)
```

**参数说明**：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| voiceId | String | 是 | 要更新的音色ID。 |
| url | String | 是 | 新的参考音频，支持公网可访问的 URL 或 Base64 Data URI，例如 `data:audio/wav;base64,...`。 |

**返回值**：`VoiceOperationResult` 对象，通过 `getRequestId()` 获取请求ID。

<a id="delete-删除音色"></a>

<a id="h4-vj4y1z6a"></a>

### delete() - 删除音色

**方法签名**：

<a id="code-block-6"></a>

```java
public VoiceOperationResult delete(String voiceId)
```

**参数说明**：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| voiceId | String | 是 | 要删除的音色ID。 |

**返回值**：`VoiceOperationResult` 对象，通过 `getRequestId()` 获取请求ID。

<a id="voicecreateparams-类"></a>

<a id="h3-vj1s7t3u"></a>

## VoiceCreateParams 类

**类路径**：`com.alibaba.dashscope.types.audio.VoiceCreateParams`

通过Builder模式构建参数对象，作为 `client.audio().voices().create(...)` 的入参；必填字段缺失时 `build()` 会抛出 `IllegalArgumentException`。

| 方法 | 类型 | 说明 |
| --- | --- | --- |
| targetModel | String | 必填。驱动音色的目标模型，必须与后续使用该音色的模型一致。 |
| prefix | String | 必填。音色名称前缀，仅允许数字和英文字母，不超过10个字符。 |
| url | String | 必填。用于复刻音色的参考音频，支持公网可访问的 URL 或 Base64 Data URI。 |
| languageHints | List<String> | language\_hints 参数，对应 2.x 的 parameter("language\_hints", Arrays.asList("zh"))。<br><br>> **说明**<br>><br>> `language_hints` 数组的长度必须为 1。可选参数及其支持模型请参见[HTTP API 参考](voice-clone-design-http-api-b6a5abbe2d5d2730.md#h2-create)。 |
| maxPromptAudioLength | Double | max\_prompt\_audio\_length 参数，对应 2.x 的 parameter("max\_prompt\_audio\_length", 10.0f)。 |
| extraInput | Map<String, Object> | 透传其他 input 字段，如 extraInput(Collections.singletonMap("enable\_preprocess", false))、extraInput(Collections.singletonMap("enable\_volume\_normalization", "false"))；具名字段优先级高于 extraInput。 |
| model | String | 覆盖默认的声音复刻模型（默认为 voice-enrollment，通常无需设置）。 |
| parameters | Map<String, Object> | 透传其他 parameters 字段。 |

<a id="扩展参数"></a>

<a id="a18b66cba924j"></a>

### 扩展参数

| 参数名 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| enable\_preprocess | boolean | 否 | 是否开启音频预处理（降噪、音频增强、音量规整）。有背景噪音时建议开启；安静环境建议关闭以最大程度还原音色。<br><br>默认值：false。<br><br>> **说明**<br>><br>> 适用于 qwen-audio-3.1-tts-plus、qwen-audio-3.1-tts-flash、qwen-audio-3.0-tts-plus、qwen-audio-3.0-tts-flash、qwen-audio-3.1-realtime-plus、qwen-audio-3.1-realtime-flash、qwen-audio-3.0-realtime-plus、qwen-audio-3.0-realtime-flash、cosyvoice-v3.5-plus、cosyvoice-v3.5-flash、cosyvoice-v3-flash。 |
| enable\_volume\_normalization | String | 否 | 是否对用于声音复刻的样本音频进行音量归一化。取值为`"true"`或`"false"`。开启后，使用所创建音色合成的音频，其音量可能与关闭该参数时创建的音色不同。默认值：`"false"`。 |

<a id="示例代码"></a>

<a id="h2-jv2d4e5f"></a>

## 示例代码

<a id="创建音色"></a>

<a id="h3-jv4j8k9l"></a>

### 创建音色

<a id="code-block-7"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.Voice;
import com.alibaba.dashscope.types.audio.VoiceCreateParams;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.Arrays;
import java.util.Map;
import java.util.Collections;

public class Main {
    private static final Logger logger = LoggerFactory.getLogger(Main.class);

    public static void main(String[] args) {
        String targetModel = "qwen-audio-3.1-tts-plus";
        String prefix = "myvoice";
        String fileUrl = "https://your-audio-file-url";

        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        // 未配置环境变量时，将下行替换为：.apiKey("sk-xxx")，即替换为实际的API Key
        try (DashScopeClient client = DashScopeClient.builder()
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build()) {
            // 声音复刻模型默认为 voice-enrollment，如需覆盖可通过 .model(...) 指定
            Voice myVoice = client.audio().voices().create(
                    VoiceCreateParams.builder()
                            .targetModel(targetModel)
                            .prefix(prefix)
                            .url(fileUrl)
                            .languageHints(Arrays.asList("zh"))
                            // .maxPromptAudioLength(10.0)
                            // .extraInput(Collections.singletonMap("enable_preprocess", false))
                            // .extraInput(Collections.singletonMap("enable_volume_normalization", "false"))
                            .build());

            logger.info("Voice creation submitted. Request ID: {}", myVoice.getRequestId());
            logger.info("Generated Voice ID: {}", myVoice.getVoiceId());
        } catch (Exception e) {
            logger.error("Failed to create voice", e);
        }
    }
}
```

使用本地 WAV 音频时，在上述 `try` 代码块内、调用 `create` 前添加以下赋值。更新音色时，也通过 `update` 的 `url` 参数传入 Data URI。将 `sample.wav` 替换为本地音频路径。

<a id="code-block-8"></a>

```java
fileUrl = "data:audio/wav;base64," + java.util.Base64.getEncoder().encodeToString(
        java.nio.file.Files.readAllBytes(java.nio.file.Paths.get("sample.wav")));
```

<a id="查询音色列表"></a>

<a id="h3-jv7s5t6u"></a>

### 查询音色列表

<a id="code-block-9"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.VoiceList;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.Map;

public class Main {
    private static String prefix = "myvoice"; // 请按实际情况进行替换
    private static final Logger logger = LoggerFactory.getLogger(Main.class);

    public static void main(String[] args) {
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        // 未配置环境变量时，将下行替换为：.apiKey("sk-xxx")，即替换为实际的API Key
        try (DashScopeClient client = DashScopeClient.builder()
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build()) {
            // 查询音色
            VoiceList voiceList = client.audio().voices().list(prefix, 0, 10);
            logger.info("List successful. Request ID: {}", voiceList.getRequestId());
            for (Map<String, Object> voice : voiceList.getVoices()) {
                logger.info("Voice Details: {}", voice);
                logger.info("Target model: {}", voice.get("target_model"));
            }
        }
    }
}
```

<a id="查询特定音色"></a>

<a id="h3-jv3h7i8j"></a>

### 查询特定音色

<a id="code-block-10"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.Voice;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class Main {
    private static String voiceId = "qwen-audio-3.1-tts-plus-myvoice-xxx"; // 请按实际情况进行替换
    private static final Logger logger = LoggerFactory.getLogger(Main.class);

    public static void main(String[] args) {
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        // 未配置环境变量时，将下行替换为：.apiKey("sk-xxx")，即替换为实际的API Key
        try (DashScopeClient client = DashScopeClient.builder()
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build()) {
            Voice voice = client.audio().voices().get(voiceId);

            logger.info("Query successful. Request ID: {}", voice.getRequestId());
            logger.info("Voice ID: {}", voice.getVoiceId());
            logger.info("Target model: {}", voice.getTargetModel());
            logger.info("Status: {}", voice.getStatus());
        }
    }
}
```

<a id="更新音色"></a>

<a id="h3-jv8w8x9y"></a>

### 更新音色

<a id="code-block-11"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.VoiceOperationResult;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class Main {
    private static String fileUrl = "https://your-audio-file-url";  // 请按实际情况进行替换
    private static String voiceId = "qwen-audio-3.1-tts-plus-myvoice-xxx"; // 请按实际情况进行替换
    private static final Logger logger = LoggerFactory.getLogger(Main.class);

    public static void main(String[] args) {
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        // 未配置环境变量时，将下行替换为：.apiKey("sk-xxx")，即替换为实际的API Key
        try (DashScopeClient client = DashScopeClient.builder()
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build()) {
            // 更新音色
            VoiceOperationResult result = client.audio().voices().update(voiceId, fileUrl);
            logger.info("Update submitted. Request ID: {}", result.getRequestId());
        }
    }
}
```

<a id="删除音色"></a>

<a id="h3-jv2f5g6h"></a>

### 删除音色

<a id="code-block-12"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.VoiceOperationResult;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class Main {
    private static String voiceId = "qwen-audio-3.1-tts-plus-myvoice-xxx"; // 请按实际情况进行替换
    private static final Logger logger = LoggerFactory.getLogger(Main.class);

    public static void main(String[] args) {
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        // 未配置环境变量时，将下行替换为：.apiKey("sk-xxx")，即替换为实际的API Key
        try (DashScopeClient client = DashScopeClient.builder()
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build()) {
            // 删除音色
            VoiceOperationResult result = client.audio().voices().delete(voiceId);
            logger.info("Deletion submitted. Request ID: {}", result.getRequestId());
        }
    }
}
```

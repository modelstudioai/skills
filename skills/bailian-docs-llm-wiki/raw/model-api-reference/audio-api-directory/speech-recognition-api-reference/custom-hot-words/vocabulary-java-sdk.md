---
source_url: https://help.aliyun.com/zh/model-studio/vocabulary-java-sdk
---

# 定制热词 Java SDK

通过Java SDK管理定制热词列表，包括VocabulariesService类的方法说明与示例代码。

**用户指南：**[提升识别准确率](../../../../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md)。热词列表数量上限等使用限制详见[热词限制与计费](../../../../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md#hw10_limit_h2)。

> **重要**
>
> 新加坡地域的子业务空间暂不支持热词功能。

<a id="接口地址"></a>

<a id="10fe1be1c35re"></a>

## 接口地址

Java SDK 3.x 默认使用**北京地域**（`region("cn-beijing")`）的接口地址。如需切换到其他地域，在构建 `DashScopeClient` 时修改 `region(...)` 即可。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1`

调用时请将`{WorkspaceId}`替换为真实的[Workspace ID](../../../../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1`

调用时请将`{WorkspaceId}`替换为真实的[业务空间ID](../../../../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

> **重要**
>
> 阿里云百炼为华北2（北京）、新加坡地域推出了业务空间专属域名，能够为推理请求提供卓越的性能和更高的稳定性，建议迁移至新域名：
>
> -   华北2（北京）地域：从 `dashscope.aliyuncs.com` 迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
> -   新加坡地域：从 `dashscope-intl.aliyuncs.com` 迁移至 `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
>
> `{WorkspaceId}`需要替换为真实的[Workspace ID](../../../../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。现有域名仍可正常使用。

**切换到新加坡地域**：

<a id="code-block"></a>

```java
import com.alibaba.dashscope.DashScopeClient;

// 切换到新加坡地域：region 指定 ap-southeast-1，workspace 指定业务空间 ID
DashScopeClient client = DashScopeClient.builder()
        .workspace("{WorkspaceId}")
        .region("ap-southeast-1")
        .apiKey(System.getenv("DASHSCOPE_API_KEY"))
        .build();
```

**注意**：

-   不同地域的 API Key 不同，请确保使用对应地域的 API Key
-   地域通过 `region(...)` 配置，作用于当前 `DashScopeClient` 实例的 API 调用

<a id="vocabulariesservice"></a>

<a id="vocabularyservice"></a>

## VocabulariesService

**获取方式**：通过 `DashScopeClient` 实例的 `audio().vocabularies()` 方法获取（类路径：`com.alibaba.dashscope.resources.audio.VocabulariesService`）

**功能**：管理热词列表的生命周期（创建、查询、更新、删除）

<a id="客户端创建"></a>

<a id="cbdefbdc4almq"></a>

### 客户端创建

<a id="code-block-2"></a>

```java
import com.alibaba.dashscope.DashScopeClient;

// SDK 版本需不低于 3.0.0
// 未配置环境变量时，将下行替换为：.apiKey("sk-xxx")，即替换为实际的API Key
try (DashScopeClient client = DashScopeClient.builder()
        .workspace("{WorkspaceId}")
        .region("cn-beijing")
        .apiKey(System.getenv("DASHSCOPE_API_KEY"))
        .build()) {
    // 通过 client.audio().vocabularies() 获取 VocabulariesService 实例后即可调用下方各接口
}
```

`DashScopeClient` 是 SDK 3.x 的同步客户端入口，实现了 `AutoCloseable`，建议配合 try-with-resources 使用。SDK 会自动从环境变量 `DASHSCOPE_API_KEY` 获取 API Key，也可通过 `apiKey(...)` 显式指定；`region(...)` 指定地域（默认为 `cn-beijing`），使用业务空间专属域名时通过 `workspace("{WorkspaceId}")` 指定业务空间 ID。

<a id="create-创建热词列表"></a>

<a id="04c805f2f7bpx"></a>

### create() - 创建热词列表

**方法签名**：

<a id="code-block-3"></a>

```java
public Vocabulary create(VocabularyCreateParams params)
```

入参为 `VocabularyCreateParams` 对象，下表字段通过 Builder 链式设置（`VocabularyCreateParams.builder().targetModel(...).prefix(...).vocabulary(...)`）。

**参数**：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| targetModel | String | 是 | 使用热词列表的语音识别模型，必须与后续调用语音识别接口时使用的模型一致。 |
| prefix | String | 是 | 热词列表自定义前缀，仅允许数字和小写字母，长度不超过10个字符。 |
| vocabulary | List<Map<String, Object>> | 是 | 热词列表，每个Map包含 text、weight、lang 等字段。<br><br>详情请参见[热词对象结构](vocabulary-java-sdk.md)。 |

**返回值**：

| 类型 | 说明 |
| --- | --- |
| Vocabulary | 热词列表对象，包含 vocabularyId 等信息。 |

**异常**：必填参数缺失时抛出 `IllegalArgumentException`；API Key 未设置时 `DashScopeClient` 构建失败。

<a id="list-批量查询热词列表"></a>

<a id="52380e9cb48w4"></a>

### list() - 批量查询热词列表

**方法签名**：

<a id="code-block-4"></a>

```java
public VocabularyList list(String prefix, int pageIndex, int pageSize)
```

**参数**：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| prefix | String | 否 | 热词列表自定义前缀，如果设定则只返回指定前缀的热词列表。 |
| pageIndex | int | 否 | 页码索引，从0开始计数。<br><br>默认值：0。 |
| pageSize | int | 否 | 每页包含数据条数。<br><br>默认值：10。 |

**返回值**：

| 类型 | 说明 |
| --- | --- |
| VocabularyList | 热词列表分页对象，通过 getVocabularies() 获取 List<Map<String, Object>>。 |

**列表项字段（list返回，Map 键）**：

<table><thead><tr><th><p><strong>字段</strong></p></th><th><p><strong>类型</strong></p></th><th><p><strong>说明</strong></p></th></tr></thead><tbody><tr><td><p>vocabularyId</p></td><td><p>String</p></td><td><div><p>热词列表ID。</p></div></td></tr><tr><td><p>gmtCreate</p></td><td><p>String</p></td><td><div><p>创建时间。</p></div></td></tr><tr><td><p>gmtModified</p></td><td><p>String</p></td><td><div><p>修改时间。</p></div></td></tr><tr><td><p>status</p></td><td><p>String</p></td><td><div><p>状态：</p><ul><li><p>OK：可调用</p></li><li><p>UNDEPLOYED：不可调用。</p></li></ul></div></td></tr></tbody></table>

**异常**：必填参数缺失时抛出 `IllegalArgumentException`；API Key 未设置时 `DashScopeClient` 构建失败。

<a id="get-查询热词列表"></a>

<a id="1bfc8cc687iyp"></a>

### get() - 查询热词列表

**方法签名**：

<a id="code-block-5"></a>

```java
public Vocabulary get(String vocabularyId)
```

**参数**：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| vocabularyId | String | 是 | 需要查询的热词列表ID。 |

**返回值**：

| 类型 | 说明 |
| --- | --- |
| Vocabulary | 热词列表对象，包含详细信息。 |

**响应字段（query返回）**：

<table><thead><tr><th><p><strong>字段</strong></p></th><th><p><strong>类型</strong></p></th><th><p><strong>说明</strong></p></th></tr></thead><tbody><tr><td><p>vocabulary</p></td><td><p>List&lt;Map&lt;String, Object&gt;&gt;</p></td><td><p>热词列表内容</p></td></tr><tr><td><p>targetModel</p></td><td><p>String</p></td><td><div><p>使用热词列表的语音识别模型，必须与后续调用语音识别接口时使用的模型一致。</p></div></td></tr><tr><td><p>gmtCreate</p></td><td><p>String</p></td><td><div><p>创建时间。</p></div></td></tr><tr><td><p>gmtModified</p></td><td><p>String</p></td><td><div><p>修改时间。</p></div></td></tr><tr><td><p>status</p></td><td><p>String</p></td><td><div><p>状态：</p><ul><li><p>OK：可调用</p></li><li><p>UNDEPLOYED：不可调用。</p></li></ul></div></td></tr></tbody></table>

**异常**：必填参数缺失时抛出 `IllegalArgumentException`；API Key 未设置时 `DashScopeClient` 构建失败。

<a id="update-更新热词列表"></a>

<a id="c0ad86c84f1wy"></a>

### update() - 更新热词列表

**方法签名**：

<a id="code-block-6"></a>

```java
public JobStatus update(String vocabularyId, List<Map<String, Object>> vocabulary)
```

**参数**：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| vocabularyId | String | 是 | 需要更新的热词列表ID。 |
| vocabulary | List<Map<String, Object>> | 是 | 新的热词列表，将完全替换原有内容。 |

**返回值**：`JobStatus` 对象，通过 `getRequestId()` 获取请求ID。

**异常**：必填参数缺失时抛出 `IllegalArgumentException`；API Key 未设置时 `DashScopeClient` 构建失败。

<a id="delete-删除热词列表"></a>

<a id="c3a11856fex14"></a>

### delete() - 删除热词列表

**方法签名**：

<a id="code-block-7"></a>

```java
public JobStatus delete(String vocabularyId)
```

**参数**：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| vocabularyId | String | 是 | 需要删除的热词列表ID。 |

**返回值**：`JobStatus` 对象，通过 `getRequestId()` 获取请求ID。

**异常**：必填参数缺失时抛出 `IllegalArgumentException`；API Key 未设置时 `DashScopeClient` 构建失败。

<a id="vocabulary-类"></a>

<a id="d5e707c526ky7"></a>

## Vocabulary 类

**类路径**：`com.alibaba.dashscope.types.audio.Vocabulary`

**功能**：热词列表对象，封装热词列表 ID 与内容

<a id="主要方法"></a>

<a id="eb463784278o7"></a>

### 主要方法

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| getVocabularyId() | String | 获取热词列表ID。 |
| getVocabulary() | List<Map<String, Object>> | 获取热词列表内容。 |
| getRequestId() | String | 获取请求ID。 |
| getStatusCode() | int | 获取HTTP状态码。 |
| getCode() | String | 获取错误码（调用失败时）。 |
| getMessage() | String | 获取错误信息（调用失败时）。 |

<a id="热词对象结构"></a>

<a id="31dbabc25dse7"></a>

## 热词对象结构

**用于**`vocabulary`**参数的字段定义（Java 侧为 Map 的键）**：

<table><thead><tr><th><p><strong>字段</strong></p></th><th><p><strong>类型</strong></p></th><th><p><strong>必填</strong></p></th><th><p><strong>说明</strong></p></th></tr></thead><tbody><tr><td><p>text</p></td><td><p>String</p></td><td><p>是</p></td><td><div><p>热词文本。</p><p>热词文本的语言必须在所选模型的支持范围内，不同模型支持的语言各不相同。</p><p>热词用于提升识别的准确率，请使用实际词语而非任意字符组合。</p><p>长度限制：含非 ASCII 字符时不超过 15 个字符；纯 ASCII 时空格分隔片段不超过 7 个。</p></div></td></tr><tr><td><p>weight</p></td><td><p>int</p></td><td><p>是</p></td><td><div><p>热词权重。</p><p>普通热词：取值为 1～5，常用值为 4。权重越高，模型越倾向于输出该词，但权重过高可能导致其他词识别不准确。</p><p>超级热词：仅<a href="../../../../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md#hw08_weight_h3">部分模型</a>支持。将权重设为 50 可提高该词的召回率。每个热词列表最多可设置 50 个超级热词。</p></div></td></tr><tr><td><p>lang</p></td><td><p>String</p></td><td><p>否</p></td><td><div><p>待识别音频的语言代码。设置后，系统将对指定语种进行热词识别增强。如果无法提前确定语种，可不设置，模型会自动识别语种。</p><p>取值范围（因模型而异）：</p><ul><li><p>Paraformer：</p><ul><li><p>zh: 中文</p></li><li><p>en: 英文</p></li><li><p>ja: 日语</p></li><li><p>yue: 粤语</p></li><li><p>ko: 韩语</p></li><li><p>de：德语</p></li><li><p>fr：法语</p></li><li><p>ru：俄语</p></li></ul></li><li><p>Fun-ASR：</p><ul><li><p>zh: 中文</p></li><li><p>en: 英文</p></li><li><p>ja: 日语</p></li></ul></li></ul></div></td></tr></tbody></table>

<a id="示例代码"></a>

<a id="java-sdk-examples-title"></a>

## 示例代码

<a id="创建热词列表"></a>

<a id="java-example-create-title"></a>

### 创建热词列表

<a id="code-block-8"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.Vocabulary;
import com.alibaba.dashscope.types.audio.VocabularyCreateParams;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class Main {
    public static void main(String[] args) {
        String targetModel = "fun-asr";

        // 热词列表：每个 Map 包含 text、weight、lang 等字段
        List<Map<String, Object>> vocabulary = new ArrayList<>();
        for (String text : Arrays.asList("吴贻弓", "阙里人家")) {
            Map<String, Object> word = new HashMap<>();
            word.put("text", text);
            word.put("weight", 4);
            vocabulary.add(word);
        }

        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
        // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
        try (DashScopeClient client = DashScopeClient.builder()
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build()) {
            Vocabulary result = client.audio().vocabularies().create(
                    VocabularyCreateParams.builder()
                            .targetModel(targetModel)
                            .prefix("testpfx")
                            .vocabulary(vocabulary)
                            .build());
            System.out.println("热词列表ID：" + result.getVocabularyId());
        }
    }
}
```

<a id="批量查询热词列表"></a>

<a id="java-example-list-title"></a>

### 批量查询热词列表

<a id="code-block-9"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.VocabularyList;
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;

public class Main {
    public static void main(String[] args) {
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
        // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
        try (DashScopeClient client = DashScopeClient.builder()
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build()) {
            // 查询时 prefix 传 null 表示不过滤前缀；页码索引从 0 开始
            VocabularyList vocabularyList = client.audio().vocabularies().list("testpfx", 0, 10);
            Gson gson = new GsonBuilder()
                    .setPrettyPrinting()
                    .create();
            System.out.println("热词列表：" + gson.toJson(vocabularyList.getVocabularies()));
        }
    }
}
```

<a id="查询热词列表"></a>

<a id="java-example-query-title"></a>

### 查询热词列表

<a id="code-block-10"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.Vocabulary;
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;

public class Main {
    public static void main(String[] args) {
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
        // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
        try (DashScopeClient client = DashScopeClient.builder()
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build()) {
            // 查询时替换为实际的热词列表ID
            Vocabulary vocabulary = client.audio().vocabularies().get("vocab-testpfx-xxxx");
            Gson gson = new GsonBuilder()
                    .setPrettyPrinting()
                    .create();
            System.out.println("热词列表：" + gson.toJson(vocabulary.getVocabulary()));
        }
    }
}
```

<a id="更新热词列表"></a>

<a id="java-example-update-title"></a>

### 更新热词列表

<a id="code-block-11"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.common.JobStatus;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class Main {
    public static void main(String[] args) {
        // 新的热词列表，将完全替换原有内容
        List<Map<String, Object>> vocabulary = new ArrayList<>();
        for (String text : Arrays.asList("吴贻弓", "阙里人家")) {
            Map<String, Object> word = new HashMap<>();
            word.put("text", text);
            word.put("weight", 4);
            word.put("lang", "zh");
            vocabulary.add(word);
        }

        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
        // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
        try (DashScopeClient client = DashScopeClient.builder()
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build()) {
            // 替换为实际的热词列表ID
            JobStatus status = client.audio().vocabularies().update("vocab-testpfx-xxx", vocabulary);
            System.out.println("更新完成，请求ID：" + status.getRequestId());
        }
    }
}
```

<a id="删除热词列表"></a>

<a id="java-example-delete-title"></a>

### 删除热词列表

<a id="code-block-12"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.common.JobStatus;

public class Main {
    public static void main(String[] args) {
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
        // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
        try (DashScopeClient client = DashScopeClient.builder()
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build()) {
            // 删除时替换为实际的热词列表ID
            JobStatus status = client.audio().vocabularies().delete("vocab-testpfx-xxxx");
            System.out.println("删除完成，请求ID：" + status.getRequestId());
        }
    }
}
```

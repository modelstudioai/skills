---
source_url: https://help.aliyun.com/zh/model-studio/document-information-extraction
---

# 信息抽取

本文为您介绍通义数据挖掘信息抽取API的语法及示例。

<a id="请求语法"></a>

<a id="fc7e5abcedu3y"></a>

## 请求语法

<a id="code-block"></a>

```bash
POST /zhiwen-chat/extraction HTTP/1.1
```

<a id="请求参数"></a>

<a id="7ee89e9538w3k"></a>

## 请求参数

| 名称 | 类型 | 必填 | 描述 | 示例值 |
| --- | --- | --- | --- | --- |
| capabilityType | string | 是 | 能力类型<br><br>招投标抽取：BID\_EXTRACTION 简历抽取：RESUME\_EXTRACTION<br><br>实体抽取：ENTITY\_EXTRACTION | ENTITY\_EXTRACTION |
| userPrompt | string | 是 | 提示词 | 你是一个专门用于命名实体识别（Named Entity Recognition, NER）的AI助手。你的任务是从给定的文本中，精准地抽取出文档里面所有出现的人名、地名和组织机构名，并按照指定的字典格式进行组织。 |
| fileIdList | array | 是 | 文档ID列表 | \[<br><br>"file\_zhiwen\_XXX"<br><br>\] |
| stream | boolean | 是 | 是否流式返回 | true |

<a id="返回参数"></a>

<a id="e4d7abfd02lfi"></a>

## 返回参数

| 名称 | 类型 | 描述 |
| --- | --- | --- |
| output | object |  |
| \-choices | array |  |
| \-finishReason | string | 结束原因 |
| \-message | object | 消息体 |
| \-role | string | 角色 |
| \-content | string | 消息内容 |
| requestId | string | 请求ID |
| usage | object | token使用信息 |
| \-inputTokens | int | 输入token数量 |
| \-outputTokens | int | 输出token数量 |
| \-totalTokens | int | 总token数量 |

<a id="示例"></a>

<a id="f3d8cb046admd"></a>

## 示例

<a id="调用示例"></a>

<a id="4ac0894bfbw7u"></a>

### 调用示例

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

python

<a id="code-code-group-python"></a>

```python
import os
import requests

'''
API名称：信息抽取
API路径：https://dashscope.aliyuncs.com/api/v2/apps/zhiwen-chat/extraction
环境要求：Python >= 3.7
'''

url = "https://dashscope.aliyuncs.com/api/v2/apps/zhiwen-chat/extraction"
request_headers = {
    "Authorization": os.environ.get("DASHSCOPE_API_KEY"),  # 如果您没有配置环境变量，请在此处替换您的API-KEY
    "Content-Type": "application/json"
}
# 信息抽取
# 招投标抽取：BID_EXTRACTION 简历抽取：RESUME_EXTRACTION 实体抽取：ENTITY_EXTRACTION
request_body = {
    "capabilityType": "ENTITY_EXTRACTION",
    "userPrompt": "你是一个专门用于命名实体识别（Named Entity Recognition, NER）的AI助手。你的任务是从给定的文本中，精准地抽取出文档里面所有出现的人名、地名和组织机构名，并按照指定的字典格式进行组织。",
    "stream": True,
    "fileIdList": [
        "file_zhiwen_XXX"  # 替换为你的文档ID
    ]
}

with requests.post(url, json=request_body, headers=request_headers) as response:
    if request_body["stream"]:
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith('data:'):
                    print("Received:", line[5:].strip())
    else:
        print("Received:", response.json())
```

<a id="fig-code-group-java-tab"></a>

java

<a id="code-code-group-java"></a>

```java
import com.fasterxml.jackson.databind.ObjectMapper;
import org.apache.http.HttpEntity;
import org.apache.http.client.config.RequestConfig;
import org.apache.http.client.methods.CloseableHttpResponse;
import org.apache.http.client.methods.HttpPost;
import org.apache.http.entity.StringEntity;
import org.apache.http.impl.client.CloseableHttpClient;
import org.apache.http.impl.client.HttpClients;
import org.apache.http.util.EntityUtils;
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.util.HashMap;
import java.util.Map;

/**
 * API名称：信息抽取
 * API路径：https://dashscope.aliyuncs.com/api/v2/apps/zhiwen-chat/extraction
 * 环境要求：Java 8及以上
 */
public class ExtractionDemo {
    // Step 1. API 地址和配置
    private static final String API_KEY = System.getenv("DASHSCOPE_API_KEY");    // 填写百炼平台的 API KEY
    private static final String API_URL = "https://dashscope.aliyuncs.com/api/v2/apps/zhiwen-chat/extraction";
    private static final String CHARSET = "UTF-8";
    private static final ObjectMapper objectMapper = new ObjectMapper();

    public static void main(String[] args) throws IOException, InterruptedException {
        // Step 2. 请求参数配置
        // 文档上传API  返回的fileId字段（格式：file_zhiwen_XXX）
        String fileId = "file_zhiwen_XXX";
        // 自定义Prompt：可根据业务需求修改，示例可参考通义智文轻应用[效果调试]页面
        String userPrompt = "你是一个专门用于命名实体识别（Named Entity Recognition, NER）的AI助手。你的任务是从给定的文本中，精准地抽取出文档里面所有出现的人名、地名和组织机构名，并按照指定的字典格式进行组织。";
        // 是否流式：是
        boolean isStreaming = true;

        // Step 3. 构建请求体
        Map<String, Object> requestBodyMap = new HashMap<>();
        requestBodyMap.put("capabilityType", "ENTITY_EXTRACTION");  //招投标抽取：BID_EXTRACTION; 简历抽取：RESUME_EXTRACTION;实体抽取：ENTITY_EXTRACTION
        requestBodyMap.put("userPrompt", userPrompt);
        requestBodyMap.put("stream", isStreaming);
        requestBodyMap.put("fileIdList", new String[]{fileId});
        String requestBody = objectMapper.writeValueAsString(requestBodyMap);

        // Step 4. 配置请求超时时间
        RequestConfig requestConfig = RequestConfig.custom().setConnectTimeout(30 * 1000).build();

        // Step 5. 执行请求，根据业务需要选择：流式请求 或 非流式请求
        try (CloseableHttpClient httpClient = HttpClients.custom()
                .setDefaultRequestConfig(requestConfig)
                .build()) {

            // 构造 HTTP POST 请求
            HttpPost httpPost = new HttpPost(API_URL);
            buildRequestHeaders(httpPost, requestBody);

            // 执行请求：本示例采用流式输出，可根据业务配置stream参数
            buildStreamingRequest(httpClient, httpPost); // 流式请求
            // buildNonStreamingRequest(httpClient, httpPost); // 非流式请求
        }
    }

    /**
     * 构建通用请求头
     *
     * @param httpPost HTTP请求对象
     * @param requestBody 请求体字符串
     */
    private static void buildRequestHeaders(HttpPost httpPost, String requestBody) {
        httpPost.setHeader("Authorization", API_KEY);
        httpPost.setHeader("Content-Type", "application/json");
        httpPost.setEntity(new StringEntity(requestBody, CHARSET));
    }

    /**
     * 构建流式请求
     * @param client HTTP客户端
     * @param httpPost HTTP请求对象
     * @return 异步执行的CompletableFuture对象
     */
    private static void buildStreamingRequest(CloseableHttpClient client, HttpPost httpPost) {
        System.out.println("流式请求:");
        try (CloseableHttpResponse response = client.execute(httpPost)) {
            HttpEntity entity = response.getEntity();
            int statusCode = response.getStatusLine().getStatusCode();
            if (statusCode == 200 && entity != null) {
                try (InputStream inputStream = entity.getContent();
                     BufferedReader reader = new BufferedReader(new InputStreamReader(inputStream))) {
                    String line;
                    while ((line = reader.readLine()) != null) {
                        if (line.startsWith("data:")) {
                            String json = line.substring(5).trim();
                            System.out.println(json);
                        }
                    }
                }
            } else {
                String errorBody = EntityUtils.toString(response.getEntity());
                System.err.println("请求失败: " + errorBody);
            }
        } catch (IOException e) {
            System.err.println("请求失败: " + e.getMessage());
            e.printStackTrace();
        }
    }

    /**
     * 构建非流式请求
     * @param client HTTP客户端
     * @param httpPost HTTP请求对象
     * @throws IOException 当网络请求或数据读取发生错误时
     */
    private static void buildNonStreamingRequest(CloseableHttpClient client, HttpPost httpPost) throws IOException {
        System.out.println("非流式请求:");
        try (CloseableHttpResponse response = client.execute(httpPost)) {
            HttpEntity entity = response.getEntity();
            if (entity == null) {
                System.err.println("响应体为空");
                return;
            }
            int statusCode = response.getStatusLine().getStatusCode();
            if (statusCode == 200 && entity != null){
                String responseBody = EntityUtils.toString(entity);
                System.out.println(responseBody);
            }else{
                String errorBody = EntityUtils.toString(entity);
                System.err.println("请求失败: " + errorBody);
            }
        }catch (IOException e) {
            System.err.println("请求失败: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
```

<a id="正常返回示例"></a>

<a id="fb70f84389k08"></a>

### 正常返回示例

`JSON`格式

<a id="code-block-2"></a>

```json
{
  "output": {
    "choices": [{
      "finishReason": "stop",
      "message": {
        "role": "assistant",
        "content": "好的，我将从给定的文本中抽取出所有的人名、地名和组织机构名，并按照指定的字典格式进行组织：文档信息抽取结果。"
      }
    }]
  },
  "requestId": "60a9c0f4-9414-9c94-81f3-f487f7769c9a",
  "usage": {
    "inputTokens": 100,
    "outputTokens": 100,
    "totalTokens": 200
  }
}
```

<a id="错误码"></a>

<a id="90bc3eb804i3l"></a>

## 错误码

请参见[错误码-通义数据挖掘](docmining-error-code-d4361ce416c8ad2d.md)。

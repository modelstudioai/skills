---
source_url: https://help.aliyun.com/zh/model-studio/vision
---

# 图像与视频理解

视觉理解模型可以根据您传入的图片或视频进行回答，支持单图或多图的输入，适用于图像描述、视觉问答、物体定位等多种任务。

<a id="快速开始"></a>

<a id="239ad42477toq"></a>

## 快速开始

用 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 设置环境变量 `DASHSCOPE_API_KEY`，用同地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace) 替换 `{WorkspaceId}`。

<a id="bc67a9a2bd2of"></a>

[如何传入本地文件](#d987f8de5395x) · [图像限制](#8211ccbe85avh) · [深度思考](deep-thinking.md#5a3fefa9786lt) · [其他地域的接入地址](../../get-started-with-models/regions.md)

<a id="sec-tabs"></a>

<a id="responses"></a>

<a id="responses-h4"></a>

#### Responses

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
inputs = [{
    "role": "user",
    "content": [
        {"type": "input_image", "image_url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg"},
        {"type": "input_text", "text": "图中描绘的是什么景象？"}
    ]
}]
response = client.responses.create(
    model="qwen4-max",
    input=inputs,
    reasoning={"effort": "none"},
)
print(response.output_text)
```

<a id="fig-code-group-node-js-tab"></a>

Node.js

<a id="code-code-group-node-js"></a>

```javascript
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.DASHSCOPE_API_KEY,
  baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
});
const response = await client.responses.create({
  model: "qwen4-max",
  input: [{
    role: "user",
    content: [
      {type: "input_image", image_url: "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg"},
      {type: "input_text", text: "图中描绘的是什么景象？"}
    ],
  }],
  reasoning: { effort: "none" },
});
console.log(response.output_text);
```

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen4-max",
    "reasoning": {"effort": "none"},
    "input": [{
      "role": "user",
      "content": [
        {"type": "input_image", "image_url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg"},
        {"type": "input_text", "text": "图中描绘的是什么景象？"}
      ]
    }]
  }'
```

<a id="dashscope"></a>

<a id="dashscope-h4"></a>

#### DashScope

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
import os
import dashscope

# 以下为华北2（北京）地域的配置，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    # 若没有配置环境变量， 请用百炼API Key将下行替换为： api_key ="sk-xxx"
    # 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

messages = [
{
    "role": "user",
    "content": [
    {"image": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg"},
    {"text": "图中描绘的是什么景象?"}]
}]
response = client.multimodal.chat.create(
    model='qwen4-max',
    messages=messages
)
print(response.output_text)
```

<a id="fig-code-group-2-java-tab"></a>

Java

<a id="code-code-group-2-java"></a>

```java
// DashScope Java SDK 2.x（com.alibaba:dashscope-sdk-java:2.23.8）
// 使用 3.0.0 时，将本文 Java 示例中的 import com.alibaba.dashscope. 替换为 import com.alibaba.dashscope.legacy_2x.
import java.util.Arrays;
import java.util.Collections;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversation;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationParam;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationResult;
import com.alibaba.dashscope.common.MultiModalMessage;
import com.alibaba.dashscope.common.Role;
import com.alibaba.dashscope.exception.ApiException;
import com.alibaba.dashscope.exception.NoApiKeyException;
import com.alibaba.dashscope.exception.UploadFileException;
import com.alibaba.dashscope.utils.JsonUtils;
import com.alibaba.dashscope.utils.Constants;

public class Main {

    // 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
    static {Constants.baseHttpApiUrl="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";}

    public static void simpleMultiModalConversationCall()
            throws ApiException, NoApiKeyException, UploadFileException {
        MultiModalConversation conv = new MultiModalConversation();
        MultiModalMessage userMessage = MultiModalMessage.builder().role(Role.USER.getValue())
                .content(Arrays.asList(
                        Collections.singletonMap("image", "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg"),
                        Collections.singletonMap("text", "图中描绘的是什么景象?"))).build();
        MultiModalConversationParam param = MultiModalConversationParam.builder()
                 // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
                 // 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .model("qwen4-max")
                .messages(Arrays.asList(userMessage))
                .build();
        MultiModalConversationResult result = conv.call(param);
        System.out.println(result.getOutput().getChoices().get(0).getMessage().getContent().get(0).get("text"));
    }
    public static void main(String[] args) {
        try {
            simpleMultiModalConversationCall();
        } catch (ApiException | NoApiKeyException | UploadFileException e) {
            System.out.println(e.getMessage());
        }
        System.exit(0);
    }
}
```

<a id="fig-code-group-2-curl-tab"></a>

curl

<a id="code-code-group-2-curl"></a>

```bash
# ======= 重要提示 =======
# 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
# 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
# === 执行时请删除该注释 ===

curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
-d '{
    "model": "qwen4-max",
    "input":{
        "messages":[
            {
                "role": "user",
                "content": [
                    {"image": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg"},
                    {"text": "图中描绘的是什么景象?"}
                ]
            }
        ]
    }
}'
```

<a id="accordion-dashscope-cli"></a>

DashScope CLI

<a id="code-block"></a>

```bash
export DASHSCOPE_API_KEY="your-api-key"
# 将 {WorkspaceId} 替换为业务空间ID，cn-beijing 替换为对应地域（新加坡: ap-southeast-1, 美东: us-east-1）
export DASHSCOPE_HTTP_BASE_URL="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1"
dashscope1 multimodal-conversation create -m qwen4-max \
  --image "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg" \
  -t "图中描绘的是什么景象?"
```

[Base URL 总览](../../../model-api-reference/preparations/base-url.md) · [DashScope SDK Expert](../../../model-api-reference/preparations/dashscope-sdk-expert.md)

<a id="49a7e3a52dvfc"></a>

<a id="658f477d492r6"></a>

<a id="j8ares0vl0h3"></a>

<a id="5ca6d0eb82hou"></a>

<a id="cf2d99de90omv"></a>

<a id="4558f285c9lfa"></a>

<a id="2440df919afj4"></a>

<a id="code-block-2"></a>

```text
一个人和一只狗坐在海滩上。狗把前爪搭在人的手上，背后是大海。
```

<a id="模型效果"></a>

<a id="80adce42ceyce"></a>

## 模型效果

<a id="sec-tabs-2"></a>

<a id="图像问答"></a>

<a id="图像问答-h4"></a>

#### 图像问答

**选择照片标题**

<a id="eaa3213775aft"></a>

|  |  |
| --- | --- |
| ![海边的人和狗](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg) | **提问**<br><br>给这张照片起标题，“追飞盘”和“击掌”哪个更贴切？从动作上说明理由。<br><br>**回答示例**<br><br>“击掌”。狗坐在沙滩上，抬起一只前爪，女孩伸手相迎。画面中没有飞盘。 |

**解答几何题**

<a id="a61d0880cadlh"></a>

<table><tbody><tr><td><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7372672671/p1025120.webp" alt="圆与弦的几何题"></td><td><p><strong>提问</strong></p><p>求圆心 O 到直线 AP 的距离和弦 EF 的长度。</p><p><strong>回答示例</strong></p><ol><li>直径 DB 为 10 cm，半径为 5 cm。AO = AD + DO = 3 + 5 = 8 cm。</li><li>从 O 向 AP 作垂线，垂足为 M。OM = 8 × sin 30° = 4 cm。</li><li>垂径平分弦，EM = √(5² − 4²) = 3 cm，所以 EF = 6 cm。</li></ol></td></tr></tbody></table>

<a id="票据与文档"></a>

<a id="票据与文档-h4"></a>

#### 票据与文档

**提取车票信息**

<a id="e05d272df05ya"></a>

提取票据上的九个字段，按原文输出 JSON。车次和座号用字符串表示，保留前导零。

<table><tbody><tr><td><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7372672671/p1025119.webp" alt="客车票"></td><td><a id="code-block-3"></a><pre class="language-json"><code>{
  &quot;发票代码&quot;: &quot;221021325353&quot;,
  &quot;发票号码&quot;: &quot;10283819&quot;,
  &quot;到站&quot;: &quot;开发区&quot;,
  &quot;燃油费&quot;: &quot;2.0&quot;,
  &quot;票价&quot;: &quot;8.00&lt;全&gt;&quot;,
  &quot;乘车日期&quot;: &quot;2013-06-29&quot;,
  &quot;开车时间&quot;: &quot;流水&quot;,
  &quot;车次&quot;: &quot;040&quot;,
  &quot;座号&quot;: &quot;371&quot;
}
</code></pre></td></tr></tbody></table>

**解析文档版面**

<a id="f8b915bc4fr3c"></a>

将扫描件或图片型 PDF 转为 QwenVL HTML 或 Markdown，保留表格和图形的位置。

提示词 `qwenvl html` 或 `qwenvl markdown`

|  |  |
| --- | --- |
| **文档原图**<br><br>![文档原图](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7372672671/p1025129.png) | **版面识别结果**<br><br>![版面识别结果](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7372672671/p1025130.webp) |

<a id="文案与代码"></a>

<a id="文案与代码-h4"></a>

#### 文案与代码

**撰写海报文案**

<a id="b4804b8fd0vzw"></a>

|  |  |
| --- | --- |
| ![中秋海报](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7372672671/p1025118.webp) | **提问**<br><br>以兔子为主角，写两句中秋海报文案，一句俏皮，一句温馨。<br><br>**回答示例**<br><br>月亮还没啃一口，兔子先把月饼偷走了。<br><br>月光落在兔耳朵上，团圆就在今晚。 |

**生成网页代码**

<a id="2c9ebdd43foc6"></a>

将图中的物品按原顺序做成两行四列的网页按钮。用 HTML 和 CSS 实现。

<table><tbody><tr><td><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7372672671/p1025117.webp" alt="沙滩图标"></td><td><a id="code-block-4"></a><pre class="language-html"><code>&lt;div style=&quot;display:grid;grid-template-columns:repeat(4,1fr)&quot;&gt;
  &lt;button&gt;棕榈树&lt;/button&gt;
  &lt;button&gt;海星&lt;/button&gt;
  &lt;button&gt;太阳镜&lt;/button&gt;
  &lt;button&gt;遮阳帽&lt;/button&gt;
  &lt;button&gt;沙堡&lt;/button&gt;
  &lt;button&gt;救生圈&lt;/button&gt;
  &lt;button&gt;沙滩球&lt;/button&gt;
  &lt;button&gt;沙滩椅&lt;/button&gt;
&lt;/div&gt;
</code></pre></td></tr></tbody></table>

<a id="物体定位"></a>

<a id="物体定位-h4"></a>

#### 物体定位

<a id="9bc20a10d7lig"></a>

**二维定位**

找出图中的绿色蔬菜。以左上角为原点，将横纵坐标归一化到 0 至 1000，用 JSON 返回边界框。

<table><tbody><tr><td><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7372672671/p1025125.webp" alt="餐桌上的菜品"></td><td><a id="code-block-5"></a><pre class="language-json"><code>[
  {
    &quot;bbox_2d&quot;: [758, 209, 984, 449],
    &quot;label&quot;: &quot;绿色蔬菜&quot;
  },
  {
    &quot;bbox_2d&quot;: [3, 462, 195, 656],
    &quot;label&quot;: &quot;绿色蔬菜&quot;
  }
]
</code></pre></td></tr></tbody></table>

如需中心点，可要求模型用 XML 返回 `point` 坐标。 [将检测框绘制到原图](#draw-vision-boxes)

**三维定位**

找出路上的汽车，预测每辆车的三维位置、尺寸和朝向。

|  |  |
| --- | --- |
| **街景**<br><br>![街景](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7372672671/p1025127.webp) | **车辆三维框**<br><br>![车辆三维框](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7372672671/p1025128.webp) |

返回格式

<a id="code-block-6"></a>

```text
[{"bbox_3d": [x_center, y_center, z_center, x_size, y_size, z_size, roll, pitch, yaw], "label": "category"}]
```

<a id="视频理解"></a>

<a id="视频理解-h4"></a>

#### 视频理解

<a id="a470b3db9ecq6"></a>

<table><tbody><tr><td><p>按动作拆分仓库视频。用 JSON 返回每段的开始时间、结束时间和动作，时间格式为 HH:mm:ss。</p></td><td><a id="code-block-7"></a><pre class="language-json"><code>{
  &quot;events&quot;: [
    {&quot;start_time&quot;: &quot;00:00:00&quot;, &quot;end_time&quot;: &quot;00:00:05&quot;, &quot;event&quot;: &quot;拿着包裹走到桌前，放在纸箱上。&quot;},
    {&quot;start_time&quot;: &quot;00:00:05&quot;, &quot;end_time&quot;: &quot;00:00:15&quot;, &quot;event&quot;: &quot;拿起扫码枪扫描标签，再把扫码枪放回支架。&quot;},
    {&quot;start_time&quot;: &quot;00:00:15&quot;, &quot;end_time&quot;: &quot;00:00:21&quot;, &quot;event&quot;: &quot;移开纸箱，拿起笔记录。&quot;}
  ]
}
</code></pre></td></tr></tbody></table>

<a id="核心能力"></a>

<a id="cf8d3e346ck1a"></a>

<a id="db2fd7cf70nq5"></a>

## 核心能力

<a id="多图像输入"></a>

<a id="52fbb68d50xfi"></a>

### 多图像输入

对比商品或处理多页文档时，将图片按顺序放入同一条用户消息的 `content` 数组。图片和文本的总 Token 数必须小于模型的最大输入长度。

<a id="sec-tabs-3"></a>

<a id="responses-2"></a>

<a id="responses-2-h4"></a>

#### Responses

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-python-tab"></a>

Python

<a id="code-code-group-3-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
inputs = [{
    "role": "user",
    "content": [
        {"type": "input_image", "image_url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg"},
        {"type": "input_image", "image_url": "https://dashscope.oss-cn-beijing.aliyuncs.com/images/tiger.png"},
        {"type": "input_text", "text": "这些图分别描绘了什么？"}
    ]
}]
response = client.responses.create(
    model="qwen4-max",
    input=inputs,
    reasoning={"effort": "none"},
)
print(response.output_text)
```

<a id="fig-code-group-3-node-js-tab"></a>

Node.js

<a id="code-code-group-3-node-js"></a>

```javascript
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.DASHSCOPE_API_KEY,
  baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
});
const response = await client.responses.create({
  model: "qwen4-max",
  input: [{
    role: "user",
    content: [
      {type: "input_image", image_url: "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg"},
      {type: "input_image", image_url: "https://dashscope.oss-cn-beijing.aliyuncs.com/images/tiger.png"},
      {type: "input_text", text: "这些图分别描绘了什么？"}
    ],
  }],
  reasoning: { effort: "none" },
});
console.log(response.output_text);
```

<a id="fig-code-group-3-curl-tab"></a>

curl

<a id="code-code-group-3-curl"></a>

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen4-max",
    "reasoning": {"effort": "none"},
    "input": [{
      "role": "user",
      "content": [
        {"type": "input_image", "image_url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg"},
        {"type": "input_image", "image_url": "https://dashscope.oss-cn-beijing.aliyuncs.com/images/tiger.png"},
        {"type": "input_text", "text": "这些图分别描绘了什么？"}
      ]
    }]
  }'
```

<a id="dashscope-2"></a>

<a id="dashscope-2-h4"></a>

#### DashScope

<a id="fig-code-group-4"></a>

<a id="fig-code-group-4-python-tab"></a>

Python

<a id="code-code-group-4-python"></a>

```python
import os
import dashscope

# 以下为华北2（北京）地域的配置，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx"
    # 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

messages = [
    {
        "role": "user",
        "content": [
            {"image": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg"},
            {"image": "https://dashscope.oss-cn-beijing.aliyuncs.com/images/tiger.png"},
            {"text": "这些图描绘了什么内容?"}
        ]
    }
]

response = client.multimodal.chat.create(
    model='qwen4-max',
    messages=messages
)

print(response.output_text)
```

<a id="fig-code-group-4-java-tab"></a>

Java

<a id="code-code-group-4-java"></a>

```java
import java.util.Arrays;
import java.util.Collections;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversation;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationParam;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationResult;
import com.alibaba.dashscope.common.MultiModalMessage;
import com.alibaba.dashscope.common.Role;
import com.alibaba.dashscope.exception.ApiException;
import com.alibaba.dashscope.exception.NoApiKeyException;
import com.alibaba.dashscope.exception.UploadFileException;
import java.util.HashMap;
import com.alibaba.dashscope.utils.Constants;

public class Main {

    // 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
    static {Constants.baseHttpApiUrl="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";}

    public static void simpleMultiModalConversationCall()
            throws ApiException, NoApiKeyException, UploadFileException {
        MultiModalConversation conv = new MultiModalConversation();
        MultiModalMessage userMessage = MultiModalMessage.builder().role(Role.USER.getValue())
                .content(Arrays.asList(
                        Collections.singletonMap("image", "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg"),
                        Collections.singletonMap("image", "https://dashscope.oss-cn-beijing.aliyuncs.com/images/tiger.png"),
                        Collections.singletonMap("text", "这些图描绘了什么内容?"))).build();
        MultiModalConversationParam param = MultiModalConversationParam.builder()
                // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
               // 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .model("qwen4-max")
                .messages(Arrays.asList(userMessage))
                .build();
        MultiModalConversationResult result = conv.call(param);
        System.out.println(result.getOutput().getChoices().get(0).getMessage().getContent().get(0).get("text"));    }
    public static void main(String[] args) {
        try {
            simpleMultiModalConversationCall();
        } catch (ApiException | NoApiKeyException | UploadFileException e) {
            System.out.println(e.getMessage());
        }
        System.exit(0);
    }
}
```

<a id="fig-code-group-4-curl-tab"></a>

curl

<a id="code-code-group-4-curl"></a>

```bash
# ======= 重要提示 =======
# 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
# 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
# === 执行时请删除该注释 ===

curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model": "qwen4-max",
    "input":{
        "messages":[
            {
                "role": "user",
                "content": [
                    {"image": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg"},
                    {"image": "https://dashscope.oss-cn-beijing.aliyuncs.com/images/tiger.png"},
                    {"text": "这些图展现了什么内容？"}
                ]
            }
        ]
    }
}'
```

<a id="d392962384w58"></a>

<a id="c6fd075d77k7j"></a>

<a id="fa10af0058saz"></a>

<a id="dfe8edf8fb33d"></a>

<a id="987558943doya"></a>

<a id="4ec743ca3f43d"></a>

<a id="code-block-8"></a>

```text
第一张图中，一个人和一只狗在海滩上握手。第二张图中，一只老虎在森林里行走。
```

<a id="视频理解-2"></a>

<a id="80dbf6ca8fh6s"></a>

### 视频理解

可传入视频文件或按时间顺序排列的视频帧。文件大小、时长和帧数要求见[视频限制](#video-input-limits)。

<a id="sec-tabs-4"></a>

<a id="视频文件"></a>

<a id="视频文件-h4"></a>

#### 视频文件

-   **fps**：控制抽帧频率，每隔 1/fps 秒抽取一帧。取值范围为 \[0.1, 10\]，默认值为 2.0。
    
    -   高速运动场景：建议设置较高的 fps 值，以捕捉更多细节
    -   静态或长视频：建议设置较低的 fps 值，以提高处理效率
-   **max\_frames**：限制视频抽取帧的上限。当按 fps 计算的总帧数超过此限制时，系统将自动在 max\_frames 内均匀抽帧。**此参数仅在使用 DashScope SDK时可用。**
    

<a id="sec-tabs-5"></a>

<a id="responses-3"></a>

<a id="responses-3-h4"></a>

#### Responses

<a id="fig-code-group-5"></a>

<a id="fig-code-group-5-python-tab"></a>

Python

<a id="code-code-group-5-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
inputs = [{
    "role": "user",
    "content": [
        {"type": "input_video", "video_url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241115/cqqkru/1.mp4", "fps": 2},
        {"type": "input_text", "text": "这段视频的内容是什么？"}
    ]
}]
response = client.responses.create(
    model="qwen4-max",
    input=inputs,
    reasoning={"effort": "none"},
)
print(response.output_text)
```

<a id="fig-code-group-5-node-js-tab"></a>

Node.js

<a id="code-code-group-5-node-js"></a>

```javascript
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.DASHSCOPE_API_KEY,
  baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
});
const response = await client.responses.create({
  model: "qwen4-max",
  input: [{
    role: "user",
    content: [
      {type: "input_video", video_url: "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241115/cqqkru/1.mp4", fps: 2},
      {type: "input_text", text: "这段视频的内容是什么？"}
    ],
  }],
  reasoning: { effort: "none" },
});
console.log(response.output_text);
```

<a id="fig-code-group-5-curl-tab"></a>

curl

<a id="code-code-group-5-curl"></a>

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen4-max",
    "reasoning": {"effort": "none"},
    "input": [{
      "role": "user",
      "content": [
        {"type": "input_video", "video_url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241115/cqqkru/1.mp4", "fps": 2},
        {"type": "input_text", "text": "这段视频的内容是什么？"}
      ]
    }]
  }'
```

<a id="dashscope-3"></a>

<a id="dashscope-3-h4"></a>

#### DashScope

<a id="fig-code-group-6"></a>

<a id="fig-code-group-6-python-tab"></a>

Python

<a id="code-code-group-6-python"></a>

```python
import dashscope
import os

# 以下为华北2（北京）地域的配置，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    # 若没有配置环境变量， 请用百炼API Key将下行替换为： api_key ="sk-xxx"
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

messages = [
    {"role": "user",
        "content": [
            # fps 可参数控制视频抽帧频率，表示每隔 1/fps 秒抽取一帧，完整用法请参见：https://help.aliyun.com/zh/model-studio/use-qwen-by-calling-api?#2ed5ee7377fum
            {"video": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241115/cqqkru/1.mp4","fps":2},
            {"text": "这段视频的内容是什么?"}
        ]
    }
]

response = client.multimodal.chat.create(
    model='qwen4-max',
    messages=messages
)

print(response.output_text)
```

<a id="fig-code-group-6-java-tab"></a>

Java

<a id="code-code-group-6-java"></a>

```java
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversation;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationParam;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationResult;
import com.alibaba.dashscope.common.MultiModalMessage;
import com.alibaba.dashscope.common.Role;
import com.alibaba.dashscope.exception.ApiException;
import com.alibaba.dashscope.exception.NoApiKeyException;
import com.alibaba.dashscope.exception.UploadFileException;
import com.alibaba.dashscope.utils.JsonUtils;
import com.alibaba.dashscope.utils.Constants;

public class Main {

    // 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
    static {Constants.baseHttpApiUrl="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";}
    public static void simpleMultiModalConversationCall()
            throws ApiException, NoApiKeyException, UploadFileException {
        MultiModalConversation conv = new MultiModalConversation();
        // fps 可参数控制视频抽帧频率，表示每隔 1/fps 秒抽取一帧，完整用法请参见：https://help.aliyun.com/zh/model-studio/use-qwen-by-calling-api?#2ed5ee7377fum
        Map<String, Object> params = new HashMap<>();
        params.put("video", "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241115/cqqkru/1.mp4");
        params.put("fps", 2);
        MultiModalMessage userMessage = MultiModalMessage.builder().role(Role.USER.getValue())
                .content(Arrays.asList(
                        params,
                        Collections.singletonMap("text", "这段视频的内容是什么?"))).build();
        MultiModalConversationParam param = MultiModalConversationParam.builder()
                // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
                // 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .model("qwen4-max")
                .messages(Arrays.asList(userMessage))
                .build();
        MultiModalConversationResult result = conv.call(param);
        System.out.println(result.getOutput().getChoices().get(0).getMessage().getContent().get(0).get("text"));
    }
    public static void main(String[] args) {
        try {
            simpleMultiModalConversationCall();
        } catch (ApiException | NoApiKeyException | UploadFileException e) {
            System.out.println(e.getMessage());
        }
        System.exit(0);
    }
}
```

<a id="fig-code-group-6-curl-tab"></a>

curl

<a id="code-code-group-6-curl"></a>

```bash
# ======= 重要提示 =======
# 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
# 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
# === 执行时请删除该注释 ===

curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
-d '{
    "model": "qwen4-max",
    "input":{
        "messages":[
            {"role": "user","content": [{"video": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241115/cqqkru/1.mp4","fps":2},
            {"text": "这段视频的内容是什么?"}]}]}
}'
```

<a id="视频帧"></a>

<a id="视频帧-h4"></a>

#### 视频帧

将多帧作为一段视频分析时，用 Chat 或 DashScope 的 `video` 数组按时间顺序传入图片。每隔 0.5 秒抽一帧时，设置 `fps=2`。只需分析多张图片时，可使用 Responses 的[多图像输入](#52fbb68d50xfi)。

<a id="sec-tabs-6"></a>

<a id="chat"></a>

<a id="chat-h4"></a>

#### Chat

<a id="fig-code-group-7"></a>

<a id="fig-code-group-7-python-tab"></a>

Python

<a id="code-code-group-7-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx",
    # 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user","content": [
        # 传入图像列表时，用户消息中的"type"参数为"video"
         {"type": "video","video": [
         "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/xzsgiz/football1.jpg",
         "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/tdescd/football2.jpg",
         "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/zefdja/football3.jpg",
         "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/aedbqh/football4.jpg"],
         "fps":2},
         {"type": "text","text": "描述这个视频的具体过程"},
    ]}]
)

print(completion.choices[0].message.content)
```

<a id="fig-code-group-7-node-js-tab"></a>

Node.js

<a id="code-code-group-7-node-js"></a>

```javascript
// 确保之前在 package.json 中指定了 "type": "module"
import OpenAI from "openai";

const openai = new OpenAI({
    // 若没有配置环境变量，请用百炼API Key将下行替换为：apiKey: "sk-xxx",
    // 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    apiKey: process.env.DASHSCOPE_API_KEY,
    // 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
    baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
});

async function main() {
    const response = await openai.chat.completions.create({
        model: "qwen4-max",
        messages: [{
            role: "user",
            content: [
                {
                    // 传入图像列表时，用户消息中的"type"参数为"video"
                    type: "video",
                    video: [
                        "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/xzsgiz/football1.jpg",
                        "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/tdescd/football2.jpg",
                        "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/zefdja/football3.jpg",
                        "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/aedbqh/football4.jpg"],
                        "fps":2
                },
                {
                    type: "text",
                    text: "描述这个视频的具体过程"
                }
            ]
        }]
    });
    console.log(response.choices[0].message.content);
}

main();
```

<a id="fig-code-group-7-curl-tab"></a>

curl

<a id="code-code-group-7-curl"></a>

```bash
# ======= 重要提示 =======
# 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
# 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
# === 执行时请删除该注释 ===

curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
-d '{
    "model": "qwen4-max",
    "messages": [{"role": "user","content": [{"type": "video","video": [
                  "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/xzsgiz/football1.jpg",
                  "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/tdescd/football2.jpg",
                  "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/zefdja/football3.jpg",
                  "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/aedbqh/football4.jpg"],
                  "fps":2},
                {"type": "text","text": "描述这个视频的具体过程"}]}]
}'
```

<a id="dashscope-4"></a>

<a id="dashscope-4-h4"></a>

#### DashScope

<a id="fig-code-group-8"></a>

<a id="fig-code-group-8-python-tab"></a>

Python

<a id="code-code-group-8-python"></a>

```python
import os
import dashscope

# 以下为华北2（北京）地域的配置，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

messages = [{"role": "user",
             "content": [
                 {"video":["https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/xzsgiz/football1.jpg",
                           "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/tdescd/football2.jpg",
                           "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/zefdja/football3.jpg",
                           "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/aedbqh/football4.jpg"],
                   "fps":2},
                 {"text": "描述这个视频的具体过程"}]}]
response = client.multimodal.chat.create(
    model='qwen4-max',
    messages=messages
)
print(response.output_text)
```

<a id="fig-code-group-8-java-tab"></a>

Java

<a id="code-code-group-8-java"></a>

```java
// DashScope Java SDK 2.x（不低于 2.21.10）
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversation;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationParam;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationResult;
import com.alibaba.dashscope.common.MultiModalMessage;
import com.alibaba.dashscope.common.Role;
import com.alibaba.dashscope.exception.ApiException;
import com.alibaba.dashscope.exception.NoApiKeyException;
import com.alibaba.dashscope.exception.UploadFileException;
import com.alibaba.dashscope.utils.Constants;

public class Main {

    // 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
    static {Constants.baseHttpApiUrl="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";}

    private static final String MODEL_NAME = "qwen4-max";
    public static void videoImageListSample() throws ApiException, NoApiKeyException, UploadFileException {
        MultiModalConversation conv = new MultiModalConversation();
        Map<String, Object> params = new HashMap<>();
        params.put("video", Arrays.asList("https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/xzsgiz/football1.jpg",
                "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/tdescd/football2.jpg",
                "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/zefdja/football3.jpg",
                "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/aedbqh/football4.jpg"));
        params.put("fps", 2);
        MultiModalMessage userMessage = MultiModalMessage.builder()
                .role(Role.USER.getValue())
                .content(Arrays.asList(
                        params,
                        Collections.singletonMap("text", "描述这个视频的具体过程")))
                .build();
        MultiModalConversationParam param = MultiModalConversationParam.builder()
                // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
                // 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .model(MODEL_NAME)
                .messages(Arrays.asList(userMessage)).build();
        MultiModalConversationResult result = conv.call(param);
        System.out.print(result.getOutput().getChoices().get(0).getMessage().getContent().get(0).get("text"));
    }
    public static void main(String[] args) {
        try {
            videoImageListSample();
        } catch (ApiException | NoApiKeyException | UploadFileException e) {
            System.out.println(e.getMessage());
        }
        System.exit(0);
    }
}
```

<a id="fig-code-group-8-curl-tab"></a>

curl

<a id="code-code-group-8-curl"></a>

```bash
# ======= 重要提示 =======
# 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
# 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
# === 执行时请删除该注释 ===

curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
-d '{
  "model": "qwen4-max",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "video": [
              "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/xzsgiz/football1.jpg",
              "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/tdescd/football2.jpg",
              "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/zefdja/football3.jpg",
              "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/aedbqh/football4.jpg"
            ],
            "fps":2

          },
          {
            "text": "描述这个视频的具体过程"
          }
        ]
      }
    ]
  }
}'
```

<a id="传入本地文件"></a>

<a id="d987f8de5395x"></a>

<a id="local-base64"></a>

<a id="local-file-path"></a>

### 传入本地文件

运行示例前，请替换本地文件路径。DashScope 的 Python 和 Java 示例直接传入文件路径，其他示例将文件编码为 [Data URL](https://www.rfc-editor.org/rfc/rfc2397)（`data:{MIME_type};base64,{base64_data}`）。[媒体类型](#8211ccbe85avh)须与文件一致。curl 示例需要 `base64` 和 `tr` 命令。

[选择上传方式](#choose-upload-method) · [文件要求](#8211ccbe85avh)

<a id="sec-tabs-7"></a>

<a id="图像"></a>

<a id="图像-h4"></a>

#### 图像

示例文件 [eagle.png](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20250326/nlgymo/eagle.png)

<a id="sec-tabs-8"></a>

<a id="responses-4"></a>

<a id="responses-4-h4"></a>

#### Responses

<a id="fig-code-group-9"></a>

<a id="fig-code-group-9-python-tab"></a>

Python

<a id="code-code-group-9-python"></a>

```python
import base64
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
with open("xxx/eagle.png", "rb") as f:
    data_url = "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")

inputs = [{
    "role": "user",
    "content": [
        {"type": "input_image", "image_url": data_url},
        {"type": "input_text", "text": "图中描绘的是什么景象？"}
    ]
}]
response = client.responses.create(
    model="qwen4-max",
    input=inputs,
    reasoning={"effort": "none"},
)
print(response.output_text)
```

<a id="fig-code-group-9-node-js-tab"></a>

Node.js

<a id="code-code-group-9-node-js"></a>

```javascript
import { readFileSync } from "node:fs";
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.DASHSCOPE_API_KEY,
  baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
});
const dataUrl = "data:image/png;base64," + readFileSync("xxx/eagle.png", "base64");

const response = await client.responses.create({
  model: "qwen4-max",
  input: [{
    role: "user",
    content: [
      {type: "input_image", image_url: dataUrl},
      {type: "input_text", text: "图中描绘的是什么景象？"}
    ],
  }],
  reasoning: { effort: "none" },
});
console.log(response.output_text);
```

<a id="fig-code-group-9-curl-tab"></a>

curl

<a id="code-code-group-9-curl"></a>

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<JSON
{
  "model": "qwen4-max",
  "reasoning": {"effort": "none"},
  "input": [{
    "role": "user",
    "content": [
      {"type": "input_image", "image_url": "data:image/png;base64,$(base64 < xxx/eagle.png | tr -d '\r\n')"},
      {"type": "input_text", "text": "图中描绘的是什么景象？"}
    ]
  }]
}
JSON
```

<a id="dashscope-5"></a>

<a id="dashscope-5-h4"></a>

#### DashScope

<a id="fig-code-group-10"></a>

<a id="fig-code-group-10-python-tab"></a>

Python

<a id="code-code-group-10-python"></a>

```python
import base64
import os
from pathlib import Path

import dashscope

path = Path("xxx/eagle.png").resolve()
image = path.as_uri()
# 如需传入 Base64，取消下一行的注释。
# image = "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
response = client.multimodal.chat.create(
    model="qwen4-max",
    messages=[{
        "role": "user",
        "content": [
            {"image": image},
            {"text": "图中描绘的是什么景象？"},
        ],
    }],
)
print(response.output_text)
```

<a id="fig-code-group-10-java-tab"></a>

Java

<a id="code-code-group-10-java"></a>

```java
// DashScope Java SDK 2.x
import java.nio.file.*;
import java.util.*;
import com.alibaba.dashscope.aigc.multimodalconversation.*;
import com.alibaba.dashscope.common.MultiModalMessage;
import com.alibaba.dashscope.common.Role;
import com.alibaba.dashscope.utils.Constants;

public class Main {
    public static void main(String[] args) throws Exception {
        Path path = Paths.get("xxx/eagle.png");
        String image = path.toUri().toString();
        // 如需传入 Base64，取消下一行的注释。
        // image = "data:image/png;base64," + Base64.getEncoder().encodeToString(Files.readAllBytes(path));

        Constants.baseHttpApiUrl = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";
        Map<String, Object> media = new HashMap<>();
        media.put("image", image);
        MultiModalMessage message = MultiModalMessage.builder()
                .role(Role.USER.getValue())
                .content(Arrays.asList(media, Collections.singletonMap("text", "图中描绘的是什么景象？")))
                .build();
        MultiModalConversationParam param = MultiModalConversationParam.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .model("qwen4-max")
                .messages(Collections.singletonList(message))
                .build();

        MultiModalConversationResult result = new MultiModalConversation().call(param);
        System.out.println(result.getOutput().getChoices().get(0).getMessage().getContent().get(0).get("text"));
    }
}
```

<a id="fig-code-group-10-curl-tab"></a>

curl

<a id="code-code-group-10-curl"></a>

```bash
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
--data-binary @- <<JSON
{
    "model": "qwen4-max",
    "input":{
        "messages":[
            {
             "role": "user",
             "content": [
               {"image": "data:image/png;base64,$(base64 < xxx/eagle.png | tr -d '\r\n')"},
               {"text": "图中描绘的是什么景象?"}
                ]
            }
        ]
    }
}
JSON
```

<a id="视频文件-2"></a>

<a id="视频文件-2-h4"></a>

#### 视频文件

示例文件 [test.mp4](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20250118/hcgaks/test.mp4)

<a id="sec-tabs-9"></a>

<a id="responses-5"></a>

<a id="responses-5-h4"></a>

#### Responses

<a id="fig-code-group-11"></a>

<a id="fig-code-group-11-python-tab"></a>

Python

<a id="code-code-group-11-python"></a>

```python
import base64
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
with open("xxx/test.mp4", "rb") as f:
    data_url = "data:video/mp4;base64," + base64.b64encode(f.read()).decode("ascii")

inputs = [{
    "role": "user",
    "content": [
        {"type": "input_video", "video_url": data_url, "fps": 2},
        {"type": "input_text", "text": "这段视频的内容是什么？"}
    ]
}]
response = client.responses.create(
    model="qwen4-max",
    input=inputs,
    reasoning={"effort": "none"},
)
print(response.output_text)
```

<a id="fig-code-group-11-node-js-tab"></a>

Node.js

<a id="code-code-group-11-node-js"></a>

```javascript
import { readFileSync } from "node:fs";
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.DASHSCOPE_API_KEY,
  baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
});
const dataUrl = "data:video/mp4;base64," + readFileSync("xxx/test.mp4", "base64");

const response = await client.responses.create({
  model: "qwen4-max",
  input: [{
    role: "user",
    content: [
      {type: "input_video", video_url: dataUrl, fps: 2},
      {type: "input_text", text: "这段视频的内容是什么？"}
    ],
  }],
  reasoning: { effort: "none" },
});
console.log(response.output_text);
```

<a id="fig-code-group-11-curl-tab"></a>

curl

<a id="code-code-group-11-curl"></a>

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<JSON
{
  "model": "qwen4-max",
  "reasoning": {"effort": "none"},
  "input": [{
    "role": "user",
    "content": [
      {"type": "input_video", "video_url": "data:video/mp4;base64,$(base64 < xxx/test.mp4 | tr -d '\r\n')", "fps": 2},
      {"type": "input_text", "text": "这段视频的内容是什么？"}
    ]
  }]
}
JSON
```

<a id="dashscope-6"></a>

<a id="dashscope-6-h4"></a>

#### DashScope

<a id="fig-code-group-12"></a>

<a id="fig-code-group-12-python-tab"></a>

Python

<a id="code-code-group-12-python"></a>

```python
import base64
import os
from pathlib import Path

import dashscope

path = Path("xxx/test.mp4").resolve()
video = path.as_uri()
# 如需传入 Base64，取消下一行的注释。
# video = "data:video/mp4;base64," + base64.b64encode(path.read_bytes()).decode("ascii")

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
response = client.multimodal.chat.create(
    model="qwen4-max",
    messages=[{
        "role": "user",
        "content": [
            {"video": video, "fps": 2},
            {"text": "这段视频的内容是什么？"},
        ],
    }],
)
print(response.output_text)
```

<a id="fig-code-group-12-java-tab"></a>

Java

<a id="code-code-group-12-java"></a>

```java
// DashScope Java SDK 2.x
import java.nio.file.*;
import java.util.*;
import com.alibaba.dashscope.aigc.multimodalconversation.*;
import com.alibaba.dashscope.common.MultiModalMessage;
import com.alibaba.dashscope.common.Role;
import com.alibaba.dashscope.utils.Constants;

public class Main {
    public static void main(String[] args) throws Exception {
        Path path = Paths.get("xxx/test.mp4");
        String video = path.toUri().toString();
        // 如需传入 Base64，取消下一行的注释。
        // video = "data:video/mp4;base64," + Base64.getEncoder().encodeToString(Files.readAllBytes(path));

        Constants.baseHttpApiUrl = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";
        Map<String, Object> media = new HashMap<>();
        media.put("video", video);
        media.put("fps", 2);
        MultiModalMessage message = MultiModalMessage.builder()
                .role(Role.USER.getValue())
                .content(Arrays.asList(media, Collections.singletonMap("text", "这段视频的内容是什么？")))
                .build();
        MultiModalConversationParam param = MultiModalConversationParam.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .model("qwen4-max")
                .messages(Collections.singletonList(message))
                .build();

        MultiModalConversationResult result = new MultiModalConversation().call(param);
        System.out.println(result.getOutput().getChoices().get(0).getMessage().getContent().get(0).get("text"));
    }
}
```

<a id="fig-code-group-12-curl-tab"></a>

curl

<a id="code-code-group-12-curl"></a>

```bash
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
--data-binary @- <<JSON
{
    "model": "qwen4-max",
    "input":{
        "messages":[
            {
             "role": "user",
             "content": [
               {"video": "data:video/mp4;base64,$(base64 < xxx/test.mp4 | tr -d '\r\n')"},
               {"text": "这段视频描绘的是什么景象? "}
                ]
            }
        ]
    }
}
JSON
```

<a id="视频帧-2"></a>

<a id="视频帧-2-h4"></a>

#### 视频帧

示例文件 [football1.jpg](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/xzsgiz/football1.jpg) · [football2.jpg](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/tdescd/football2.jpg) · [football3.jpg](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/zefdja/football3.jpg) · [football4.jpg](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/aedbqh/football4.jpg)

<a id="sec-tabs-10"></a>

<a id="chat-2"></a>

<a id="chat-2-h4"></a>

#### Chat

<a id="fig-code-group-13"></a>

<a id="fig-code-group-13-python-tab"></a>

Python

<a id="code-code-group-13-python"></a>

```python
import os
from openai import OpenAI
import base64

# 编码函数： 将本地文件转换为 Base64 编码的字符串
def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")

base64_image1 = encode_image("football1.jpg")
base64_image2 = encode_image("football2.jpg")
base64_image3 = encode_image("football3.jpg")
base64_image4 = encode_image("football4.jpg")
client = OpenAI(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx",
    # 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="qwen4-max",
    messages=[
    {"role": "user","content": [
        {"type": "video","video": [
            f"data:image/jpeg;base64,{base64_image1}",
            f"data:image/jpeg;base64,{base64_image2}",
            f"data:image/jpeg;base64,{base64_image3}",
            f"data:image/jpeg;base64,{base64_image4}",]},
        {"type": "text","text": "描述这个视频的具体过程"},
    ]}]
)
print(completion.choices[0].message.content)
```

<a id="fig-code-group-13-node-js-tab"></a>

Node.js

<a id="code-code-group-13-node-js"></a>

```javascript
import OpenAI from "openai";
import { readFileSync } from 'fs';

const openai = new OpenAI(
    {
        // 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
        // 若没有配置环境变量，请用百炼API Key将下行替换为：apiKey: "sk-xxx"
        apiKey: process.env.DASHSCOPE_API_KEY,
        // 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
        baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
    }
);

const encodeImage = (imagePath) => {
    const imageFile = readFileSync(imagePath);
    return imageFile.toString('base64');
  };

const base64Image1 = encodeImage("football1.jpg")
const base64Image2 = encodeImage("football2.jpg")
const base64Image3 = encodeImage("football3.jpg")
const base64Image4 = encodeImage("football4.jpg")
async function main() {
    const completion = await openai.chat.completions.create({
        model: "qwen4-max",
        messages: [
            {"role": "user",
             "content": [{"type": "video",
                        "video": [
                            `data:image/jpeg;base64,${base64Image1}`,
                            `data:image/jpeg;base64,${base64Image2}`,
                            `data:image/jpeg;base64,${base64Image3}`,
                            `data:image/jpeg;base64,${base64Image4}`]},
                        {"type": "text", "text": "这段视频描绘的是什么景象？"}]}]
    });
    console.log(completion.choices[0].message.content);
}

main();
```

<a id="fig-code-group-13-curl-tab"></a>

curl

<a id="code-code-group-13-curl"></a>

```bash
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
--data-binary @- <<JSON
{
    "model": "qwen4-max",
    "messages": [{"role": "user",
                "content": [{"type": "video",
                "video": [
                          "data:image/jpeg;base64,$(base64 < football1.jpg | tr -d '\r\n')",
                          "data:image/jpeg;base64,$(base64 < football2.jpg | tr -d '\r\n')",
                          "data:image/jpeg;base64,$(base64 < football3.jpg | tr -d '\r\n')",
                          "data:image/jpeg;base64,$(base64 < football4.jpg | tr -d '\r\n')"
                          ]},
                {"type": "text",
                "text": "描述这个视频的具体过程"}]}]
}
JSON
```

<a id="dashscope-7"></a>

<a id="dashscope-7-h4"></a>

#### DashScope

<a id="fig-code-group-14"></a>

<a id="fig-code-group-14-python-tab"></a>

Python

<a id="code-code-group-14-python"></a>

```python
import base64
import os
from pathlib import Path

import dashscope

frames = []
for i in range(1, 5):
    path = Path(f"football{i}.jpg").resolve()
    frame = path.as_uri()
    # 如需传入 Base64，取消下一行的注释。
    # frame = "data:image/jpeg;base64," + base64.b64encode(path.read_bytes()).decode("ascii")
    frames.append(frame)

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
response = client.multimodal.chat.create(
    model="qwen4-max",
    messages=[{
        "role": "user",
        "content": [
            {"video": frames, "fps": 2},
            {"text": "请按顺序描述视频中发生的事。"},
        ],
    }],
)
print(response.output_text)
```

<a id="fig-code-group-14-java-tab"></a>

Java

<a id="code-code-group-14-java"></a>

```java
// DashScope Java SDK 2.x (>= 2.21.10)
import java.nio.file.*;
import java.util.*;
import com.alibaba.dashscope.aigc.multimodalconversation.*;
import com.alibaba.dashscope.common.MultiModalMessage;
import com.alibaba.dashscope.common.Role;
import com.alibaba.dashscope.utils.Constants;

public class Main {
    public static void main(String[] args) throws Exception {
        List<String> frames = new ArrayList<>();
        for (int i = 1; i <= 4; i++) {
            Path path = Paths.get("football" + i + ".jpg");
            String frame = path.toUri().toString();
            // 如需传入 Base64，取消下一行的注释。
            // frame = "data:image/jpeg;base64," + Base64.getEncoder().encodeToString(Files.readAllBytes(path));
            frames.add(frame);
        }

        Constants.baseHttpApiUrl = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";
        Map<String, Object> media = new HashMap<>();
        media.put("video", frames);
        media.put("fps", 2);
        MultiModalMessage message = MultiModalMessage.builder()
                .role(Role.USER.getValue())
                .content(Arrays.asList(media, Collections.singletonMap("text", "请按顺序描述视频中发生的事。")))
                .build();
        MultiModalConversationParam param = MultiModalConversationParam.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .model("qwen4-max")
                .messages(Collections.singletonList(message))
                .build();

        MultiModalConversationResult result = new MultiModalConversation().call(param);
        System.out.println(result.getOutput().getChoices().get(0).getMessage().getContent().get(0).get("text"));
    }
}
```

<a id="fig-code-group-14-curl-tab"></a>

curl

<a id="code-code-group-14-curl"></a>

```bash
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
--data-binary @- <<JSON
{
  "model": "qwen4-max",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "video": [
                      "data:image/jpeg;base64,$(base64 < football1.jpg | tr -d '\r\n')",
                      "data:image/jpeg;base64,$(base64 < football2.jpg | tr -d '\r\n')",
                      "data:image/jpeg;base64,$(base64 < football3.jpg | tr -d '\r\n')",
                      "data:image/jpeg;base64,$(base64 < football4.jpg | tr -d '\r\n')"
            ],
            "fps":2
          },
          {
            "text": "描述这个视频的具体过程"
          }
        ]
      }
    ]
  }
}
JSON
```

<a id="处理高分辨率图像"></a>

<a id="dc43c93a03vv6"></a>

<a id="deepseek-image-detail"></a>

### 处理高分辨率图像

在 Chat 或 DashScope 中，提高图像处理精度有助于识别小字，但可能消耗更多[视觉 Token](#estimate-vision-tokens)。

**图像处理精度（`detail`）**

-   Qwen4 系列默认使用 `high`。处理大图时，`low` 和 `auto` 更省 Token。
-   [DeepSeek V4.1 Flash](../../get-started-with-models/model-studio-model-list/model-list-text-generation/deepseek-v4-1-flash.md#deepseek-image-input) 除上述三个取值外，还支持 `original`，与 `high` 等效。

**高分辨率开关（`vl_high_resolution_images`）**

默认关闭。设为 `true` 可提高部分模型的单图像素上限。使用 `detail` 时无需开启。

**自定义像素上限（`max_pixels`）**

超过上限的图像会等比缩小。建议保持 `vl_high_resolution_images=false`。各模型的像素上限见 [Chat](../../../model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md#vl-high-resolution-images) 或 [DashScope](../../../model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md#vl-high-resolution-images)。

<a id="sec-tabs-11"></a>

<a id="chat-3"></a>

<a id="chat-3-h4"></a>

#### Chat

<a id="fig-code-group-15"></a>

<a id="fig-code-group-15-python-tab"></a>

Python

<a id="code-code-group-15-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen4-max",
    messages=[{
        "role": "user",
        "content": [
            {
                "type": "image_url",
                "image_url": {
                    "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20250212/earbrt/vcg_VCG211286867973_RF.jpg",
                    "detail": "high"
                }
            },
            {"type": "text", "text": "这张图表现的是哪个节日的氛围？"},
        ]
    }]
)
print(f"模型输出结果: {completion.choices[0].message.content}")
print(f"输入总Tokens: {completion.usage.prompt_tokens}")
```

<a id="fig-code-group-15-node-js-tab"></a>

Node.js

<a id="code-code-group-15-node-js"></a>

```javascript
import OpenAI from "openai";

const openai = new OpenAI({
    apiKey: process.env.DASHSCOPE_API_KEY,
    baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
});
const response = await openai.chat.completions.create({
    model: "qwen4-max",
    messages: [{
        role: "user",
        content: [
            {
                "type": "image_url",
                "image_url": {
                    "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20250212/earbrt/vcg_VCG211286867973_RF.jpg",
                    "detail": "high"
                }
            },
            {type: "text", text: "这张图表现的是哪个节日的氛围？" },
        ]
    }]
});

console.log("模型输出结果：",response.choices[0].message.content);
console.log("输入总Tokens",response.usage.prompt_tokens);
```

<a id="fig-code-group-15-curl-tab"></a>

curl

<a id="code-code-group-15-curl"></a>

```bash
# ======= 重要提示 =======
# 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
# 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
# === 执行时请删除该注释 ===

curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
-d '{
  "model": "qwen4-max",
  "messages": [
    {
      "role": "user",
      "content": [
        {
          "type": "image_url",
          "image_url": {
            "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20250212/earbrt/vcg_VCG211286867973_RF.jpg",
            "detail": "high"
          }
        },
        {
          "type": "text",
          "text": "这张图表现的是哪个节日的氛围？"
        }
      ]
    }
  ]
}'
```

<a id="dashscope-8"></a>

<a id="dashscope-8-h4"></a>

#### DashScope

<a id="fig-code-group-16"></a>

<a id="fig-code-group-16-python-tab"></a>

Python

<a id="code-code-group-16-python"></a>

```python
import os
import dashscope

client = dashscope.Client(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

messages = [
    {
        "role": "user",
        "content": [
            {
                "image": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20250212/earbrt/vcg_VCG211286867973_RF.jpg",
                "detail": "high"
            },
            {"text": "这张图表现的是哪个节日的氛围？"}
        ]
    }
]

response = client.multimodal.chat.create(
    model="qwen4-max",
    messages=messages
)

print("模型输出", response.output_text)
print("输入总Tokens：", response.usage.input_tokens)
```

<a id="fig-code-group-16-java-tab"></a>

Java

<a id="code-code-group-16-java"></a>

```java
import java.util.Arrays;
import java.util.Collections;
import java.util.Map;
import java.util.HashMap;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversation;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationParam;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationResult;
import com.alibaba.dashscope.common.MultiModalMessage;
import com.alibaba.dashscope.common.Role;
import com.alibaba.dashscope.exception.ApiException;
import com.alibaba.dashscope.exception.NoApiKeyException;
import com.alibaba.dashscope.exception.UploadFileException;
import com.alibaba.dashscope.utils.Constants;

public class Main {

    // 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
    static {Constants.baseHttpApiUrl="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";}

    public static void simpleMultiModalConversationCall()
            throws ApiException, NoApiKeyException, UploadFileException {
        MultiModalConversation conv = new MultiModalConversation();
        Map<String, Object> map = new HashMap<>();
        map.put("image", "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20250212/earbrt/vcg_VCG211286867973_RF.jpg");
        map.put("detail", "high");
        MultiModalMessage userMessage = MultiModalMessage.builder().role(Role.USER.getValue())
                .content(Arrays.asList(
                        map,
                        Collections.singletonMap("text", "这张图表现的是哪个节日的氛围？"))).build();
        MultiModalConversationParam param = MultiModalConversationParam.builder()
                // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .model("qwen4-max")
                .message(userMessage)
                .build();
        MultiModalConversationResult result = conv.call(param);
        System.out.println(result.getOutput().getChoices().get(0).getMessage().getContent().get(0).get("text"));
        System.out.println(result.getUsage().getInputTokens());
    }

    public static void main(String[] args) {
        try {
            simpleMultiModalConversationCall();
        } catch (ApiException | NoApiKeyException | UploadFileException e) {
            System.out.println(e.getMessage());
        }
        System.exit(0);
    }
}
```

<a id="fig-code-group-16-curl-tab"></a>

curl

<a id="code-code-group-16-curl"></a>

```bash
# ======= 重要提示 =======
# 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
# 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
# === 执行时请删除该注释 ===

curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
-d '{
  "model": "qwen4-max",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "image": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20250212/earbrt/vcg_VCG211286867973_RF.jpg",
            "detail": "high"
          },
          {
            "text": "这张图表现的是哪个节日的氛围？"
          }
        ]
      }
    ]
  }
}'
```

<a id="使用限制"></a>

<a id="792af192e91mr"></a>

## 使用限制

<a id="输入文件限制"></a>

<a id="8211ccbe85avh"></a>

### 输入文件限制

以下限制适用于 Qwen3.5 及后续版本中支持图像或视频输入的 Max、Plus、Flash 和开源模型，以及 Qwen3-VL-Plus。Qwen-Omni 系列请参见[全模态](../omni-modal/omni.md)。

<a id="sec-tabs-12"></a>

<a id="图像限制"></a>

<a id="图像限制-h4"></a>

#### 图像限制

-   **图像分辨率：**
    -   最小尺寸：图像的宽度和高度均须大于`10`像素。
        
    -   宽高比：原图及缩放后的图像，长边与短边的比值不得超过 `200:1`。
        
        > 图像缩放逻辑请参见 [计算图像的Token](#estimate-vision-tokens) 中 `smart_resize` 函数。
        
    -   像素上限：
        
        -   推荐将图像分辨率控制在`8K(7680x4320)`以内。超过此分辨率的图像可能因文件过大、网络传输耗时过长而导致API调用超时。
        -   自动缩放机制：模型可通过`max_pixels`和`min_pixels`调整图像大小；因此，提供超高分辨率的图像并不会提升识别精度，反而会增加调用失败的风险，建议在客户端提前将图像缩放至合理大小。
-   **支持的图像格式**
    -   分辨率在4K `(3840x2160)`以下，支持的图像格式如下：
        
        | 图像格式 | 常见扩展名 | MIME Type |
        | --- | --- | --- |
        | BMP | .bmp | image/bmp |
        | JPEG | .jpe, .jpeg, .jpg | image/jpeg |
        | PNG | .png | image/png |
        | TIFF | .tif, .tiff | image/tiff |
        | WEBP | .webp | image/webp |
        | HEIC | .heic | image/heic |
        
    -   分辨率处于`4K(3840x2160)`到`8K(7680x4320)`范围，仅支持 JPEG、JPG 、PNG 格式
        
-   **图像大小：**
    
    -   通过公网 URL 传入时，单张图像不超过 `200 MiB`。
    -   以 Base64 编码传入时：编码后的字符串，在 Responses、Chat 和 DashScope 中不超过 `50 MiB`（包含 Data URI 前缀），在 Anthropic 兼容接口中小于 `32 MiB`。
    
    上述限制取决于所选模型，不支持通过购买高级套餐或升级模型版本提升。
    
    所有图像及其他请求字段的总大小还需满足[请求体大小限制](../../get-started-with-models/regions.md#request-body-size)。
    
    > 如需压缩文件体积请参见 [如何将图像或视频压缩到满足要求的大小](#compress-vision-file)。
    
-   **图片数量限制：**多图输入时根据传入方式不同，支持的图片数量上限有所区别：
    
    -   以公网URL或本地路径传入时：
        
        -   Qwen4-Max、Qwen3.8-Max、Qwen3.8-Flash、Qwen3.7-Plus：最多 2048 张
        -   Qwen3.7-Flash、Qwen3.6-Plus、Qwen3.6-Flash、Qwen3.5-Plus、Qwen3.5-Flash、Qwen3-VL-Plus：最多 256 张
    -   以 Base64 编码传入时：最多 250 张
        

> 同时受模型图文总 Token 上限（即最大输入）的限制，所有图片的总 Token 数必须小于模型的最大输入。

<a id="视频限制"></a>

<a id="视频限制-h4"></a>

#### 视频限制

<a id="video-input-limits"></a>

| 模型 | 公网 URL 图像列表 | 单个视频文件时长 |
| --- | --- | --- |
| Qwen3.5 及后续版本 | 4 至 8000 张 | 2 秒至 2 小时 |
| Qwen3-VL-Plus | 4 至 2000 张 | 2 秒至 1 小时 |

-   Base64 图像列表最多包含 250 张图片。
-   视频文件和图像列表的单帧像素上限由 `max_pixels` 控制，最大值为 `2048000`。模型根据 `min_pixels` 和 `max_pixels` 自动缩放视频帧。

**视频文件**

-   公网 URL 传入的文件不超过 2 GB，本地文件不超过 100 MB。使用 Base64 时，编码后的字符串须小于 10 MB。 [如何压缩图像或视频](#compress-vision-file)
-   支持 MP4、AVI、MKV、MOV、FLV 和 WMV 格式。每次请求最多传入 64 个视频。模型仅分析画面，不处理音频。

<a id="文件传入方式"></a>

<a id="531707ed76i06"></a>

### 文件传入方式

-   **公网URL**：提供一个公网可访问的文件地址，支持HTTP或HTTPS协议。为获得最佳稳定性和性能，可将文件[上传至OSS](https://help.aliyun.com/zh/oss/user-guide/console-quick-start)或[上传文件获取临时URL](../../../model-api-reference/more-about-models/get-temporary-file-url.md)，获取公网 URL。**百炼**服务无法访问 OSS 内网地址（endpoint 中带 `-internal`，如 `https://<bucket>.oss-cn-hangzhou-internal.aliyuncs.com/image.jpg`），传入内网地址会导致文件下载失败，返回 `InvalidParameter`，message 为 `Failed to download multimodal content`。请改用 OSS 公网域名（如 `https://<bucket>.oss-cn-hangzhou.aliyuncs.com/image.jpg`）或 OSS 临时签名 URL 传入文件。
    
    > **重要**
    >
    > 为确保模型能成功下载文件，提供的公网URL的响应头中**必须**包含 Content-Length（文件大小）和 Content-Type（媒体类型，如 image/jpeg）。任一字段缺失或者错误将会导致文件下载失败。
    
-   **Base64编码传入：**将文件转换为 Base64 编码字符串再传入。
    
-   **本地文件路径传入（仅限 DashScope SDK）：**传入本地文件的路径。
    

> 关于文件传入方式的建议，请参见 [如何选择文件上传方式？](#choose-upload-method)

<a id="api-参考"></a>

<a id="bd096d877f19f"></a>

## API 参考

[Responses](../../../model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [Chat](../../../model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [DashScope](../../../model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [模型价格](../../test-1/model-pricing.md) · [限流](../../get-started-with-models/rate-limit.md)

关于视觉理解模型的输入输出参数，请参见[文本生成](../../../model-api-reference/qwen-api-reference.md)。

<a id="常见问题"></a>

<a id="95d7e9d177vuh"></a>

<a id="8661ece8d79lj"></a>

## 常见问题

<a id="accordion-处理大图时调用超时怎么办"></a>

处理大图时调用超时怎么办？

如果 OpenAI Python SDK 抛出 `APITimeoutError`，可用 `client.with_options(timeout=1800.0)` 延长客户端超时时间，或设置 `stream=True` 逐步接收输出。

Chat 非流式调用的服务端超时上限因模型和地域而异，至少为 300 秒。若响应头包含 `x-dashscope-partialresponse: true`，返回的是超时前生成的部分内容。支持前缀续写的模型可[接着生成](partial-mode.md#8cc28acfd7a91)。

<a id="choose-upload-method"></a>

<a id="accordion-如何选择文件上传方式"></a>

如何选择文件上传方式？

推荐综合考虑SDK类型、文件大小以及网络稳定性来选择最合适的上传方式。

<table><thead><tr><th><p><strong>文件类型</strong></p></th><th><p><strong>文件规格</strong></p></th><th><p><strong>DashScope SDK（Python、Java）</strong></p></th><th><p><strong>Responses / Chat / DashScope HTTP</strong></p></th></tr></thead><tbody><tr><td rowspan="2"><p>图像</p></td><td><p>不超过 10MB</p></td><td><p>传入本地路径</p></td><td><p>公网 URL 或 Base64 编码，遵守上述大小限制。公网 URL 可使用<a href="https://www.aliyun.com/product/oss">阿里云对象存储服务</a>。</p></td></tr><tr><td><p>超过 10MB</p></td><td><p>使用公网 URL</p></td><td><p>公网 URL 或 Base64 编码，遵守上述大小限制。公网 URL 可使用<a href="https://www.aliyun.com/product/oss">阿里云对象存储服务</a>。</p></td></tr><tr><td rowspan="3"><p>视频</p></td><td><p>大于 100 MB</p></td><td><p>仅支持公网 URL，建议使用<a href="https://www.aliyun.com/product/oss">阿里云对象存储服务</a></p></td><td><p>仅支持公网 URL，建议使用<a href="https://www.aliyun.com/product/oss">阿里云对象存储服务</a></p></td></tr><tr><td><p>大于 7MB 小于 100 MB</p></td><td><p>传入本地路径</p></td><td><p>仅支持公网 URL，建议使用<a href="https://www.aliyun.com/product/oss">阿里云对象存储服务</a></p></td></tr><tr><td><p>小于 7MB</p></td><td><p>传入本地路径</p></td><td><p>Base64 编码</p></td></tr></tbody></table>

> Base64 编码会增大数据体积，请遵守上述单项编码字符串和请求体整体大小限制。

> 使用 Base64 或本地路径可避免服务端下载超时，提升稳定性。

<a id="compress-vision-file"></a>

<a id="accordion-如何将图像或视频压缩到满足要求的大小"></a>

如何将图像或视频压缩到满足要求的大小？

视觉理解模型对输入的文件有大小限制，可通过以下方法压缩。

<a id="sec-tabs-13"></a>

<a id="图像-2"></a>

<a id="图像-2-h4"></a>

#### 图像

-   在线工具：使用 [CompressJPEG](https://compressjpeg.com/zh/) 等在线工具进行压缩。
-   本地软件：使用 Photoshop 等软件，在导出时调整质量。
-   代码实现：

<a id="code-block-9"></a>

```python
# pip install pillow

from PIL import Image
def compress_image(input_path, output_path, quality=85):
    with Image.open(input_path) as img:
        img.save(output_path, "JPEG", optimize=True, quality=quality)

# 传入本地图像
compress_image("/xxx/before-large.jpeg","/xxx/after-min.jpeg")

# 批量压缩目录下的图像
import glob
import os

def batch_compress(input_dir, output_dir, quality=85):
    files = (
        glob.glob(os.path.join(input_dir, "*.jpg"))
        + glob.glob(os.path.join(input_dir, "*.jpeg"))
        + glob.glob(os.path.join(input_dir, "*.png"))
    )
    for i, f in enumerate(files, 1):
        try:
            compress_image(f, os.path.join(output_dir, os.path.basename(f)), quality)
            print(f"[{i}/{len(files)}] {os.path.basename(f)} done")
        except Exception as e:
            print(f"[{i}/{len(files)}] {os.path.basename(f)} error: {e}")

batch_compress("/xxx/input_dir", "/xxx/output_dir")
```

<a id="视频"></a>

<a id="视频-h4"></a>

#### 视频

-   在线工具：使用 [FreeConvert](https://www.freeconvert.com/) 等在线工具进行压缩。
-   本地软件：使用 [HandBrake](https://handbrake.fr/) 等软件。
-   代码实现：使用FFmpeg工具，更多用法请参见[FFmpeg官网](https://ffmpeg.org/download.html)。

<a id="code-block-10"></a>

```bash
# 基础转换命令
# -i，作用：输入文件路径，常用值示例：input.mp4
# -vcodec，作用 视频编码器 ，一般取值有libx264（通用推荐）、libx265（压缩率更高）、
# -crf，作用：控制视频质量，取值范围：[18-28]，数值越小，质量越高，文件体积越大。
# --preset，作用：控制编码速度与压缩效率的平衡。一般取值有 slow、fast、faster
# -y，作用：覆盖已存在文件(无需赋值)
# output.mp4，作用：输出文件路径

ffmpeg -i input.mp4 -vcodec libx264 -crf 28 -preset slow output.mp4
```

<a id="draw-vision-boxes"></a>

<a id="accordion-模型输出物体定位的结果后-如何将检测框绘制到原图上"></a>

模型输出物体定位的结果后，如何将检测框绘制到原图上？

Qwen3.5 及后续版本的视觉模型和 Qwen3-VL-Plus 返回的坐标已归一化到 `[0, 999]`。在原图上绘制检测框可参考 [qwen3\_vl\_2d.py](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20251031/eamyrc/qwen3-vl-2d.py)（二维定位）和 [qwen3\_vl\_3d.zip](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20251031/uukdlq/qwen3_vl_3d.zip)（三维定位）。

<a id="dabab9c6413c9"></a>

<a id="estimate-vision-tokens"></a>

<a id="accordion-如何估算图像和视频的-token-用量"></a>

如何估算图像和视频的 Token 用量？

<a id="sec-tabs-14"></a>

<a id="图像-3"></a>

<a id="图像-3-h4"></a>

#### 图像

图像 Token 数 ≈ 缩放后的宽 × 高 ÷ 每个视觉 Token 对应的像素数 + 2。图像的起始和结束标记各占 1 个 Token。

Qwen3.5 及后续版本的视觉模型和 Qwen3-VL-Plus 每 32 × 32 像素计 1 个视觉 Token。

例如，Qwen4 系列处理一张缩放后为 1024 × 1024 像素的图像，约消耗 `(1024 ÷ 32) × (1024 ÷ 32) + 2 = 1026` 个 Token。

以下代码适用于每 32 × 32 像素计 1 个 Token 的模型。将 `max_pixels` 设为本次请求实际生效的像素上限。参数取值范围见 [Chat](../../../model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md#vl-high-resolution-images) 或 [DashScope](../../../model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md#vl-high-resolution-images)。

<a id="code-block-11"></a>

```python
import math
from PIL import Image  # pip install Pillow

def smart_resize(image_path, max_pixels, min_pixels=65536):
    """根据模型参数，计算图像缩放后的尺寸，用于估算图像 Token。"""
    image = Image.open(image_path)
    height, width = image.height, image.width

    factor = 32
    h_bar = round(height / factor) * factor
    w_bar = round(width / factor) * factor

    # 将总像素数约束在 [min_pixels, max_pixels] 范围内
    if h_bar * w_bar > max_pixels:
        beta = math.sqrt((height * width) / max_pixels)
        h_bar = math.floor(height / beta / factor) * factor
        w_bar = math.floor(width / beta / factor) * factor
    elif h_bar * w_bar < min_pixels:
        beta = math.sqrt(min_pixels / (height * width))
        h_bar = math.ceil(height * beta / factor) * factor
        w_bar = math.ceil(width * beta / factor) * factor

    return h_bar, w_bar

if __name__ == "__main__":
    h_bar, w_bar = smart_resize("xxx/test.jpg", max_pixels=16_777_216)
    print(f"缩放后的图像尺寸：高度 {h_bar}，宽度 {w_bar}")

    # 每张图像额外包含 <vision_bos> 和 <vision_eos> 各 1 个 Token
    token = int(h_bar * w_bar / (32 * 32)) + 2
    print(f"图像的 Token 数：{token}")
```

<a id="视频-2"></a>

<a id="视频-2-h4"></a>

#### 视频

-   **视频文件：**
    
    模型处理视频文件时，会先进行抽帧，然后计算所有视频帧的总 Token 数。由于该计算过程较为复杂，可使用以下代码，通过传入视频路径来估算视频消耗的总 Token 数：
    

以下视频 Token 估算示例使用 Qwen3-VL-Plus 的参数配置。

<a id="code-block-12"></a>

```python
# 使用前安装：pip install opencv-python
import math
import os
import logging
import cv2

logger = logging.getLogger(__name__)

FRAME_FACTOR = 2

IMAGE_FACTOR = 32

# 视频帧的最大长宽比
MAX_RATIO = 200
# 视频帧的像素下限
VIDEO_MIN_PIXELS = 4 * 32 * 32
VIDEO_MAX_PIXELS = 640 * 32 * 32

# 用户未传入FPS参数，则fps使用默认值
FPS = 2.0
# 最少抽取帧数
FPS_MIN_FRAMES = 4
# 最大抽取帧数（根据模型选择设置值）
FPS_MAX_FRAMES = 2000

VIDEO_TOTAL_PIXELS = int(float(os.environ.get('VIDEO_TOTAL_PIXELS', 131072 * 32 * 32)))

def round_by_factor(number: int, factor: int) -> int:
    """返回与”number“最接近的整数，该整数可被”factor“整除。"""
    return round(number / factor) * factor

def ceil_by_factor(number: int, factor: int) -> int:
    """返回大于或等于“number”且可被“factor”整除的最小整数。"""
    return math.ceil(number / factor) * factor

def floor_by_factor(number: int, factor: int) -> int:
    """返回小于或等于“number”且可被“factor”整除的最大整数。"""
    return math.floor(number / factor) * factor

def extract_vision_info(conversations):
    vision_infos = []
    if isinstance(conversations[0], dict):
        conversations = [conversations]
    for conversation in conversations:
        for message in conversation:
            if isinstance(message["content"], list):
                for ele in message["content"]:
                    if (
                        "image" in ele
                        or "image_url" in ele
                        or "video" in ele
                        or ele.get("type","") in ("image", "image_url", "video")
                    ):
                        vision_infos.append(ele)
    return vision_infos

def smart_nframes(ele,total_frames,video_fps):
    """用于计算抽取的视频帧数。

    Args:
        ele (dict): 包含视频配置的字典格式
            - fps: fps用于控制提取模型输入帧的数量。
        total_frames (int): 视频的原始总帧数。
        video_fps (int | float): 视频的原始帧率

    Raises:
        nframes应该在[FRAME_FACTOR，total_frames]间隔内，否则会报错

    Returns:
        用于模型输入的视频帧数。
    """
    assert not ("fps" in ele and "nframes" in ele), "Only accept either `fps` or `nframes`"
    fps = ele.get("fps", FPS)
    min_frames = ceil_by_factor(ele.get("min_frames", FPS_MIN_FRAMES), FRAME_FACTOR)
    max_frames = floor_by_factor(ele.get("max_frames", min(FPS_MAX_FRAMES, total_frames)), FRAME_FACTOR)
    duration = total_frames / video_fps if video_fps != 0 else 0
    if duration-int(duration)>(1/fps):
        total_frames = math.ceil(duration * video_fps)
    else:
        total_frames = math.ceil(int(duration)*video_fps)
    nframes = total_frames / video_fps * fps
    if nframes > total_frames:
        logger.warning(f"smart_nframes: nframes[{nframes}] > total_frames[{total_frames}]")
    nframes = int(min(min(max(nframes, min_frames), max_frames), total_frames))
    if not (FRAME_FACTOR <= nframes and nframes <= total_frames):
        raise ValueError(f"nframes should in interval [{FRAME_FACTOR}, {total_frames}], but got {nframes}.")

    return nframes

def get_video(video_path):
    # 获取视频信息
    cap = cv2.VideoCapture(video_path)

    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    # 获取视频高度
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    video_fps = cap.get(cv2.CAP_PROP_FPS)
    return frame_height, frame_width, total_frames, video_fps

def smart_resize(ele, path, factor=IMAGE_FACTOR):
    # 获取原视频的宽和高
    height, width, total_frames, video_fps = get_video(path)
    # 视频帧的Token下限
    min_pixels = VIDEO_MIN_PIXELS
    total_pixels = VIDEO_TOTAL_PIXELS
    # 抽取的视频帧数
    nframes = smart_nframes(ele, total_frames, video_fps)
    max_pixels = max(min(VIDEO_MAX_PIXELS, total_pixels / nframes * FRAME_FACTOR),int(min_pixels * 1.05))

    # 视频的长宽比不应超过200:1或1:200
    if max(height, width) / min(height, width) > MAX_RATIO:
        raise ValueError(
            f"absolute aspect ratio must be smaller than {MAX_RATIO}, got {max(height, width) / min(height, width)}"
        )

    h_bar = max(factor, round_by_factor(height, factor))
    w_bar = max(factor, round_by_factor(width, factor))
    if h_bar * w_bar > max_pixels:
        beta = math.sqrt((height * width) / max_pixels)
        h_bar = floor_by_factor(height / beta, factor)
        w_bar = floor_by_factor(width / beta, factor)
    elif h_bar * w_bar < min_pixels:
        beta = math.sqrt(min_pixels / (height * width))
        h_bar = ceil_by_factor(height * beta, factor)
        w_bar = ceil_by_factor(width * beta, factor)
    return h_bar, w_bar

def token_calculate(video_path, fps):
    # 传入视频路径和fps抽帧参数
    messages = [{"content": [{"video": video_path, "fps": fps}]}]
    vision_infos = extract_vision_info(messages)[0]

    resized_height, resized_width = smart_resize(vision_infos, video_path)

    height, width, total_frames, video_fps = get_video(video_path)
    num_frames = smart_nframes(vision_infos, total_frames, video_fps)
    print(f"原视频尺寸：{height}*{width}， 输入模型的尺寸：{resized_height}*{resized_width}，视频总帧数:{total_frames}，fps等于{fps}时，抽取的总帧数：{num_frames}", end="，")
    video_token_count = int(math.ceil(num_frames / 2) * resized_height / 32 * resized_width / 32)
    video_token_count += 2   # 系统会自动添加<|vision_bos|>和<|vision_eos|>视觉标记（各计1个Token）
    return video_token_count

video_token_count = token_calculate("xxx/test.mp4", 1)
print("视频tokens:", video_token_count)
```

-   **图像列表：**
    
    当以图像列表形式传入视频时，表示已预先完成视频抽帧，可使用以下代码，通过传入图像的路径和数量来计算传入图像列表时消耗的Token数：
    

以下视频 Token 估算示例使用 Qwen3-VL-Plus 的参数配置。

<a id="code-block-13"></a>

```python
# 使用前安装：pip install Pillow
import math
import os
import logging
from typing import Tuple
from PIL import Image

logger = logging.getLogger(__name__)

# ==================== 常量定义 ====================
FRAME_FACTOR = 2
IMAGE_FACTOR = 32

# Token计算相关常量
TOKEN_DIVISOR = 32  # token计算时的除数
VISION_SPECIAL_TOKENS = 2  # <|vision_bos|>和<|vision_eos|>标记

# 视频帧的最大长宽比
MAX_RATIO = 200
# 视频帧的像素下限
VIDEO_MIN_PIXELS = 4 * 32 * 32
VIDEO_MAX_PIXELS = 640 * 32 * 32

VIDEO_TOTAL_PIXELS = int(float(os.environ.get('VIDEO_TOTAL_PIXELS', 131072 * 32 * 32)))

def round_by_factor(number: int, factor: int) -> int:
    """返回与”number“最接近的整数，该整数可被”factor“整除。"""
    return round(number / factor) * factor

def ceil_by_factor(number: int, factor: int) -> int:
    """返回大于或等于“number”且可被“factor”整除的最小整数。"""
    return math.ceil(number / factor) * factor

def floor_by_factor(number: int, factor: int) -> int:
    """返回小于或等于“number”且可被“factor”整除的最大整数。"""
    return math.floor(number / factor) * factor

def get_image_size(image_path: str) -> Tuple[int, int]:
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"图像文件不存在: {image_path}")

    try:
        image = Image.open(image_path)
        height = image.height
        width = image.width
        image.close()  # 及时关闭文件
        return height, width
    except Exception as e:
        raise ValueError(f"无法读取图像文件 {image_path}: {str(e)}")

def smart_resize(height: int, width: int, nframes: int, factor: int = IMAGE_FACTOR) -> Tuple[int, int]:
    """
    计算图像缩放后的尺寸

    Args:
        height: 原始图像高度
        width: 原始图像宽度
        nframes: 视频帧数
        factor: 缩放因子，默认为IMAGE_FACTOR

    Returns:
        (resized_height, resized_width) 缩放后的高度和宽度

    Raises:
        ValueError: 长宽比超过限制
    """
    # 视频帧的Token下限
    min_pixels = VIDEO_MIN_PIXELS
    total_pixels = VIDEO_TOTAL_PIXELS
    # 抽取的视频帧数
    max_pixels = max(min(VIDEO_MAX_PIXELS, total_pixels / nframes * FRAME_FACTOR), int(min_pixels * 1.05))

    # 视频的长宽比不应超过200:1或1:200
    aspect_ratio = max(height, width) / min(height, width)
    if aspect_ratio > MAX_RATIO:
        raise ValueError(
            f"图像长宽比必须小于 {MAX_RATIO}:1，当前为 {aspect_ratio:.2f}:1"
        )

    h_bar = max(factor, round_by_factor(height, factor))
    w_bar = max(factor, round_by_factor(width, factor))
    if h_bar * w_bar > max_pixels:
        beta = math.sqrt((height * width) / max_pixels)
        h_bar = floor_by_factor(height / beta, factor)
        w_bar = floor_by_factor(width / beta, factor)
    elif h_bar * w_bar < min_pixels:
        beta = math.sqrt(min_pixels / (height * width))
        h_bar = ceil_by_factor(height * beta, factor)
        w_bar = ceil_by_factor(width * beta, factor)
    return h_bar, w_bar

def calculate_video_tokens(image_path: str, nframes: int = 1, factor: int = IMAGE_FACTOR, verbose: bool = True) -> int:
    """

    Args:
        image_path: 视频帧文件路径
        nframes: 视频帧数，
        factor: 缩放因子，默认为IMAGE_FACTOR
        verbose: 是否打印详细信息

    Returns:
        所消耗的token数量

    Raises:
        FileNotFoundError: 文件不存在
        ValueError: 文件格式无效或长宽比超限
    """
    # 获取原始图像尺寸（只读取一次）
    height, width = get_image_size(image_path)

    # 计算缩放后的尺寸
    resized_height, resized_width = smart_resize(height, width, nframes, factor)

    # 计算token数量
    # 公式：⌈帧数/2⌉ × (高度/TOKEN_DIVISOR) × (宽度/TOKEN_DIVISOR) + VISION_SPECIAL_TOKENS
    video_token_count = int(
        math.ceil(nframes / 2) *
        (resized_height / TOKEN_DIVISOR) *
        (resized_width / TOKEN_DIVISOR)
    )
    # 添加视觉标记token（<|vision_bos|>和<|vision_eos|>）
    video_token_count += VISION_SPECIAL_TOKENS

    if verbose:
        print(f"原视频帧尺寸：{height}×{width}，输入模型的尺寸：{resized_height}×{resized_width}，", end="")

    return video_token_count

if __name__ == "__main__":
    try:
        video_token_count = calculate_video_tokens("xxx/test.jpg", nframes=30)
        print(f"视频tokens: {video_token_count}\n")
    except Exception as e:
        print(f"错误: {str(e)}\n")
```

<a id="错误码"></a>

<a id="efc117f59a2gm"></a>

## 错误码

如果模型调用失败并返回报错信息，请参见[错误码](../../../model-api-reference/preparations/error-code.md)进行解决。

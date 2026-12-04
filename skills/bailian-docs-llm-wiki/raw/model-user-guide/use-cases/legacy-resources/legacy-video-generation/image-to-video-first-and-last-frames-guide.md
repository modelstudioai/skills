---
source_url: https://help.aliyun.com/zh/model-studio/image-to-video-first-and-last-frames-guide
---

# 图生视频-基于首尾帧

万相图生视频模型支持基于首帧图像、尾帧图像与文本提示词，生成平滑过渡的视频。

-   **基础能力**：固定视频时长（5秒）、指定视频分辨率（480P/720P/1080P）、智能改写prompt、添加水印。
-   **特效模板**：仅需输入首帧图片，再选择一个特效模板，生成具有特定动态效果的视频。

**快速入口：**[API参考](../../../../_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md)**｜**[Prompt指南](../../text-to-video-prompt.md)**｜** [万相-图生视频-视频特效列表](../../../../_short/wanx-video-effects-5b23bdd72b8e7944.md)

<a id="快速开始"></a>

<a id="a05623c0f4msm"></a>

## 快速开始

|  |  |  |  |
| --- | --- | --- | --- |
| **输入提示词** | **输入首帧图像** | **输入尾帧图像** | **输出视频（无声视频）** |
| 一个可爱且表情有些忧伤的蓝色小怪物站在雨中。镜头缓慢拉近，定格在小怪物抬头仰望天空的瞬间。 | ![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/0229060771/p958738.png) | ![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/0229060771/p1049069.png) |  |

在调用前，先[获取与配置 API Key](../../../../model-api-reference/preparations/get-api-key.md)，再[配置API Key到环境变量](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)。通过SDK进行调用，请[安装DashScope SDK](../../../../model-api-reference/preparations/install-sdk.md)。

<a id="sec-tabs"></a>

<a id="python-sdk"></a>

<a id="python-sdk-h4"></a>

#### Python SDK

> **重要**
>
> 请确保 DashScope Python SDK 版本**不低于**2.0.1，再运行以下代码。
>
> 若版本过低，可能会触发 “url error, please check url!” 等错误。请参考[安装SDK](../../../../model-api-reference/preparations/install-sdk.md)进行更新。

<a id="code-block"></a>

```python
import os
import dashscope
from dashscope import DashScopeError

# 以下为华北2（北京）地域的配置。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的region取值不同。
# 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

print('please wait...')
# generate 为一步式调用（提交任务并等待完成），返回已完成的 Job
# first_frame_url / last_frame_url 为 input 段字段，不在具名签名内，经 extra_input 透传
try:
    job = client.videos.generate(model="wan2.2-kf2v-flash",
                                 prompt="一个可爱且表情有些忧伤的蓝色小怪物站在雨中。镜头缓慢拉近，定格在小怪物抬头仰望天空的瞬间。",
                                 extra_input={'first_frame_url': "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260126/ixdxvt/wan-kf2v-blue-1.png",
                                              'last_frame_url': "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260126/nhtdrc/wan-kf2v-blue-2.png"},
                                 duration=5,  # 固定为5，不可修改
                                 resolution="720P",
                                 prompt_extend=True,
                                 watermark=True)
    print(job)
    print("video_url:", job.video_url)
except DashScopeError as e:
    print(f"HTTP返回码：{e.status_code}")
    print(f"错误码：{e.code}")
    print(f"错误信息：{e.message}")
    print("请参考文档：https://help.aliyun.com/zh/model-studio/developer-reference/error-code")
```

<a id="java-sdk"></a>

<a id="java-sdk-h4"></a>

#### Java SDK

> **重要**
>
> 请确保 DashScope Java SDK 版本**不低于**`2.22.6`，再运行以下代码。
>
> 若版本过低，可能会触发 “url error, please check url!” 等错误。请参考[安装SDK](../../../../model-api-reference/preparations/install-sdk.md)进行更新。

<a id="code-block-2"></a>

```java
import com.alibaba.dashscope.aigc.videosynthesis.VideoSynthesis;
import com.alibaba.dashscope.aigc.videosynthesis.VideoSynthesisParam;
import com.alibaba.dashscope.aigc.videosynthesis.VideoSynthesisResult;
import com.alibaba.dashscope.exception.ApiException;
import com.alibaba.dashscope.exception.InputRequiredException;
import com.alibaba.dashscope.exception.NoApiKeyException;
import com.alibaba.dashscope.utils.JsonUtils;
import com.alibaba.dashscope.utils.Constants;

public class Image2Video {

    static {
        // 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同，获取URL：https://help.aliyun.com/zh/model-studio/image-to-video-by-first-and-last-frame-api-reference
        Constants.baseHttpApiUrl = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";
    }

    // 若没有配置环境变量，请用百炼API Key将下行替换为：apiKey="sk-xxx"
    // 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    static String apiKey = System.getenv("DASHSCOPE_API_KEY");

    public static void image2video() throws ApiException, NoApiKeyException, InputRequiredException {
        VideoSynthesis vs = new VideoSynthesis();
        VideoSynthesisParam param =
                VideoSynthesisParam.builder()
                        .apiKey(apiKey)
                        .model("wan2.2-kf2v-flash")
                        .prompt("一个可爱且表情有些忧伤的蓝色小怪物站在雨中。镜头缓慢拉近，定格在小怪物抬头仰望天空的瞬间。")
                        .firstFrameUrl("https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260126/ixdxvt/wan-kf2v-blue-1.png")
                        .lastFrameUrl("https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260126/nhtdrc/wan-kf2v-blue-2.png")
                        .resolution("720P")
                        .promptExtend(true)
                        .watermark(true)
                        .build();
        System.out.println("please wait...");
        VideoSynthesisResult result = vs.call(param);
        System.out.println(JsonUtils.toJson(result));
    }

    public static void main(String[] args) {
        try {
            image2video();
        } catch (ApiException | NoApiKeyException | InputRequiredException e) {
            System.out.println(e.getMessage());
        }
        System.exit(0);
    }
}
```

<a id="curl"></a>

<a id="curl-h4"></a>

#### curl

**步骤1：创建任务获取任务ID**

<a id="code-block-3"></a>

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2video/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H 'Content-Type: application/json' \
    -d '{
    "model": "wan2.2-kf2v-flash",
    "input": {
        "first_frame_url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260126/ixdxvt/wan-kf2v-blue-1.png",
        "last_frame_url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260126/nhtdrc/wan-kf2v-blue-2.png",
        "prompt": "一个可爱且表情有些忧伤的蓝色小怪物站在雨中。镜头缓慢拉近，定格在小怪物抬头仰望天空的瞬间。"
    },
    "parameters": {
        "resolution": "720P",
        "prompt_extend": true,
        "watermark": true
    }
}'
```

**步骤2：根据任务ID获取结果**

将`{task_id}`完整替换为上一步接口返回的`task_id`的值。`task_id`查询有效期为24小时，并请将`{WorkspaceId}`替换为真实的[业务空间ID](../../../get-started-with-models/regions.md#h2_migrate_domain)。

<a id="code-block-4"></a>

```bash
curl -X GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id} \
--header "Authorization: Bearer $DASHSCOPE_API_KEY"
```

**输出示例（HTTP 接口返回）**

> `video_url` 有效期24小时，请及时下载视频。

<a id="code-block-5"></a>

```json
{
    "request_id": "c1209113-8437-424f-a386-xxxxxx",
    "output": {
        "task_id": "966cebcd-dedc-4962-af88-xxxxxx",
        "task_status": "SUCCEEDED",
        "video_url": "https://dashscope-result-sh.oss-accelerate.aliyuncs.com/xxx.mp4?Expires=xxx",
         ...
    },
    ...
}
```

<a id="适用范围"></a>

<a id="06f39eafa2dwt"></a>

## 适用范围

-   各地域支持的模型有所差异，且资源相互独立。各地域支持的模型请参见[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)。
-   调用时，确保**模型、Endpoint URL 和 API Key 均属于同一地域**，跨地域调用将会失败。

> **说明**
>
> 本文的示例代码适用于**北京地域**。

<a id="核心能力"></a>

<a id="dbdc7e40e2alh"></a>

## 核心能力

<a id="首尾帧生视频"></a>

<a id="d33030e620z40"></a>

### 首尾帧生视频

**支持模型**：所有模型。

**功能介绍**：根据首帧和尾帧，生成平滑过渡的视频（无声视频）。

**参数设置：**

-   `first_frame_url`：**必填**，必须传入首帧图像。
-   `last_frame_url`：**必填**，必须传入尾帧图像。
-   `prompt`：可选，推荐填写，控制视频画面的变化。

|  |  |  |  |
| --- | --- | --- | --- |
| **输入提示词** | **输入首帧图像** | **输入尾帧图像** | **输出视频（无声视频）** |
| 写实风格,一只小黑猫好奇地仰望天空,镜头从平视角度逐渐升高,最后以俯视角度捕捉到它好奇的眼神。 | ![首帧图像](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8239161571/p944793.png) | ![尾帧图像](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/9239161571/p944794.png) |  |

<a id="sec-tabs-2"></a>

<a id="python-sdk-2"></a>

<a id="python-sdk-2-h4"></a>

#### Python SDK

> 请确保 DashScope Python SDK 版本不低于 2.0.1，可参考[安装SDK](../../../../model-api-reference/preparations/install-sdk.md)进行更新。

<a id="code-block-6"></a>

```python
import os
import dashscope
from dashscope import DashScopeError

# 以下为华北2（北京）地域的配置。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx"
    # 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

def sample_async_call_kf2v():
    # 异步调用，返回一个task_id
    # first_frame_url / last_frame_url 为 input 段字段，不在具名签名内，经 extra_input 透传
    try:
        job = client.videos.jobs.create(model="wan2.2-kf2v-flash",
                                        prompt="写实风格，一只黑色小猫好奇地看向天空，镜头从平视逐渐上升，最后俯拍它的好奇的眼神。",
                                        extra_input={'first_frame_url': "https://wanx.alicdn.com/material/20250318/first_frame.png",
                                                     'last_frame_url': "https://wanx.alicdn.com/material/20250318/last_frame.png"},
                                        duration=5,  # 固定为5，不可修改
                                        prompt_extend=True,
                                        watermark=True)
        print(job)
        print("task_id: %s" % job.task_id)
    except DashScopeError as e:
        print(f"HTTP返回码：{e.status_code}")
        print(f"错误码：{e.code}")
        print(f"错误信息：{e.message}")
        print("请参考文档：https://help.aliyun.com/zh/model-studio/developer-reference/error-code")
        return

    # 等待异步任务结束（指数退避轮询，默认总预算24小时）
    try:
        done = client.videos.jobs.wait(job)
        print(done)
        print(done.video_url)
    except DashScopeError as e:
        print(f"HTTP返回码：{e.status_code}")
        print(f"错误码：{e.code}")
        print(f"错误信息：{e.message}")
        print("请参考文档：https://help.aliyun.com/zh/model-studio/developer-reference/error-code")

if __name__ == '__main__':
    sample_async_call_kf2v()
```

<a id="java-sdk-2"></a>

<a id="java-sdk-2-h4"></a>

#### Java SDK

> 请确保 DashScope Java SDK 版本不低于 `2.22.6`，可参考[安装SDK](../../../../model-api-reference/preparations/install-sdk.md)进行更新。

<a id="code-block-7"></a>

```java
import com.alibaba.dashscope.aigc.videosynthesis.VideoSynthesis;
import com.alibaba.dashscope.aigc.videosynthesis.VideoSynthesisParam;
import com.alibaba.dashscope.aigc.videosynthesis.VideoSynthesisResult;
import com.alibaba.dashscope.exception.ApiException;
import com.alibaba.dashscope.exception.InputRequiredException;
import com.alibaba.dashscope.exception.NoApiKeyException;
import com.alibaba.dashscope.utils.JsonUtils;
import com.alibaba.dashscope.utils.Constants;

public class Image2Video {

    static {
        // 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同，获取URL：https://help.aliyun.com/zh/model-studio/image-to-video-by-first-and-last-frame-api-reference
        Constants.baseHttpApiUrl = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";
    }

    // 若没有配置环境变量，请用百炼API Key将下行替换为：apiKey="sk-xxx"
    // 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    static String apiKey = System.getenv("DASHSCOPE_API_KEY");

    public static void image2video() throws ApiException, NoApiKeyException, InputRequiredException {
        VideoSynthesis vs = new VideoSynthesis();
        VideoSynthesisParam param =
                VideoSynthesisParam.builder()
                        .apiKey(apiKey)
                        .model("wan2.2-kf2v-flash")
                        .prompt("写实风格，一只黑色小猫好奇地看向天空，镜头从平视逐渐上升，最后俯拍它的好奇的眼神。")
                        .firstFrameUrl("https://wanx.alicdn.com/material/20250318/first_frame.png")
                        .lastFrameUrl("https://wanx.alicdn.com/material/20250318/last_frame.png")
                        .resolution("720P")
                        .promptExtend(true)
                        .watermark(true)
                        .build();
        // 异步调用
        VideoSynthesisResult task = vs.asyncCall(param);
        System.out.println(JsonUtils.toJson(task));
        System.out.println("please wait...");

        //获取结果
        VideoSynthesisResult result = vs.wait(task, apiKey);
        System.out.println(JsonUtils.toJson(result));
    }

    public static void main(String[] args) {
        try {
            image2video();
        } catch (ApiException | NoApiKeyException | InputRequiredException e) {
            System.out.println(e.getMessage());
        }
        System.exit(0);
    }
}
```

<a id="curl-2"></a>

<a id="curl-2-h4"></a>

#### curl

**步骤1：创建任务获取任务ID**

<a id="code-block-8"></a>

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2video/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H 'Content-Type: application/json' \
    -d '{
    "model": "wan2.2-kf2v-flash",
    "input": {
        "first_frame_url": "https://wanx.alicdn.com/material/20250318/first_frame.png",
        "last_frame_url": "https://wanx.alicdn.com/material/20250318/last_frame.png",
        "prompt": "写实风格，一只黑色小猫好奇地看向天空，镜头从平视逐渐上升，最后俯拍它的好奇的眼神。"
    },
    "parameters": {
        "resolution": "720P",
        "prompt_extend": true,
        "watermark": true
    }
}'
```

**步骤2：根据任务ID获取结果**

将`{task_id}`完整替换为上一步接口返回的`task_id`的值。`task_id`查询有效期为24小时，并请将`{WorkspaceId}`替换为真实的[业务空间ID](../../../get-started-with-models/regions.md#h2_migrate_domain)。

<a id="code-block-9"></a>

```bash
curl -X GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id} \
--header "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="使用视频特效"></a>

<a id="e4e8fe3b49tet"></a>

### 使用视频特效

**支持模型**：`wanx2.1-kf2v-plus`。

**功能介绍**：输入首帧，无需输入提示词和尾帧图像，直接使用内置的特效模板，实现特定特效。

**参数设置：**

-   `template`：**必填**，指定特效名称（例如 "mech1" 表示机械觉醒特效）。调用前请查阅[万相-图生视频-视频特效列表](../../../../_short/wanx-video-effects-5b23bdd72b8e7944.md)，确认模型是否支持，以免调用失败。
-   `first_frame_url`：**必填**，必须传入首帧图像。
-   `last_frame_url`：**忽略**，在使用特效时，last\_frame\_url 字段无效，建议留空或不传。
-   `prompt`：**忽略**，在使用特效时，prompt 字段无效，建议留空或不传。

|  |  |
| --- | --- |
| **输入首帧图像** | **输出视频（特效视频）** |
| ![首尾帧生视频-视频特效-demo](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8150385571/p1000087.png) |  |

<a id="sec-tabs-3"></a>

<a id="python-sdk-3"></a>

<a id="python-sdk-3-h4"></a>

#### Python SDK

> 请确保 DashScope Python SDK 版本不低于 2.0.1，可参考[安装SDK](../../../../model-api-reference/preparations/install-sdk.md)进行更新。

<a id="code-block-10"></a>

```python
import os
import dashscope
from dashscope import DashScopeError

# 以下为华北2（北京）地域的配置。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx"
    # 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

def sample_async_call_kf2v():
    # 异步调用，返回一个task_id
    # first_frame_url / template（视频特效模板）为 input 段字段，不在具名签名内，经 extra_input 透传
    try:
        job = client.videos.jobs.create(model="wanx2.1-kf2v-plus",
                                        extra_input={'first_frame_url': "https://ty-yuanfang.oss-cn-hangzhou.aliyuncs.com/lizhengjia.lzj/tmp/11.png",
                                                     'template': "mech1"},
                                        resolution="720P",
                                        watermark=True)
        print(job)
        print("task_id: %s" % job.task_id)
    except DashScopeError as e:
        print(f"HTTP返回码：{e.status_code}")
        print(f"错误码：{e.code}")
        print(f"错误信息：{e.message}")
        print("请参考文档：https://help.aliyun.com/zh/model-studio/developer-reference/error-code")
        return

    # 等待异步任务结束（指数退避轮询，默认总预算24小时）
    try:
        done = client.videos.jobs.wait(job)
        print(done)
        print(done.video_url)
    except DashScopeError as e:
        print(f"HTTP返回码：{e.status_code}")
        print(f"错误码：{e.code}")
        print(f"错误信息：{e.message}")
        print("请参考文档：https://help.aliyun.com/zh/model-studio/developer-reference/error-code")

if __name__ == '__main__':
    sample_async_call_kf2v()
```

<a id="java-sdk-3"></a>

<a id="java-sdk-3-h4"></a>

#### Java SDK

> 请确保 DashScope Java SDK 版本不低于 `2.22.6`，可参考[安装SDK](../../../../model-api-reference/preparations/install-sdk.md)进行更新。

<a id="code-block-11"></a>

```java
import com.alibaba.dashscope.aigc.videosynthesis.VideoSynthesis;
import com.alibaba.dashscope.aigc.videosynthesis.VideoSynthesisParam;
import com.alibaba.dashscope.aigc.videosynthesis.VideoSynthesisResult;
import com.alibaba.dashscope.exception.ApiException;
import com.alibaba.dashscope.exception.InputRequiredException;
import com.alibaba.dashscope.exception.NoApiKeyException;
import com.alibaba.dashscope.utils.JsonUtils;
import com.alibaba.dashscope.utils.Constants;

public class Image2Video {
    static {
        // 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同，获取URL：https://help.aliyun.com/zh/model-studio/image-to-video-by-first-and-last-frame-api-reference
        Constants.baseHttpApiUrl = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";
    }

    // 若没有配置环境变量，请用百炼API Key将下行替换为：apiKey="sk-xxx"
    // 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    static String apiKey = System.getenv("DASHSCOPE_API_KEY");

    public static void image2video() throws ApiException, NoApiKeyException, InputRequiredException {
        VideoSynthesis vs = new VideoSynthesis();
        VideoSynthesisParam param =
                VideoSynthesisParam.builder()
                        .apiKey(apiKey)
                        .model("wanx2.1-kf2v-plus")
                        .firstFrameUrl("https://ty-yuanfang.oss-cn-hangzhou.aliyuncs.com/lizhengjia.lzj/tmp/11.png")
                        .template("mech1")   /*特效模板*/
                        .resolution("720P")
                        .watermark(true)
                        .build();
        // 异步调用
        VideoSynthesisResult task = vs.asyncCall(param);
        System.out.println(JsonUtils.toJson(task));
        System.out.println("please wait...");

        //获取结果
        VideoSynthesisResult result = vs.wait(task, apiKey);
        System.out.println(JsonUtils.toJson(result));
    }

    public static void main(String[] args) {
        try {
            image2video();
        } catch (ApiException | NoApiKeyException | InputRequiredException e) {
            System.out.println(e.getMessage());
        }
        System.exit(0);
    }
}
```

<a id="curl-3"></a>

<a id="curl-3-h4"></a>

#### curl

**步骤1：创建任务获取任务ID**

<a id="code-block-12"></a>

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/image2video/video-synthesis' \
    -H 'X-DashScope-Async: enable' \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H 'Content-Type: application/json' \
    -d '{
    "model": "wanx2.1-kf2v-plus",
    "input": {
        "first_frame_url": "https://ty-yuanfang.oss-cn-hangzhou.aliyuncs.com/lizhengjia.lzj/tmp/11.png",
        "template": "mech1"
    },
    "parameters": {
        "resolution": "720P",
        "watermark": true
    }
}'
```

**步骤2：根据任务ID获取结果**

将`{task_id}`完整替换为上一步接口返回的`task_id`的值。`task_id`查询有效期为24小时，并请将`{WorkspaceId}`替换为真实的[业务空间ID](../../../get-started-with-models/regions.md#h2_migrate_domain)。

<a id="code-block-13"></a>

```bash
curl -X GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id} \
--header "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="如何输入图像"></a>

<a id="69308edfbebnx"></a>

## 如何输入图像

-   **图像数量**：1张首帧图像，1张尾帧图像。
-   **输入方式**：图像URL、本地文件路径、Base64 编码字符串。

<a id="accordion-方式一-图像url-http-接口-sdk-推荐"></a>

方式一：图像URL（HTTP 接口、SDK） 推荐

-   **公网URL**：支持 HTTP 或 HTTPS 协议。示例：[](https://xxxx/xxx.png)[https://xxxx/xxx.png](https://xxxx/xxx.png)。
-   **临时URL**：支持OSS协议，必须通过[上传文件获取临时 URL](../../../../model-api-reference/more-about-models/get-temporary-file-url.md)。示例：oss://dashscope-instant/xxx/xxx.png。

<a id="accordion-方式二-本地文件路径-仅限sdk"></a>

方式二：本地文件路径（仅限SDK）

不同编程语言（Python/Java）对文件路径的要求略有不同，请严格参照下方规则拼写。

**Python SDK**：支持**绝对路径和相对路径**。文件路径规则如下：

<table><thead><tr><th><p><strong>操作系统</strong></p></th><th><p><strong>传入的文件路径</strong></p></th><th><p><strong>示例（绝对路径）</strong></p></th><th><p><strong>示例（相对路径）</strong></p></th></tr></thead><tbody><tr><td><p>Linux / macOS</p></td><td rowspan="2"><p>file://{文件的绝对路径或相对路径}</p></td><td><p>file:///home/images/test.png</p></td><td><p>file://./images/test.png</p></td></tr><tr><td><p>Windows</p></td><td><p>file://D:/images/test.png</p></td><td><p>file://./images/test.png</p></td></tr></tbody></table>

**Java SDK**：仅支持**绝对路径**。文件路径规则如下：

| 操作系统 | 传入的文件路径 | 示例（绝对路径） |
| --- | --- | --- |
| Linux / macOS | file://{文件的绝对路径} | file:///home/images/test.png |
| Windows | file:///{文件的绝对路径} | file:///D:/images/test.png |

<a id="accordion-方式三-base64-编码字符串-http-接口-sdk"></a>

方式三：Base64 编码字符串（HTTP 接口、SDK）

-   **示例值**：`data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAABDg......`（示例已截断，仅做演示）**。**
    
-   **格式要求**：遵循 `data:{MIME_type};base64,{base64_data}` 的格式，其中：
    
    -   {base64\_data}：图像文件经过 Base64 编码后的字符串。
        
    -   {MIME\_type}：图像的媒体类型，需与文件格式对应。
        
        | 图像格式 | MIME Type |
        | --- | --- |
        | JPEG | image/jpeg |
        | JPG | image/jpeg |
        | PNG | image/png |
        | BMP | image/bmp |
        | WEBP | image/webp |
        

<a id="示例代码-图像的多种输入方式"></a>

<a id="0b60fba67ann8"></a>

#### 示例代码：图像的多种输入方式

<a id="fig-code-group"></a>

<a id="fig-code-group-python-sdk-tab"></a>

Python SDK

<a id="code-code-group-python-sdk"></a>

```python
import base64
import os
import mimetypes
import dashscope
from dashscope import DashScopeError

# 以下为华北2（北京）地域的配置。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx"
    # 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

# --- 辅助函数：用于 Base64 编码 ---
# 格式为 data:{MIME_type};base64,{base64_data}
def encode_file(file_path):
    mime_type, _ = mimetypes.guess_type(file_path)
    if not mime_type or not mime_type.startswith("image/"):
        raise ValueError("不支持或无法识别的图像格式")
    with open(file_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
    return f"data:{mime_type};base64,{encoded_string}"

"""
图像输入方式说明：
以下提供了三种图片输入方式，三选一即可

1. 使用公网URL - 适合已有公开可访问的图片
2. 使用本地文件 - 适合本地开发测试
3. 使用Base64编码 - 适合私有图片或需要加密传输的场景
"""

# 【方式一】使用公网图片 URL
first_frame_url = "https://wanx.alicdn.com/material/20250318/first_frame.png"
last_frame_url = "https://wanx.alicdn.com/material/20250318/last_frame.png"

# 【方式二】使用本地文件（支持绝对路径和相对路径）
# 格式要求：file:// + 文件路径
# 示例（绝对路径）：
# first_frame_url = "file://" + "/path/to/your/first_frame.png"  # Linux/macOS
# last_frame_url = "file://" + "C:/path/to/your/last_frame.png"  # Windows
# 示例（相对路径）：
# first_frame_url = "file://" + "./first_frame.png"              # 以实际路径为准
# last_frame_url = "file://" + "./last_frame.png"                # 以实际路径为准

# 【方式三】使用Base64编码的图片
# first_frame_url = encode_file("./first_frame.png")            # 以实际路径为准
# last_frame_url = encode_file("./last_frame.png")              # 以实际路径为准

def sample_sync_call_kf2v():
    print('please wait...')
    # generate 为一步式调用（提交任务并等待完成），返回已完成的 Job
    # first_frame_url / last_frame_url 为 input 段字段，不在具名签名内，经 extra_input 透传
    try:
        job = client.videos.generate(model="wan2.2-kf2v-flash",
                                     prompt="写实风格，一只黑色小猫好奇地看向天空，镜头从平视逐渐上升，最后俯拍它的好奇的眼神。",
                                     extra_input={'first_frame_url': first_frame_url,
                                                  'last_frame_url': last_frame_url},
                                     resolution="720P",
                                     prompt_extend=True)
        print(job)
        print(job.video_url)
    except DashScopeError as e:
        print(f"HTTP返回码：{e.status_code}")
        print(f"错误码：{e.code}")
        print(f"错误信息：{e.message}")
        print("请参考文档：https://help.aliyun.com/zh/model-studio/developer-reference/error-code")

if __name__ == '__main__':
    sample_sync_call_kf2v()
```

<a id="fig-code-group-java-sdk-tab"></a>

Java SDK

<a id="code-code-group-java-sdk"></a>

```java
// Copyright (c) Alibaba, Inc. and its affiliates.

import com.alibaba.dashscope.aigc.videosynthesis.VideoSynthesis;
import com.alibaba.dashscope.aigc.videosynthesis.VideoSynthesisParam;
import com.alibaba.dashscope.aigc.videosynthesis.VideoSynthesisResult;
import com.alibaba.dashscope.exception.ApiException;
import com.alibaba.dashscope.exception.InputRequiredException;
import com.alibaba.dashscope.exception.NoApiKeyException;
import com.alibaba.dashscope.utils.Constants;
import com.alibaba.dashscope.utils.JsonUtils;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Base64;
import java.util.HashMap;
import java.util.Map;

/**
 * 环境要求
 *      dashscope java SDK >= 2.20.9
 * 更新maven依赖:
 *      https://mvnrepository.com/artifact/com.alibaba/dashscope-sdk-java
 */
public class Kf2vSync {

    static {
        // 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
```

<a id="输出视频"></a>

<a id="80761d0d13me6"></a>

## 输出视频

-   **视频数量**：1个。
    
-   **视频规格**：各模型的输出规格有所差异，具体请参见[视频规格](image-to-video-first-and-last-frames-guide.md#06f39eafa2dwt)。
    
-   **视频URL有效期**：**24小时**。
    
-   **视频尺寸**：由输入首帧图像和设置的分辨率`resolution`决定。
    
    -   模型将尽量保持输入首帧图像的宽高比不变，缩放总像素数接近目标值。因编码规范，输出视频的宽高必须被16整除，模型会自动微调尺寸。
    -   例如：输入图像750×1000（宽高比 3:4 = 0.75），设置 resolution = "720P"（目标总像素约 92 万）。最终输出可能为 816 × 1104（宽高比 ≈ 0.739，总像素 ≈ 90 万），且宽高均为 16 的倍数。

<a id="计费与限流"></a>

<a id="6f5774ce5fqie"></a>

## 计费与限流

-   模型免费额度和计费单价请参见[模型价格](../../../test-1/model-pricing.md#517789fb633zr)。
    
-   模型限流请参见[万相系列](../../../get-started-with-models/rate-limit.md)。
    
-   计费说明：
    
    -   输入不计费，输出计费。输出按成功生成的 **视频秒数** 计费。
    -   模型调用失败或处理错误不产生任何费用，也不消耗[新人免费额度](../../../test-1/new-free-quota.md)。
    -   图生视频还支持[节省计划](https://help.aliyun.com/zh/model-studio/billing-for-model-studio)。

<a id="api文档"></a>

<a id="a847ef6c2ecvj"></a>

## API文档

[图生视频-基于首尾帧API参考](../../../../_short/legacy-image-to-video-by-first-and-last-frame-ap-524bb66cfed1f5de.md)

<a id="常见问题"></a>

<a id="01dd2cf1ff8ql"></a>

## 常见问题

<a id="q-如何生成特定宽高比-如3-4-的视频"></a>

<a id="d4c9286243gjf"></a>

#### Q：如何生成特定宽高比（如3:4）的视频？

A：当前 API 不支持直接指定视频宽高比。您只能通过 `resolution` 参数设置视频的分辨率。

`resolution` 控制的是视频的总像素数量，而非严格固定宽高比。模型会优先保留首帧图像（`first_frame_url`）的原始宽高比，并在此基础上进行微调，以满足视频编码要求（即宽度和高度均需为 16 的整数倍）。因此，若希望输出接近 3:4 的视频，建议上传宽高比为 3:4 的首帧图像，模型将尽可能保持该比例。

> 例如：输入图像750×1000（宽高比 3:4 = 0.75），设置 resolution = "720P"（目标总像素约 92 万）。最终输出可能为 816 × 1104（宽高比 ≈ 0.739，总像素 ≈ 90 万），且宽高均为 16 的倍数。

<a id="q-为什么运行sdk代码时出现-url-error-please-check-url-错误"></a>

<a id="556cf15871rin"></a>

#### Q：为什么运行SDK代码时出现 “url error, please check url!” 错误？

A：请确保：

-   DashScope Python SDK 版本不低于 2.0.1。
-   DashScope Java SDK 版本不低于 `2.22.6`。

若版本过低，可能会触发 “url error, please check url!” 的错误。请参考[升级SDK](../../../../model-api-reference/preparations/install-sdk.md)进行更新。

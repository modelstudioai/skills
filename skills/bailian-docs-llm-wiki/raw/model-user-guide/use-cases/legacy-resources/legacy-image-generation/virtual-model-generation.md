---
source_url: https://help.aliyun.com/zh/model-studio/virtual-model-generation
---

# 虚拟模特生成

万相-虚拟模特模型支持在保持真人实拍模特站姿不变的前提下，对拍摄背景图、模特进行替换，快速生成更多模特拍摄图。

> **重要**
>
> -   本文档仅适用于华北2（北京）地域，且必须使用该地域的[API Key](https://bailian.console.aliyun.com/model/settings/api-key)。
> -   wanx-virtualmodel、virtualmodel-v2 模型当前仅提供**免费体验**，免费额度用完后不可调用且不支持付费，推荐参考[图像编辑-千问](../../../model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md)或[图像编辑-万相2.1](wanx-image-edit.md)获取替代方案。

<a id="基本介绍"></a>

<a id="84fe04b018n4c"></a>

## 基本介绍

万相-虚拟模特可以对上传的真人或者人台实拍商品展示图进行智能生成，将其中的模特和背景替换为心仪的内容，在保持人物姿态不变的情况下，使用虚拟模特对商品进行更加精美、多样的展示。支持各种与模特产生互动的商品，如手持小商品、服装、鞋靴、配饰等。

如想了解功能效果或使用流程，可以在[万相-虚拟模特](https://tongyi.aliyun.com/wanxiang/app/virtual-model)(V0.7)功能中进行初步体验。

<a id="使用场景"></a>

<a id="5745bcbe728r4"></a>

### 使用场景

-   商品模特创意设计：电商商品设计领域，客户上传一张身着基础款连衣裙的模特照片，通过虚拟模特功能，选择维多利亚时代复古风格的虚拟模特与奢华背景，保留原有模特的优雅姿态，将连衣裙材质和色彩自动调整以匹配新场景，实现高端定制系列的视觉预览。
-   珠宝饰品穿戴展示：珠宝商希望突出展示其新款项链，上传佩戴基础项链的半身人台照或者基础模特照，通过AI技术生成更为精致优美的虚拟模特，实现虚拟模特穿戴珠宝的璀璨效果，同时调整背景为高贵典雅的室内环境，提升商品档次感，增加珠宝细节纹理融合。
-   模特鞋靴穿戴展示：设计师为展示新款多功能球鞋，上传穿着新款鞋靴的基础站立姿势的模特照片，利用虚拟模特技术快速更换生成新的虚拟模特，生成一系列从休闲街头风到专业运动风格背景展示图，满足不同顾客群体的场景需求，创造出多样化的时尚造型。
-   童装童鞋模特生成：童装品牌需要展示儿童在多风格场景中的穿着效果，上传基础照片后，使用虚拟模特生成活泼可爱的儿童形象，更换为品牌最新童装系列，背景设置为学校、游乐场等场景，展现孩子们的天真烂漫与服装的舒适度，确保童装新品都能极速展示。

<a id="特色优势"></a>

<a id="ff96e05b3di34"></a>

### 特色优势

-   效果业界领先：虚拟模特生成图像语义一致性更精准，AI局部创作布局自然、细节丰富、画面细腻、结果逼真，又保持视觉效果的和谐与专业性，无需担心人工合成的痕迹。
-   稳定、易用平台服务：提供在高并发、大流量下的稳定虚拟模特图片生成响应，可直接调用的简单推理API 接口，服务简单易用，易被集成，兼容性强。
-   模特图高品质生成：支持人台图、真人图、服装图模特生成，支持2:1、16:9、4:3、1:1、3:4、9:16、1:2多比例图片生成，支持最大短边大小到2024，支持背景参考图输入和权重自由配置。

<a id="模型概览"></a>

<a id="09c221880dp5b"></a>

### 模型概览

<table><thead><tr><th><strong>模型版本</strong></th><th><strong>模型名称</strong></th><th><strong>模型简介</strong></th></tr></thead><tbody><tr><td><p>虚拟模特</p><p>（V1版本）</p></td><td><p>wanx-virtualmodel</p></td><td><ul><li><p>支持真人实拍图上传</p></li></ul><ul><li><p>生成的图片短边：512像素或1024像素</p></li></ul></td></tr><tr><td><p>虚拟模特V2</p><p>（V2版本）</p></td><td><p>virtualmodel-v2</p></td><td><ul><li><p>支持真人、人台实拍图上传</p></li><li><p>生成的图片短边为：1024像素或2048像素</p></li><li><p>支持改变分辨率，生成图片长宽比可选择：比例不变、2:1、16:9、4:3、1:1、3:4、 9:16、1:2。</p></li><li><p>支持背景参考图权重自由控制</p></li><li><p>文本引导效果更准确</p></li></ul></td></tr></tbody></table>

<table><thead><tr><th rowspan="2"><strong>模型名称</strong></th><th rowspan="2"><strong>计费单价</strong></th><th colspan="2"><strong>限流（主账号与RAM子账号共用）</strong></th><th rowspan="2"><p><strong>免费额度</strong><a href="../../../test-1/new-free-quota.md">（查看）</a></p></th></tr><tr><th><strong>任务下发接口RPS限制</strong></th><th><strong>同时处理中任务数量</strong></th></tr></thead><tbody><tr><td><p>wanx-virtualmodel</p></td><td rowspan="2"><p>目前仅供免费体验。</p><blockquote><p>免费额度用完后不可调用，推荐参考<a href="../../../model-experience/image-and-video-generation/image-model/image-edit-guide/qwen-image-edit-guide.md">图像编辑-千问</a>或<a href="wanx-image-edit.md">图像编辑-万相2.1</a>获取替代方案。</p></blockquote></td><td rowspan="2"><p>2</p></td><td rowspan="2"><p>1</p></td><td rowspan="2"><p>500张</p></td></tr><tr><td><p>virtualmodel-v2</p></td></tr></tbody></table>

<a id="快速开始"></a>

<a id="46758eeb89xcr"></a>

## 快速开始

图像关键参数：

-   图像格式：JPEG、JPG、PNG、WEBP。
-   图像大小：建议不超过5MB。
-   图像分辨率：长宽比大于1:2且小于2:1，大于256×256像素，长边小于4096像素，人脸占比不低于128×128像素。
-   URL地址中不能包含中文字符。
-   V1、V2版本prompt输入支持中英文格式的提示词描述。

<a id="virtualmodel-v2-推荐"></a>

<a id="b868524dfbips"></a>

### virtualmodel-V2（推荐）

支持输入真人实拍图和英文任务描述，模型在保持人物站姿不变的前提下，重新生成展拍图。

相较于wanx-virtualmodel，virtualmodel-v2对任务文字描述的理解更加准确。

|  |  |  |  |  |  |
| --- | --- | --- | --- | --- | --- |
| **原始图像（base\_image\_url）** | **期望保留区域（mask\_image\_url）** | **全身形象描述（prompt）** | **人像面部描述（face\_prompt）** | **背景参考图像（background\_image\_url）** | **输出** |
| ![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/4644874271/p827236.png) | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7068778171/p810523.png) | A woman stands on a rural road | good face, beautiful face, best quality. | ![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/4644874271/p827239.png) | ![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/4644874271/p827240.png) |

由于模型计算耗时较长，示例代码展示异步处理的调用方式，以避免请求超时。

您需要已[获取与配置 API Key](../../../../model-api-reference/preparations/get-api-key.md)并[配置API Key到环境变量](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)。

调用时请将`{WorkspaceId}`替换为真实的[业务空间ID](../../../get-started-with-models/regions.md#h2_migrate_domain)。

<a id="sec-tabs"></a>

<a id="curl"></a>

<a id="curl-h4"></a>

#### curl

**1、创建虚拟模特生成任务**

接口返回任务ID，可根据任务ID查询图像生成的结果。

<a id="code-block"></a>

```bash
# 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/virtualmodel/generation' \
--header 'X-DashScope-Async: enable' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
  "model": "virtualmodel-v2",
  "input": {
    "base_image_url": "https://g-adoc.alcasset.com/media/maas_docs/sfm/common/images/6a4b3c2d1e0f9275.jpg",
    "mask_image_url": "https://g-adoc.alcasset.com/media/maas_docs/sfm/common/images/6a4b3c2d1e0f9274.png",
    "prompt": "A woman stands on a rural road",
    "face_prompt": "good face, beautiful face, best quality.",
    "background_image_url": "https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/4644874271/p827239.png"
  },
  "parameters": {
      "short_side_size": "1024",
      "n": 1
  }
}'
```

**2、根据任务ID查询结果**

<a id="code-block-2"></a>

```bash
# 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
curl -X GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{your_task_id} \
     -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
```

<a id="wanx-virtualmodel-v1"></a>

<a id="c1a71f242bzev"></a>

### wanx-virtualmodel-V1

wanx-virtualmodel，输入真人模特实拍图和中英文任务描述，模型在保持人物站姿不变的前提下，生成展拍图。

|  |  |  |  |  |
| --- | --- | --- | --- | --- |
| **原始图像（base\_image\_url）** | **期望保留区域（mask\_image\_url）** | **全身形象描述（prompt）** | **人像面部描述（face\_prompt）** | **输出** |
| ![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7749386271/p850516.png) | ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7068778171/p810523.png) | 一名年轻女子，身穿白色短裤，极简风格调色板，长镜头，双色效果，暗银色和浅粉色 | 一名年轻女子，面容娇好，最好的品质 | ![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7749386271/p850911.png) |

由于模型计算耗时较长，示例代码展示异步处理的调用方式，以避免请求超时。API调用准备可参考[虚拟模特](../../../../model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md)。

调用时请将`{WorkspaceId}`替换为真实的[业务空间ID](../../../get-started-with-models/regions.md#h2_migrate_domain)。

<a id="sec-tabs-2"></a>

<a id="curl-2"></a>

<a id="curl-2-h4"></a>

#### curl

**1、创建虚拟模特生成任务**

接口返回任务ID，可根据任务ID查询图像生成的结果。

<a id="code-block-3"></a>

```bash
# 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/virtualmodel/generation' \
--header 'X-DashScope-Async: enable' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
  "model": "wanx-virtualmodel",
  "input": {
    "base_image_url": "https://g-adoc.alcasset.com/media/maas_docs/sfm/common/images/6a4b3c2d1e0f9275.jpg",
    "mask_image_url": "https://g-adoc.alcasset.com/media/maas_docs/sfm/common/images/6a4b3c2d1e0f9274.png",
    "prompt": "一名年轻女子，身穿白色短裤，极简风格调色板，长镜头，双色效果（暗银色和浅粉色）",
    "face_prompt": "年轻女子，面容姣好，最高品质"
  },
  "parameters": {
    "short_side_size": "512",
    "n": 2
  }
}'
```

**2、根据任务ID查询结果**

<a id="code-block-4"></a>

```bash
# 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
curl -X GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{your_task_id} \
     -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="场景示例"></a>

<a id="377b2738fb3ib"></a>

## 场景示例

<a id="wanx-virtualmodel-v1-2"></a>

<a id="2ae469b789wyl"></a>

### wanx-virtualmodel-V1

<table><thead><tr><th><p><strong>输入图</strong></p></th><th><p><strong>参数配置</strong></p></th><th><p><strong>输出图</strong></p></th></tr></thead><tbody><tr><td colspan="3"><p><strong>真人图示例</strong></p></td></tr><tr><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8068778171/p810512.jpeg" alt="image.jpeg"></p></td><td><p>&quot;prompt&quot;:&quot;一位年轻男性站着摆拍，在空荡的卧室里，窗户旁边，阳光照射进来，highly detailed，8K，极简主义风格&quot;</p><p>&quot;face_prompt&quot;:&quot;英俊的男性，脸好，脸美，质量上乘，杰作，（逼真度：1.4）&quot;</p><p>&quot;predefined_face_id&quot;:&quot;boy3&quot;</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8068778171/p810516.png" alt="image.png"></p></td></tr></tbody></table>

<a id="virtualmodel-v2"></a>

<a id="318e914764h3w"></a>

### virtualmodel-V2

<table><thead><tr><th><p><strong>输入图</strong></p></th><th><p><strong>参数配置</strong></p></th><th><p><strong>输出图</strong></p></th></tr></thead><tbody><tr><td colspan="3"><p><strong>真人图示例</strong></p></td></tr><tr><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8068778171/p810519.jpeg" alt="image.jpeg"></p></td><td><p>&quot;prompt&quot;:&quot;a beautiful chinese girl, she stands in front of a pure pink background, she is smiling&quot;</p><p>&quot;face_prompt&quot;:&quot;good face, beautiful face, best quality.&quot;</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8068778171/p810510.png" alt="image.png"></p></td></tr><tr><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8068778171/p810520.jpeg" alt="image.jpeg"></p></td><td><p>&quot;prompt&quot;:&quot;a beautiful chinese girl, at a pastel-themed ice cream pop-up store, the sunny weather casts a warm glow, highlighting the colorful dessert displays and a clear blue sky, she is smiling&quot;</p><p>&quot;face_prompt&quot;:&quot;good face, beautiful face, best quality.&quot;</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7068778171/p810518.png" alt="image.png"></p></td></tr><tr><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8068778171/p810521.jpeg" alt="image.jpeg"></p></td><td><p>&quot;prompt&quot;:&quot;A woman stands on a rural road&quot;</p><p>&quot;face_prompt&quot;:&quot;good face, beautiful face, best quality.&quot;</p><p>&quot;background_image_url&quot;:<img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7068778171/p810509.png" alt="image.png"></p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8068778171/p810517.png" alt="image.png"></p></td></tr><tr><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8068778171/p810511.png" alt="image.png"></p></td><td><p>&quot;prompt&quot;:&quot;A Europe handsome man, natural light, open subway platform, he is waiting, behind him is an incoming train. the train is coming from left to right&quot;</p><p>&quot;face_prompt&quot;:&quot;good face, beautiful face, best quality.&quot;</p><p>&quot;aspect_ratio&quot;:&quot;4:3&quot;</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7068778171/p810505.png" alt="image.png"></p></td></tr><tr><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7068778171/p810514.png" alt="image.png"></p></td><td><p>&quot;prompt&quot;:&quot;A person's hands are holding a bottle for display. The background is saffron yellow, and sunlight is shining on it.&quot;</p><p>&quot;face_prompt&quot;:&quot;good face, beautiful face, best quality.&quot;</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8068778171/p810508.png" alt="image.png"></p></td></tr><tr><td colspan="3"><p><strong>人台图示例</strong></p></td></tr><tr><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8068778171/p810506.png" alt="image.png"></p></td><td><p>&quot;prompt&quot;:&quot;A woman stands in front of a quaint French flower shop, the charming streetscape embodying the essence of a picturesque scene in France. Brightly colored flowers in an array of varieties spill out from buckets and vases, creating a vibrant tapestry that decorates the storefront. The cobblestone path tells tales of a city rich in history, and the shop itself, with its traditional façade and large windows, invites passersby to pause and indulge in the visual feast of petals and leaves. good hands&quot;</p><p>&quot;face_prompt&quot;:&quot;good face, beautiful face, best quality.&quot;</p><p>&quot;aspect_ratio&quot;:&quot;4:3&quot;</p><p>&quot;background_image_url&quot;:<img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8068778171/p810504.png" alt="image.png"></p><p>&quot;realPerson&quot;:false</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7068778171/p810513.png" alt="image.png"></p></td></tr><tr><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8068778171/p810507.png" alt="image.png"></p></td><td><p>&quot;prompt&quot;:&quot;A woman stands beside a luxurious swimming pool, her attire and posture suggesting leisure and relaxation. The pool's calm, crystal-clear waters reflect the surrounding opulent setting, with elegant lounge chairs inviting moments of repose under the sun. Perhaps it's a high-end resort or an upscale private villa, where the tiled pool deck and meticulously landscaped greenery speak of exclusivity and refinement.&quot;</p><p>&quot;face_prompt&quot;:&quot;good face, beautiful face, best quality.&quot;</p><p>&quot;aspect_ratio&quot;:&quot;4:3&quot;</p><p>&quot;realPerson&quot;:false</p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8068778171/p810515.png" alt="image.png"></p></td></tr></tbody></table>

<a id="api参考"></a>

<a id="8db33ec4b87vm"></a>

## API参考

API的输入输出参数，请参见[虚拟模特](../../../../model-api-reference/image-generation/image-creative-tools-api-reference/virtual-model-api-details.md)。

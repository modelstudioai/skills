---
source_url: https://help.aliyun.com/zh/model-studio/qwen-image-edit-guide
---

# 千问图像生成与编辑

使用千问图像 3.5 生成海报、持续编辑图片、合成多张参考图，并提取带透明通道的 PNG 素材。

![云上书市日场海报，热气球吊起书页上的微缩城镇，底部票根分三栏列出日程](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f8ac1.webp)

[原图 · 日场](#image-create)

![云上书市夜场海报，钟楼后升起满月，右上角印章和底部三栏日程均已更新](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f8a18.png)

[第一轮 · 改为夜场](#image-edit)

![夜场海报右上角的印章由橘红色改为青绿色，印章文字仍为“夜场”](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f8a1f.png)

[第二轮 · 印章改色](#image-continue)

第一轮将晴空改为星夜，更新印章文字和三栏日程。第二轮只把右上角印章的底色改为青绿色，标题、日期、书城和日程保持不变。

示例代码和两轮海报编辑均使用 qwen-image-3.5。日场原图和阅读室样图由 3.0 系列生成，角色合成和胸针样图由 2.1 系列生成。

[线稿渲染](#image-compose)[多图合成](#ec1bc82f88x04)[抠图（透明 PNG）](#image-alpha)

<a id="文生图"></a>

<a id="image-create"></a>

<a id="61747164c4o6o"></a>

## 文生图

用 qwen-image-3.5 生成“云上书市”海报。按从上到下的顺序描述标题、书城和票根，用引号标出要印在海报上的文字，逐栏指定时间和活动。

**提示词**

<a id="code-block"></a>

```text
制作一张竖版文化节主视觉，像一份设计精良的旅行海报。顶部占五分之一，奶油白色的云间用浓蓝色超粗美术字排“云上书市”，右上放一枚橘红色圆形印章，反白字“日场”。标题下方细字横排“夏日阅读节  07.26”。中间是一座漂浮在晴空和云海中的精美微缩书城。巨大的朱红与奶白竖条纹热气球，细细的缆绳向下牵起整座岛屿。岛的基座是一本摊开的深蓝色精装书，金色书口，书页翻卷成山坡。从斜上方能看见书上三条错落的街道、拱廊、遮阳篷书摊、露天剧场和一座钟楼，蜿蜒的高架轨道绕过书脊，亮黄色电车驶过桥梁，读者在树下读书。近处一只折纸燕子穿过画面，远处是几朵卷云。微距摄影的真实纸纤维、黄铜、玻璃和树影，画面明亮而有深度。底部留出规整的暖白票根区，顶边是细密的齿孔。票根中间用两条竖线分成三栏，各栏上方是橘红色粗体时间，下方是深蓝色活动名称。左栏“10:00”“旧书交换”，中栏“13:30”“手工装订”，右栏“16:00”“作家对谈”。严格逐字排印引号中的文字，不出现其他文字。
```

<a id="image-setup"></a>

将[北京的 API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 存入环境变量 `DASHSCOPE_API_KEY`，用[同地域业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace) 替换 `{WorkspaceId}`。切换地域时，请同时更换请求地址、API Key 和业务空间 ID。

<a id="sec-tabs"></a>

<a id="dashscope"></a>

<a id="dashscope-h4"></a>

#### DashScope

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
# python3 -m pip install requests
import os
from pathlib import Path

import requests

prompt = (
    "制作一张竖版文化节主视觉，像一份设计精良的旅行海报。"
    "顶部占五分之一，奶油白色的云间用浓蓝色超粗美术字排“云上书市”，"
    "右上放一枚橘红色圆形印章，反白字“日场”。标题下方细字横排“夏日阅读节  07.26”。"
    "中间是一座漂浮在晴空和云海中的精美微缩书城。"
    "巨大的朱红与奶白竖条纹热气球，细细的缆绳向下牵起整座岛屿。"
    "岛的基座是一本摊开的深蓝色精装书，金色书口，书页翻卷成山坡。"
    "从斜上方能看见书上三条错落的街道、拱廊、遮阳篷书摊、露天剧场和一座钟楼，"
    "蜿蜒的高架轨道绕过书脊，亮黄色电车驶过桥梁，读者在树下读书。"
    "近处一只折纸燕子穿过画面，远处是几朵卷云。"
    "微距摄影的真实纸纤维、黄铜、玻璃和树影，画面明亮而有深度。"
    "底部留出规整的暖白票根区，顶边是细密的齿孔。"
    "票根中间用两条竖线分成三栏，各栏上方是橘红色粗体时间，下方是深蓝色活动名称。"
    "左栏“10:00”“旧书交换”，中栏“13:30”“手工装订”，右栏“16:00”“作家对谈”。"
    "严格逐字排印引号中的文字，不出现其他文字。"
)
body = {
    "model": "qwen-image-3.5",
    "input": {"messages": [{"role": "user", "content": [{"text": prompt}]}]},
    "parameters": {"n": 1, "size": "1536*1920"},
}
response = requests.post(
    "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
    headers={"Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"]},
    json=body,
    timeout=300,
)
data = response.json()
if not response.ok or data.get("code"):
    raise RuntimeError(data.get("request_id"), data.get("code"), data.get("message"))

urls = [
    item["image"]
    for choice in data.get("output", {}).get("choices", [])
    for item in choice.get("message", {}).get("content", [])
    if item.get("image")
]
if not urls:
    raise RuntimeError(data.get("request_id"), "output.choices[].message.content[].image")
image = requests.get(urls[0], timeout=120)
image.raise_for_status()
path = Path("poster.png")
path.write_bytes(image.content)
print(path)
```

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
# Bash + curl + jq
(
set -e
response=$(curl -sS "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "model": "qwen-image-3.5",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "text": "制作一张竖版文化节主视觉，像一份设计精良的旅行海报。顶部占五分之一，奶油白色的云间用浓蓝色超粗美术字排“云上书市”，右上放一枚橘红色圆形印章，反白字“日场”。标题下方细字横排“夏日阅读节  07.26”。中间是一座漂浮在晴空和云海中的精美微缩书城。巨大的朱红与奶白竖条纹热气球，细细的缆绳向下牵起整座岛屿。岛的基座是一本摊开的深蓝色精装书，金色书口，书页翻卷成山坡。从斜上方能看见书上三条错落的街道、拱廊、遮阳篷书摊、露天剧场和一座钟楼，蜿蜒的高架轨道绕过书脊，亮黄色电车驶过桥梁，读者在树下读书。近处一只折纸燕子穿过画面，远处是几朵卷云。微距摄影的真实纸纤维、黄铜、玻璃和树影，画面明亮而有深度。底部留出规整的暖白票根区，顶边是细密的齿孔。票根中间用两条竖线分成三栏，各栏上方是橘红色粗体时间，下方是深蓝色活动名称。左栏“10:00”“旧书交换”，中栏“13:30”“手工装订”，右栏“16:00”“作家对谈”。严格逐字排印引号中的文字，不出现其他文字。"
          }
        ]
      }
    ]
  },
  "parameters": {
    "n": 1,
    "size": "1536*1920"
  }
}
JSON
)
url=$(printf '%s' "$response" | jq -er '
  first(.output.choices[]?.message.content[]? | .image // empty) // error([.request_id, .code, .message, .error] | tostring)
')
curl -fsSL "$url" -o poster.png
)
```

<a id="openai-兼容"></a>

<a id="openai-兼容-h4"></a>

#### OpenAI 兼容

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
# python3 -m pip install requests
import os
from pathlib import Path

import requests

prompt = (
    "制作一张竖版文化节主视觉，像一份设计精良的旅行海报。"
    "顶部占五分之一，奶油白色的云间用浓蓝色超粗美术字排“云上书市”，"
    "右上放一枚橘红色圆形印章，反白字“日场”。标题下方细字横排“夏日阅读节  07.26”。"
    "中间是一座漂浮在晴空和云海中的精美微缩书城。"
    "巨大的朱红与奶白竖条纹热气球，细细的缆绳向下牵起整座岛屿。"
    "岛的基座是一本摊开的深蓝色精装书，金色书口，书页翻卷成山坡。"
    "从斜上方能看见书上三条错落的街道、拱廊、遮阳篷书摊、露天剧场和一座钟楼，"
    "蜿蜒的高架轨道绕过书脊，亮黄色电车驶过桥梁，读者在树下读书。"
    "近处一只折纸燕子穿过画面，远处是几朵卷云。"
    "微距摄影的真实纸纤维、黄铜、玻璃和树影，画面明亮而有深度。"
    "底部留出规整的暖白票根区，顶边是细密的齿孔。"
    "票根中间用两条竖线分成三栏，各栏上方是橘红色粗体时间，下方是深蓝色活动名称。"
    "左栏“10:00”“旧书交换”，中栏“13:30”“手工装订”，右栏“16:00”“作家对谈”。"
    "严格逐字排印引号中的文字，不出现其他文字。"
)
body = {
    "model": "qwen-image-3.5",
    "prompt": prompt,
    "n": 1,
    "size": "1536x1920",
    "response_format": "url",
}
response = requests.post(
    "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/images/generations",
    headers={"Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"]},
    json=body,
    timeout=300,
)
data = response.json()
if not response.ok or data.get("error"):
    raise RuntimeError(response.headers.get("x-request-id"), data.get("error"))

urls = [item["url"] for item in data.get("data", []) if item.get("url")]
if not urls:
    raise RuntimeError(response.headers.get("x-request-id"), "data[].url")

image = requests.get(urls[0], timeout=120)
image.raise_for_status()
path = Path("poster.png")
path.write_bytes(image.content)
print(path)
```

<a id="fig-code-group-2-curl-tab"></a>

curl

<a id="code-code-group-2-curl"></a>

```bash
# Bash + curl + jq
(
set -e
response=$(curl -sS "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/images/generations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "model": "qwen-image-3.5",
  "prompt": "制作一张竖版文化节主视觉，像一份设计精良的旅行海报。顶部占五分之一，奶油白色的云间用浓蓝色超粗美术字排“云上书市”，右上放一枚橘红色圆形印章，反白字“日场”。标题下方细字横排“夏日阅读节  07.26”。中间是一座漂浮在晴空和云海中的精美微缩书城。巨大的朱红与奶白竖条纹热气球，细细的缆绳向下牵起整座岛屿。岛的基座是一本摊开的深蓝色精装书，金色书口，书页翻卷成山坡。从斜上方能看见书上三条错落的街道、拱廊、遮阳篷书摊、露天剧场和一座钟楼，蜿蜒的高架轨道绕过书脊，亮黄色电车驶过桥梁，读者在树下读书。近处一只折纸燕子穿过画面，远处是几朵卷云。微距摄影的真实纸纤维、黄铜、玻璃和树影，画面明亮而有深度。底部留出规整的暖白票根区，顶边是细密的齿孔。票根中间用两条竖线分成三栏，各栏上方是橘红色粗体时间，下方是深蓝色活动名称。左栏“10:00”“旧书交换”，中栏“13:30”“手工装订”，右栏“16:00”“作家对谈”。严格逐字排印引号中的文字，不出现其他文字。",
  "n": 1,
  "size": "1536x1920",
  "response_format": "url"
}
JSON
)
url=$(printf '%s' "$response" | jq -er '
  .data[0].url // error([.request_id, .code, .message, .error] | tostring)
')
curl -fsSL "$url" -o poster.png
)
```

<a id="image-results"></a>

海报保存为 `poster.png`，会覆盖同名文件。图片链接有效期为 24 小时。

<a id="图像编辑"></a>

<a id="image-edit"></a>

<a id="4b444a1ae43hz"></a>

<a id="edit-request"></a>

## 图像编辑

<a id="9cae04c1813pz"></a>

<a id="801542a01agqh"></a>

<a id="98ef7c1efc1ge"></a>

<a id="ecb13d474al4f"></a>

<a id="283abbf15eygg"></a>

<a id="f2dc87f477869"></a>

<a id="6ffb9cd9568z7"></a>

用 qwen-image-3.5 编辑[日场海报](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f8acc.png)。按位置写出新场次和三栏日程，再指定光线变化，以及要保留的文字和物体。编辑时，[输入图片也可能计费](#supported-models)。

DashScope 在一条 `user` 消息中按顺序放入图片，最后放一条 `text`。OpenAI 兼容接口仍用 `/images/generations`，在 JSON 顶层传 `image` 和 `prompt`。

**提示词**

<a id="code-block-2"></a>

```text
为同一场云上书市制作夜场版。右上印章里的“日场”改成“夜场”。票根三栏从左到右依次改成“18:00”“诗歌朗读”、“19:30”“灯影剧场”、“21:00”“星空夜谈”，仍然上排是时间，下排是活动名称。标题、副标题和日期保持不变，保留票根的浅色纸张、齿孔和分栏线。把白天的云海变成深蓝星夜，在右侧钟楼后方升起一轮淡金色圆月。书摊之间挂起成串暖黄小灯，书页间飞出金色萤火虫。让热气球从内部透出暖光。保留书本、热气球、黄色电车、钟楼和白色折纸鸟的位置与比例，确保深色天空上标题清晰。
```

<a id="sec-tabs-2"></a>

<a id="dashscope-2"></a>

<a id="dashscope-2-h4"></a>

#### DashScope

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-python-tab"></a>

Python

<a id="code-code-group-3-python"></a>

```python
import os
from pathlib import Path

import requests

images = [
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f8acc.png",
]
prompt = (
    "为同一场云上书市制作夜场版。右上印章里的“日场”改成“夜场”。"
    "票根三栏从左到右依次改成“18:00”“诗歌朗读”、“19:30”“灯影剧场”、“21:00”“星空夜谈”，"
    "仍然上排是时间，下排是活动名称。标题、副标题和日期保持不变，"
    "保留票根的浅色纸张、齿孔和分栏线。把白天的云海变成深蓝星夜，"
    "在右侧钟楼后方升起一轮淡金色圆月。书摊之间挂起成串暖黄小灯，"
    "书页间飞出金色萤火虫。让热气球从内部透出暖光。"
    "保留书本、热气球、黄色电车、钟楼和白色折纸鸟的位置与比例，"
    "确保深色天空上标题清晰。"
)
content = [{"image": image} for image in images] + [{"text": prompt}]
body = {
    "model": "qwen-image-3.5",
    "input": {"messages": [{"role": "user", "content": content}]},
    "parameters": {
        "n": 1,
        "size": "1536*1920",
        "prompt_extend": True,
        "prompt_extend_mode": "agent",
        "consistent_edit": True,
    },
}
response = requests.post(
    "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
    headers={"Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"]},
    json=body,
    timeout=300,
)
data = response.json()
if not response.ok or data.get("code"):
    raise RuntimeError(data.get("request_id"), data.get("code"), data.get("message"))

urls = [
    item["image"]
    for choice in data.get("output", {}).get("choices", [])
    for item in choice.get("message", {}).get("content", [])
    if item.get("image")
]
if not urls:
    raise RuntimeError(data.get("request_id"), "output.choices[].message.content[].image")
image = requests.get(urls[0], timeout=120)
image.raise_for_status()
path = Path("revised.png")
path.write_bytes(image.content)
print(path)
```

<a id="fig-code-group-3-curl-tab"></a>

curl

<a id="code-code-group-3-curl"></a>

```bash
(
set -e
response=$(curl -sS "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "model": "qwen-image-3.5",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f8acc.png"
          },
          {
            "text": "为同一场云上书市制作夜场版。右上印章里的“日场”改成“夜场”。票根三栏从左到右依次改成“18:00”“诗歌朗读”、“19:30”“灯影剧场”、“21:00”“星空夜谈”，仍然上排是时间，下排是活动名称。标题、副标题和日期保持不变，保留票根的浅色纸张、齿孔和分栏线。把白天的云海变成深蓝星夜，在右侧钟楼后方升起一轮淡金色圆月。书摊之间挂起成串暖黄小灯，书页间飞出金色萤火虫。让热气球从内部透出暖光。保留书本、热气球、黄色电车、钟楼和白色折纸鸟的位置与比例，确保深色天空上标题清晰。"
          }
        ]
      }
    ]
  },
  "parameters": {
    "n": 1,
    "size": "1536*1920",
    "prompt_extend": true,
    "prompt_extend_mode": "agent",
    "consistent_edit": true
  }
}
JSON
)
url=$(printf '%s' "$response" | jq -er '
  first(.output.choices[]?.message.content[]? | .image // empty) // error([.request_id, .code, .message, .error] | tostring)
')
curl -fsSL "$url" -o revised.png
)
```

<a id="openai-兼容-2"></a>

<a id="openai-兼容-2-h4"></a>

#### OpenAI 兼容

<a id="fig-code-group-4"></a>

<a id="fig-code-group-4-python-tab"></a>

Python

<a id="code-code-group-4-python"></a>

```python
import os
from pathlib import Path

import requests

images = [
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f8acc.png",
]
prompt = (
    "为同一场云上书市制作夜场版。右上印章里的“日场”改成“夜场”。"
    "票根三栏从左到右依次改成“18:00”“诗歌朗读”、“19:30”“灯影剧场”、“21:00”“星空夜谈”，"
    "仍然上排是时间，下排是活动名称。标题、副标题和日期保持不变，"
    "保留票根的浅色纸张、齿孔和分栏线。把白天的云海变成深蓝星夜，"
    "在右侧钟楼后方升起一轮淡金色圆月。书摊之间挂起成串暖黄小灯，"
    "书页间飞出金色萤火虫。让热气球从内部透出暖光。"
    "保留书本、热气球、黄色电车、钟楼和白色折纸鸟的位置与比例，"
    "确保深色天空上标题清晰。"
)
body = {
    "model": "qwen-image-3.5",
    "prompt": prompt,
    "image": images[0],
    "n": 1,
    "size": "1536x1920",
    "prompt_extend": True,
    "prompt_extend_mode": "agent",
    "consistent_edit": True,
    "response_format": "url",
}
response = requests.post(
    "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/images/generations",
    headers={"Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"]},
    json=body,
    timeout=300,
)
data = response.json()
if not response.ok or data.get("error"):
    raise RuntimeError(response.headers.get("x-request-id"), data.get("error"))

urls = [item["url"] for item in data.get("data", []) if item.get("url")]
if not urls:
    raise RuntimeError(response.headers.get("x-request-id"), "data[].url")

image = requests.get(urls[0], timeout=120)
image.raise_for_status()
path = Path("revised.png")
path.write_bytes(image.content)
print(path)
```

<a id="fig-code-group-4-curl-tab"></a>

curl

<a id="code-code-group-4-curl"></a>

```bash
(
set -e
response=$(curl -sS "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/images/generations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "model": "qwen-image-3.5",
  "prompt": "为同一场云上书市制作夜场版。右上印章里的“日场”改成“夜场”。票根三栏从左到右依次改成“18:00”“诗歌朗读”、“19:30”“灯影剧场”、“21:00”“星空夜谈”，仍然上排是时间，下排是活动名称。标题、副标题和日期保持不变，保留票根的浅色纸张、齿孔和分栏线。把白天的云海变成深蓝星夜，在右侧钟楼后方升起一轮淡金色圆月。书摊之间挂起成串暖黄小灯，书页间飞出金色萤火虫。让热气球从内部透出暖光。保留书本、热气球、黄色电车、钟楼和白色折纸鸟的位置与比例，确保深色天空上标题清晰。",
  "n": 1,
  "size": "1536x1920",
  "prompt_extend": true,
  "prompt_extend_mode": "agent",
  "consistent_edit": true,
  "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/images/6a4b3c2d1e0f8acc.png",
  "response_format": "url"
}
JSON
)
url=$(printf '%s' "$response" | jq -er '
  .data[0].url // error([.request_id, .code, .message, .error] | tostring)
')
curl -fsSL "$url" -o revised.png
)
```

<a id="继续编辑夜场海报"></a>

<a id="image-continue"></a>

### 继续编辑夜场海报

开启 `consistent_edit` 后，模型会尽量保留未指定修改的区域。每轮传入上一轮的 RGB 图片和本轮指令，无需重发历史消息。请勿同时开启 `force_rgba`，也不要在提示词中要求透明背景。

例如，只把夜场海报右上角的印章改成青绿色。运行上面的任一 Python 编辑示例后，用以下代码替换其中的 `images` 和 `prompt` 赋值语句。将输出文件名改为 `revised-v2.png` 后重新运行，以保留第一版。

<a id="code-block-3"></a>

```python
import base64

encoded = base64.b64encode(Path("revised.png").read_bytes()).decode("ascii")
images = ["data:image/png;base64," + encoded]
prompt = "只把右上角印章的底色改成青绿色。保留印章文字、夜空、标题、日期和三栏日程，其他区域不变。"
```

<a id="f3dddcc9cc2w0"></a>

<a id="accordion-换用公网图片或本地文件"></a>

换用公网图片或本地文件

换用自己的图片前，请确认[输入规格](#image-specs)。

使用公网图片时，直接将示例中的图片地址换成自己的 HTTP 或 HTTPS 地址。使用本地文件时，用以下代码替换 Python 编辑示例中整个 `images = [...]` 赋值语句，将最后一行的 `poster.png` 换成自己的文件路径。`image_source` 会将本地文件编码为 Base64 数据 URL，公网地址则原样返回。

<a id="code-block-4"></a>

```python
import base64
import mimetypes
from pathlib import Path

def image_source(value):
    if value.startswith(("https://", "http://")):
        return value
    mime, _ = mimetypes.guess_type(value)
    if not mime or not mime.startswith("image/"):
        raise ValueError(value)
    encoded = base64.b64encode(Path(value).read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"

images = [image_source("poster.png")]
```

华北2（北京）和新加坡提供[临时存储](../../../../model-api-reference/more-about-models/get-temporary-file-url.md)，仅供测试。若目标模型支持临时文件，上传和调用时须指定同一模型，并使用同一阿里云主账号下的 API Key。请在上传后 48 小时内将 `oss://` 地址直接放入 `images` 列表，跳过 `image_source`，并在 DashScope 请求中添加 `X-DashScope-OssResourceResolve: enable` 请求头。

<a id="线稿渲染"></a>

<a id="8fadfa0717t1o"></a>

<a id="image-compose"></a>

<a id="bf15c676fb8di"></a>

<a id="87e8051f646bi"></a>

## 线稿渲染

用 qwen-image-3.5 将三张参考图合成一张室内效果图。图 1 确定视角和家具位置，图 2 提供单人椅的造型，图 3 提供地毯纹样。按输入顺序在提示词中引用各图。

![两扇拱窗和弧形书架围成的阅读室线稿，左侧标出单人椅的位置](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ade.webp)

[1 · 透视线稿](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8adf.png)

![朱红色绒面单人椅，弧形靠背下方镂空，椅脚呈圆柱形](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ad2.webp)

[2 · 绒面单人椅](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8adc.png)

![钴蓝色地毯上有白色分叉曲线和橙色圆形，两端有短流苏](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ad5.webp)

[3 · 图案地毯](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ad0.png)

![阳光穿过海景阅读室的两扇拱窗，红椅在左前方，蓝色地毯沿地面向书架延伸](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ad4.webp)

**提示词**

<a id="code-block-5"></a>

```text
将图 1 的室内铅笔稿变成一张地中海海边阅读室的建筑摄影照片。保留原稿的视角和透视，左墙有且仅有两扇拱形落地窗，右侧满墙的胡桃木书架向后弯成弧形，白色球形吊灯正下方是低矮的石材圆几。把图 2 的单人椅置于左侧前景，椅面朝向镜头，保留朱红色绒面、靠背下的月牙形镂空和圆柱形椅脚。在画面下方完整铺开图 3 的地毯，按地面透视压缩，保留钴蓝色底、白色分叉曲线、右侧橙色圆形和短流苏。圆几上有一本展开的画册和细长的透明琥珀色玻璃花瓶，几枝橙红色花朵。窗外是碧蓝海湾、远处的悬崖与白帆。金色斜阳透过左侧的高窗，投下明亮光斑、拱形长影和花瓶的琥珀色折射光。感觉温暖、生动，明暗层次丰富。画面中没有人物、文字或边框。
```

<a id="sec-tabs-3"></a>

<a id="dashscope-3"></a>

<a id="dashscope-3-h4"></a>

#### DashScope

<a id="fig-code-group-5"></a>

<a id="fig-code-group-5-python-tab"></a>

Python

<a id="code-code-group-5-python"></a>

```python
import os
from pathlib import Path

import requests

images = [
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8adf.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8adc.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ad0.png",
]
prompt = (
    "将图 1 的室内铅笔稿变成一张地中海海边阅读室的建筑摄影照片。"
    "保留原稿的视角和透视，左墙有且仅有两扇拱形落地窗，"
    "右侧满墙的胡桃木书架向后弯成弧形，白色球形吊灯正下方是低矮的石材圆几。"
    "把图 2 的单人椅置于左侧前景，椅面朝向镜头，"
    "保留朱红色绒面、靠背下的月牙形镂空和圆柱形椅脚。"
    "在画面下方完整铺开图 3 的地毯，按地面透视压缩，"
    "保留钴蓝色底、白色分叉曲线、右侧橙色圆形和短流苏。"
    "圆几上有一本展开的画册和细长的透明琥珀色玻璃花瓶，几枝橙红色花朵。"
    "窗外是碧蓝海湾、远处的悬崖与白帆。金色斜阳透过左侧的高窗，"
    "投下明亮光斑、拱形长影和花瓶的琥珀色折射光。"
    "感觉温暖、生动，明暗层次丰富。画面中没有人物、文字或边框。"
)
content = [{"image": image} for image in images] + [{"text": prompt}]
body = {
    "model": "qwen-image-3.5",
    "input": {"messages": [{"role": "user", "content": content}]},
    "parameters": {"n": 1, "size": "1920*1280", "prompt_extend": False},
}
response = requests.post(
    "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
    headers={"Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"]},
    json=body,
    timeout=300,
)
data = response.json()
if not response.ok or data.get("code"):
    raise RuntimeError(data.get("request_id"), data.get("code"), data.get("message"))

urls = [
    item["image"]
    for choice in data.get("output", {}).get("choices", [])
    for item in choice.get("message", {}).get("content", [])
    if item.get("image")
]
if not urls:
    raise RuntimeError(data.get("request_id"), "output.choices[].message.content[].image")
image = requests.get(urls[0], timeout=120)
image.raise_for_status()
path = Path("reading-room.png")
path.write_bytes(image.content)
print(path)
```

<a id="fig-code-group-5-curl-tab"></a>

curl

<a id="code-code-group-5-curl"></a>

```bash
(
set -e
response=$(curl -sS "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "model": "qwen-image-3.5",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8adf.png"
          },
          {
            "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8adc.png"
          },
          {
            "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ad0.png"
          },
          {
            "text": "将图 1 的室内铅笔稿变成一张地中海海边阅读室的建筑摄影照片。保留原稿的视角和透视，左墙有且仅有两扇拱形落地窗，右侧满墙的胡桃木书架向后弯成弧形，白色球形吊灯正下方是低矮的石材圆几。把图 2 的单人椅置于左侧前景，椅面朝向镜头，保留朱红色绒面、靠背下的月牙形镂空和圆柱形椅脚。在画面下方完整铺开图 3 的地毯，按地面透视压缩，保留钴蓝色底、白色分叉曲线、右侧橙色圆形和短流苏。圆几上有一本展开的画册和细长的透明琥珀色玻璃花瓶，几枝橙红色花朵。窗外是碧蓝海湾、远处的悬崖与白帆。金色斜阳透过左侧的高窗，投下明亮光斑、拱形长影和花瓶的琥珀色折射光。感觉温暖、生动，明暗层次丰富。画面中没有人物、文字或边框。"
          }
        ]
      }
    ]
  },
  "parameters": {
    "n": 1,
    "size": "1920*1280",
    "prompt_extend": false
  }
}
JSON
)
url=$(printf '%s' "$response" | jq -er '
  first(.output.choices[]?.message.content[]? | .image // empty) // error([.request_id, .code, .message, .error] | tostring)
')
curl -fsSL "$url" -o reading-room.png
)
```

<a id="openai-兼容-3"></a>

<a id="openai-兼容-3-h4"></a>

#### OpenAI 兼容

<a id="fig-code-group-6"></a>

<a id="fig-code-group-6-python-tab"></a>

Python

<a id="code-code-group-6-python"></a>

```python
import os
from pathlib import Path

import requests

images = [
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8adf.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8adc.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ad0.png",
]
prompt = (
    "将图 1 的室内铅笔稿变成一张地中海海边阅读室的建筑摄影照片。"
    "保留原稿的视角和透视，左墙有且仅有两扇拱形落地窗，"
    "右侧满墙的胡桃木书架向后弯成弧形，白色球形吊灯正下方是低矮的石材圆几。"
    "把图 2 的单人椅置于左侧前景，椅面朝向镜头，"
    "保留朱红色绒面、靠背下的月牙形镂空和圆柱形椅脚。"
    "在画面下方完整铺开图 3 的地毯，按地面透视压缩，"
    "保留钴蓝色底、白色分叉曲线、右侧橙色圆形和短流苏。"
    "圆几上有一本展开的画册和细长的透明琥珀色玻璃花瓶，几枝橙红色花朵。"
    "窗外是碧蓝海湾、远处的悬崖与白帆。金色斜阳透过左侧的高窗，"
    "投下明亮光斑、拱形长影和花瓶的琥珀色折射光。"
    "感觉温暖、生动，明暗层次丰富。画面中没有人物、文字或边框。"
)
body = {
    "model": "qwen-image-3.5",
    "prompt": prompt,
    "image": images,
    "n": 1,
    "size": "1920x1280",
    "prompt_extend": False,
    "response_format": "url",
}
response = requests.post(
    "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/images/generations",
    headers={"Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"]},
    json=body,
    timeout=300,
)
data = response.json()
if not response.ok or data.get("error"):
    raise RuntimeError(response.headers.get("x-request-id"), data.get("error"))

urls = [item["url"] for item in data.get("data", []) if item.get("url")]
if not urls:
    raise RuntimeError(response.headers.get("x-request-id"), "data[].url")

image = requests.get(urls[0], timeout=120)
image.raise_for_status()
path = Path("reading-room.png")
path.write_bytes(image.content)
print(path)
```

<a id="fig-code-group-6-curl-tab"></a>

curl

<a id="code-code-group-6-curl"></a>

```bash
(
set -e
response=$(curl -sS "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/images/generations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "model": "qwen-image-3.5",
  "prompt": "将图 1 的室内铅笔稿变成一张地中海海边阅读室的建筑摄影照片。保留原稿的视角和透视，左墙有且仅有两扇拱形落地窗，右侧满墙的胡桃木书架向后弯成弧形，白色球形吊灯正下方是低矮的石材圆几。把图 2 的单人椅置于左侧前景，椅面朝向镜头，保留朱红色绒面、靠背下的月牙形镂空和圆柱形椅脚。在画面下方完整铺开图 3 的地毯，按地面透视压缩，保留钴蓝色底、白色分叉曲线、右侧橙色圆形和短流苏。圆几上有一本展开的画册和细长的透明琥珀色玻璃花瓶，几枝橙红色花朵。窗外是碧蓝海湾、远处的悬崖与白帆。金色斜阳透过左侧的高窗，投下明亮光斑、拱形长影和花瓶的琥珀色折射光。感觉温暖、生动，明暗层次丰富。画面中没有人物、文字或边框。",
  "n": 1,
  "size": "1920x1280",
  "prompt_extend": false,
  "image": [
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8adf.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8adc.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ad0.png"
  ],
  "response_format": "url"
}
JSON
)
url=$(printf '%s' "$response" | jq -er '
  .data[0].url // error([.request_id, .code, .message, .error] | tostring)
')
curl -fsSL "$url" -o reading-room.png
)
```

<a id="多图合成"></a>

<a id="ec1bc82f88x04"></a>

## 多图合成

用 qwen-image-3.5 合成四张参考图。让图 1 的狐狸驾驶图 3 的边三轮摩托车，图 2 的海鹦抱着包裹坐在边斗里。用图 4 的灯塔和钟楼确定背景方位。

![戴黄铜风镜、系黄围巾的毛毡狐狸](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae8.webp)

[1 · 狐狸](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae9.png)

![戴红帽的海鹦抱着带火漆印的包裹](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8aec.webp)

[2 · 海鹦](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8aed.png)

![薄荷绿色边三轮摩托车，边斗带有挡风玻璃](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae0.webp)

[3 · 边三轮](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae2.png)

![雨后港口的石板路，左边是灯塔，右边是钟楼](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8afb.webp)

[4 · 港口街景](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae6.png)

![狐狸驾驶亮着前灯的边三轮驶过雨后的港口，海鹦抱着包裹坐在右侧的边斗里](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8af9.webp)

**提示词**

<a id="code-block-6"></a>

```text
用四张参考图制作横幅定格动画电影剧照。图 4 是街道布景，保留左边灯塔、右边钟楼和海面落日。在雨后发亮的弧形石桥上，图 3 的薄荷绿边三轮摩托车向镜头飞驰。车头略偏向左，亮起的金色大灯在水面拉出一条长长倒影。图 1 的狐狸是驾驶员，戴蓝帽和黄铜风镜，双手分别握住两侧车把，黄围巾随风飘扬。图 2 的海鹦是乘客，坐在右边的边斗里，抱着盖有红色火漆印的包裹，保留红帽、橙色嘴和条纹毛衣。电影摄影，机位贴近路面，侧逆光勾勒湿润的绒毛和溅起的水珠，路边的街灯化作迷人的金色光斑。角色和车占画面宽度的三分之二，聚焦两个角色和前灯。只有一辆车、两个角色和一个包裹，无文字。
```

<a id="sec-tabs-4"></a>

<a id="dashscope-4"></a>

<a id="dashscope-4-h4"></a>

#### DashScope

<a id="fig-code-group-7"></a>

<a id="fig-code-group-7-python-tab"></a>

Python

<a id="code-code-group-7-python"></a>

```python
import os
from pathlib import Path

import requests

images = [
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae9.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8aed.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae2.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae6.png",
]
prompt = (
    "用四张参考图制作横幅定格动画电影剧照。图 4 是街道布景，"
    "保留左边灯塔、右边钟楼和海面落日。在雨后发亮的弧形石桥上，"
    "图 3 的薄荷绿边三轮摩托车向镜头飞驰。车头略偏向左，"
    "亮起的金色大灯在水面拉出一条长长倒影。图 1 的狐狸是驾驶员，戴蓝帽和黄铜风镜，"
    "双手分别握住两侧车把，黄围巾随风飘扬。图 2 的海鹦是乘客，坐在右边的边斗里，"
    "抱着盖有红色火漆印的包裹，保留红帽、橙色嘴和条纹毛衣。"
    "电影摄影，机位贴近路面，侧逆光勾勒湿润的绒毛和溅起的水珠，"
    "路边的街灯化作迷人的金色光斑。角色和车占画面宽度的三分之二，"
    "聚焦两个角色和前灯。只有一辆车、两个角色和一个包裹，无文字。"
)
content = [{"image": image} for image in images] + [{"text": prompt}]
body = {
    "model": "qwen-image-3.5",
    "input": {"messages": [{"role": "user", "content": content}]},
    "parameters": {"n": 1, "size": "1728*1152"},
}
response = requests.post(
    "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
    headers={"Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"]},
    json=body,
    timeout=300,
)
data = response.json()
if not response.ok or data.get("code"):
    raise RuntimeError(data.get("request_id"), data.get("code"), data.get("message"))

urls = [
    item["image"]
    for choice in data.get("output", {}).get("choices", [])
    for item in choice.get("message", {}).get("content", [])
    if item.get("image")
]
if not urls:
    raise RuntimeError(data.get("request_id"), "output.choices[].message.content[].image")
image = requests.get(urls[0], timeout=120)
image.raise_for_status()
path = Path("mail-run.png")
path.write_bytes(image.content)
print(path)
```

<a id="fig-code-group-7-curl-tab"></a>

curl

<a id="code-code-group-7-curl"></a>

```bash
(
set -e
response=$(curl -sS "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "model": "qwen-image-3.5",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae9.png"
          },
          {
            "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8aed.png"
          },
          {
            "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae2.png"
          },
          {
            "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae6.png"
          },
          {
            "text": "用四张参考图制作横幅定格动画电影剧照。图 4 是街道布景，保留左边灯塔、右边钟楼和海面落日。在雨后发亮的弧形石桥上，图 3 的薄荷绿边三轮摩托车向镜头飞驰。车头略偏向左，亮起的金色大灯在水面拉出一条长长倒影。图 1 的狐狸是驾驶员，戴蓝帽和黄铜风镜，双手分别握住两侧车把，黄围巾随风飘扬。图 2 的海鹦是乘客，坐在右边的边斗里，抱着盖有红色火漆印的包裹，保留红帽、橙色嘴和条纹毛衣。电影摄影，机位贴近路面，侧逆光勾勒湿润的绒毛和溅起的水珠，路边的街灯化作迷人的金色光斑。角色和车占画面宽度的三分之二，聚焦两个角色和前灯。只有一辆车、两个角色和一个包裹，无文字。"
          }
        ]
      }
    ]
  },
  "parameters": {
    "n": 1,
    "size": "1728*1152"
  }
}
JSON
)
url=$(printf '%s' "$response" | jq -er '
  first(.output.choices[]?.message.content[]? | .image // empty) // error([.request_id, .code, .message, .error] | tostring)
')
curl -fsSL "$url" -o mail-run.png
)
```

<a id="openai-兼容-4"></a>

<a id="openai-兼容-4-h4"></a>

#### OpenAI 兼容

<a id="fig-code-group-8"></a>

<a id="fig-code-group-8-python-tab"></a>

Python

<a id="code-code-group-8-python"></a>

```python
import os
from pathlib import Path

import requests

images = [
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae9.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8aed.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae2.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae6.png",
]
prompt = (
    "用四张参考图制作横幅定格动画电影剧照。图 4 是街道布景，"
    "保留左边灯塔、右边钟楼和海面落日。在雨后发亮的弧形石桥上，"
    "图 3 的薄荷绿边三轮摩托车向镜头飞驰。车头略偏向左，"
    "亮起的金色大灯在水面拉出一条长长倒影。图 1 的狐狸是驾驶员，戴蓝帽和黄铜风镜，"
    "双手分别握住两侧车把，黄围巾随风飘扬。图 2 的海鹦是乘客，坐在右边的边斗里，"
    "抱着盖有红色火漆印的包裹，保留红帽、橙色嘴和条纹毛衣。"
    "电影摄影，机位贴近路面，侧逆光勾勒湿润的绒毛和溅起的水珠，"
    "路边的街灯化作迷人的金色光斑。角色和车占画面宽度的三分之二，"
    "聚焦两个角色和前灯。只有一辆车、两个角色和一个包裹，无文字。"
)
body = {
    "model": "qwen-image-3.5",
    "prompt": prompt,
    "image": images,
    "n": 1,
    "size": "1728x1152",
    "response_format": "url",
}
response = requests.post(
    "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/images/generations",
    headers={"Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"]},
    json=body,
    timeout=300,
)
data = response.json()
if not response.ok or data.get("error"):
    raise RuntimeError(response.headers.get("x-request-id"), data.get("error"))

urls = [item["url"] for item in data.get("data", []) if item.get("url")]
if not urls:
    raise RuntimeError(response.headers.get("x-request-id"), "data[].url")

image = requests.get(urls[0], timeout=120)
image.raise_for_status()
path = Path("mail-run.png")
path.write_bytes(image.content)
print(path)
```

<a id="fig-code-group-8-curl-tab"></a>

curl

<a id="code-code-group-8-curl"></a>

```bash
(
set -e
response=$(curl -sS "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/images/generations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "model": "qwen-image-3.5",
  "prompt": "用四张参考图制作横幅定格动画电影剧照。图 4 是街道布景，保留左边灯塔、右边钟楼和海面落日。在雨后发亮的弧形石桥上，图 3 的薄荷绿边三轮摩托车向镜头飞驰。车头略偏向左，亮起的金色大灯在水面拉出一条长长倒影。图 1 的狐狸是驾驶员，戴蓝帽和黄铜风镜，双手分别握住两侧车把，黄围巾随风飘扬。图 2 的海鹦是乘客，坐在右边的边斗里，抱着盖有红色火漆印的包裹，保留红帽、橙色嘴和条纹毛衣。电影摄影，机位贴近路面，侧逆光勾勒湿润的绒毛和溅起的水珠，路边的街灯化作迷人的金色光斑。角色和车占画面宽度的三分之二，聚焦两个角色和前灯。只有一辆车、两个角色和一个包裹，无文字。",
  "n": 1,
  "size": "1728x1152",
  "image": [
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae9.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8aed.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae2.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8ae6.png"
  ],
  "response_format": "url"
}
JSON
)
url=$(printf '%s' "$response" | jq -er '
  .data[0].url // error([.request_id, .code, .message, .error] | tostring)
')
curl -fsSL "$url" -o mail-run.png
)
```

<a id="抠图-透明-png"></a>

<a id="image-alpha"></a>

## 抠图（透明 PNG）

用 qwen-image-3.5 从[原图](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8af8.png)中抠出胸针。除了背景，还要写明哪些缝隙需要透出底色。

![粉色底纸上的蓝绿色珐琅蝴蝶胸针，翅膀外缘有金丝镂空](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8afe.webp)

原图

![去掉底纸和投影的蝴蝶胸针，保留细金边、两根触须和三颗蓝色宝石](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8afc.png)

[抠图结果（透明 PNG）](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8afc.png)

棋盘格表示透明区域，包括两根触须之间和翅膀边缘的镂空处。下载的 PNG 不含棋盘格。

`force_rgba=true` 强制输出带透明通道的 PNG。即使设置 `prompt_extend=false` 关闭提示词改写，该参数也会生效。用提示词指定哪些区域需要透明。此时请勿开启 `consistent_edit`。[查看各版本的透明背景设置](../../../../model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md#faq-image-background)。

**提示词**

<a id="code-block-7"></a>

```text
从照片抠出唯一的蝴蝶胸针，输出有真实透明通道的 PNG 素材。清除粉色底纸和投影，胸针外侧、两根触须之间、左右上翅外缘金丝之间的每个镂空孔都应完全透明。保留两根金色触须、细金边、蓝绿珐琅和中央的三颗蓝色宝石，不移动、不缩放主体。
```

<a id="sec-tabs-5"></a>

<a id="dashscope-5"></a>

<a id="dashscope-5-h4"></a>

#### DashScope

<a id="fig-code-group-9"></a>

<a id="fig-code-group-9-python-tab"></a>

Python

<a id="code-code-group-9-python"></a>

```python
import os
from pathlib import Path

import requests

images = [
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8af8.png",
]
prompt = (
    "从照片抠出唯一的蝴蝶胸针，输出有真实透明通道的 PNG 素材。"
    "清除粉色底纸和投影，"
    "胸针外侧、两根触须之间、左右上翅外缘金丝之间的每个镂空孔都应完全透明。"
    "保留两根金色触须、细金边、蓝绿珐琅和中央的三颗蓝色宝石，不移动、不缩放主体。"
)
content = [{"image": image} for image in images] + [{"text": prompt}]
body = {
    "model": "qwen-image-3.5",
    "input": {"messages": [{"role": "user", "content": content}]},
    "parameters": {
        "n": 1,
        "size": "1152*1152",
        "prompt_extend": False,
        "force_rgba": True,
        "seed": 42,
    },
}
response = requests.post(
    "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
    headers={"Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"]},
    json=body,
    timeout=300,
)
data = response.json()
if not response.ok or data.get("code"):
    raise RuntimeError(data.get("request_id"), data.get("code"), data.get("message"))

urls = [
    item["image"]
    for choice in data.get("output", {}).get("choices", [])
    for item in choice.get("message", {}).get("content", [])
    if item.get("image")
]
if not urls:
    raise RuntimeError(data.get("request_id"), "output.choices[].message.content[].image")
image = requests.get(urls[0], timeout=120)
image.raise_for_status()
path = Path("cutout.png")
path.write_bytes(image.content)
print(path)
```

<a id="fig-code-group-9-curl-tab"></a>

curl

<a id="code-code-group-9-curl"></a>

```bash
(
set -e
response=$(curl -sS "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "model": "qwen-image-3.5",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8af8.png"
          },
          {
            "text": "从照片抠出唯一的蝴蝶胸针，输出有真实透明通道的 PNG 素材。清除粉色底纸和投影，胸针外侧、两根触须之间、左右上翅外缘金丝之间的每个镂空孔都应完全透明。保留两根金色触须、细金边、蓝绿珐琅和中央的三颗蓝色宝石，不移动、不缩放主体。"
          }
        ]
      }
    ]
  },
  "parameters": {
    "n": 1,
    "size": "1152*1152",
    "prompt_extend": false,
    "force_rgba": true,
    "seed": 42
  }
}
JSON
)
url=$(printf '%s' "$response" | jq -er '
  first(.output.choices[]?.message.content[]? | .image // empty) // error([.request_id, .code, .message, .error] | tostring)
')
curl -fsSL "$url" -o cutout.png
)
```

<a id="openai-兼容-5"></a>

<a id="openai-兼容-5-h4"></a>

#### OpenAI 兼容

<a id="fig-code-group-10"></a>

<a id="fig-code-group-10-python-tab"></a>

Python

<a id="code-code-group-10-python"></a>

```python
import os
from pathlib import Path

import requests

images = [
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8af8.png",
]
prompt = (
    "从照片抠出唯一的蝴蝶胸针，输出有真实透明通道的 PNG 素材。"
    "清除粉色底纸和投影，"
    "胸针外侧、两根触须之间、左右上翅外缘金丝之间的每个镂空孔都应完全透明。"
    "保留两根金色触须、细金边、蓝绿珐琅和中央的三颗蓝色宝石，不移动、不缩放主体。"
)
body = {
    "model": "qwen-image-3.5",
    "prompt": prompt,
    "image": images[0],
    "n": 1,
    "size": "1152x1152",
    "prompt_extend": False,
    "force_rgba": True,
    "seed": 42,
    "response_format": "url",
}
response = requests.post(
    "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/images/generations",
    headers={"Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"]},
    json=body,
    timeout=300,
)
data = response.json()
if not response.ok or data.get("error"):
    raise RuntimeError(response.headers.get("x-request-id"), data.get("error"))

urls = [item["url"] for item in data.get("data", []) if item.get("url")]
if not urls:
    raise RuntimeError(response.headers.get("x-request-id"), "data[].url")

image = requests.get(urls[0], timeout=120)
image.raise_for_status()
path = Path("cutout.png")
path.write_bytes(image.content)
print(path)
```

<a id="fig-code-group-10-curl-tab"></a>

curl

<a id="code-code-group-10-curl"></a>

```bash
(
set -e
response=$(curl -sS "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/images/generations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "model": "qwen-image-3.5",
  "prompt": "从照片抠出唯一的蝴蝶胸针，输出有真实透明通道的 PNG 素材。清除粉色底纸和投影，胸针外侧、两根触须之间、左右上翅外缘金丝之间的每个镂空孔都应完全透明。保留两根金色触须、细金边、蓝绿珐琅和中央的三颗蓝色宝石，不移动、不缩放主体。",
  "n": 1,
  "size": "1152x1152",
  "prompt_extend": false,
  "force_rgba": true,
  "seed": 42,
  "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8af8.png",
  "response_format": "url"
}
JSON
)
url=$(printf '%s' "$response" | jq -er '
  .data[0].url // error([.request_id, .code, .message, .error] | tostring)
')
curl -fsSL "$url" -o cutout.png
)
```

<a id="accordion-检查透明通道"></a>

检查透明通道

下载[透明 PNG](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8afc.png)或打开本次输出的 `cutout.png`。白底或画出的棋盘格都不能证明图片透明。用 Pillow 读取 Alpha 通道，0 表示完全透明，255 表示完全不透明。

<a id="code-block-8"></a>

```bash
python3 -m pip install Pillow
```

<a id="code-block-9"></a>

```python
from PIL import Image

with Image.open("cutout.png") as image:
    print(image.size, image.mode)
    alpha = image.convert("RGBA").getchannel("A")
    print(alpha.getextrema())
    if image.size == (1152, 1152):
        for point in [(0, 0), (200, 320), (576, 560)]:
            print(point, alpha.getpixel(point))
```

在这张 1152 × 1152 的样图中，左上角和左上翅的镂空处为 0，中央的蓝色宝石为 255。换图后请按实际位置调整采样点。

<a id="输入与输出规格"></a>

<a id="image-specs"></a>

<a id="96633cdad4avs"></a>

<a id="fe491e0f39tfz"></a>

<a id="7995070a9ep8i"></a>

## 输入与输出规格

<a id="e70c6f863ecyc"></a>

提示词支持中文和英文，建议不超过 4500 个 Token。

| 规格 | 输入图片 | 输出图片 |
| --- | --- | --- |
| 张数 | 文生图不传图。编辑时，3.5 和 2.1 支持 1～10 张参考图，3.0 支持 1～3 张 | 返回图片 URL 时，`n` 可设为 1～6，默认值为 1。返回 Base64 数据时，`n` 只能为 1。示例只下载第一张图片 |
| 格式 | JPG、JPEG、PNG、BMP、TIFF、WebP、GIF（仅首帧），每张不超过 10 MB | PNG，默认返回图片链接 |
| 尺寸 | 宽和高均为 1–8000 像素，建议 384–2048 像素 | 总像素为 512 × 512 至 2048 × 2048 |
| 宽高比 | 1:10 至 10:1 | 1:8 至 8:1 |

<a id="ca14ce5cee6m7"></a>

省略 `size` 时，模型根据提示词选择尺寸。以书市海报为例，DashScope 用 `1536*1920`，OpenAI 兼容接口用 `1536x1920`。更多尺寸见[常用画幅](../image-model.md#ebc41fe492cyx)。

<a id="模型与-api"></a>

<a id="435d878036n1t"></a>

<a id="5e47636b7ekb5"></a>

## 模型与 API

千问图像 3.5 默认使用 `agent` 改写文生图和图像编辑的提示词。3.0 和 2.1 默认使用 `direct`，仅文生图支持 `agent`。千问图像 2.1 Pro 和 Turbo 根据提示词决定是否输出透明通道。

<a id="supported-models"></a>

适用地域与价格　[千问图像 3.5](../../../get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-3-5.md#pricing) · [千问图像 3.0 系列](../../../test-1/model-pricing.md#2e0ddf5c9edy0) · [千问图像 2.1 Pro](../../../get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-pro.md#h-2c1pro-price) · [千问图像 2.1 Turbo](../../../get-started-with-models/model-studio-model-list/model-list-image-generation/qwen-image-2-1-turbo.md#h-2c1turbo-price)

API 参考　[DashScope 同步](../../../../model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md#6740266-sync-title) · [DashScope 异步](../../../../model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md#6740266-async-title) · [OpenAI 兼容](../../../../model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md#6740266-openai-title) · [Python SDK ≥ 2.0.1 / Java SDK](../../../../model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md#6740266-sdk-title)

<a id="OajFO"></a>

<a id="ae11776b04p4u"></a>

<a id="5fb153423ct8z"></a>

相关文档　[下载域名白名单](../image-model.md#image-download-domains) · [模型监控](../../../model-monitoring/model-telemetry.md#h2-sec-overview) · [错误码](../../../../model-api-reference/preparations/error-code.md) · [限流](../../../get-started-with-models/rate-limit.md#f812e7c63axvx)

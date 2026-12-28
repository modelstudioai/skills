---
source_url: https://help.aliyun.com/zh/model-studio/wan-image-edit
---

# 万相图像生成与编辑

用万相 2.7 根据提示词生成和编辑图片、框选局部区域、参考其他图片替换材质、指定色板或生成组图。

![玩具店橱窗上方是金色太阳，蓝色帷幕之间是一座亮着灯的红金色旋转木马](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8af7.webp)

[文生图](#image-create)橱窗原图

![酒红色的玩具店门面上落着雪，金色太阳圆章下，玻璃后的旋转木马亮着暖黄色的灯](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a10.webp)

[图像编辑](#image-prompt-edit)冬日雪夜

用提示词把雨后的街景改成雪夜，保留橱窗里的旋转木马和上方的太阳圆章。

[框选编辑](#image-edit)[参考图编辑](#image-blend)[指定色板](#image-palette)[组图生成](#image-series)[图文混排](#image-interleave)

<a id="文生图"></a>

<a id="image-create"></a>

<a id="d2c90c950ejvd"></a>

<a id="547d87944433t"></a>

## 文生图

用 wan2.7-image-pro 生成玩具店橱窗的正面照。提示词从上到下描述门面和陈设，再补充灯光和玻璃反光的细节。万相按[成功生成的图片张数](#supported-models)计费，账户需有可用余额。

**提示词**

<a id="code-block"></a>

```text
4:5 竖幅商业橱窗摄影。蓝调时刻，正面平视一家古董玩具店的一整扇拱形橱窗，外墙为深孔雀绿烤漆木板，左右对称的黄铜壁灯已亮起。上方正中是一块独立的圆形浮雕，深蓝底，金色太阳和放射状长短金芒。下方的大块透明玻璃内，绚烂的红金色旋转木马占据画面中央一半以上，奶白色木马、红白条纹锥形顶篷、黄铜立杆、成圈小灯泡，放在厚厚的胡桃木圆台上。深蓝天鹅绒帷幕向两侧拉开，周围是零星的黄铜星星，前景有几只小巧的礼物盒。金属有真实反光，玻璃上有轻微街灯倒影。最下沿是雨后石板路的反光。橱窗中央没有竖框，清晰分开上方的太阳圆章和下方的木马。橱窗占满画面，不要人、车、文字和商标。
```

<a id="image-setup"></a>

<a id="title-quickstart"></a>

将[北京的 API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 存入环境变量 `DASHSCOPE_API_KEY`，用[同地域业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace) 替换 `{WorkspaceId}`。切换地域时，请同时更换请求地址、API Key 和业务空间 ID。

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
    "4:5 竖幅商业橱窗摄影。蓝调时刻，正面平视一家古董玩具店的一整扇拱形橱窗，"
    "外墙为深孔雀绿烤漆木板，左右对称的黄铜壁灯已亮起。"
    "上方正中是一块独立的圆形浮雕，深蓝底，金色太阳和放射状长短金芒。"
    "下方的大块透明玻璃内，绚烂的红金色旋转木马占据画面中央一半以上，"
    "奶白色木马、红白条纹锥形顶篷、黄铜立杆、成圈小灯泡，放在厚厚的胡桃木圆台上。"
    "深蓝天鹅绒帷幕向两侧拉开，周围是零星的黄铜星星，前景有几只小巧的礼物盒。"
    "金属有真实反光，玻璃上有轻微街灯倒影。最下沿是雨后石板路的反光。"
    "橱窗中央没有竖框，清晰分开上方的太阳圆章和下方的木马。"
    "橱窗占满画面，不要人、车、文字和商标。"
)
body = {
    "model": "wan2.7-image-pro",
    "input": {"messages": [{"role": "user", "content": [{"text": prompt}]}]},
    "parameters": {
        "n": 1,
        "enable_sequential": False,
        "size": "1280*1600",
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
path = Path("window.png")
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
  "model": "wan2.7-image-pro",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "text": "4:5 竖幅商业橱窗摄影。蓝调时刻，正面平视一家古董玩具店的一整扇拱形橱窗，外墙为深孔雀绿烤漆木板，左右对称的黄铜壁灯已亮起。上方正中是一块独立的圆形浮雕，深蓝底，金色太阳和放射状长短金芒。下方的大块透明玻璃内，绚烂的红金色旋转木马占据画面中央一半以上，奶白色木马、红白条纹锥形顶篷、黄铜立杆、成圈小灯泡，放在厚厚的胡桃木圆台上。深蓝天鹅绒帷幕向两侧拉开，周围是零星的黄铜星星，前景有几只小巧的礼物盒。金属有真实反光，玻璃上有轻微街灯倒影。最下沿是雨后石板路的反光。橱窗中央没有竖框，清晰分开上方的太阳圆章和下方的木马。橱窗占满画面，不要人、车、文字和商标。"
          }
        ]
      }
    ]
  },
  "parameters": {
    "n": 1,
    "enable_sequential": false,
    "size": "1280*1600"
  }
}
JSON
)
url=$(printf '%s' "$response" | jq -er '
  first(.output.choices[]?.message.content[]? | .image // empty) // error([.request_id, .code, .message, .error] | tostring)
')
curl -fsSL "$url" -o window.png
)
```

<a id="image-results"></a>

橱窗照片保存为 `window.png`，会覆盖同名文件。图片链接有效期为 24 小时。

<a id="图像编辑"></a>

<a id="image-prompt-edit"></a>

## 图像编辑

只需传入[橱窗原图](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a01.png)和提示词，就能用 wan2.7-image-pro 把街景改成[雪夜](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a10.webp)。在提示词里说明要改变和保留的内容。

**提示词**

<a id="code-block-2"></a>

```text
把门面换成酒红色，改为飘雪的冬夜。让路灯照亮雪花，室外的窗台和石板路覆上积雪。保留太阳圆章、蓝色帷幕和原构图，玻璃后的旋转木马依旧亮着暖黄的灯，店里没有雪。
```

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
import os
from pathlib import Path

import requests

images = [
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a01.png",
]
prompt = (
    "把门面换成酒红色，改为飘雪的冬夜。让路灯照亮雪花，"
    "室外的窗台和石板路覆上积雪。保留太阳圆章、蓝色帷幕和原构图，"
    "玻璃后的旋转木马依旧亮着暖黄的灯，店里没有雪。"
)
content = [{"image": image} for image in images] + [{"text": prompt}]
body = {
    "model": "wan2.7-image-pro",
    "input": {"messages": [{"role": "user", "content": content}]},
    "parameters": {
        "n": 1,
        "enable_sequential": False,
        "size": "1280*1600",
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
path = Path("winter-window.png")
path.write_bytes(image.content)
print(path)
```

<a id="fig-code-group-2-curl-tab"></a>

curl

<a id="code-code-group-2-curl"></a>

```bash
(
set -e
response=$(curl -sS "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "model": "wan2.7-image-pro",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a01.png"
          },
          {
            "text": "把门面换成酒红色，改为飘雪的冬夜。让路灯照亮雪花，室外的窗台和石板路覆上积雪。保留太阳圆章、蓝色帷幕和原构图，玻璃后的旋转木马依旧亮着暖黄的灯，店里没有雪。"
          }
        ]
      }
    ]
  },
  "parameters": {
    "n": 1,
    "enable_sequential": false,
    "size": "1280*1600"
  }
}
JSON
)
url=$(printf '%s' "$response" | jq -er '
  first(.output.choices[]?.message.content[]? | .image // empty) // error([.request_id, .code, .message, .error] | tostring)
')
curl -fsSL "$url" -o winter-window.png
)
```

<a id="8db0e2215frua"></a>

<a id="accordion-换用公网图片或本地文件"></a>

换用公网图片或本地文件

换用自己的图片前，请确认[输入规格](#image-specs)。

使用公网图片时，直接将示例中的图片地址换成自己的 HTTP 或 HTTPS 地址。使用本地文件时，将下方 Python 代码中的 `window.png` 换成自己的文件路径。代码会将文件编码为完整的 Base64 数据 URL，请确保 MIME 类型与文件格式一致。

-   万相 2.7 在 `images = [...]` 前插入下方代码。单图编辑时，将原赋值语句替换为 `images = [image_url]`。双图编辑时，保留图片顺序，只将对应位置的地址替换为 `image_url`。
-   万相 2.6 用下方代码替换原来的 `image_url` 赋值语句。

<a id="code-block-3"></a>

```python
import base64
import mimetypes
from pathlib import Path

path = Path("window.png")
mime = mimetypes.guess_type(path.name)[0]
if mime not in {"image/jpeg", "image/png", "image/bmp", "image/webp"}:
    raise ValueError(path)
data = base64.b64encode(path.read_bytes()).decode("ascii")
image_url = f"data:{mime};base64,{data}"
```

通过业务空间专属域名调用 DashScope 多模态生成接口时，编码后的整个[请求体](../../../get-started-with-models/regions.md#request-body-size)不能超过 128 MiB。传入多张大图时，建议使用公网 URL。

SDK 可直接读取本地文件。Python 支持相对路径和绝对路径，Java 仅支持绝对路径。

-   Python · `file://./images/window.png` · `file:///home/images/window.png` · `file://D:/images/window.png`
-   Java · `file:///home/images/window.png` · `file:///D:/images/window.png`

[DashScope SDK](../../../../model-api-reference/preparations/install-sdk.md) · 最低 SDK 版本

-   2.7 · [Python ≥ 2.1.0](../../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md#1751252d8bf7c) · [Java ≥ 2.22.13](../../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md#d3a0dcecf1tyl)
-   2.6 · [Python ≥ 2.1.0](../../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md#1751252d8bf7c) · [Java ≥ 2.22.6](../../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md#a5c3e8d7b9xyz)

<a id="框选编辑"></a>

<a id="image-edit"></a>

<a id="4f6d37d6acmy5"></a>

<a id="f257e128e517d"></a>

## 框选编辑

<a id="title-features"></a>

<a id="5505b6129bgtw"></a>

<a id="db3a9b052anng"></a>

<a id="1881e5e754w2w"></a>

<a id="a3f76982969rn"></a>

输入一张未画框的橱窗原图（1280 × 1600 像素）和提示词。用 `parameters.bbox_list` 指定两个区域，按选框顺序在提示词里描述改动。

![玩具店橱窗上方是金色太阳，蓝色帷幕之间是一座亮着灯的红金色旋转木马](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8af7.webp)

[输入原图（PNG）](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a01.png)

![上框圈出太阳圆章，下框圈出旋转木马](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8af7.webp)

选框示意（无需上传）

![圆章上换成金色弯月和星星，橱窗里的白帆船下方是蓝色浪花](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8af6.webp)

编辑结果

1.  `[444, 60, 844, 442]` 将太阳换成弯月和星星。
2.  `[304, 474, 976, 1190]` 将旋转木马换成帆船。

**提示词**

<a id="code-block-4"></a>

```text
将玩具店的橱窗改成月夜航海主题。第一个框内，保留深蓝圆形底座，把太阳及周围的光芒替换成一弯开口朝右的金色月牙和几颗金色小星星。第二个框内，移走旋转木马，在原来的圆形木台上摆一艘精细的三桅帆船模型。船首朝左，深红色木质船身，象牙白风帆扬起，桅杆之间挂着点亮的金色小灯串，船底是翻卷的蓝色琉璃海浪。保持两侧帷幕、黄铜壁灯、礼盒、绿色门框和相机位置不变。玻璃上保留街灯的微弱反光，不加文字。
```

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-python-tab"></a>

Python

<a id="code-code-group-3-python"></a>

```python
import os
from pathlib import Path

import requests

images = [
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a01.png",
]
prompt = (
    "将玩具店的橱窗改成月夜航海主题。第一个框内，保留深蓝圆形底座，"
    "把太阳及周围的光芒替换成一弯开口朝右的金色月牙和几颗金色小星星。"
    "第二个框内，移走旋转木马，在原来的圆形木台上摆一艘精细的三桅帆船模型。"
    "船首朝左，深红色木质船身，象牙白风帆扬起，桅杆之间挂着点亮的金色小灯串，"
    "船底是翻卷的蓝色琉璃海浪。"
    "保持两侧帷幕、黄铜壁灯、礼盒、绿色门框和相机位置不变。"
    "玻璃上保留街灯的微弱反光，不加文字。"
)
content = [{"image": image} for image in images] + [{"text": prompt}]
body = {
    "model": "wan2.7-image-pro",
    "input": {"messages": [{"role": "user", "content": content}]},
    "parameters": {
        "n": 1,
        "enable_sequential": False,
        "size": "1280*1600",
        "bbox_list": [[[444, 60, 844, 442], [304, 474, 976, 1190]]],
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
path = Path("sailing-window.png")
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
  "model": "wan2.7-image-pro",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a01.png"
          },
          {
            "text": "将玩具店的橱窗改成月夜航海主题。第一个框内，保留深蓝圆形底座，把太阳及周围的光芒替换成一弯开口朝右的金色月牙和几颗金色小星星。第二个框内，移走旋转木马，在原来的圆形木台上摆一艘精细的三桅帆船模型。船首朝左，深红色木质船身，象牙白风帆扬起，桅杆之间挂着点亮的金色小灯串，船底是翻卷的蓝色琉璃海浪。保持两侧帷幕、黄铜壁灯、礼盒、绿色门框和相机位置不变。玻璃上保留街灯的微弱反光，不加文字。"
          }
        ]
      }
    ]
  },
  "parameters": {
    "n": 1,
    "enable_sequential": false,
    "size": "1280*1600",
    "bbox_list": [[[444, 60, 844, 442], [304, 474, 976, 1190]]]
  }
}
JSON
)
url=$(printf '%s' "$response" | jq -er '
  first(.output.choices[]?.message.content[]? | .image // empty) // error([.request_id, .code, .message, .error] | tostring)
')
curl -fsSL "$url" -o sailing-window.png
)
```

选框用于定位，改动可能延伸到框外，例如船底的蓝色浪花。

<a id="image-boxes"></a>

<a id="accordion-用-opencv-获取选框坐标"></a>

用 OpenCV 获取选框坐标

在有图形界面的电脑上运行示例。每张图片最多框选两个区域。

1.  将[橱窗原图](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a01.png)保存为当前目录下的 `window.png`，或将代码中的文件名换成自己的图片路径。
2.  运行代码，用鼠标依次框选太阳圆章和旋转木马，每次按空格键确认。只选一个区域时，确认第一个框后按 `c` 结束。
3.  在请求中使用同一张原图，将输出的列表填入 `parameters.bbox_list`。

<a id="code-block-5"></a>

```python
# python3 -m pip install opencv-python
import cv2

image = cv2.imread("window.png")
if image is None:
    raise ValueError("Cannot read window.png")

height, width = image.shape[:2]
scale = min(960 / width, 640 / height, 1)
cv2.namedWindow("ROI", cv2.WINDOW_NORMAL)
cv2.imshow("ROI", image)
cv2.resizeWindow("ROI", round(width * scale), round(height * scale))

boxes = []
for _ in range(2):
    x, y, w, h = cv2.selectROI("ROI", image)
    if not w or not h:
        break
    boxes.append([x, y, x + w, y + h])
cv2.destroyWindow("ROI")

if boxes:
    bbox_list = [boxes]
    print(bbox_list)
```

每个框用 `[x1, y1, x2, y2]` 表示左上角和右下角的像素坐标。原图左上角为 (0, 0)，x 向右递增，y 向下递增。缩放窗口不改变坐标系。

传入多张图片时，`bbox_list` 中的每个列表对应一张图片，顺序与输入一致。无需框选的图片用空列表 `[]` 占位。

<a id="参考图编辑"></a>

<a id="image-blend"></a>

<a id="1e9c5e513eioi"></a>

<a id="87e8051f646bi"></a>

## 参考图编辑

依次传入相机照片和纹理图。用 wan2.7-image 将图 1 的绿色皮革换成图 2 的红色珠母贝花纹，保留镜头和银色边框。

![银色相机的镜头两侧包覆着墨绿色皮革](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a09.webp)

[1 · 相机](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a00.png)

![朱红色板材上分布着酒红和白色珠母贝碎片与细曲线](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a0e.webp)

[2 · 板材纹理](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a06.png)

![红色珠母贝花纹沿相机握把的弧度贴合，镜头和银色边框保持不变](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a17.webp)

替换结果

**提示词**

<a id="code-block-6"></a>

```text
将图 1 中相机机身两侧的墨绿色皮革换成图 2 的红色珠母贝花纹。保留图 2 中朱红、酒红和白色碎片的比例，让纹理顺着握把的弧度自然弯曲。保持镜头、银色金属边框、光线和背景不变。
```

<a id="fig-code-group-4"></a>

<a id="fig-code-group-4-python-tab"></a>

Python

<a id="code-code-group-4-python"></a>

```python
import os
from pathlib import Path

import requests

images = [
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a00.png",
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a06.png",
]
prompt = (
    "将图 1 中相机机身两侧的墨绿色皮革换成图 2 的红色珠母贝花纹。"
    "保留图 2 中朱红、酒红和白色碎片的比例，"
    "让纹理顺着握把的弧度自然弯曲。"
    "保持镜头、银色金属边框、光线和背景不变。"
)
content = [{"image": image} for image in images] + [{"text": prompt}]
body = {
    "model": "wan2.7-image",
    "input": {"messages": [{"role": "user", "content": content}]},
    "parameters": {
        "n": 1,
        "enable_sequential": False,
        "size": "1280*1600",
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
path = Path("camera.png")
path.write_bytes(image.content)
print(path)
```

<a id="fig-code-group-4-curl-tab"></a>

curl

<a id="code-code-group-4-curl"></a>

```bash
(
set -e
response=$(curl -sS "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "model": "wan2.7-image",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a00.png"
          },
          {
            "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a06.png"
          },
          {
            "text": "将图 1 中相机机身两侧的墨绿色皮革换成图 2 的红色珠母贝花纹。保留图 2 中朱红、酒红和白色碎片的比例，让纹理顺着握把的弧度自然弯曲。保持镜头、银色金属边框、光线和背景不变。"
          }
        ]
      }
    ]
  },
  "parameters": {
    "n": 1,
    "enable_sequential": false,
    "size": "1280*1600"
  }
}
JSON
)
url=$(printf '%s' "$response" | jq -er '
  first(.output.choices[]?.message.content[]? | .image // empty) // error([.request_id, .code, .message, .error] | tostring)
')
curl -fsSL "$url" -o camera.png
)
```

将 `size` 设为 `1280*1600`，保持相机照片的竖幅比例。多图输入时，选用 `1K` 或 `2K` 会沿用最后一张图的宽高比，本例中是横版纹理图。

<a id="指定色板"></a>

<a id="image-palette"></a>

## 指定色板

用 wan2.7-image 绘制同一座海滨救生站。两次请求使用相同的提示词，只替换 `color_palette`。

![米色天空下的海滨救生站，朱红色圆日和青绿色海草](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a9d.webp)

青绿与朱红#F6E7C9 60%#13575B 30%#E95A39 10%

![蓝色天空和深蓝色沙丘，浅黄色圆日和木屋亮面](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a9c.webp)

深蓝与浅黄#14243F 60%#6987BA 30%#FFD17A 10%

关闭组图后，色板可指定 3～10 种颜色。`ratio` 用保留两位小数的百分数字符串，合计为 `100.00%`。比例表示配色目标，实际面积和构图仍可能变化。

**提示词**

<a id="code-block-7"></a>

```text
横版三色丝网版画。右侧沙丘上是一座有窗户和栏杆的高脚海滨救生站，长木梯向左下方伸展。左侧是一轮圆日和飞过的海鸥，近处海草随风弯曲。天空留出大片色面，木屋、远海和前景形成明暗分明的几何轮廓，屋顶小旗点缀画面。平涂，略带纸纹，无文字和人物。
```

<a id="fig-code-group-5"></a>

<a id="fig-code-group-5-python-tab"></a>

Python

<a id="code-code-group-5-python"></a>

```python
import os
from pathlib import Path

import requests

theme = "day"
palettes = {
    "day": [
        {"hex": "#F6E7C9", "ratio": "60.00%"},
        {"hex": "#13575B", "ratio": "30.00%"},
        {"hex": "#E95A39", "ratio": "10.00%"},
    ],
    "night": [
        {"hex": "#14243F", "ratio": "60.00%"},
        {"hex": "#6987BA", "ratio": "30.00%"},
        {"hex": "#FFD17A", "ratio": "10.00%"},
    ],
}
prompt = (
    "横版三色丝网版画。右侧沙丘上是一座有窗户和栏杆的高脚海滨救生站，"
    "长木梯向左下方伸展。左侧是一轮圆日和飞过的海鸥，近处海草随风弯曲。"
    "天空留出大片色面，木屋、远海和前景形成明暗分明的几何轮廓，屋顶小旗点缀画面。"
    "平涂，略带纸纹，无文字和人物。"
)
body = {
    "model": "wan2.7-image",
    "input": {"messages": [{"role": "user", "content": [{"text": prompt}]}]},
    "parameters": {
        "n": 1,
        "enable_sequential": False,
        "size": "1408*960",
        "color_palette": palettes[theme],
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
path = Path(f"{theme}.png")
path.write_bytes(image.content)
print(path)
```

<a id="fig-code-group-5-curl-tab"></a>

curl

<a id="code-code-group-5-curl"></a>

```bash
(
set -e
theme=day
case "$theme" in
  day) palette='[
    {"hex": "#F6E7C9", "ratio": "60.00%"},
    {"hex": "#13575B", "ratio": "30.00%"},
    {"hex": "#E95A39", "ratio": "10.00%"}
  ]' ;;
  night) palette='[
    {"hex": "#14243F", "ratio": "60.00%"},
    {"hex": "#6987BA", "ratio": "30.00%"},
    {"hex": "#FFD17A", "ratio": "10.00%"}
  ]' ;;
  *) exit 1 ;;
esac
body=$(jq -c --argjson palette "$palette" '.parameters.color_palette = $palette' <<'JSON'
{
  "model": "wan2.7-image",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "text": "横版三色丝网版画。右侧沙丘上是一座有窗户和栏杆的高脚海滨救生站，长木梯向左下方伸展。左侧是一轮圆日和飞过的海鸥，近处海草随风弯曲。天空留出大片色面，木屋、远海和前景形成明暗分明的几何轮廓，屋顶小旗点缀画面。平涂，略带纸纹，无文字和人物。"
          }
        ]
      }
    ]
  },
  "parameters": {
    "n": 1,
    "enable_sequential": false,
    "size": "1408*960"
  }
}
JSON
)
response=$(curl -sS "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary "$body")
url=$(printf '%s' "$response" | jq -er '
  first(.output.choices[]?.message.content[]? | .image // empty) // error([.request_id, .code, .message, .error] | tostring)
')
curl -fsSL "$url" -o "$theme.png"
)
```

示例每次请求一张图。将 `theme` 从 `day` 改为 `night` 后再运行一次，分别得到 `day.png` 和 `night.png`。

<a id="组图生成"></a>

<a id="image-series"></a>

<a id="909dbca612c2i"></a>

<a id="1feb2b5af9nwg"></a>

## 组图生成

用一张[露营灯照片](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9551.png)生成一组产品照。wan2.7-image-pro 本次只返回图片，依次是日落时的远景、蓝调时刻的中景和入夜后的特写。

![从帐门望向日落时的海湾，未点亮的露营灯放在岩石上](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8aa9.webp)

![蓝调时刻，露营灯的暖光照在搪瓷杯和针织毯上](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8aae.webp)

![雨后微距，橙色旋钮和深蓝灯座上布满水珠](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8aa2.webp)

开启组图（`enable_sequential=true`）后，`n` 表示张数上限，范围 1～12，默认 12。示例设置为 3，实际可能少于三张。关闭组图时，`n` 表示指定张数，范围 1～4，默认 1。

**提示词**

<a id="code-block-8"></a>

```text
以参考图中的露营灯为同一件商品，拍摄三张独立的竖幅广告照片，保持深蓝灯身、橙色圆弧提手、橙色圆旋钮和乳白灯罩。第一张是日落时的远景，透过三角形帐门看见金色海面和层叠的岬角，右侧岩石上的灯尚未点亮。第二张是蓝调时刻的中景，灯在海边的木桌上亮起，暖光照亮旁边冒着热气的白色搪瓷杯和折叠的焦糖色粗针织毯，远处海浪虚化。第三张是雨后的夜间微距，橙色圆旋钮和深蓝灯座上的水珠清晰可见，乳白灯罩下沿投出暖光，冷蓝海面化为光斑。每张只出现一盏灯，没有人物、文字、商标或拼贴边框。
```

<a id="fig-code-group-6"></a>

<a id="fig-code-group-6-python-tab"></a>

Python

<a id="code-code-group-6-python"></a>

```python
import os
from pathlib import Path

import requests

images = [
    "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9551.png",
]
prompt = (
    "以参考图中的露营灯为同一件商品，拍摄三张独立的竖幅广告照片，"
    "保持深蓝灯身、橙色圆弧提手、橙色圆旋钮和乳白灯罩。"
    "第一张是日落时的远景，透过三角形帐门看见金色海面和层叠的岬角，"
    "右侧岩石上的灯尚未点亮。第二张是蓝调时刻的中景，灯在海边的木桌上亮起，"
    "暖光照亮旁边冒着热气的白色搪瓷杯和折叠的焦糖色粗针织毯，远处海浪虚化。"
    "第三张是雨后的夜间微距，橙色圆旋钮和深蓝灯座上的水珠清晰可见，"
    "乳白灯罩下沿投出暖光，冷蓝海面化为光斑。每张只出现一盏灯，"
    "没有人物、文字、商标或拼贴边框。"
)
content = [{"image": image} for image in images] + [{"text": prompt}]
body = {
    "model": "wan2.7-image-pro",
    "input": {"messages": [{"role": "user", "content": content}]},
    "parameters": {"n": 3, "enable_sequential": True, "size": "1024*1280"},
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
for i, image_url in enumerate(urls, 1):
    image = requests.get(image_url, timeout=120)
    image.raise_for_status()
    path = Path(f"coast-{i}.png")
    path.write_bytes(image.content)
    print(path)
```

<a id="fig-code-group-6-curl-tab"></a>

curl

<a id="code-code-group-6-curl"></a>

```bash
(
set -e
response=$(curl -sS "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "model": "wan2.7-image-pro",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "image": "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9551.png"
          },
          {
            "text": "以参考图中的露营灯为同一件商品，拍摄三张独立的竖幅广告照片，保持深蓝灯身、橙色圆弧提手、橙色圆旋钮和乳白灯罩。第一张是日落时的远景，透过三角形帐门看见金色海面和层叠的岬角，右侧岩石上的灯尚未点亮。第二张是蓝调时刻的中景，灯在海边的木桌上亮起，暖光照亮旁边冒着热气的白色搪瓷杯和折叠的焦糖色粗针织毯，远处海浪虚化。第三张是雨后的夜间微距，橙色圆旋钮和深蓝灯座上的水珠清晰可见，乳白灯罩下沿投出暖光，冷蓝海面化为光斑。每张只出现一盏灯，没有人物、文字、商标或拼贴边框。"
          }
        ]
      }
    ]
  },
  "parameters": {
    "n": 3,
    "enable_sequential": true,
    "size": "1024*1280"
  }
}
JSON
)
urls=$(printf '%s' "$response" | jq -er '
  [.output.choices[]?.message.content[]? | .image // empty] as $images
  | if ($images | length) > 0 then $images[]
    else error([.request_id, .code, .message, .error] | tostring) end
')
i=1
while IFS= read -r url; do
  curl -fsSL "$url" -o "coast-$i.png"
  i=$((i + 1))
done <<< "$urls"
)
```

这次请求返回 3 张独立图片，依次保存为 `coast-1.png`、`coast-2.png` 和 `coast-3.png`。

<a id="图文混排"></a>

<a id="image-interleave"></a>

<a id="image-legacy"></a>

## 图文混排

传入一张[露营灯照片](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9551.png)，让 wan2.6-image 分别介绍提手和灯罩。模型在一次响应中交替返回两段文字和两张配图。

**模型输出（文字节选）**text → image → text → image

“提手表面的磨砂质感在侧光的勾勒下显得格外细腻”

![夕阳照亮橙色弧形提手的边缘，提手下方是深蓝色顶盖](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a1b.webp)

“光线透过半透明的材质散射成均匀的光晕”

![乳白色灯罩透出暖光，灯座上的橙色旋钮映衬着远处的蓝色海面](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f8a19.webp)

图文混排可传 0 或 1 张图。设置 `enable_interleave=true`，`n` 固定为 1。`max_images` 指定图片上限（1 至 5，默认 5）。示例最多生成 2 张，实际可能更少。

同步 HTTP 调用必须同时设置 `X-DashScope-Sse: enable` 和 `parameters.stream=true`。法兰克福仅支持[异步调用](../../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md#42703589880ts)。

<a id="code-block-9"></a>

```python
import json
import os
from pathlib import Path

import requests

url = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"
image_url = "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/images/6a4b3c2d1e0f9551.png"
prompt = (
    "为图中的露营灯写两条产品图注，每条不超过 25 个字，写完一条就配一张横幅特写。"
    "第一条介绍橙色提手的弧线，配夕阳下提手与深蓝顶盖的侧面近景。"
    "第二条介绍乳白灯罩的透光效果，配入夜后暖光透过灯罩的微距照片，"
    "背景是虚化的蓝色海面。保留原灯的结构和配色。"
    "不要拍整灯，不加标题、序号或额外说明，图片中不要出现文字。"
)
headers = {
    "Authorization": "Bearer " + os.environ["DASHSCOPE_API_KEY"],
    "X-DashScope-Sse": "enable",
}
content = [{"image": image_url}, {"text": prompt}]
body = {
    "model": "wan2.6-image",
    "input": {"messages": [{"role": "user", "content": content}]},
    "parameters": {
        "enable_interleave": True,
        "stream": True,
        "n": 1,
        "max_images": 2,
        "size": "1344*896",
    },
}

parts, images = [], []
with requests.post(url, headers=headers, json=body, stream=True, timeout=300) as r:
    if not r.ok or "application/json" in r.headers.get("Content-Type", ""):
        error = r.json()
        raise RuntimeError(error.get("request_id"), error.get("code"), error.get("message"))
    for line in r.iter_lines():
        if not line.startswith(b"data:"):
            continue
        payload = line[5:].strip()
        if payload == b"[DONE]":
            break
        if not payload:
            continue
        event = json.loads(payload)
        if event.get("code") or "output" not in event:
            raise RuntimeError(event.get("request_id"), event.get("code"), event.get("message"))
        for choice in event["output"].get("choices", []):
            for item in choice.get("message", {}).get("content", []):
                if item.get("text"):
                    parts.append(item["text"])
                if item.get("image"):
                    name = f"detail-{len(images) + 1}.png"
                    images.append((name, item["image"]))
                    parts.append(f"\n\n![{name}]({name})\n\n")

if not parts:
    raise RuntimeError("output.choices[].message.content[]")
for name, link in images:
    photo = requests.get(link, timeout=60)
    photo.raise_for_status()
    Path(name).write_bytes(photo.content)
Path("exhibit.md").write_text("".join(parts), encoding="utf-8")
print("exhibit.md", len(images))
```

示例按接收顺序将文字和图片引用写入 `exhibit.md`，图片保存在同一目录。

只想编辑图片时，传入 1 至 4 张图，保留默认值 `enable_interleave=false`。此时 `n` 指定生成张数（1 至 4，默认 4）。只需一张时，请显式设为 1。

<a id="5ad5ca93c187i"></a>

万相 2.6 普通编辑默认扩展提示词，可能增加耗时。要保留原文，将 `parameters.prompt_extend` 设为 `false`。

<a id="输入与输出规格"></a>

<a id="image-specs"></a>

<a id="title-input"></a>

<a id="title-input-images"></a>

## 输入与输出规格

输入支持 JPG、JPEG、PNG（无透明通道）、BMP 和 WebP。输出为 PNG。

| 模型与模式 | 输入图片 | 输出图片 |
| --- | --- | --- |
| [万相 2.7](../../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md#wan27-h5-body) | 0–9 张，每张 ≤ 20 MB<br>每边 240–8000 像素<br>宽高比 1:8 至 8:1 | 1–4 张，组图最多 12 张<br>1K、2K（默认）<br>仅 Pro 在不传图且关闭组图时支持 4K |
| [万相 2.6](../../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md#7d7bb26156npj) 编辑 | 1–4 张，每张 ≤ 10 MB<br>每边 240–8000 像素<br>宽高比不限 | 1–4 张，默认 4 张<br>1K（默认）、2K |
| [万相 2.6](../../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md#7d7bb26156npj) 图文混排 | 0–1 张，≤ 10 MB<br>每边 240–8000 像素<br>宽高比不限 | 最多 5 张（`max_images`）<br>可指定宽高 |

万相 2.7 在不传图且关闭组图时默认开启思考模式（`thinking_mode=true`），可能增加耗时。

<a id="ebc41fe492cyx"></a>

用 `parameters.size` 指定[画幅](../image-model.md#ebc41fe492cyx)，如 `1280*1600`。万相 2.7 编辑图片时，设为 `1K` 或 `2K` 可沿用最后一张输入图的宽高比。实际尺寸可能略有偏差，万相 2.6 将宽高调整为接近的 16 的倍数。

<a id="title-params"></a>

<a id="527b35fad3899"></a>

提示词支持中英文，超出上限会截断。2.7 上限为 5000 个字符，2.6 为 2000 个字符。

<a id="1f90197d8cagy"></a>

<a id="b0515f126ag6l"></a>

<a id="7bd0a67abeuuz"></a>

<a id="d5de68e40618u"></a>

<a id="189e4d8658kmi"></a>

<a id="e4fbc7f75d4gg"></a>

<a id="5ce97169950io"></a>

<a id="02dea79668owz"></a>

<a id="b3db89a8696pz"></a>

<a id="6e842f301amoi"></a>

<a id="b9b6d3bf42rc7"></a>

<a id="4f9da575fdd1b"></a>

<a id="237c0af5bdj68"></a>

<a id="5e411fb9fc9pu"></a>

<a id="f7b9a75fbbo26"></a>

<a id="228c690525jkh"></a>

<a id="模型与-api"></a>

<a id="title-model-selection"></a>

<a id="title-api-ref"></a>

## 模型与 API

<a id="5c8103963fq6g"></a>

<a id="supported-models"></a>

适用地域与价格　[万相 2.7](../../../test-1/model-pricing.md#e2540d71a2utl) · [万相 2.6](../../../get-started-with-models/model-studio-model-list/model-list-image-generation/wan2-6-image.md#h-b02195a523)

<a id="8ebfcd81c7uem"></a>

<a id="16580067f1ofj"></a>

<a id="23dce082faw3n"></a>

<a id="wan27-async-step1-title"></a>

<a id="wan27-async-step2-title"></a>

API 参考　[2.7 同步](../../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md#wan27-sync-title) · [2.7 异步](../../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md#wan27-async-title) · [2.6 同步](../../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md#dac5ce452cwz1) · [2.6 异步](../../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-api-reference.md#42703589880ts) · [其他版本](../image-model.md#189eed0801tx2)

相关文档　[下载域名白名单](../image-model.md#image-download-domains) · [错误码](../../../../model-api-reference/preparations/error-code.md) · [限流](../../../get-started-with-models/rate-limit.md#513e0a3df24v7)

# image generation

百炼平台提供多种图像生成模型的统一 API 接口，支持文生图、图生图、局部重绘、风格迁移等核心能力。所有模型均通过标准 RESTful 接口调用，返回 Base64 编码图像或可下载 URL。开发者需根据任务类型选择适配模型，并注意各模型在分辨率、长宽比和输入长度上的差异。

## 支持的模型与功能

当前支持以下图像生成模型（按发布顺序排列）：
- **Qwen-VL / Qwen2-VL 图像生成版**：支持中英文提示词、多轮图文理解+生成，适用于通用文生图与简单编辑任务；详见 [图像生成](../../raw/model-api-reference/image-generation.md)。
- **WanX（万相）**：专注中国风与艺术创作，支持精细风格控制（如“水墨”“工笔”“赛博朋克”），但不支持图生图；参考 [图像生成](../../raw/model-api-reference/image-generation.md)。
- **Z-Image**：面向高保真商业出图，支持 1024×1024 及以上分辨率输出，支持 negative prompt 和 seed 控制；其详细参数说明见 [图像生成](../../raw/model-api-reference/image-generation.md)。
- **Kling（可灵）**：主打高质量写实人像与复杂场景，支持面部细节增强与光照模拟，但对中文提示词理解弱于 Qwen 系列。
- **Vidu**：虽以视频生成为主，但其图像生成子模块支持单帧高质量渲染，适用于影视分镜等垂直场景。
- **创意工具（Creative Tools）**：提供裁剪、扩图、涂鸦重绘等轻量编辑能力，不依赖大模型推理，延迟低，适合前端实时交互。

> **注意**：原始文档中将 Vidu 归类为“图像生成模型”，但实际 [Vidu 模型文档](../../raw/model-api-reference/video-generation/vidu-models.md) 明确指出其图像生成能力仅为视频生成 pipeline 的副产物，输出稳定性与可控性低于专用图像模型，不建议用于生产环境中的独立图像生成任务。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `model` | string | 是 | 模型标识符，如 `qwen-vl-plus`, `wanx`, `z-image`, `kling` 等，必须与所选模型严格匹配 |
| `prompt` | string | 是 | 中文或英文提示词，长度 ≤ 512 字符（Z-Image 限 384 字符） |
| `negative_prompt` | string | 否 | 不支持该参数的模型（如 WanX、Kling）将忽略此字段 |
| `size` | string | 否 | 格式为 `"WxH"`，如 `"1024x1024"`；默认值依模型而异（Qwen 默认 `"768x768"`，Z-Image 默认 `"1024x1024"`） |
| `seed` | integer | 否 | 控制生成随机性，设为 `-1` 表示随机；仅 Z-Image 和 Qwen-VL Plus 完全支持 |
| `n` | integer | 否 | 一次请求生成图像数量，取值范围 `1–4`；WanX 仅支持 `n=1` |

## 使用方式

1. **认证**：使用 `Authorization: Bearer <api_key>` 请求头；
2. **请求地址**：`POST https://dashscope.aliyuncs.com/api/v1/services/aigc/image-generation/generation`；
3. **请求体**（JSON）：
   ```json
   {
     "model": "z-image",
     "input": {
       "prompt": "一只青花瓷风格的猫，站在江南庭院中，高清摄影",
       "negative_prompt": "文字、水印、模糊、畸变"
     },
     "parameters": {
       "size": "1024x1024",
       "seed": 42
     }
   }
   ```
4. **响应解析**：成功时 `output.results[]` 包含 `url`（有效期 24 小时）和/或 `image_url`（长期有效 CDN 链接），部分模型（如 WanX）仅返回 `url`。

## 限制和注意事项

- 单次请求最大 token 数（prompt + negative_prompt）：Qwen-VL ≤ 512，Z-Image ≤ 384，WanX ≤ 256；
- 所有模型禁止生成含暴力、色情、政治敏感或侵犯版权的内容，违规请求将被拦截并记录；
- WanX 不支持 `negative_prompt` 和 `seed`，若传入将被静默忽略；
- Kling 对中文提示词的语义解析能力较弱，建议优先使用英文关键词（如 `"portrait, studio lighting, sharp focus"`）；
- Z-Image 在 `size="1024x1024"` 时响应延迟显著升高（P95 ≈ 8s），生产环境建议预估超时阈值 ≥12s；
- 扩图（outpainting）和局部重绘（inpainting）功能仅在 [创意工具](../../raw/model-api-reference/image-generation/image-creative-tools-api-reference.md) 中提供，主图像生成接口不支持。

## 来源文档

- [图像生成](../../raw/model-api-reference/image-generation.md)



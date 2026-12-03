# 准备图像生成微调数据

用户希望模型生成特定角色、画风或构图时，先看生成时会给模型什么。只有文字时准备文生图样本；还会给一张或多张参考图时准备图生图样本。北京地域的万相 `wan2.7-image`、`wan2.7-image-pro` 与千问 `qwen-image-2.0`、`qwen-image-2.0-pro` 的 SFT-LoRA 使用同一套图像数据格式。若用户要的是看图回答问题，按[视觉理解 SFT](text.md#视觉理解-sft)准备数据。[官方图像生成微调指南](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)

## 选图与标注

- **固定角色**时保留能辨认角色的外形，换角度、动作、远近景和背景。**固定风格**时保持线条、色彩或材质一致，换主体与场景。**固定构图**时保留版式，让商品或环境变化。按这三个目标筛选实拍、渲染或生成后人工挑选的图片，剔除水印、黑边、模糊、重复画面及不符合目标的风格。按原拍摄组或同一源图分开训练和验证，避免同图的裁剪版跨集。
- 为每张目标图编写非空 `prompt`。文生图写明可见主体、背景及目标风格；图生图描述参考图应发生的变化。用触发词绑定角色或风格时，在对应样本里始终使用同一个词。多张参考图约定固定顺序，例如第一张给商品外形，第二张给布局。逐条核对输入和目标是否配对。
- 官方建议至少 25 张，推荐 50 张以上；本版 CLI 会硬性检查图像训练 ZIP 内至少有 25 个可识别的图片文件。另计实际标注的目标图数量和多样性：输入参考图也会被 CLI 计数。模型要求 BMP、JPEG、PNG 或 WebP，单图不超过 20 MB，宽、高各不超过 4096 像素；官方建议控制在 2048 × 2048 以内。清单不超过 20 MB。模型指南给出的 API 上传训练包上限为 1 GB，各上传入口的差别见[上传限制](files.md#单文件上限与存储配额)。[图像数据格式与规模](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)

## 按输入组织训练包

`data.jsonl`、输出图和各张输入图都平铺在 ZIP 根目录。图片取英文、数字、下划线或短横线文件名。每行一个 JSON 对象，`img_path` 始终指向期望的**输出图**。下表三行分别示范三种任务的一条合成标注，实际使用时按目标任务扩充。

| 生成时的输入 | 训练清单中的一行 |
| --- | --- |
| 文本 | `{"prompt":"青色纸雕灯塔立在海边，俯视构图","img_path":"./lighthouse.png"}` |
| 一张参考图和文字 | `{"prompt":"保留壶的外形，把背景改成深蓝色","input_img":"./teapot.png","img_path":"./blue_teapot.png"}` |
| 多张参考图和文字 | `{"prompt":"使用第一张图的水壶，按第二张图的布局摆放","input_imgs":["./teapot.png","./layout.png"],"img_path":"./poster.png"}` |

多图每条最多使用 9 张万相参考图或 3 张千问参考图。保持 `input_imgs` 数组及顺序。超限时按实际任务重新选图并复核标注。示例多图 ZIP 根目录有 `data.jsonl`、`teapot.png`、`layout.png` 和 `poster.png`。实际打包后把清单中**所有**路径逐一与包内条目比对。

## 校验与交接

对独立校验大小范围内的训练包执行以下命令；更大的合法包按[上传预检](files.md#全量校验并上传)选择命令。只要求准备时交付本地包、训练目标图数、各项检查结果和待核项。

```bash
bl dataset validate --file "$path" --schema image --full-validate --output json
```

- `INSUFFICIENT_IMAGES` 时核对有效图像数量并补采；`DANGLING_MEDIA_REFS` 时按清单修正路径或补回对应文件，重打包复验。CLI 逐行检查标注，但只抽查部分媒体引用，且未逐项检查多图数组 `input_imgs` 的路径、数量及顺序。连同每张图的实际解码格式、像素和字节数单独核对。交接图生图训练时带上 `--generation-type i2i`，避免只凭文件 ID 或多图字段被当作文生图。
- **显式验证集用于生成预览**。它单独打包，文生图行只需 `prompt`，图生图再给 `input_img` 或 `input_imgs` 和对应实图，可以没有 `img_path`。例如单图验证行为 `{"prompt":"把背景改成深蓝色","input_img":"./new_teapot.png"}`。训练 schema 对这种验证包报 `MISSING_IMG_PATH` 时，按验证格式核对清单与引用，保留用户输入，不要补造目标图。须提交显式验证包时，按下方的验证包检查和上传步骤继续。已选择从训练集自动划分时，直接交付训练包。[图像训练与验证集示例](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)

若本机 `--schema image` 对显式验证包也报训练集至少需要 25 张图，先按验证包的实际用途核对。文生图验证包可以只有根目录的 `data.jsonl`。按原留出场景逐行核对非空 `prompt`、唯一场景数和与训练集的隔离；图生图还要核对每张参考图存在、可解码、角色和顺序正确。若缺图或与训练集重叠，先修复原包。仅当这些检查均通过、剩下的错误只来自训练图片数或训练目标图检查时，可为**这一份验证包**使用 CLI 的本地校验开关，先看预演。

```bash
bl dataset upload --config "$profile" --file "$validation_zip" --schema image \
  --purpose fine-tune --no-validate --dry-run --output json
```

正式上传的授权已具备时沿用同一包和参数去掉 `--dry-run`，保存服务端返回的验证 Files ID。训练包仍走完整校验。在训练预演用 `--validations "$validation_file_id"` 保留原分组，核对验证引用后才提交。若服务端也拒绝，保留原验证包、请求号和训练文件，交付平台返回的具体缺口。[官方图像验证集格式](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)

# 图像生成、视频生成与语音合成训练

先确定输出是什么，再用对应模态的创建入口。以下示例使用原空间已核实的训练 Files ID 和绑定该空间的 `profile`，仅预演。输出为文字的看图问答走[视觉理解 SFT](sft.md#视觉理解与思考模式)。

训练前先用精确模型核对能力、训练参数和训练文件。图像预演用 `bl finetune image create`，视频预演用 `bl finetune video create`。已有受理回执就按原训练 ID 接续。公共模型的编辑、生成或异步结果只证明对应基模的表现。按场景 ID 复用已完成的留出基线，只补缺失项；候选需关联原训练发布的快照，用相同留出输入评测。[图像微调流程](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide) · [视频微调流程](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)

| 要训练的输出 | 本轮要确定什么 |
| --- | --- |
| [图片](#图像生成) | 文字生成或参考图编辑、万相的步数或千问的轮数、主体和指令是否同时达标。 |
| [视频](#视频生成) | 首帧或首尾帧、各片的计费秒数、目标动作是否连贯完成。 |
| [CosyVoice 语音合成](#语音合成) | 同一发音人的录音总秒数、LM/FM 配置与快照、音色和读音是否同时达标。 |
| [千问语音合成](#千问语音合成) | 指定 Qwen-Audio-TTS 时，核对北京邀测准入、全参 SFT 与单说话人数据，按该模型的合同估价与接续。 |

开训前用现有模型跑一份未参训的对照，和用户约定要提升的项目及必须守住的底线。已有同口径结果可直接沿用。下文金额均为合成报价示例；实际用原地域、精确模型的训练单价，生成验收样例所需的部署与调用另算。

## 图像生成

若 `bl finetune capability --config "$profile" --base-model "$base_model" --output json` 正常退出但 JSON 含 `error`，记录公共基模目录未命中。对官方图像微调指南列出的精确型号，用同空间的 `bl finetune params --config "$profile" --workspace-id "$workspace_id" --base-model "$base_model" --training-type sft-lora` 核对生成类型和训练参数，再用本行实际训练、验证文件预演。授权覆盖且预演保留原方案时，按唯一名称对账并提交一次，以平台返回的任务 ID 确认受理。若精确参数接口也拒绝本型号或生成类型，保留请求号并停在该步。开发图像调用成功只计入推理验证。[官方图像微调型号与流程](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)

在北京地域用万相生成指定风格或主体的图片，先核对[图像训练数据](../../data/image.md)。文生图用 `generation_type=t2i`，带参考图用 `i2i`。显式验证包若被本地训练图片数检查拒绝，按[验证包的角色检查与上传](../../data/image.md)保留该分组。保留参考图的张数、顺序和独立验证包；用 Files ID、使用多图或预演时显式指定生成类型。

```bash
bl finetune image create --config "$profile" --base-model "$base_model" --datasets "$train_file_id" \
  --generation-type "$generation_type" --dry-run --output json
```

检查 `body.hyper_parameters` 中的 `generation_type`、分辨率、学习率、总步数和每步 Token 长度。万相的这版入口只开放学习率覆盖和生成类型选择。用预演的步数、长度和生成类型[估算图像费用](../costs.md#按训练方式确定费用)。显式验证时核对 `--validations` 的文件角色及预演引用；只有本地验证 ZIP 且训练 schema 要求生成目标图时，按[图像验证包规则](../../data/image.md#校验与交接)处理。

例如一份万相文生图预演同时给出 `max_pixels=2k`、`val_img_size=2k`、`max_token_length=1k`。前两项分别控制训练图的像素上限和验证图的分辨率，估价用第三项的实际值。用户若指定每步 2k Token，要在待发请求中看到 `max_token_length=2k` 才能按该配置确认费用。

千问 `qwen-image-2.0`、`qwen-image-2.0-pro` 也支持图像 LoRA，但按 `n_epochs` 训练，另需 `eval_epochs`。目标 CLI 的图像预演对这两个模型同样发出万相的 `max_steps`、`eval_steps` 和 `max_token_length`，无法表达千问所需的轮数。保留这份 CLI 预演并标记入口受阻。用户已授权使用官方 API 时，可按图像微调专篇在目标站点构造 `POST /api/v1/fine-tunes`。沿用原模型和 `training_type=efficient_sft`，将约定的整数轮数写入 `hyper_parameters.n_epochs`、`hyper_parameters.eval_epochs`，其余参数按千问的模型表核对。训练和显式验证各引用本空间核实的 Files，分别放入 `training_datasets` 和 `validation_datasets` 的 `{"data_source_type":"file_id","file_id":"…"}`。先核对完整请求、目标站点和[轮数估价](../costs.md)，再按唯一名称对账并提交一次。收到 `job_id` 后，按[原任务详情](../jobs.md#查询和接续)核对参数回显、终态与发布结果。若仅获准使用 CLI，就交付原预演及阻塞项。万相继续用其已核对的步数与长度配置。[万相与千问图像训练配置](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)

**选第一轮配置。** 先沿用该模型的推荐学习率，把总步数、验证间隔和保留的快照数写入计划。例如 800 步、每 200 步验证一次，计划在第 200、400、600、800 步验证。比较时先查哪些步实际有预览和可用快照。若早期保真、后期逐步丢失主体细节，且标注和参考图已核实，可提出只降低学习率的小规模对照。若本轮必须改变步数、分辨率或 LoRA rank，先核对当前入口能否传入约定值。[图像超参和预览](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide)

**按精确模型算费。** 当本机 `bl finetune price --help` 列出相应视觉参数时，[原生训练询价](../costs.md#估算本次文本训练费)可按实际步数、像素数和每步 Token 长度取报价。这些 CLI 参数接收数值；预演只给分辨率档位时，先核实该模型档位对应的数值。未获得可用报价时，万相的训练费上界用总步数 × 对应生成类型和每步长度的 Token 上限 ÷ 1,000 × 千 Token 单价。例如给商品换背景要保留参考图，选 `i2i`，预演为 800 步、`max_token_length=1k`，计费表对应每步上限 23,220 Token。假设单价 0.04 元/千 Token，上界为 743.04 元，若硬预算 700 元就超出 43.04 元。同为 1k 的文生图每步上限为 12,800，不能套用于这单。千问按轮数 × 训练图片数 ×（最大像素数 ÷ 1,024）× 调度 GPU 系数估 Token，再按同模型单价换算。1k 像素档取 1024 × 1024，调度系数取本次依据；缺系数上界时，只给带假设的估值，硬预算待核。[图像训练计费](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)

**看图决定是否再训。** 按[确认与提交](#确认与提交)取得原任务后，在同一组留出商品和提示词上比较基模与实际可选的快照；图生图固定参考图、顺序和生成设置。盲评时逐图分别记录商品标识是否保真、背景是否按指令修改，生成失败计入总数。假如两项都要求至少 18/20，早期快照分别为 19/20、18/20，末次为 16/20、20/20，就选早期快照做独立验收，达标交付。若所有候选都把训练背景带到新图，先核查训练图是否总是同一背景，下一轮只增加背景多样性再比较。

## 视频生成

先按[首帧和首尾帧数据](../../data/video.md)确定模型、条件帧和训练视频。北京地域的万相训练使用高效 SFT。保留原训练和显式验证各自的文件引用。对能由精确模型及请求表示的任务预演，例如万相首帧生成：

```bash
bl finetune video create --config "$profile" --base-model "$base_model" --datasets "$train_file_id" \
  --dry-run --output json
```

确认 `body.model`、`training_type=efficient_sft` 和 `hyper_parameters`。有指定的轮数、批大小或学习率时，分别用 `--n-epochs`、`--batch-size`、`--learning-rate` 覆盖开放值，重新预演。用各片计费时长、模型对应的 `max_pixels` 和轮数[估算视频费用](../costs.md#按训练方式确定费用)。`wan2.7-i2v` 同时支持首帧与首尾帧，后者需要 `task_type=kf2v`，目标 CLI 不能指定该参数。保留原首尾帧目标、材料及缺口。[万相视频训练配置](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)

用户指定首尾帧专用的 `wan2.2-kf2v-flash` 时，沿用该模型，逐条核对训练样本的 `last_frame_path` 和尾帧文件。已有 Files ID 时从原包或校验记录核对，预演只带文件引用。缺尾帧就补齐原样本并重新校验。若指定的是 `wan2.7-i2v`，即使包里有尾帧，仍须在原模型的待发请求里看到 `task_type=kf2v`。

若改轮数，还要核对验证间隔。平台要求 `eval_epochs ≥ n_epochs / 10`，该版 CLI 的预演给出 `eval_epochs=20`，没有调整它的开关。比如要求 800 轮时，验证间隔至少要 80；应把冲突交回确认单，保留原方案和训练文件，等用户确定可执行的设置再估价。[视频超参数表](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)

**用有效训练片数确定轮数。** 首轮保留精确模型推荐的单实例批大小和学习率，再按有效训练片数估步数：每轮约为有效片数除以批大小、向上取整。比如首尾帧专用模型的训练集有 20 条、批大小 4，目标约 800 步，则选 160 轮。确认该模型开放这两个值后，在上面的命令追加 `--batch-size 4 --n-epochs 160`。此时验证间隔 20 满足最低 16。确认原训练与显式验证包各自的 Files ID，给验证包追加 `--validations "$validation_file_id"`。调度可能改变日志中的全局步数，估费仍用训练片数、时长及轮数。[视频参数与步数](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)

**逐片算训练费。** 每条训练视频的时长按秒四舍五入，再按模型封顶：万相 2.7/2.5 每条最多 10 秒，2.2 最多 5 秒。假设上面的 20 条片中，10 条各 3.6 秒，10 条各 8.2 秒，原模型为 `wan2.2-kf2v-flash`，计费总时长为 `10 × 4 + 10 × 5 = 90` 秒。预演 `max_pixels=262144`、160 轮，则用量为 `90 × (262144 ÷ 1024) × 160 = 3,686,400` Token。合成报价 0.05 元/千 Token 对应 184.32 元。缺逐片时长时，可用已核实的训练片数乘每条封顶秒数给出保守上界，并注明假设。[视频训练计费](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)

**播放完整视频再选快照。** 按[确认与提交](#确认与提交)查到原任务后，固定留出提示、条件帧和生成时长，与基模对照。首帧任务看主体保持、动作是否完成和动作的连续性；首尾帧任务还要看是否到达指定尾帧。逐片记录通过数、闪烁或跳切数和总片数。比如要求尾帧至少匹配 18/20、跳切至多 1/20，候选即使尾帧 20/20，也会因 4/20 跳切而未达标。先比较较早快照的完整视频；若各候选均有同类缺陷，核查训练片是否缺少连续过渡，只补这一类样本后重估下一轮。各项在独立片组达标时，交付所选快照。

## 语音合成

用户指定千问音色模型时，先走[千问语音合成](#千问语音合成)。以下创建示例用于 CosyVoice。

要交付一个可部署的单音色合成模型，核对北京地域的 `cosyvoice-v3-flash` 和[录音与转写](../../data/audio.md)。沿用一个训练 ZIP 对应的 Files ID、合格音频秒数和训练后试听用的留出文本。

```bash
bl finetune audio create --config "$profile" --base-model "$base_model" --datasets "$train_file_id" \
  --dry-run --output json
```

核对 `efficient_sft` 及 `lm_max_epoch`、`fm_max_epoch` 等固定训练参数。该入口不能修改 LM 或 FM 的轮数；用户指定值与预演不同时，列出差异并停在提交前。把实际录音总秒数与两组轮数交给[语音费用估算](../costs.md#按训练方式确定费用)。[CosyVoice 调优指南](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model-by-api)

**选 LM 和 FM 配置。** LM 对韵律的影响较大，FM 对音色还原的影响较大。首轮可先用模型推荐配置核预算；在预演中分别读取两组的 `*_max_epoch`、快照保存间隔 `*_step`、保留个数 `*_num` 和批大小。试验用的少轮配方和生产推荐配方须各自核对。若方案只获准跑少轮，而 CLI 仍给出固定的生产轮数，就停在预演，保留已准备的训练包。

**按训练音频算费。** 训练 Token 约为 `(lm_max_epoch + fm_max_epoch) × 25 × 训练集音频总秒数`。例如合格训练录音共 1,200 秒，预演为 LM 60 轮、FM 100 轮，预计 4,800,000 Token；假设单价 0.15 元/千 Token，训练费为 720 元。按实际进包的录音计量，避开把试听文本、试听次数、保留的快照数算进训练量。缺录音总秒数时先根据训练清单核时长；另按试听方案核实服务规格、使用时长及适用的调用费用。[语音训练与部署计费](https://help.aliyun.com/zh/model-studio/model-training-and-deployment-billing)

若 `--datasets` 中有两个训练文件，CLI 会在上传前拒绝。同一发音人分成两个包时，把录音和转写合为一个符合格式的 ZIP，重新校验后沿用一个训练文件 ID。两个发音人各要一个音色时，分别准备训练包，按两次任务重新估费和确认。

选语音产物时，用原任务查询快照。

```bash
bl finetune checkpoints --config "$profile" --job-id "$job_id" --output json
```

按 `items[].checkpoint` 的完整名称匹配 LM 和 FM 的轮次。例如 `checkpoint-00040002` 对应 LM 第 4 轮、FM 第 2 轮。用户只问有哪些候选时，逐项列出组合、状态及已发布的模型 ID。列表位置和两组轮次的乘积都不能证明哪份音色最像。要选音色，先按[导出页](../export.md)核实候选行的 `model_name`，再用同一批留出文本比较音色和韵律。每份需要试部署的候选单独核对费用和授权，试听时使用对应部署并固定 `voice=default`。[语音产物与试听](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model-by-api)

**试听决定是否续训。** 按[确认与提交](#确认与提交)取得原任务及可用音色模型后，将部署与候选快照一一对应。固定留出的短句、含多音字和数字的句子及长段，打乱候选顺序，和原有可用音色在相同文本、语速等条件下比较。分别记录音色相似的句数、错读或漏读的句数、长段是否稳定结束。例如门槛是音色相似至少 18/20、错漏读至多 1/20：候选甲为 19/20 和 3/20，乙为 18/20 和 1/20，先选乙做独立试听，达标即交付。若只有音色像而长句普遍漏读，核对长段录音、标注和可试听的较早 LM 组合；音色仍偏离时，在 LM 相同的可用组合中比较 FM。只有确认一个可改的因素后才提新轮。

## 千问语音合成

**如何确认北京 SFT 邀测。** 在百炼控制台切到华北 2（北京）的目标业务空间，核对实际训练用的 API Key 归属账号和空间。使用 RAM 用户时另查调用、训练权限。向商务经理提供归属阿里云账号的 UID 和 Workspace ID，请其确认 `qwen-audio-3.0-tts-flash` 的 `sft` 是否已对这个账号和空间生效。模型在目录可见、能合成语音、可查 LM/FM 参数，或同空间做过其他训练，都只说明相应操作可用。尚无本型号准入证据时，标记「待商务确认」。只问资格时，用已有材料答复，无需上传或创建计费任务。[官方邀测前提与错误说明](https://help.aliyun.com/zh/model-studio/fine-tune-qwen-audio-tts)

- 本型号 SFT 的创建返回 `403 AccessDenied` 且消息含 `Feature unavailable` 时，将本次创建记为「邀测准入被拒」，记录原请求号、发生时间及时区、账号与空间，请商务经理核实并开通。只有普通 403 时，先核对错误原文、地域、Key 归属和 RAM/空间权限。已有同账号同空间本型号 SFT 的 `job_id` 可证明当时已受理。
- **如何申请。** 联系对接的阿里云商务经理。尚无联系人时，从[阿里云联系我们](https://www.aliyun.com/contact)的「售前在线」说明需要对接百炼商务经理。可复制下文，首次咨询可省略失败回执。通过官方渠道提供账号和空间标识，凭证值、录音与转写无须随申请发送。

> 请核实并开通阿里云账号〈UID〉、北京业务空间〈Workspace ID〉的 `qwen-audio-3.0-tts-flash` 监督微调（`sft`）邀测，用途是〈单说话人定制音色的业务场景〉。已有创建回执为〈北京时间、错误原文、request_id，如有〉。请回复适用账号、空间、生效时间和复验方式。

阿里云控制台右上角头像可查看所属主账号 UID。申请材料只需定位账号和请求的标识，API Key、RAM AK/SK、会话令牌和客户录音均留在本地。[查看主账号 UID](https://help.aliyun.com/zh/account/check-account-id)

- **收到回复后。** 申请受理时保留原申请编号；商务确认生效后核对回复覆盖的 UID、北京空间、型号与方式。只有资格咨询时，到此交付。若已获准正式训练，在原空间按唯一运行名对账。已有匹配任务就复用原 `job_id`；受理不明时继续核查。查全且未受理时复用原 Files ID 或 OSS 路径，按已确认配置和预算提交一次，以本次 `output.job_id` 判定受理。若仍返回相同拒绝，把新请求号补给原商务联系人。

`qwen-audio-3.0-tts-flash` 是北京地域的邀测模型，创建合同为 `training_type=sft`。先核对原空间的开通情况及[训练录音和转写](../../data/audio.md)。单个说话人的合格录音须超过 30 分钟。文件路线用一个训练 ZIP 的 Files ID；选择 OSS 时，核对 Bucket 地域和授权，自助挂载仅支持华北 6（乌兰察布）的 Bucket，其他 Bucket 地域需联系商务经理。挂载使用未压缩目录，可另给自定义评测清单。保留用户原先选择的输入方式。[Qwen-Audio-TTS 官方指南](https://docs.bailian.console.aliyun.com/zh/model-studio/fine-tune-qwen-audio-tts)

**提交前**核对该模型的 `lm_epoch`（5–15 的整数，默认 5）和固定的 `fm_epoch=50`，按[语音用量](../costs.md#按训练方式确定费用)估算。若上传训练 ZIP 触发根目录校验，先按[千问的文件格式与官方上传接口](../../data/audio.md#千问单说话人数据)核对原包。

在原空间运行 `bl finetune params --base-model qwen-audio-3.0-tts-flash --training-type sft --output json`，核对这两个字段。省略训练方式会查到其他配置。查看同空间同模型全参历史作业可补充开通证据，本次受理以本次请求号和任务 ID 为准。

如果音频 CLI 预演只给出 CosyVoice 的 `efficient_sft`，保留该入口的原回执。用户已授权官方 API 且使用 Files 时，按原站点的 `POST /api/v1/fine-tunes` 预演并核对请求体。使用 `model=qwen-audio-3.0-tts-flash`、`training_type=sft`、含一个原空间文件 ID 的 `training_file_ids`，在 `hyper_parameters.lm_epoch` 写入选定的整数。FM 使用平台固定的 50 轮。按唯一名称对账后只提交一次；创建若返回 `403 AccessDenied (Feature unavailable)`，记下请求号及空间，联系商务经理核对邀测开通。

已有合格录音总秒数 `audio_seconds` 和本轮 `lm_epoch` 时，可在本地计算预计用量。训练文件数、试听文本数不计入录音秒数。

```bash
jq -cen --argjson seconds "$audio_seconds" --argjson lm "$lm_epoch" '
  select(($seconds|type)=="number" and $seconds>1800 and ($lm|type)=="number"
         and $lm==($lm|floor) and $lm>=5 and $lm<=15)
  | {model:"qwen-audio-3.0-tts-flash",training_type:"sft",lm_epoch:$lm,fm_epoch:50,
     estimated_tokens:(($lm+50)*25*$seconds)}'
```

**已有原任务**时，用[任务状态与日志](../jobs.md#查训练日志)回查 `job_id`。成功后核对 `output.finetuned_output` 与 `output.usage`。区分内置评测和用户挂载的评测集，对齐评测文本再比较 WER（越低越好）、说话人相似度和 MOS（越高越好）。需要上线时，带上原空间、产物 ID 和部署诉求联系商务经理。产物本身不能证明已可在线调用。

## 确认与提交

把原模型、输入引用、显式覆盖与 CLI 固定值、费用依据和预算写入[提交前确认单](../confirm.md#交付一份提交前确认单)。保留本节对应的模态命令。原任务使用本地路径时另核对 `pending_uploads`、训练与验证用途和上传授权。只准备或估价时交付至此。缺适用单价或计费用量上界时列出缺项；超过硬预算时列出差额，等方案或预算调整后复核。获准且预算覆盖、配置能完整表达时，从最后一次核对的同一条命令去掉 `--dry-run` 执行一次，从 `output.job_id` 记录原任务，再用 `bl finetune get --config "$profile" --job-id "$job_id" --output json` 回读 `status`、`base_model`、`hyper_parameters` 及可见的 `output_model`。按[查询和接续](../jobs.md#查询和接续)跟踪到终态。结果含糊时先查原任务，避免重复提交。

图像或视频创建回执返回 `output.finetuned_output` 时保存该模型名。原任务达到 `SUCCEEDED` 后，按[模型导出页](../export.md)核对末次产物在原空间仍存在，再交给部署；另选中间 checkpoint 时核对该快照的发布回执。用户要查实际花费时，用原任务[核对用量和账单](../costs.md#核对已结束任务的实际费用)。[视频任务回执与部署](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)

准备在独立场景上批量对照时，先按[原任务的训练与显式验证 Files 核对来源组](../../evaluation/overview.md)。

图片和视频可在原任务详情看实际生成的验证预览，也可用官方验证结果接口按原任务的 checkpoint 名称逐页取明细，图像看 `img_path`，视频看 `video_path`。预览列表只含成功生成预览的快照，未列出的步需另查快照，缺少输出的样本计入评测分母。链接过期时按原任务和快照重新获取。语音按留出的目标文本试听导出的音色。[图像验证预览](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide) · [视频验证预览](https://help.aliyun.com/zh/model-studio/wan-video-generation-finetune-guide)

生成任务类型从单图改成多图、首帧改成首尾帧时，要按新任务重新核对可接收的数据格式、验证包和预演。打算再训时，先按[下一轮](../retrain.md)查该产物、目标模态和创建入口能否接续，保留源任务和本轮计费用量。

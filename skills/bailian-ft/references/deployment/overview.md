# 从训练产物选择部署入口

已有部署回执、ModelCode 或提交超时时，先[查原服务](#查找可复用服务)或[按原请求对账](#创建后核对原服务)。需要新建时，先按模型任务选命令，再核对这个产物实际支持的资源方案。只问“该选哪条命令”时，答到命令和依据即可。 [部署 CLI](https://help.aliyun.com/zh/model-studio/cli/deploy)

已有外部训练的 OSS 权重时，先[导入自训模型](import.md)。已有导入任务 ID、成功回执或“已失效”提示时，直接[核对原空间导入模型的当前状态](import.md#核对导入模型的当前状态)。已有压缩任务时，[核对压缩产物](../training/compression.md)后再查该模型的部署目录。只想为现有服务换计费方式时，按[新旧服务交接](lifecycle.md#更换部署计费方式)处理。

## 试用图片或语音服务

要验证已有生成任务、下载回执或可交付文件时，直接打开[媒体试用与结果核对](media.md)，按原任务状态和每份文件判断。用户只问结果时复用原任务和文件。需要首次试用时，在同一页核对调用协议、用户批准的生成次数及交付标准。 千问基模的系统音色、英文语言字段及路径见[语音试用](media.md#语音)。

需要首次试用万相首帧或首尾帧服务时，从部署回执取 ModelCode，按[视频首次调用](media.md#万相视频首次调用)核对模型协议和每张输入图。

## 按模型选创建命令

只问用法时，按下表直接解释，不要求任务 ID。为某个产物准备部署时，才从原空间的训练或导出回执确认**精确基模版本、模型任务和产物 ID**。下表的微调示例以北京地域的产品说明为依据，其他地域另核。训练材料里有图片、视频或录音，都不能单独决定用哪条命令。用户给的是别名时，先查原任务、发布回执或[可部署模型目录](#查精确产物和模板)。确实无法区分模型任务时，只补问模型版本或要交付的服务用途。

| 已核实的模型和任务 | 创建入口 | 如何判断 |
| --- | --- | --- |
| 千问文本生成，如 `qwen3-8b` 的微调产物，用于问答、分类或返回 JSON | `bl deploy text create` | 先核对原产物及其可用方案，再按下表选共享 LoRA、MU 等资源。[文本模型部署](https://help.aliyun.com/zh/model-studio/create-deployment-api) |
| 专用决策模型，如 `decision-model-preview-2026-09-24`，按固定问题返回类别或概率 | 按[决策模型的部署与试用](#试用已部署的决策模型)核对原产物和 MU 规格 | 交付原决策模型的部署就绪回执，试用时保持问题 ID 和定义。普通对话模型做分类仍走文本路线。 |
| 千问视觉理解，如 `qwen3-vl-8b-instruct` 的微调产物，看图或视频后回答文字 | `bl deploy text create` | 核对该版本按视觉理解模型提供对话服务且目录支持目标方案。图片是问题的输入；这里交付的是回答。[视觉理解模型与任务](https://help.aliyun.com/zh/model-studio/model-training-overview) · [部署模型及规格](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference) |
| CosyVoice 语音合成，如用 `cosyvoice-v3-flash` 微调得到的独立单音色模型，输入文字、输出语音 | `bl deploy audio create` | 该系列调优产物只支持 MU。核对原空间的模板、每实例所需单元数和总容量。若手里只有声音复刻的 `voice_id`，用它配合匹配的 TTS 模型合成，止于音色使用，无须新建模型部署。[语音合成部署](https://help.aliyun.com/zh/model-studio/tts-deploy-model-api) · [声音复刻](https://help.aliyun.com/zh/model-studio/voice-cloning-and-voice-design) |
| 邀测的 Qwen-Audio-3.0-TTS-Flash 调优产物 | 按专篇联系商务经理安排部署 | 保留原空间、成功训练的 `job_id` 和 `finetuned_output`，待取得该产物的部署及调用回执再试用。CosyVoice 的自助创建示例仅适用于其对应产物。[Qwen-Audio TTS 调优与部署](https://docs.bailian.console.aliyun.com/zh/model-studio/fine-tune-qwen-audio-tts) |
| 万相 `wan2.7-image` 或千问 `qwen-image-2.0` 等已微调的图像生成模型，按描述出图或按参考图生成新图 | `bl deploy image create` | 文生图和图生图都交付图片。按目标产物核对图像部署方案及按张计费规则。[支持的图像模型](https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide) · [图像模型部署](https://help.aliyun.com/zh/model-studio/image-generation-deploy-model-api) |
| Fun-ASR、Paraformer 等录音转文字 | 转写调用见 `bl speech recognize --help`；若要新建专属服务，先核实该版本的部署入口 | ASR 是语音识别。转写结果为文字、输入为录音，都不足以选用 `text` 或 TTS 的 `audio` 创建。[语音识别 CLI](https://help.aliyun.com/zh/model-studio/cli/speech) |
| 只知道是 Omni 多模态模型，或产物任务不明 | 先核对精确版本、原空间部署目录和所需能力 | 平台对部分 Omni 型号单列 MU 规格。仅凭模型名含 Omni 或支持声音，无法确认该走哪一条 CLI；证据不足时返回待核项。[部署模型及规格](https://help.aliyun.com/zh/model-studio/model-deployment-api-reference) |
| 万相 `wan2.7-i2v` 等以首帧或首尾帧生成视频的微调模型 | 本机 `bl deploy --help` 未列出 `video create` 时，交付待部署模型 ID 和 CLI 缺口 | 平台有视频部署 API，当前已核对的 CLI 无相应子命令。保留视频场景所需的提示词配置，不改走 `image` 或 `text` 创建。[视频模型部署](https://help.aliyun.com/zh/model-studio/video-generation-deploy-model-api) |

示例中的基模名用于辨认模型类型。部署微调模型时，`--model-name` 填原任务成功后核实的实际产物：选中 checkpoint 的 `model_name`，或该媒体任务返回的 `output.finetuned_output`。`--plan` 单独选择资源方案；参数默认值和预演通过都不能证明具体模型可部署。[训练产物交接](../training/methods/media.md) · [模型导出](../training/export.md)

**媒体产物的本地预演。** 沿用原空间的 `profile` 和模型 ID。CosyVoice 的 `deploy_spec` 与 `capacity` 来自该产物的 MU 模板及已选实例数。按后付费准备时运行：

```bash
bl deploy audio create --config "$profile" --model-name "$model_name" --display-name "$display_name" \
  --plan mu --deploy-spec "$deploy_spec" --capacity "$capacity" --billing-method POST_PAY --dry-run --output json
```

图像生成产物已核实支持 LoRA 按量方案时运行：

```bash
bl deploy image create --config "$profile" --model-name "$model_name" --display-name "$display_name" \
  --plan lora --dry-run --output json
```

音色 MU 预演的 `deploy_spec` 取自选中模板的标识，`model_unit_spec` 用于估价。[MU 模板取值](mu.md#核对规格容量并预演)

核对预演中的模型 ID、方案和容量。图像 LoRA 预演的 `capacity` 为 1；用户指定其他值而请求体无法表达时，交付这个缺项。若要正式部署，先[核对可复用的服务](#查找可复用服务)，按对应模态核实费率与授权；需要新建时，将核对通过的同一条预演命令的 `--dry-run` 换为 `--yes` 提交一次，保存返回的 `deployed_model` 并查原服务。部署就绪后按[验证生成的图片或语音](media.md)检查原 ModelCode 的实际输出。

## 文本模型的部署方案

已确认走文本入口时，沿用原训练任务的空间、地域和选中 checkpoint。已发布的 `model_name` 标识源模型，部署返回的 `deployed_model`（ModelCode）标识可查询、可调用的服务。已有配置、目录、配额和订单回执可沿用。按用户目标读取下表中的专题。

| 用户的表达和已有输入 | Agent 的下一步 | 交付或停止点 |
| --- | --- | --- |
| “用刚训练好的这版，看看能怎么部署” | 仅有任务或导出回执时先[取得选中 checkpoint 的模型 ID](../training/export.md)。已有模型 ID 时，[核对精确产物及支持方案](#查精确产物和模板)，结合已知负载筛选。 | 给出有依据的候选、计费单位和缺项。只在预算、独占要求或使用窗口会改变选择且上文未给出时再问。 |
| “这版模型能怎么量化，量化后用哪个 MU 模板？” | 已有全参源模型时[查该模型的量化卡片](../training/compression.md#核对源和模板)；已有成功压缩任务时直接[查量化产物自己的部署模板](../training/compression.md#给量化产物选部署模板)。 | 压缩前列量化方式和目标 MU；压缩后给与新产物精确匹配的部署候选。只问选型时停在推荐。 |
| “用共享 LoRA”或“这版按输入输出 Token 付费” | 读[共享 LoRA](lora.md)，确认该产物支持共享部署和对应费率。 | 给出调用预算或共享方案的预演。训练使用过 LoRA 本身不足以选定共享部署。 |
| “共享部署要填哪些超参？这版 rank 是多少？能调 temperature 吗？” | 从[共享 LoRA 参数](lora.md)按意图查原训练回执、部署预演或单次调用。 | 说明哪一步能改、历史值从哪里取得；只问用法时直接答复。 |
| “就要 MU9，一个实例”或“复用原来的 MU 做一次小试” | 读[MU 模型单元](mu.md)，按已选规格核对模板、容量或已有服务。 | 能复用时交付同一 checkpoint 的 ModelCode，需要新建时给出容量、窗口和预演。 |
| “刚建 MU 被拒绝”，已有错误或请求号 | 读 [MU 创建失败后的判断](mu.md#创建失败后如何接续)，按具体消息区分身份、模型授权、商品状态、账号额度和库存。 | 交付能证实的阻塞、原请求号与复验条件；受理不明先对账。 |
| “不用训练，给这个基模预留输入和输出吞吐”或已指定 PTU | [从基模预演 PTU 订单](ptu.md)，按原空间核准基模版本、PTU 资格、双向 kTPM 和付款周期。 | 给出所选版本的适配结果、同口径报价和订单预演。只问费用或预演时，到此交付。 |
| “指定 DTU，按双向峰值算两个月”或“帮我查这几份首购草稿” | 读[DTU 首购条件](dtu.md#核对预付条件)，核对各草稿的付款字段。估价时再核同空间的专用目录、双向配额和包月周期。 | 草稿按原编号交付字段诊断。估价给出预付包月的可购组合、预算或缺额。只接受后付时说明约定冲突，停在方案。 |
| “比较三种方式”、核对整轮预算或已有部署报价，或只给了预算、没有指定方案 | 读[部署前询价](costs.md#部署前询价)，按同一模型、地域和负载比较方案。需要当前报价时用 `bl deploy price`，已有回执按原范围核算。 | 给出费用范围、预算差额和影响结论的缺项。询价到此为止。 |
| “这个方式被拒了，能换哪种？”“都用不了，怎么申请？”或已有支持方回复 | [核对首选和替代方案](#首选部署受阻后怎么办)。已有工单就[核对原单回复并复验](support.md#根据工单回复复验)。 | 交付可接续的服务或替代方案；需要平台处理时给工单草稿或原单补充。 |
| “按刚确认的方案部署” | [查找原空间可复用的服务](#查找可复用服务)。需要新建时，回到选定方式的参数，再核对[提交前的配置、预算和授权](#提交前交付)。 | 复用匹配服务，或按已授权的同一预演提交一次。 |
| 已有 ModelCode、创建回执或提交超时 | [查原服务](#查找可复用服务)或[根据提交记录对账](#创建后核对原服务)。要试用时再[检查就绪](#检查就绪并试用)。 | 返回已查实的服务、状态和来源，按原授权决定是否试用。 |
| “这几项还在扣费吗”、换模、变配、停用或退订 | 读[已有部署的状态、费用与处置](lifecycle.md)，按服务、方案和关联订单核实结果。 | 交付生效容量、实际运行的模型或费用证据。 |

## 查精确产物和模板

**国际站新加坡先查该产物自己的方案。** 仅在 `custom` 中找到选中快照的精确 ID 和对应后付模板后，才提交该微调模型的 MU 部署。下方 `base` 目录可用于说明基模能力和询价，不能补齐微调产物缺失的部署资格。其他同基模产物能部署，也不能直接沿用它们的模板。[新加坡部署目录](https://www.alibabacloud.com/help/en/model-studio/get-deployment-api)

**核实原空间、发布状态和完整目录后，若目标产物没有匹配模板，立即停止。** 直接告知「当前模型未找到任何可用于部署的模板。已停止部署。请联系百炼模型部署支持人员。」附地域、工作空间、模型 ID 和训练任务 ID，提供[支持入口](support.md#准备工单)。若只有指定付费方式或所选模板不匹配，限定到该条件。未查全时说明查询阻塞。不要试建、替换模型或切换方案。

国际站用[原站点和工作空间](../setup/site-routing.md#用脚本核对并执行生产命令)核对部署目录、服务来源、试调和释放。训练方式为 LoRA 也可能只返回 MU 模板，先核实方案与费用。

模型面部署命令使用已核实属于原空间的 `profile`、API Key 和端点。仅修改本地空间变量无法切换身份，训练参数查询的 `--workspace-id` 不适用于下面的模型面命令。若另选量化产物，先核对它与原版本的对应回执。[认证范围](../setup/authentication.md)

`page` 从 1 开始。先在 `custom` 找与发布回执完全相同的 `model_name`，读取该行的 `base_model`、`supported_plans` 或 `plans[].plan`。仅查询基模自身能力或报价时使用 `base`。逐页累计不同的 `model_name`，并记下每页的请求号。有的页实际返回数小于 `page_size`，后面仍有其他模型。累计数达到 `total` 才能确认全目录未命中；没有总数时继续到空页。遇到重复页或提前空页且累计数仍小于总数，保留未核完的数量和页码。未命中先核对空间、端点及发布状态。[可部署模型目录与分页字段](https://help.aliyun.com/zh/model-studio/get-deployment-api)

```bash
bl deploy models --config "$profile" --source custom --page "$page" --page-size 100 --output json
```

```bash
bl deploy models --config "$profile" --source base --page "$page" --page-size 100 --output json
```

微调部署只用目标产物目录中与选定方案匹配的模板。报价、配额和购买权限各自核对，目录中出现方案只证明目录声明支持。

对于已确认走文本入口的产物，只想试跑少量请求时，先看已发布产物能否[按调用量使用共享 LoRA](lora.md)。需要按时段独占时，核对[MU 规格和单元数](mu.md)。要求按双向峰值包月则核对[DTU 专用目录](dtu.md)，普通目录的结果不足以判断 DTU 的可购性。多种方式均符合时，按用户给出的负载[比较费用](costs.md)，沿用已确认的预算和保留窗口。

## 首选部署受阻后怎么办

已有创建记录时，先[核对原请求与原服务](#创建后核对原服务)。已有 ModelCode 就接续该服务；受理情况不明时继续对账。模板不匹配按[上节](#查精确产物和模板)停止。用户明确要求比较替代方案，或已授权特定备选且原请求确认被拒、没有匹配服务时，保留客户的模型、地域、付费方式、预算及硬性要求，判断还有哪条路可走。

- **有可行替代。** 例如共享 LoRA 缺货，而同一产物有后付 MU 模板。查原空间可复用的服务，核对模板、容量、保留时长和整窗报价。已有授权覆盖这次 MU 试用时，按[MU 预演与提交](mu.md#核对规格容量并预演)接续；只问建议就交付方案。若需改变付费方式、费用上限或地域，只确认这项变化。
- **没有满足原约束的方案。** 逐项说明实际阻塞。例如共享 LoRA 收到库存拒绝、该产物没有可用的后付 MU 模板、DTU 需要预付。目录尚未查全时标出待核项。能在用户侧处理的权限问题给出管理员要补的授权；其余需要平台核实的问题，或客户明确要求人工支持时，直接[准备工单](support.md#准备工单)。已有单号就补原单。

## 查找可复用服务

只有创建回执或匹配列表行返回了 `deployed_model`，才执行 `bl deploy get --deployed-model`。只持有展示名、源 `model_name` 或原请求号时，从第一页查部署列表；每页核对来源和方案，按返回的 `total` 翻页。无总数时查到不足一页或空页。若用了 `--status`，它只筛当前页；以服务端总数或未筛前的行数判断还有没有下一页。

```bash
bl deploy list --config "$profile" --page "$page" --page-size 100 --output json
```

```bash
bl deploy get --config "$profile" --deployed-model "$deployed_model" --output json
```

核对详情中的 `model_name` 是否等于**选定训练产物的实际模型 ID**，以及 `plan`、`status`、计费方式和所需规格。MU 对照 `model_unit_spec`、模板、`capacity` 与 `ready_capacity`；DTU 对照该订单的模板和详情中实际生效的输入、输出 TPM。统一与分离角色、DTU 变配和换模中的详情按[已受理操作的验收](lifecycle.md#已受理的操作怎样验收)核对。字段不足时交付待核项。同模型第一页是共享 LoRA、第二页有符合要求的 MU9，就复用第二页的 ModelCode。只有正在部署的匹配服务时，继续查询原标识。展示名相同、容量未就绪或使用另一个 checkpoint 的服务不可当作已匹配。

## 提交前交付

从训练或上个 Agent 接续时，按[跨阶段交接](../../SKILL.md#换阶段或换-agent-时交给谁交什么)核对源任务、发布模型与用户批准出处。训练批准只覆盖训练；收到部署回执先据此查原服务。新增收费服务须有能追溯到用户、且覆盖本次配置与费用的部署授权。

确认原空间、源任务、实际模型 ID 和已选 checkpoint（如适用）。列出可复用的服务或新建理由、部署方式和参数、负载与保留窗口、费率及[预算结论](costs.md)、预演结果、待核项和本轮授权。用户只要求准备参数、比较或估价时，在这里交付。

对需要新建的文本模型[共享 LoRA](lora.md)或[后付费 MU](mu.md)，只有已确认需要的配置、金额和窗口都在原授权内，才将同一条预演命令的 `--dry-run` 换成 `--yes` 提交一次。记录响应的 `output.deployed_model`（或实际响应的同名字段）、请求 ID、时间和原始状态，按下节核对。DTU 按[专用方案的 CLI 支持范围](dtu.md)交付。

## 创建后核对原服务

超时、响应丢失或仅有请求 ID 时，在原空间按来源、展示名、方案和提交时段逐页对账，对候选用[部署详情命令](#查找可复用服务)核实。仅一个候选且字段一致时接续该服务。暂未查到或有多个无法区分的候选时，报告受理待核，保存原请求时间及 ID 供后续核查。等待对账期间不重提。新建服务无幂等重放保证。

明确返回 `StockLimit` 且没有 `deployed_model` 时，同样从列表按原展示名、源模型、方案和提交时段逐页核对。全页匹配数为 0 就以原拒绝请求号和各页请求号结束本次服务对账，详情查询次数为 0。历史材料若曾拿展示名或源模型查到 404，跳过这两条命令。

## 检查就绪并试用

回查同一 ModelCode 至 `RUNNING`，对有容量的方案另查生效容量。没有返回目标服务身份及状态的回执也要按待核处理。等待状态查原服务；失败时保留错误码、原因和请求 ID，先核对空间权限、模型支持、模板与配额，再按原目标重做预演。试用百炼调优后的模型时，先核对源基模，按[该基模的 DashScope 原生调用格式](lora.md#为一次推理设置参数)向服务所在业务空间发送原题。下例适用于已确认支持 OpenAI 兼容协议的文本服务。需要试用且授权已覆盖一次文本调用时，从该服务端点运行：

```bash
bl text chat --config "$profile" --model "$deployed_model" \
  --message '请只回复数字 2。' --max-tokens 16 --output json
```

刚就绪的后付 MU 首题若返回 HTTP 500 `BalanceError`，且详情为 `There are no suitable services.`，先保存原请求号，回查同一空间的 ModelCode、源模型、`RUNNING` 和各角色的生效容量。核实原生接口与输入后，若首题尚无有效回答且已有试调授权，可稍后用同一服务、同一题和原参数复验一次。成功后把这次回答计入首题，只补剩余题；再次遇到同样错误则保留两个请求号、时间和状态，暂停批量推理，请平台核查该服务的路由。若错误详情明确提到 `in forward clusters`，按[共享服务的转发错误](lora.md#为一次推理设置参数)核实。 [部署详情字段](https://help.aliyun.com/zh/model-studio/get-deployment-api)

若要验证视觉理解，使用该版本支持的图文输入和带已知答案的测试图片；仅发文字只能确认文本对话。核对是否收到来自目标服务的助手回答，记录请求 ID、脱敏结果和可见用量。试用失败时交付错误与服务查询结果。用户约定吞吐或时延指标时，一次冒烟调用只证明可调用；在负载和测试费用获准后，按约定并发、输入输出长度和样例实测吞吐或时延。 [部署状态](https://help.aliyun.com/zh/model-studio/get-deployment-api) · [文本对话](https://help.aliyun.com/zh/model-studio/cli/text-chat)

核对生成的图片、视频或语音时，转到[媒体试用与中断接续](media.md)。

## 试用已部署的决策模型

专篇列出的 `decision-model-preview-2026-09-24` 微调产物使用 MU5 × 1。用训练原回执的 `finetuned_output` 核对源模型，在原空间确认部署规格、费用和就绪回执。当前说明尚未验证用文本创建命令部署该专用模型；缺少就绪证据时交付原产物 ID、所需规格和待核的部署步骤。只问部署条件时到此结束。[决策模型部署及调用](https://docs.bailian.console.aliyun.com/zh/model-studio/decision-model-tuning-guide)

已确认部署就绪且获准试用时，将 `decision_example` 设为一条独立 JSON 样本，包含 `state` 和与训练一致的 `questions`。沿用原空间与地域，显式传入部署所对应的 `finetuned_output`。将 `decision_origin` 设为该空间确认的推理源站（协议与域名）。使用标准公网空间入口时，源站为 `https://${workspace_id}.${region}.maas.aliyuncs.com`。专用环境从该空间的推理配置获取源站。CLI 的 `--base-url`、`DASHSCOPE_BASE_URL` 或 profile 的 `base_url` 优先于按空间拼接域名，复用管理 profile 时也要显式传入推理源站。先在本地检查请求。 [决策模型 CLI](https://help.aliyun.com/zh/model-studio/cli/decision)

```bash
bl decision --config "$profile" --base-url "$decision_origin" --workspace-id "$workspace_id" --region "$region" \
  --model "$finetuned_output" --request-file "$decision_example" --dry-run --output json
```

核对预演返回的 `endpoint` 为该源站的 `/compatible-mode/v1/systemone`，检查目标模型、问题 ID 和选项，并确认请求中已移除训练标签。已获准的一次试用移除 `--dry-run`，按原问题 ID 从 `answers` 核对类型、结果和该类型的概率字段，保留请求 ID。文本对话成功不能证明决策接口可用。

## 交接或释放

向[评测](../evaluation/overview.md)交付已试通的 ModelCode、源任务、checkpoint、模型 ID、空间及保留窗口。按原 ModelCode 给出复查命令、就绪状态、观测时间和已取得的试调用结果。报告仍在计费或已释放的资源，已知费用注明报价或账单依据。用户询问停费、取消续费或删除时，按[已有服务的状态、费用与处置](lifecycle.md)区分共享按量、后付费 MU 和预付订阅，分别核对服务及订单结果。

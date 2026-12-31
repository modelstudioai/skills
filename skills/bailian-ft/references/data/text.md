# 准备文本生成、视觉理解和决策微调数据

先看模型要学的输出。标准答复用 SFT，同一问题的两个候选答复有明确优劣时用 DPO，只有领域原文时用 CPT。看图或看视频后**回答文字**属于视觉理解 SFT；输出封闭选项、布尔值或等级时，还要区分普通对话模型与专用决策模型。已有目标模型和训练方式时，沿用原约定。常规文本调优可用 `bl finetune capability --config "$profile" --base-model "$base_model" --output json` 查询目标组合。[模型与训练方式](https://help.aliyun.com/zh/model-studio/model-training-overview)

## 文本 SFT

从实际任务收集输入、必要上下文和期望答复。把标注者看得到、模型上线后也能取得的信息放进输入，检查每一轮答复是否正确。去掉重复会话和过时答案；同一对话始终留在同一数据划分。普通问答、多轮、思考与工具调用可以按目标模型支持的格式逐行组织。上传规则建议文本 SFT 准备上千条高质量样本；实际能否开训还取决于[有效条数及批大小](overview.md#检查开训条件)。[文本 SFT 格式](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)

以下是合成示例，每个代码块的一行都是一条 JSONL 记录。普通 SFT 使用 `--schema chatml`，可选的 `system` 放开头，`user` 给出任务，`assistant` 给出标注答案。

```jsonl
{"messages":[{"role":"user","content":"验收记录：计划测 6 项，已测 4 项。还剩几项？"},{"role":"assistant","content":"还剩 2 项。"}]}
```

将该行保存为 UTF-8 的 `train.jsonl`，运行 `bl dataset validate --file train.jsonl --schema chatml --full-validate --output json`。其他文本文件换成实际路径及下文对应的 schema。按回执的 `line`、`path` 修正原行，再验证整份文件。

- **思考样本**。仅在训练目标需要且模型支持时使用。将有依据的推导和最终答复写在最后一条 assistant 的 `content` 中，例如 `"<think>\n6 减 4 等于 2。\n</think>\n\n还剩 2 项。"`。保留 JSON 字符串中的换行转义。中间轮次保留正常答复。
- **工具调用样本**。选有完整调用记录的任务，核对工具定义、参数、真实工具结果与最终答复。记录顶层 `tools`，调用名对应 `function.name`，`arguments` 是可解析的 JSON **字符串**，工具结果的 `tool_call_id` 对应本轮调用的 `id`。同一任务里换了 ID 时两边一起改。官方将工具调用格式列在千问 3.5 及以后支持此格式的模型下。[工具调用与思考格式](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)

```jsonl
{"tools":[{"type":"function","function":{"name":"stock","description":"查询库存件数","parameters":{"type":"object","properties":{"sku":{"type":"string"}},"required":["sku"]}}}],"messages":[{"role":"user","content":[{"text":"货号 A 有几件？"}]},{"role":"assistant","content":[{"text":"我来查库存。"}],"tool_calls":[{"id":"call1","type":"function","function":{"name":"stock","arguments":"{\"sku\":\"A\"}"}}]},{"role":"tool","tool_call_id":"call1","content":[{"text":"4"}]},{"role":"assistant","content":[{"text":"货号 A 有 4 件。"}]}]}
```

通过 Files 上传这类千问 3.5 工具调用数据时，先确认模型使用的导入格式。若按视觉理解格式导入，把训练与验证各自的原始 JSONL 封装为一个 ZIP，成员名为根目录的 `data.jsonl`。即使所有消息都只含文本，也要保留原工具定义、调用和返回。核对解压后的文件摘要与原分片一致，并核验每个文件的服务端有效导入行数。若上传过相同内容且行数齐全，沿用原文件 ID。裸 JSONL 本地校验通过、云端却扫描零行时，先核对导入方式与包结构。[官方打包规则](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)

核验工具监督时，分别统计训练、验证分片中含调用的会话数、纯文本会话数，以及调用轮缺少 `content` 的次数。官方样例在调用轮同时保留正文和 `tool_calls`。若原记录只有调用，保留原件，记录这个差异。沿原任务比较文件导入行数和训练预处理过滤后的行数。若过滤数与含调用的会话数相同，且错误记录只剩 `role=assistant, content=null`，应报告训练数据被过滤、调用监督待核。没有原行标识时，只能核对两组数量。可取得训练目标时，检查调用名和参数是否落入有损失权重的位置，并记录实际覆盖了哪些样本。仅看到提示模板中的工具说明或训练成功时，仍需保留这一待验项。沿用原文件和任务回执，避免为核验重复上传、训练或补写原对话。 [工具调用样例与字段说明](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)

例如 `TOOL_CALL_ID_UNMATCHED` 表示返回记录关联不到对应调用。按原始工具轨迹还原该次调用的 ID，再核对返回值确实支持最后的答复。

### Swift 工具调用格式转换

看到 `INVALID_ROLE`，先按回执的行号和 `messages[i].role` 对照原文。若命中 `tool_call` 或 `tool_response`，这是 Swift Agent 数据与百炼 ChatML 的写法差异。百炼支持工具调用 SFT。模型是否支持、文件是否被接收、调用是否参与训练要分别核实。其他非法角色按原始记录排查，不要批量改名。

| 原始消息 | 百炼工具调用格式 |
| --- | --- |
| `tool_call` 的正文含 `name` 和 `arguments` | `assistant.tool_calls[]`，每次调用有独立的 `id`，`function.arguments` 为 JSON 字符串 |
| 紧随的 `tool_response` | `role: "tool"`，用 `tool_call_id` 关联该次调用，结果原文放入 `content` 文本项 |
| 已有 `assistant.tool_calls` 和 `role: "tool"` | 直接检查原始调用和 ID 对应关系，按目标入口校验，跳过转换 |

**只问原因时**，说明命中的具体字段、所需配对和修法，保留原文件。用户要求迁移时，打开 [Swift SFT 转换和等效性验证](swift-sft-conversion.md)，用[转换脚本](../../scripts/convert_agent_sft.py)生成独立包，再用[对照脚本](../../scripts/verify_agent_sft_conversion.py)检查监督范围。训练、验证分开转换。已有权重、并行调用或未提供原始配置时，先按指南确定能交付到哪一级。

## 文本 DPO 与 CPT

**DPO** 从同一输入的两个可比答复开始。标注者用同一标准选出较好的答复，记录差别（如事实错误或未遵守输出格式）。两份答案相同或偏好无法确定的样本先留出复核。`messages` 最后一条为 user，`chosen` 和 `rejected` 是分别含 assistant 角色和内容的对象。可包含支持模型的思考格式。图像、视频和工具调用不在 DPO 格式内。官方建议至少上百组。用 `--schema dpo`；回执出现 `DPO_LAST_MSG_NOT_USER` 时，把对应问题留在共同上下文末尾，将该问题的两个候选答复移到各自字段。[训练元素支持矩阵](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)

例如下面是一条合成的 DPO 样本。将这一行保存为 UTF-8 的 `pair.jsonl`，设置 `path=./pair.jsonl`、`schema=dpo`，即可按[全量校验命令](files.md#全量校验并上传)验证。若收到 `MESSAGE_NOT_OBJECT`，按回执的 `line` 和 `path` 找到 `chosen` 或 `rejected`，把裸字符串或数组改成示例中的单个消息对象。两份答案是否表达真实偏好，还需按业务核对。

```jsonl
{"messages":[{"role":"user","content":"一小时有多少分钟？"}],"chosen":{"role":"assistant","content":"60 分钟。"},"rejected":{"role":"assistant","content":"24 分钟。"}}
```

从带分数的偏好标注构造样本时，对同一问题的两个回答按约定评分维度确定优劣，剔除平局与空答。检查同一问题是否跨分区，再分别全量校验训练、验证和评测文件。

**CPT** 收集有使用权限的领域文档，核对来源和版本，去掉模板页眉、重复段落、失真的 OCR 文本及无关内容。按连续语义切段，保留术语与上下文。每行是带非空 `text` 字符串的对象，无需标注问题或答案。按目标模型的分词方式统计 Token；上传规则建议至少 5,000 万 Token，这是备料建议。用 `--schema cpt`；`EMPTY_TEXT` 表示清洗后只剩空白，回查原段或剔除该行并更新条数。文本 DPO 和 CPT 的地域可用性应按目标空间核实，当前上传规则将二者列在北京地域。[CPT 数据要求](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)

```jsonl
{"text":"采样泵停机后，先记录停机时间与流量计读数，再由值班人员登记本次采样时长。"}
```

## 视觉理解 SFT

组包前先核对清单的内容字段和精确基模。北京 SFT 的 `image` 和 `video` 分别有训练准入条件。`qwen3-vl-4b-instruct` 可以准备图片问答；官方矩阵将视频输入列为千问 3.5 及以上多模态模型。`video` 写成 MP4 文件名或有序 JPG 帧列表，都按视频核对。当前组合超出公开范围时，先查原空间是否有明确覆盖该模型及视频训练的专项回执。缺少回执就停在上传前，保留原数据和模型选择。若原任务已经受理，按原任务 ID 查状态、日志和计量。[北京训练方式与元素支持矩阵](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)

在支持视频训练的模型上，同一份 ChatML 清单的 `messages[].content[].video` 应统一为文件路径字符串，或统一为按时间排序的帧列表。逐题校验可分别接受这两种写法，后端将整份清单转为 Arrow 表时，同一列混用字符串和列表会失败。组包前分别遍历完整训练、验证清单，报告两种类型的数量和首个冲突行。需要统一时保留题号、金标、关键帧和逆序对照，按原业务确认后的表示重建。已受理任务沿用原 ID 查证。[Arrow 对 JSON 数组的类型推断](https://arrow.apache.org/docs/python/json.html#automatic-type-inference)

采集能支持答案的画面及问题，让标注者只凭样本画面作答。涉及动作顺序的标注要检查起止时间、抽帧顺序和关键画面；同一段原视频拆出的片段放在同一数据划分。使用 `--schema chatml`。ZIP 根目录放 `data.jsonl`。媒体可以平铺，也可以保留在子目录。填写清单时去掉目录前缀，只取全包唯一的文件名。例如 ZIP 条目为 `frames/panel.png`，下例 `image` 的值仍是字符串 `panel.png`。如果两个目录下都有同名文件，先重命名并更新引用。[视觉理解 SFT 格式与打包规则](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules)

```jsonl
{"messages":[{"role":"user","content":[{"image":"panel.png"},{"text":"面板上显示的是哪个字母？"}]},{"role":"assistant","content":[{"text":"A"}]}]}
```

| 输入 | 准备和检查 |
| --- | --- |
| 图片 | 训练规则要求单图宽、高各不超过 1,024 px，大小不超过 10 MB，支持 BMP、JPEG/JPG、PNG、TIF/TIFF 和 WebP。检查源图实际宽高、字节和可读性，调整尺寸后重新确认答案仍可辨认。清单里的 `resized_width`、`resized_height` 用于指定缩放目标。 |
| 视频文件 | 在支持视频理解训练的千问 3.5 及以后多模态模型上，用 `{"video":"run.mp4","fps":2,"video_start":0,"video_end":4}` 替换上述图片项，同时改写问题与答案。`fps` 控制抽帧率，起止时间用秒。解码确认片段覆盖标注的事件。 |
| 已抽取的帧 | 用 `{"video":["f1.jpg","f2.jpg","f3.jpg","f4.jpg"],"sample_fps":2}` 表示按时间排列的帧序列。文件模式用 `fps`，帧列表用 `sample_fps`，均在 0.1–10 范围，可省略，默认 2。两种模式都需复核目标模型的帧数、时长和输入上限。 |

`bl dataset validate --file "$path" --schema chatml --full-validate --output json` 能检查消息、内容项和采样率。报 `INVALID_VIDEO_FPS` 时按素材的实际抽帧率修正；出现 `VIDEO_PARAM_MODE_MISMATCH` 时按输入模式调整字段。**即使得到 valid=true，也要核对媒体是否存在**。该 CLI 的 ZIP 引用检查未遍历 `messages[].content[]` 中的 `image`、`video`。用 ZIP 条目逐一核对整份清单的图片、视频和每一帧，再检查媒体可解码、时序和图文对应。视觉理解 ZIP 走 `chatml` 的[大小预检](files.md#单文件上限与存储配额)。[视频输入规格](https://help.aliyun.com/zh/model-studio/vision)

## 决策模型

若业务要求人工确认源类别到目标标签的映射，先在本地列出完整映射、有分歧的类别和版本，交给指定的人确认。确认前可检查分组、交叉样本和 JSONL 结构；带有草拟标签的分片保留在本地。确认后以同一版本计算硬标签，核对问题 ID、样本数和跨集重复，再上传。已有对该版本的确认回执时直接沿用；内容哈希和原空间均一致的文件可复用原 Files ID。CLI 的格式检查只能核对字段和取值，业务归类以确认的映射为准。

专用决策模型处理固定答案集合。先定问题 ID、问题说明和选项定义，再用同一口径标注训练、验证和线上输入。收集边界样本，如相邻等级容易混淆的情形，复核标签分歧。每条 JSONL 的 `state.content` 是待判断的文本，`questions` 按问题 ID 存放定义及必填的硬标签 `label`。下例一份记录同时标注三类问题。[决策模型微调指南](https://help.aliyun.com/zh/model-studio/decision-model-tuning-guide)

```jsonl
{"state":{"content":"样品已到仓，包装完好，尚未验收。"},"questions":{"stage":{"type":"choice","instructions":"判断当前环节","criteria":{"waiting":"已到仓待验收","done":"已验收"},"label":"waiting","target":{"waiting":0.95,"done":0.05}},"damaged":{"type":"noul","instructions":"包装是否破损？","label":false},"severity":{"type":"score","instructions":"按包装受损程度评分","criteria":["完好","轻微破损","严重破损"],"label":0}}}
```

- `choice` 的标签用选项键；`noul` 用 JSON 布尔值；`score` 将档位含义由低到高排列，用从 0 开始的整数下标。
- 有可信的软标签才提供 `target`。键应覆盖该题全部选项，判断题使用字符串键 `"true"`、`"false"`，评分使用各下标的字符串。每项概率在 0–1 之间，合计为 1。报 `DECISION_INVALID_TARGET_KEYS` 时按同一问题定义补对齐；报 `DECISION_TARGET_SUM_NOT_ONE` 时回查原始标注分布，切勿凭空补概率。
- 本地运行 `bl dataset validate --file "$path" --schema decision --full-validate --output json`，按 `line` 和 `path` 定位具体问题。需要上传时沿用[单文件校验和授权上传](files.md#全量校验并上传)。训练文件回执只能证明该文件已受理；将其交给决策模型前，还须核对该模型的专属微调资格及创建入口。
- 准备开训时按决策模型的专属数据门槛核对。分别上传训练集和验证集时，两份有效样本数都要至少达到 `batch_size`；只上传训练集时，至少要有 `10 × batch_size` 条。例如批大小为 8，单独上传训练集要有 80 条。[决策模型训练与验证数据要求](https://help.aliyun.com/zh/model-studio/decision-model-tuning-guide)

## 强化学习与在线蒸馏

用户已有 Reward 函数或点名 RL、OPD 时，先核对 `messages` 与 `rollout_extra` 的约定。每行放用户 prompt（可有 system）；模型在 rollout 阶段生成回答。数学任务可用下例把参考值提供给评分函数。代码任务按评分函数的合同给测试用例；工具任务给出可核实的成功条件。准备训练和可选验证两份独立 JSONL，固定字段后用一个正确答案、一个错误答案检验评分规则。纯教师蒸馏仅透传 `rollout_extra`，教师模型在训练配置中指定。[强化学习数据格式](https://help.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules) · [OPD 数据准备](https://help.aliyun.com/zh/model-studio/opd-training-overview)

```jsonl
{"messages":[{"role":"user","content":"7 减去 3 等于多少？只输出整数。"}],"rollout_extra":{"solution":"4"}}
```

用 `bl dataset validate --help` 核对本机提供的校验类型。只提供 ChatML 校验时，另用已知样例验证评分函数能读取 `rollout_extra`。交付题目、参考数据、实际条数与[步数核对结果](overview.md#检查开训条件)。需要准备训练时，从 [RL](../training/methods/rl.md) 或 [OPD](../training/methods/opd.md) 指南核对专用命令及所需参数。[百炼微调 CLI](https://help.aliyun.com/zh/model-studio/cli/finetune)

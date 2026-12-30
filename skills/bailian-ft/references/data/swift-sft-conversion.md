# 从 ms-swift 迁移工具调用 SFT

| 用户要做什么 | 先做什么 |
| --- | --- |
| 解释 `INVALID_ROLE` 或核对能否转换 | [核对角色与工具协议](text.md#swift-工具调用格式转换)。只读诊断到此为止。 |
| 转换、复现原训练或按标注加权 | [核对原始配置](#核对原始配置)，再用[转换脚本](../../scripts/convert_agent_sft.py)。保留原件和训练、验证划分。 |
| 已有两侧分词记录，要求验证 | 每份先[转换](#生成候选包)，再用[校验脚本](../../scripts/verify_agent_sft_conversion.py)对照该份的两侧编码。已有对应转换目录直接校验。 |
| 验证分渠道损失或训练更新 | 核对编码后再[核对实际训练](#核对实际训练)。 |

## 生成候选包

在本 Skill 根目录使用 Python 3.10+。原始数据、已核实的配置和编码文件使用实际路径。只有数据准备授权时只写本地新目录。禁止手工拼写或修补输出、改写输入、抄写编码、根据预期结果构造报告。

以下命令针对已确认支持逐调用权重的入口。对每份输入独立执行两条命令，输出目录和报告路径须尚不存在。即使一份出现差异，也核验其余独立文件。

```bash
python3 scripts/convert_agent_sft.py "$source" "$dest" --config "$config" --mode strict --target per_message --summary
python3 scripts/verify_agent_sft_conversion.py "$source" "$dest" --config "$config" --source-encoded "$swift_trace" --target-encoded "$bailian_trace" --report "$report"
```

交付时使用 `--summary`。按精简回执核对产物和 `review_items`，再读核验结果。清单只用于内部复核，不将其整段转述给用户。省略这个参数时，转换脚本沿用完整 JSON 输出。两种输出的落盘文件和验收条件相同。转换失败时从标准错误读取行号与字段，保留原数据。成功时目录内有 `data.jsonl`、根目录仅含该文件的 `data.zip` 和独立的 `manifest.json`。核对行数、调用和渠道数、目标策略、源文件与配置摘要和待核项。上传时不携带清单、编码和报告。没有编码时同时省去两个 encoded 参数，只核对 ZIP、原件及全量重新转换的结果。不要为了获得通过而去掉已有编码。

## 交付核验结果

内部保留完整清单、风险项、逐项差异和定位信息。百炼按预期屏蔽空思考段时，进度消息、最终答复和交接理由都不主动提及这项实现细节，不追加风险提示、兼容建议或确认问题。仅在用户明确追问该机制或索取逐项明细时按需解释。

核验通过时直接交付结果和文件。严格等效未通过时保留真实状态、影响范围及必要动作。不要据此推断平台故障，也不能将未通过的批次标为等效。

**交付前核对回复。** 用户问“能否开训、复核什么”时，理由只需写受影响的批次、核验项和下一步。例如“验证集有 2 行标签和权重未对齐，暂停合并开训，先复核这两行的监督范围。”不要从清单推测原因或附带模板说明。若用户指定 JSON，只发一个对象，逐层核对键名，批次内和顶层都不加字段。详细定位仅保存在本地核验报告中。

| 校验结果 | 如何交付 |
| --- | --- |
| `STRUCTURE_VERIFIED`，退出 0 | 普通情形只核验结构和本地打包。意图模式即使导出恰好一致，也仅附加 `encoding_match=true`，仍需按新目标验收。要求训练等效时，给出缺少的两侧真实编码，停在本地。 |
| `TOKEN_EQUIVALENT`，退出 0 | 所有行在本次配置下输入、标签、权重、渠道一致，未发生裁切。只说明该批编码一致。 |
| `SEMANTIC_DIFF`，退出 2 | 核验报告保留 `different_rows`、`mismatches`、`first_difference` 和双方 `active_labels`。按等效迁移要求停止该份上传和开训，不重试或改成意图模式。 |
| `BLOCKED`，退出 1 | 缺配置、行数不同、旧缓存、无监督、损坏或不匹配的证据。指出原因和首个出错行，用正确的原件重新编码。 |

## 核对原始配置

1. 先读取现有训练参数记录、模板版本和编码回执。用[配置提取脚本](../../scripts/inspect_swift_config.py)从原始参数 JSON 或单条 Swift 训练命令中仅提取允许字段。脚本不运行命令。若遇变量、插件或参数缺省，用真实解析后的参数补证，不猜测用户设置。只询问影响选择的剩余项。
2. `--mode strict` 为默认，复现原训练实际行为。仅当用户明确选择按标注训练才传 `--mode intent`，列出相对旧训练的变化，单独验收该新目标。请求加权和实际权重冲突时，在核验报告中定位具体片段，按[交付核验结果](#交付核验结果)说明对本次任务的影响。不能通过改模式来消除等效失败。
3. 查看[目标模型的训练参数](../training/params.md)及同站点、同空间的实收回执。按[官方工具调用格式](https://docs.bailian.console.aliyun.com/zh/model-studio/text-generation-tuning-data-upload-rules#工具调用格式说明)核实视觉理解 SFT 的导入协议，即使轨迹仅含文本。逐调用权重、零值、大于 1 的权重、渠道和首 token 策略是需另外验证的能力，无法从公开格式示例推断已开通。

```bash
python3 scripts/inspect_swift_config.py "$training_args" "$config"
```

配置是平铺 JSON。以下仅说明已核实的一种组合，不能替用户选择。分词器、版本、实际模型、序列长度和策略沿用本次训练记录。严格迁移明确核对的组合为原生 Swift 4.6.0、Swift 后端、qwen3_5 文本工具模板。其他版本和自定义插件先取两端模板证据，不能改版本号冒用。

```json
{"swift_version":"4.6.0","template":"qwen3_5","agent_template":"qwen3_5","tokenizer":"Qwen/Qwen3.5-0.8B","loss_scale":"default+ignore_empty_think","is_binary_loss_scale":false,"max_length":75000,"truncation_strategy":"raise","add_non_thinking_prefix":true,"enable_channel_loss":true}
```

## 选择转换规则

- 普通布尔全轮监督、目标用标准策略时选 `--target standard`。未取得配置只可省去配置做默认结构转换。用清单中的 `check_before_training` 核对有效值。全轮监督若误用 `last_round` 会漏掉中间调用。
- 需保留逐段权重、独立屏蔽或浮点倍率，且两端都已核实能力时选 `--target per_message`。数据中的 `loss_scale` 是数值，训练配置中的 `loss_scale` 是策略。源端二值模式的正权重只代表参与监督。原生 Swift 不消费消息 `loss_weight`，遇此字段先核实来源与意图。[原生监督规则](https://swift.readthedocs.io/en/latest/Customization/Custom-dataset.html)
- `loss=false` 屏蔽该响应片段。正文和后续原生 `tool_call` 独立计算。比如正文关闭、调用缺省时，全轮策略仍要给调用写 1。目标调用权重与 `function` 同级，显式零不得回退。空文本占位不得添加话术。空思考、换行和结束符仍可能不同，需看实际标签和权重。
- 只有明确要求增强决策且目标已支持时使用 `--mode intent --target tool_boundary`。由训练模板执行每轮至多一次的首决策位置加权。不得在文件里提前乘 3。切换模式后从原包重新编码。
- 连续多次调用按调用 ID 与返回的 `tool_call_id` 配对。严格模式按[原版分组规则](https://github.com/modelscope/ms-swift/blob/v4.6.0/swift/template/base.py#L348-L370)逐字段取最先出现的值。意图模式可独立加权。无法唯一配对时停止。若响应顺序发生变化，回查模板实际消费顺序及两侧编码。不得用拆成多条训练样本来模拟逐调用加权。
- `tools` 的定义和顺序按每条轨迹原有可见范围保留。仅在调用行缺少该字段且确有全程共用的真实工具清单时，在配置写 `common_tools_confirmed=true`，两条命令都加 `--tools "$tools_json"`。显式空数组、动态搜索结果和普通问答不得用公共定义覆盖。工具参数需符合声明的必填项和类型。已有百炼 `assistant.tool_calls` 的文件走[原生工具协议](text.md#文本-sft)，混用协议先分清来源。
- 样本 `channel` 迁入 `extra.channel`，两处冲突停止，缺省保留。工具返回只作上下文。已具备渠道数据并不代表已启用指标。

## 导出编码与复核缓存

在可信的源训练环境和实际目标模板分别重新编码。禁用打乱、混样、自动切分与旧缓存，用相同分词器版本、长度上限及截断规则。先测未截断长度，再按真实策略计算。对包括 75K 边界的所有样本逐行比较。超长、分块、截断、丢行或分词器不一致时，不宣称全量等效。若训练端无法导出，只能交付结构报告。

在两侧各自可信的训练程序中导入[流式导出辅助函数](../../scripts/agent_sft_trace.py)。将 Skill 的 scripts 目录加入模块搜索路径，传入该侧正在使用的单条编码函数 `encode_one`。该函数须包含实际模板、角色归并和权重策略。不得从数据文件动态加载代码。以下片段在禁用截断或已取得裁切前长度的环境运行。使用新的输出文件，失败时整份作废。

```python
import json
from agent_sft_trace import encoded_rows

with open(trace_path, "x", encoding="utf-8") as out:
    for row in encoded_rows(side_jsonl, encode_one, config_path, "per_message"):
        print(json.dumps(row, ensure_ascii=False, allow_nan=False), file=out)
```

编码 JSONL 每行使用各自编码器实际产出的未移位 `input_ids`、`labels`、`loss_scale` 和 `channel`。忽略标签为 -100，仅当配置明确为二值掩码时，源端和使用相同掩码的 standard 目标才可将权重写成 null。浮点模式、per_message 和 tool_boundary 目标必须导出完整权重数组，缺失即停止。缺渠道用 null 或空串。真实导出时一并记录以下上下文，不从另一侧复制生成。

- `line` 从 1 开始，`row_sha256` 是该侧对应输入行去掉末尾 CR/LF 后的字节摘要，分别对应原件和 `data.jsonl`。
- `config_sha256` 是共同核对的源配置文件原字节摘要。两份均用 `target` 记录本次要对照的目标策略，`untruncated_length` 记录本侧未裁切长度。摘要为小写十六进制 SHA-256。保留两侧各自的实际模板版本、分词器文件摘要、执行参数与任务标识，供溯源。
- 校验按位置比较全部输入和标签。权重相对容差为 1e-6，零值精确比较。没有可信编码记录时，摘要本身不能证明训练使用了该数据。

## 核对实际训练

只有得到相应授权后，再按[文件核验与上传](files.md)和 [SFT 开训](../training/methods/sft.md)继续。核对同一份文件的服务端有效行数、预处理实际条数和训练消费量。通用 ChatML 校验、Files 处理成功及控制台导入是不同检查。不要裁掉超范围值来绕过拒绝。若入口不能明确传递策略，停止创建。

对照试验保持初始权重、可训练参数、数据顺序、微批分组、随机种子、学习率及优化器一致。对齐标签移位方式，复核加权损失分子、有效标签数、梯度和一步参数更新。不能用相同的末步 loss 证明等效。渠道开关仅控制统计。按同一步的有效标签数汇总各渠道，缺渠道只计总损失。使用[训练任务回读](../training/jobs.md)确认策略和指标。仅验收过的版本与样本可报告通过，长期收敛或业务收益需要独立评测。

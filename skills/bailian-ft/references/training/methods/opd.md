# OPD：用教师模型指导学生自己的生成过程

预发任务先核对[当前构建的 OPD 路由](../../setup/pre-release.md)。纯模型 OPD 训练 API 和准入检查分别使用模型端点与 Console 网关。

在线策略蒸馏（OPD）让学生自己采样，由可用的教师模型逐 Token 提供指导。用户指定 OPD、手上只有教师事先生成的答案时，先核对同一方案能否使用在线教师。若用户未指定方式，或已同意改用 SFT，可以将这些答案审核为 [SFT 示范](sft.md)。[OPD 蒸馏训练概述](https://help.aliyun.com/zh/model-studio/opd-training-overview)

1. **核对师生组合。** 记录原空间、地域以及教师和学生两个精确的百炼模型 ID。在官方师生组合表与目标空间中核对开通状态、词表对齐和资源要求，确认教师对目标任务更强。用户只给了模型大小时，先交付候选组合和还缺的模型或权限依据。[师生约束与超参数](https://help.aliyun.com/zh/model-studio/opd-training-config)
2. **选择蒸馏信号。** 纯蒸馏由平台生成和教师监督，无须自定义评分函数。还要优化任务得分时加入 Reward；任务需要工具或自定义多轮交互时准备自定义 Rollout。训练和验证都保留 `messages`，需要透传的任务字段按[OPD 数据](../../data/text.md#强化学习与在线蒸馏)编排。记录所选分支和组件版本。
3. **确认能产生更新并有预算。** 核对采样批大小、每题采样数、最大提示长度和总长度、学习率、轮数及保存策略。计数用独立训练问题数：一轮需 64 条凑一个批次，现有 12 条时还差 52 条，增加每题采样数不能增加独立问题。按师生组合核对合计容量、计费实例和时长；用下文的[费用算例](#核算这轮蒸馏费用)填[费用确认](../costs.md#按训练方式确定费用)。
4. **核对执行入口。** 纯模型 LoRA 蒸馏用[预检脚本的 OpenAPI 入口](opd-preflight.md#lora-蒸馏)。带自定义 Rollout 的 LoRA 蒸馏按 [Agentic OPD LoRA](agentic-opd-preview.md#agentic-opd-lora) 通过 Python SDK 执行，可带 Reward。仅有自定义 Reward、使用平台原生 Rollout 时保留需求并单独核实 SDK 请求，禁止改成全参。纯模型全参蒸馏先查看 `bl finetune opd run --help`。核实它能表达本次师生模型、训练与验证输入、后付费资源及 `--dry-run`，再按下节预演。命令不存在或所需参数缺失时，交付原方案、预算依据和具体缺项。若当前帮助只提供纯蒸馏参数，含组件的任务按下列官方 SDK 路径准备。[OPD 命令说明](https://help.aliyun.com/zh/model-studio/cli/finetune)

在北京控制台，蒸馏卡片提供开通和开发说明。纯模型蒸馏从下面的专用入口提交，需自定义组件时沿原分支核实。已有 OPD 任务时，直接按原任务 ID 查询，可跳过师生选型与开通检查。[蒸馏训练流程](https://help.aliyun.com/zh/model-studio/opd-training-overview)

**需要独立评分或自定义交互时。** 官方 SDK 的 `AgenticRL().run(...)` 用 `model` 传学生、`teacher_model` 传教师。保留原训练和验证数据、师生资源、超参及组件版本，把它们与注册、上传、训练和函数费用一并交付确认。

使用官方工具意图示例时，先[只读预演原始示例 ZIP](agentic-opd-preview.md)，核对包内 SDK 摘要、两份数据和脚本实际容量。此步在运行示例及配置业务凭证之前完成。

- **学生自行回答、另加任务 Reward。** 保留平台原生 Rollout，`functions` 传已测试的 `RewardFunctionComponent`。用一条正确和一条错误回答核实分数方向、权重与超时，复核训练题里的评分依据。[Model OPD 与 Reward 开发](https://help.aliyun.com/zh/model-studio/opd-model-development-guide.md)
- **需要工具或自定义多轮 Rollout。** 在 `functions` 中传 `RolloutFunctionComponent`；另有独立评分约定时一并传 `RewardFunctionComponent`。用代表性工具交互验证学生生成、工具返回与最终评分，记录函数入口及资源。正式 SDK 调用会注册函数、处理数据并提交计费任务；只做方案或只授权使用纯模型 CLI 时，交付可接续的 SDK 配置与待授权动作。[Agentic OPD 开发](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide.md) · [SDK 提交配置](https://help.aliyun.com/zh/model-studio/opd-training-config)

**自建学生推理客户端时保留原端点的回执。** 从每次 Rollout 的 `model_resource` 获取模型、地址和凭证。对固定推理地址发送 POST 时关闭自动重定向（Requests 的 `allow_redirects=False`），按本次响应的 HTTP 状态核验成功。3xx 或 4xx 出现时记录状态、异常类型和原响应中可核实的请求号及来源。原响应缺少请求号时写明缺失。日志和回执只保留这些字段，省略原始响应体、完整 URL 和凭证。用不含业务凭证的本地端点模拟错误响应和跳转，核对跳转目标收到的请求数为零。[Agentic OPD 组件](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide) · [Requests 重定向说明](https://requests.readthedocs.io/en/latest/user/quickstart/#redirection-and-history)

**先验送出的 SDK 请求。** 先用本机 `bl finetune opd run --help` 核对能否传入所需组件，并核对训练运行时的 DashScope SDK 版本。带教师和组件的方案可以在独立 Python 环境核对官方 `dashscope==2.1.1`，保留 CLI 原环境。在无业务凭证的本地录制中运行本次正式脚本，把网络请求接到本地替身，检查最终请求同时含选定的训练类型（全参 `pg_opd`，LoRA `pg_opd_lora`）、学生 `model`、`teacher_model`、原训练及验证 Files ID、选定的 `rollout` 或 `rewards` 和资源。正式 SDK 会给任务名追加后缀，创建回执不明时按原前缀、空间、时间和 Files 对账。[官方 Python SDK 2.1.1](https://pypi.org/project/dashscope/2.1.1/) · [OPD 参数](https://help.aliyun.com/zh/model-studio/opd-training-config)

组件运行在独立的云端 Python 环境。检查两项实际输入：SDK 最终打入 ZIP 的启动模块，以及 `requirements.txt` 传给函数层的依赖集合。在只安装这组依赖的干净环境导入启动模块并运行代表性组件用例。如果启动脚本引用 `dashscope.applications.finetune.reinforcement.component.server.server`，而环境缺这个模块，将已核版本 `dashscope==2.1.1` 写入对应组件依赖并重新验证打包结果。分别记录训练与函数的费用；已受理的组件或任务按原 ID 接续。[Agentic OPD 开发](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide.md)

**复用已登记组件时，从原空间按原训练任务 ID 查询完整详情。** 按 `rollout_id`、`reward_id` 匹配各自配置，从当前 SDK 和提交接口确认可写字段，再从原任务详情逐项取值。若本次请求漏掉其中一项，仍要保留并报告原值。逐项核对组件所需的 `layer_code`、超时、CPU、内存、并发与容量、容量上下限、扩缩容阈值及 Reward 权重。保留字段是否存在的差异，原来缺省的字段不要自行补零或填 null。实例状态、请求号等只读信息留作回执。展示摘要只用于定位原任务。若原详情提供了完整配置，在 DashScope SDK 2.1.1 中用原 `entity_id` 即可复用。官方示例打包通过只覆盖示例的代码和依赖。

先比对 SDK **实际序列化的提交请求**与原任务详情；获准提交且已受理后，再按新任务 ID 查询正式详情，按相同字段逐项比对。分别记录缺失、新增或改值的字段。已受理任务沿用原 ID 排查。在独立诊断实例上用同一实体、版本和层运行一条真实的组件调用：Rollout 核对工具动作、工具返回和最终答复，Reward 核对正反样本的分差。只看到实例 `RUNNING` 时，继续查该实例的启动日志和回包。若正式任务已受理，保留原任务 ID，在独立实例排查并在测后释放，单列恢复结果。[官方 Python SDK 2.1.1](https://pypi.org/project/dashscope/2.1.1/) · [Agentic OPD 开发](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide)

## 按师生差距选参

先用固定的开发题，以相同提示、采样设置和评分规则测原学生与教师。记录任务成功数、关键错误数和各自分母，另留最终验收题。例如希望小模型学会按工单规则派单，先验证教师确实擅长学生常错的类别。若两者都答错同一批题，先核实规则、题目与教师能力，再决定用哪组师生。

| 参数 | 首轮怎样选，什么时候改 |
| --- | --- |
| `n_rollouts`、`batch_size` | 纯蒸馏中，每条学生回复的有效 Token 都可以得到教师指导。小规模试跑可从每题 1 条回复开始。要比较同题不同走法或叠加任务 Reward 时，再按需要增加采样；每步生成量为独立提示数 × 每题采样数。采样增加也会增加教师打分耗时，重新估价。 |
| `algorithm`、`kl_loss_coef` | 官方 OPD 参数表列出的算法是 `gspo`。叠加任务 Reward 时，按该师生组合的可选项确认策略更新算法；用户从普通 RL 配方带来 `grpo` 等选项时，先核实 OPD 是否支持。纯蒸馏可保留算法默认值，它不参与教师蒸馏损失计算。官方表将 `kl_loss_coef` 列为未启用，回执中即使有值，也不把它当作教师监督强度的调参项。 |
| `learning_rate`、`n_epochs` | 采用该学生和训练方式已验证的配方。首次试跑可用官方小模型示例的低学习率 `1e-6` 和 1 轮作候选，先核对精确组合的允许值。验证中输出格式开始退化时，先比较较早快照；教师信号正常且需要重试时，只调低学习率做对照。 |
| 预热、验证和保存 | 先按有效题数算总步数。例如 96 道题、1 轮、每步 32 道，仅有 3 步；需要比较第 2 步时，选 `save_strategy=steps`、`save_steps=2`，核对 `save_total_limit` 能留住候选。短轮的预热步数也应落在总步数内。有任务 Reward 时，把 `eval_steps` 对齐想比较的保存步。 |

在下方预演命令中用重复的 `--hp` 传入每个已选覆盖项，例如 `--hp n_rollouts=1 --hp learning_rate=1e-6 --hp save_strategy=steps --hp save_steps=2`。回读 `body.hyper_parameters` 区分本次显式值与省略项；提交后再核对原任务记录的生效值。[OPD 超参数与训练配置](https://help.aliyun.com/zh/model-studio/opd-training-config)

约定保留中间步骤时，在预演回执中同时核对 `save_strategy=steps` 和约定的 `save_steps`。只传间隔不会替你选择按步保存。尚未提交时补齐原预演，再核对正式请求与该预演一致。

## 核算这轮蒸馏费用

对纯模型 OPD，用原地域、同规格的**后付费单价 × 计费实例数 × 预计计费小时数**。先将师生布局与预演容量核对，再从报价确认该容量对应多少计费实例，以及单价按单实例还是整组收取。报价已经覆盖学生训练、学生采样和教师打分时，整组只算一次。计费时长用同配置历史任务或获准小试的有效训练时长估算，留出长回复和教师打分吞吐的变化范围；排队、预处理和保存产物的时间按计费规则剔除。[训练单元计费](https://help.aliyun.com/zh/model-studio/model-training-unit-billing)

例如独立教师布局为学生 16 卡、教师 8 卡，原报价明确这整组共计 24 个计费实例。假设单价 6 元/实例小时，预计运行 1.5～2 个计费小时，纯蒸馏训练费为 `24 × 6 × (1.5～2) = 216～288 元`。按 280 元预算，估算上界超出 8 元。若 2 小时仅是历史观测值，288 元也只是估值；硬预算还缺可执行的时长或费用上限时，留在预演。纯蒸馏没有自定义函数费用；训练使用 Reward、Rollout 或外部工具时，按实际使用的服务另列费用。用户指定预付费时核实支持该模式的入口，保留既有约定；纯模型命令只接受后付费。

## 预演与提交纯模型蒸馏

用 `bl finetune opd authorize --yes --config "$profile" --workspace-id "$workspace_id" --output json` 只读核对 OPD 的开通情况。`--yes` 用于非交互 CLI 确认这次探测，探测命令不带开启业务的 `--authorize`。若返回 `UNKNOWN` 或 `REQUIRES_USER_ACTION`，保留具体待核能力，确认身份或处理对应角色后在原空间复查。已选 MTU 规格时，LoRA 由[预检脚本](opd-preflight.md#lora-蒸馏)同时查询两组参数，全参用[OPD 两组参数的完整命令](../mtu/commands.md#查两组参数并确定覆盖值)同时核对训练设置和资源布局。这里的推荐值不能确定所选教师实际采用的默认值，仅将已决定的覆盖项写入请求。

首次申请 MTU、核对开通结果或按任务查计量时，见[训练单元指南](../mtu.md)。纯蒸馏由宿主机直连训练 API，无须安装 RL 沙箱或注册函数。该入口使用 `mtu_postpaid`。预演前先核对三项会影响开训的条件。

- **按师生布局配容量。** 以独立教师 Worker 布局为例，学生的训练和采样共需 16 卡、教师所有副本共需 8 卡时，容量必须正好为 24，填 32 也不匹配。这项校验可能在任务受理后执行。布局未知时先核实当前师生组合的资源配置；改教师、副本数或学生布局后，重算容量和预算。
- **核对教师能处理的长度。** 显式指定 `opd_teacher_max_model_len` 时，核对学生的 `max_length` 和 `max_prompt_length` 均在该范围内。例如教师上限 8192、学生总长 16384，即使拿到预演正文也要处理长度警告。缩短学生长度或核实原教师支持的配置，再预演。省略教师上限时，向所选教师核实有效值。
- **按有效题数推算步数。** 用 `floor(有效训练题数 × n_epochs / batch_size)` 估算总步数。只有 Files ID 时，预演可能提醒题数未知；应取该训练文件的实收数，并考虑预处理过滤。总步数为 0 时，补有效题或重新选批大小、轮数。还要核对 `ppo_mini_batch_size ≤ batch_size × n_rollouts`。计划按步验证、保存中间产物时，若本轮只有 3 步、每 10 步保存，期间不会触发这次保存；按业务需要调整间隔，再确认预算。[蒸馏配置与调参](https://help.aliyun.com/zh/model-studio/opd-training-config)

下面的 `bl finetune opd run` 只用于**全参**，使用原空间的训练和显式验证 Files ID。LoRA 直接按[高效蒸馏预检与提交](opd-preflight.md#lora-蒸馏)操作。

```bash
bl finetune opd run --config "$profile" --workspace-id "$workspace_id" \
  --base-model "$student_model" --teacher-model "$teacher_model" \
  --datasets "$train_file_id" --validations "$validation_file_id" \
  --hp "n_epochs=$n_epochs" --hp "batch_size=$batch_size" \
  --charge-type mtu_postpaid --mtu-spec "$mtu_spec" --mtu-count "$mtu_count" --dry-run --output json
```

核对 `action=finetune.opd.run`、`body.training_type=pg_opd`、师生方向、训练和验证引用、显式超参以及 `body.resource_config`。遇到师生配对警告时，回查该地域已开放的组合和该空间的邀测资格；预演成功仍需核实实际可用性。只问方案或预算时交付至此。准备付费开训时，先[运行七阶段预检并核对两种教师布局](opd-preflight.md)，携带原批准摘要和授权出处提交一次。本地文件另需核对上传授权。

保存受理回执中的任务 ID，用 `bl finetune opd get --config "$profile" --workspace-id "$workspace_id" --job-id "$job_id" --output json` 回查 `output.training_type`、原模型对、资源和状态。LoRA 必须回显 `pg_opd_lora`，发布所选 checkpoint 后按[共享 LoRA 部署](../../deployment/lora.md)继续；受理结果不明时先对账。运行中先看教师评分的有效 Token 比例 `valid_token_rate`。持续小于 1 时，先核实师生模型和教师打分日志，保留受影响的步数；覆盖不全会影响蒸馏损失的解读。纯蒸馏没有独立 Reward 时，任务奖励指标可以缺席。待教师评分正常，再看蒸馏损失趋势，并用同一业务评测集对照学生训练前的基线。[OPD 指标](https://help.aliyun.com/zh/model-studio/opd-observable-config)

带自定义 Rollout 的 OPD 任务在有对应轨迹标识时可从控制台查看轨迹。纯蒸馏没有轨迹页时，沿用 OPD 任务状态和蒸馏指标判断进展。要交付学生产物，核对源任务所列 checkpoint 与[导出模型](../export.md)；若要继续蒸馏，按[下一轮](../retrain.md)复核学生产物能否继续作为学生，以及原教师和本轮资源是否仍可用。

若已有任务 ID，回读却发现生效的是 `save_strategy=epoch`，保留原任务，记录它与确认单的差异，跟到终态并查询实际快照。将可用的学生产物与缺少的中间步分别交付。确需取消或另训时，先说明原任务的计费影响、新方案与费用，请用户决定；原先的一次开训授权只覆盖已受理的任务。

## 查训练日志

先用 `bl finetune opd logs --help` 核对本机支持 `--workspace-id`、`--page` 和 `--page-size`，再用原 OPD 任务 ID 和所属工作空间读取日志。首次设 `page=1`，例如取 `page_size=100` 行。续查使用原每页大小和下一页码，从日志回执核对实际行数及总数；提前遇到空页、缺页时保留覆盖范围。要看教师评分覆盖率，仍按上文核对 `valid_token_rate`。

```bash
bl finetune opd logs --config "$profile" --job-id "$job_id" --workspace-id "$workspace_id" --page "$page" --page-size "$page_size" --output json
```

## 从学生产物决定交付或续训

若用户跳过训练前的学生基线，报告仅比较已实测的教师和训后学生。明确这批题是训练配置中的验证集，还是另外留出的测试集，并给出分母。缺少原学生同题结果时，训练前后的提升记为待测。

先确认同一步的 `trace/distillation/valid_token_rate` 接近 1；持续偏低时，结合 `missing_token_rate`、`empty_response_rate` 和原任务日志核实可学习回复 Token 是否取得教师评分。评分覆盖正常后，观察 `actor/distillation/loss` 是否下降或趋稳。有任务 Reward 时，用 `validation/data/reward/mean@1` 和实际保存的步骤选候选；纯蒸馏缺少这条曲线是预期行为。到原任务产出页把候选步对应到可用的已发布学生模型；只有末次可用时，先评末次和基模。使用同一套未参训开发题、同一解码和评分规则，对照原学生、教师与候选学生的任务成功率、格式与关键错误。若目的是替换昂贵教师，再核对候选的实际推理成本或时延。[指标和产出说明](https://help.aliyun.com/zh/model-studio/opd-observable-config) · [业务评测](../../evaluation/overview.md)

| 同口径结果 | 这一轮怎样收尾 |
| --- | --- |
| 原学生成功 75/100，教师 92/100；早期学生 89/100、违规 0 次，末次 90/100、违规 3 次。约定至少 88/100 且违规 0 次 | 选早期学生，用未参与选型的独立验收题核验两项门槛；通过就交付该学生模型和对应快照，结束训练。 |
| 教师评分持续缺失，或损失下降但没有独立业务结果 | 前者先查评分覆盖及对应失败样例，记录异常步数和任务 ID，恢复后复核；后者先补学生业务评测。 |
| 学生仍未达标，教师在同类题上明显更好 | 若错例来自训练题缺失的场景，用独立来源补这类提示。若覆盖足够、留出效果持续上升且关键约束稳定，可提一次短续训。每轮说明唯一变化和预期；若教师也常犯相同错误，先重选或验证教师。 |

决定再训时，核实已发布学生模型与原基模版本兼容，作为新一轮的学生输入；教师仍单独传入。保留父任务、所选快照和数据版本，用本轮的新配置重算容量、费用并确认授权，再记录新的任务 ID。[续训配置](https://help.aliyun.com/zh/model-studio/opd-training-config) · [下一轮交接](../retrain.md)

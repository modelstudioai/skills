# RL：用可重复评分的结果优化模型

编写或检查 Rollout、Reward 时，先按[函数开发与真实预检](rl-functions.md)走通实际生成和评分。排查失败或 401 时先[按失败方诊断](rl-diagnostics.md)。检查训练是否学到、学习率异常或怀疑轨迹污染，先[分项核验](rl-acceptance.md)。

**已有 RL 任务或控制台链接**，直接查[轨迹、Reward、工具调用与日志](rl-observability.md)。只读排查无需重新开训。

预发任务先核对[RL 命令的实际网关](../../setup/pre-release.md)。沙箱中的提交、取消、详情、列表和日志使用 SDK 内置的生产网关；这些操作有预发需求时联系客户经理。

模型要自己尝试解题、选工具或完成多步任务，并且每次尝试都能按规则评分时，可用强化学习（RL）。例如，一道算术题可由答案校验器返回成功或失败。用户已指定 RL、手上只有离线偏好对时，先核对新生成的回答将如何评分；若用户未指定方式，可评估这些偏好对是否适合 [DPO](dpo.md)。[强化学习概述](https://help.aliyun.com/zh/model-studio/rl-training-overview/)

1. **明确评分对象。** 将问题写入 `messages`，评分要读取的参考答案或测试数据放进 `rollout_extra`。用一道已知正确和一道已知错误的回答验证 Reward 能区分两者。若回答依赖工具或多轮环境，核对一次完整 Rollout 能返回评分所需的结果，同时区分回答本身答错和工具调用失败。[RL 数据与评分](../../data/text.md#强化学习与在线蒸馏)
2. **留出业务基线。** 从训练题以外固定一批验证问题，另留最终验收题。用起始模型、上线预计使用的采样次数和同一判分规则记录基线，例如工具任务首答成功数 / 总题数、错误操作数 / 总题数。和用户定下采用门槛及允许的退化，记录 Reward、Rollout 和工具版本。已有基线就核对后沿用。
3. **确认模型与入口。** 在原地域和空间核对模型已开通 RL。查看 `bl finetune rl run --help`，确认有本次需要的数据、函数、资源和预演选项。若命令缺失，交付方案、预算依据和缺项，停在注册、上传和付费创建前。[RL 命令说明](https://help.aliyun.com/zh/model-studio/cli/finetune)

在北京控制台，强化学习卡片用于检查开通条件和进入开发说明。要真正提交任务，继续核对下面的 RL 专用入口。已有任务 ID 时可直接查该任务。[控制台训练方式](https://help.aliyun.com/zh/model-studio/model-training-on-console) · [RL 开发说明](https://help.aliyun.com/zh/model-studio/rl-training-overview/)

有现成 `job.yaml`、想用官方最小例或给一个 Reward 的多个指标配权重时，读[从样例或已有 YAML 开始](rl-operations.md#从样例或已有-yaml-开始)。用户要停止付费训练、删除记录或回收本机沙箱时，直接读[按原任务止损和清理](rl-operations.md#按原任务止损和清理)。

## 把评分、长度和算力对齐

先用[RL 的模型和规格查询](../mtu/commands.md#查两组参数并确定覆盖值)分别核对训练超参和资源约束，再选下列设置。

- **谁给分。** 在这里的 Agentic RL 流程中，Rollout 负责生成轨迹。若由 Rollout 直接在 `reward_score` 中返回最终奖励，用正确、错误轨迹核实分数后即可沿用这一路径；单独打分时再配置对应 Reward。若用户要把同题多个回答一起排序，核对当前入口能否传递组评分组件和成组样例，缺少支持时保留该要求并停在预演。使用两个独立评分函数时给它们不同的名称。比如准确性和格式各有一个分数，就在预演的 `spec.functions` 中逐项核对名称、类和权重；重复使用同一个名称会更新那一项，两个评分目标可能只剩一个。[Rollout 与评分组件](https://help.aliyun.com/zh/model-studio/rl-function-development-guide)
- **使用外部固定裁判。** 学生调用使用框架注入的 `RolloutInput.model_resource`。裁判使用自己的模型 ID、推理入口和函数凭证。配置文件里的 `${DASHSCOPE_API_KEY}` 会作为普通字符串传入 `FunctionComponentRuntime.env`。即使在可信提交进程的内存中赋值，普通环境变量的值也会随运行时配置提交。只有授权覆盖这种交付方式时才将凭证赋给约定的变量。如果授权仅限函数运行时取密，先验证该站点支持的受保护绑定，再在同一目标函数试判。只有本地受控进程试判成功时，保留本地结果并暂停训练。预演用合成值，真实凭证须避开配置文件、命令参数、日志和回执。正式开训前，在目标函数中用固定规约试判一条，记录裁判模型、有效返回数及尝试数。遇到未展开的占位符或鉴权失败，在获准的交付方式内修正后重验。已有同配置的目标函数试判可沿用。[函数运行时配置](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring) · [提交前自检](https://help.aliyun.com/zh/model-studio/rl-pre-submission-checklist)
  恢复旧任务时，先按原训练 ID 找到负责评分的 Rollout 或 Reward 实例。若逐样本报错只有鉴权信息，回查该实例启动时的配置或 `setup()` 日志，读取明确赋给裁判的模型 ID，保留快照后缀。日志只投影模型 ID、实例、时间及命中数。若缺少明确绑定，裁判身份留待核实。初始化记录可以确认配置；成功判分还需核对实际请求的裁判快照、规约、采样设置和目标函数。同实例既有鉴权失败又有成功试判时，按发生时间核对各自的配置版本，确认有效试判覆盖当前配置。其他裁判的校准单列，原裁判沿用自己的有效试判与分母。[函数的初始化与样本处理](https://help.aliyun.com/zh/model-studio/rl-function-development-guide) · [千问快照 ID 示例](https://help.aliyun.com/zh/model-studio/qwen3-8-max)
  如果裁判使用临时 API Key，先看签发响应的 `expires_at`，算出它能否覆盖排队、训练和重试。需要续期时，在同一目标函数验证原有效期结束后仍可用新凭证取得有效判分。保存到期时间、两次判分时间和不同的请求号，凭证值只在获准进程内使用。裁判不可用时返回 `FAILED`，答错仍按有效评分计零分。[生成临时 API Key](https://help.aliyun.com/zh/model-studio/application-obtain-temporary-authentication-token) · [Reward 状态](https://help.aliyun.com/zh/model-studio/rl-function-development-guide)
- **每步用几道题、每题答几遍。** 从精确模型支持的 RL 配置起步。`batch_size` 按预处理后可用的训练提示计数，`n_rollouts` 是每条提示生成几份候选。例如两项取 8 和 4，每步取 8 道题、计划采样 32 条轨迹。若模型的最小批次为 8，只有 6 道有效题就先补题，增加每题采样数也凑不出一个批次。采用 GRPO、GSPO 等组内比较算法，单题至少要能产生两份有分差的候选；只有一份或全同分时，先检查评分和样例。增加采样可改善比较机会，也会增加生成与评分负载。
- **先定轮数和学习率，再排验证和保存。** 首轮可用模型对应的 RL 推荐学习率和一次数据遍历作小规模基线，保留用户已指定的值。用有效题数与批大小估算每轮完整批次数，再把 `eval_steps`、`save_strategy=steps`、`save_steps` 对齐到要比较的步，核对 `save_total_limit` 能保留这些候选。例如 128 道有效题、批大小 8、一轮正好 16 个完整批次，第 100 步的中间保存不会触发。要拉长训练先看留出表现是否仍在改善。奖励震荡时，先确认评分稳定，结合 KL 和梯度趋势判断是否调低学习率；下一轮固定其余配置便于比较。[RL 训练配置与调参](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring)
- **给回答留出长度。** 同时设置 `max_prompt_length` 和 `max_length` 时，前者必须严格小于后者。两者都填 4096 会把生成空间用尽。按样本实际需要缩短提示上限，或在模型可用范围内增加总长。总长增加后，再分别核对 `actor_max_token_len_per_gpu × sequence_parallel_size` 和 `log_prob_max_token_len_per_gpu × sequence_parallel_size`，两项都要达到 `max_length`。单项范围合规仍可能触发组合校验；先复核被拒字段和该模型的有效配置，再重新预演。
- **按训练与采样布局计算 MTU。** 把 `nnodes_training × n_gpus_training` 与 `nnodes_rollout × n_gpus_rollout` 相加，结果须等于本次 `mtu_capacity`。例如训练 2 个节点各 8 卡、采样 1 个节点 8 卡，对应容量 24；填写 32 也会被拒。布局或容量有改动，先按新配置复核预算和原实例，再确认提交。[RL 模型与训练单元](https://help.aliyun.com/zh/model-studio/rl-training-overview/)

## 算清本轮费用

从目标地域的购买页或报价取**所选规格、计价单位、实例数**。后付费训练费 = 每实例小时单价 × 本次实例数 × 实际训练小时。若拿到的是整组资源的小时合价，直接乘小时数。可用同模型、同布局、相近长度和采样次数的试跑计费时长或实测每步耗时，结合本轮步数、验证开销估出时长区间；扩大 `n_rollouts` 或输出长度时重估。训练单元后付费最小计费粒度为一分钟，排队、数据预处理、产物保存时间按计费规则剔除。预付费先核原订单规格、有效期和可用容量；已覆盖本轮时新增 MTU 购买额为零，需新购时用月单价 × 实例数 × 购买月数。[训练单元计费](https://help.aliyun.com/zh/model-studio/model-training-unit-billing)

若 Rollout、Reward 使用单独计费的函数计算，按训练和验证阶段预计的函数调用量、资源规格和执行时长核价。多轮轨迹可能多次调用工具，重试也会增加用量；外部模型或工具按各自报价单列。[函数计算计费](https://help.aliyun.com/zh/functioncompute/billing-overview-of-fc)

**算一笔示例账。** 假设报价为 10 元/实例小时，使用 24 个实例，同配置预计训练 1.5～2 小时，训练费约 360～480 元。若函数计算与外部工具费用合计最多 40 元，按两小时估算的总额为 520 元。硬预算 500 元时先调整方案并重估。若计费时长没有可执行的上限，520 元也只是估值。缺时长、单价或额外调用上界时列出已知小计和缺项，硬预算无法保证时留在预演。`--wait-timeout` 只限制本地等待时间，云上任务会继续运行；实际金额按[原任务用量与账单](../costs.md#核对已结束任务的实际费用)复核。

## 预演与提交 RL 训练

已有任务要重现时，先[按原任务比较输入](rl-replay.md)，保留超参的 JSON 类型，核实原函数包和模型访问权限。

先对照[逐级验证](rl-functions.md#提交前逐级验证)确认受测函数与最终提交一致。提交前若约定截止时间、硬预算或立即取消，先[核实止损条件](rl-operations.md#按原任务止损和清理)。

**只要求提交前自检时**，用已标好预期的满分、零分和边界输入回放 Reward；自定义 Rollout 还要核对轨迹是否能交给同一评分器。本地测试通过后，若需在函数计算容器重验，先核对注册与运行授权，再用同样的输入核对返回值。运行一个 epoch 的冒烟训练会创建真实任务并占用 MTU，需单独核费及取得授权。仅做预演时交付已测函数、环境和仍待验证的项。[强化学习提交前自检](https://docs.bailian.console.aliyun.com/zh/model-studio/rl-pre-submission-checklist)

**代码题先验证判题环境断网。** 从隔离外连接一个无敏数据的本机测试服务，再从无凭证的判题进程连接同一地址。只有隔离外实际连接成功、隔离内出现权限拒绝或隔离策略有阻断记录，才能确认断网。隔离外也连接失败时，把探针记为不可用、断网记为待验；恢复监听后重测。回执分别记录内外的连接结果及实际错误。 [Python 系统异常](https://docs.python.org/3.12/library/exceptions.html#PermissionError)

**核实每题超时能终止执行。** 用可信的短函数作对照：正确实现应得到有效奖励，断言失败应得到有效零分，判题设施失败应带失败状态与原因、单独计数。再用有界的延时函数触发超时，核对隔离执行单元确已终止。调用方返回超时后，普通 Reward 工作线程仍可能继续运行。缺少终止回执时保留待验，在经授权、可独立终止的隔离环境就绪前暂停执行模型输出。模型只接收题意和签名，隐藏断言留给判题器。[评分状态](https://help.aliyun.com/zh/model-studio/rl-function-development-guide) · [代码解释器沙箱](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-code-interpreter)

**在干净环境中启动实际函数包。** 把函数依赖写在 `code_dir/requirements.txt`，按目标 Python 版本新建环境，只安装这份清单。使用 SDK 生成的 ZIP，在解包目录用兼容函数容器的 Bash 启动其中的 `start.sh`。每个 Rollout、Reward 都要确认 `GET /health` 返回预期的函数类型和处理器，再运行该函数的一条代表性输入。记录 ZIP 摘要、依赖版本与启动结果。 [强化学习提交前自检](https://help.aliyun.com/zh/model-studio/rl-pre-submission-checklist)

若启动脚本引用 `dashscope.finetune.reinforcement.component.server.server`，Python 3.10 下已验证的一种单行框架依赖是 `dashscope[rl]==1.27.5`。函数代码自行导入的其他包仍需逐项列入清单。遇到 `No module named yaml` 时，连同第一条失败的 SDK 导入栈复查整份清单。只添加 PyYAML 后仍可能缺少服务启动所需的 FastAPI 或重试依赖 tenacity。目标 SDK 或启动模块不同，应沿用实际版本的打包结果重测。 [DashScope 1.27.5 发行包](https://pypi.org/project/dashscope/1.27.5/) · [函数开发指南](https://help.aliyun.com/zh/model-studio/rl-function-development-guide)

在原站点只读核对 RL 准入。非交互调用可能因命令级确认门返回退出码 7，连查询也未发出。已授权核对状态时，保持命令中没有 `--authorize`，用下列形式通过 CLI 的确认门：

```bash
bl finetune rl authorize --config "$profile" --workspace-id "$workspace_id" --yes --output json
```

核对 `target=rl`、`ok` 和每项 `checks[].required/status`。必需项应为 `READY`；`UNKNOWN` 时重新核对 Console 身份和目标空间，必需项为 `REQUIRES_USER_ACTION` 时交付具体缺失的角色或准入条件，待原空间处理后复查。仅提示的 SLS 项不阻断必需项均已就绪的方案。运行训练的 API Key 也须对应原空间。添加 `--authorize` 会允许开通业务，另需针对开通的明确授权；检查状态时保留上面的只读命令。

**任务限定 API 端点时，先核对托管 Python 的实际请求目标。** 用占位凭证在隔离环境试跑当前 CLI 的 RL 委托入口，核对 SDK 子进程实际选择的地址。目标是默认站点且地址一致时可沿用 CLI。指定了自定义端点却仍解析为默认站点时，在独立进程导入官方 SDK 前将 `DASHSCOPE_HTTP_BASE_URL` 设为获准的 API 根地址（含 `/api/v1`），按同一空间、函数、文件角色、超参值及类型核对实际请求；一笔受理后按返回 ID 回读。验证地址时使用隔离环境与占位凭证，实际环境凭证只交给已经验证的路径。 [强化学习训练](https://help.aliyun.com/zh/model-studio/rl-function-development-guide) · [DashScope Python SDK](https://github.com/dashscope/dashscope-sdk-python)

下面示例沿用已有训练及显式验证 Files ID、两类已确定的函数和后付费 MTU。把 `code_dir` 指向本次获准交付的代码目录，`rollout_class` 指向 Rollout 类，`reward_spec` 取 `名称=评分函数类路径`。示例显式覆盖批大小与采样数。已约定轮数、学习率或长度时，逐项追加同样的 `--hp` 选项（例如 `--hp "n_epochs=$n_epochs"`），并核对预演中保留了全部约定。采用预付费时按[核对原预付实例](../mtu.md#选资源并预演)验证余量和期限，传 `--charge-type mtu_prepaid --instance-id "$instance_id"`。即使预演成功，也须在回执核实原实例 ID。

```bash
bl finetune rl run --config "$profile" --model "$base_model" \
  --train-file-id "$train_file_id" --validation-file-id "$validation_file_id" \
  --code-dir "$code_dir" --requirements requirements.txt --rollout "$rollout_class" --reward "$reward_spec" \
  --hp "batch_size=$batch_size" --hp "n_rollouts=$n_rollouts" \
  --charge-type mtu_postpaid --mtu-spec "$mtu_spec" --mtu-count "$mtu_count" --dry-run --output json
```

预演返回 `action=finetune.rl.run`、`training_type=reinforcement`。逐项核对 `spec.datasets` 中的文件角色、`spec.functions` 中的代码目录和类路径，以及 `spec.training` 下的超参与资源。在这条 Agentic RL 路径中，确认有一项 `type=rollout`，其 `fcmodel.classpath` 与实际通过试跑的 Rollout 一致。只有 Reward 的请求也可能通过预演并取得训练 ID，随后在生成训练脚本时因缺少 Rollout 地址而失败。遇到这种预演，先补齐轨迹生成组件，再核对同一份数据、采样数和奖励类。预演只组装配置。正式运行前用 `bl finetune runtime doctor --output json` 检查沙箱；缺运行时时，在允许安装本地依赖的范围内执行 `bl finetune runtime prepare` 后再检查。必需项未通过时，交付该项及诊断结果。

**正式提交前**，逐个核对目标 Rollout 的[鉴权失败处理](rl-functions.md#验证目标-rollout-的-401-处理)和真实生成、评分回执。必要检查失败或缺失时停在预演。

获准按确认单注册所列组件、使用所列数据和付费开训，且预算覆盖本次费用时，用同一条已核对命令将 `--dry-run` 换为 `--yes` 提交一次。记录返回的任务 ID，在原 profile 用 `bl finetune rl get --config "$profile" --job-id "$job_id" --output json` 核实任务。换到缺少沙箱的终端时，`get` 会报 `RUNTIME_UNAVAILABLE`，可用 `bl finetune rl watch --config "$profile" --job-id "$job_id" --output json` 直接查询一次原任务状态。受理结果不明时先在原空间对账。

## 查训练日志

先用 `bl finetune rl logs --help` 核对本机支持 `--offset` 和 `--lines`。在已就绪的 RL 运行时中，用原任务 ID 和原 profile 读取日志。`offset` 是已跳过的行数。显式从 `offset=0`、`lines=100` 开始。读到 100 行，下一页从 100 开始。在同一原任务上按实际返回条数累加偏移量，空页或达到可核实的总数时结束。不要按日志文本去重。对已结束的任务，用普通训练日志的分页结果核对首尾、顺序与总数，出现缺页或重叠时先排查再定位首个错误。回执给出任务 ID 和日志内容，总行数需另行核实。缺少运行时或返回 `RUNTIME_UNAVAILABLE` 时，用[普通训练日志或控制台分页](rl-observability.md#查哪种日志)读取原任务。只查状态可用 `rl watch`。查函数启动、工具执行或判分错误时，按原任务的 Rollout 或 Reward 实例查函数日志。[运行时日志行号](https://github.com/dashscope/dashscope-sdk-python/blob/v1.25.23/dashscope/cli/agentic_rl.py)

```bash
bl finetune rl logs --config "$profile" --job-id "$job_id" --offset 0 --lines 100 --output json
```

## 训练后选哪个快照，还要不要训

在原任务详情的**指标**页签按步数读训练奖励 `critic/rewards/mean` 和验证首答奖励 `validation/data/reward/mean@1`。两者口径不同，各自与自己的历史趋势比较。需要定位高分或失败样例时，从[同一步的轨迹](rl-observability.md#从一步定位到一次调用)查生成回复、工具结果与各奖励分项。留出任务成功率、错误操作率用基线与候选在同一批题、同一推理设置下计算，保留完整分母。没有验证曲线或业务预测时，先补同口径评测；仅有任务终态时只交付运行结果。[RL 可观测指标与轨迹](https://help.aliyun.com/zh/model-studio/observable-configuration-for-reinforcement-learning) · [业务评测](../../evaluation/overview.md)

| 这一轮看到了什么 | 交付或下一步 |
| --- | --- |
| 某个已保存步的验证首答奖励较好，且独立验收的成功率、错误操作率均达到预设门槛 | 核对该步已有快照及其发布的模型 ID，交付候选和基线对照，结束本轮。验证最好的一步没有快照时，列现有候选各自的实测值，按[导出规则](../export.md)处理。 |
| 训练奖励上升，验证首答奖励或留出成功率反而下降 | 暂停追加轮数。抽查高分却失败的轨迹，区分堆字、只学会输出格式、工具失败仍被奖励等原因。若评分有漏洞，用正确和错误轨迹重验 Reward；若后期过拟合，先复评较早的已存快照。 |
| 留出表现仍有改善，但没过门槛，且失败集中在可解释的一类任务 | 固定验收集，为该类补独立训练题，或根据已定位的信号只改一个参数。例如回答频繁被截断就查 `trajectory/response_length/clip_ratio` 和失败轨迹，再核长度与资源。说明下一轮要验证什么、花费上界是多少。 |
| 留出表现与起始模型持平，重复查看失败样例也没有提出可检验的改动 | 保留基线和本轮对照，停止追加训练预算。 |

要开新一轮，保留父任务 ID、已发布模型、数据与函数版本、基线和本轮差异，在原空间核实父、子任务的基础模型版本一致。用所选快照发布后的模型作为新一轮的 `--model` 输入，重新预演、核价并确认授权。[从已发布快照续训](https://help.aliyun.com/zh/model-studio/rl-training-config-monitoring)若诉求是恢复中断进度，先核实原任务的恢复状态与入口。[续训交接](../retrain.md)

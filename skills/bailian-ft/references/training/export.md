# 选择 checkpoint 并导出模型

已有发布的全参模型，用户要通过量化降低部署规格时，按[模型压缩](compression.md)核实原空间的量化模板。

输入是原训练任务的 `job_id` 及其所属空间；输出是源任务、选中的 checkpoint 和该产物实际返回的模型 ID。已有发布回执时可直接从第 3 步核对。以下命令沿用训练时核实的 `profile`、空间和端点。

**先确定是否需要手动导出。** 标准控制台的 SFT、DPO、CPT 任务按训练产出配置自动发布最后一个 checkpoint。要用末次结果，先回查发布状态与实际模型 ID。该控制台只为 SFT 提供手选中间快照。北京的 Checkpoint API 另支持文本生成、图像生成、视频生成和语音合成的列举与导出；要用该入口，核对原任务实际可见的 checkpoint 及其状态。来自 [RL](methods/rl.md) 或 [OPD](methods/opd.md) 专用入口的任务先按该方式回查产出，取得可关联的任务、模型或 checkpoint 回执后再继续。[控制台训练产出与发布](https://help.aliyun.com/zh/model-studio/model-training-on-console) · [Checkpoint API 适用范围](https://help.aliyun.com/zh/model-studio/list-checkpoints-api)

1. **确认任务终态。** 用 `bl finetune get --config "$profile" --job-id "$job_id" --output json` 查询原任务。仍在运行时回到[训练进度](jobs.md#查询和接续)；失败或取消时如实交付终态。任务为 `CANCELED` 且用户要找回产物时，继续查取消前已经发布的 checkpoint，按第 3 步核实；保留原任务的取消状态。

   **北京文本 SFT 的任务显示 `FAILED` 时，也可从原任务找回已有快照。** 先列出所有步数，核对同一任务的到期时间、发布状态和原空间已有的模型。如果末步仍为 `PROCESSING`，继续查该行。用户接受较早步且已有导出授权时，可选仍有效的 `PENDING` 中间步，按第 4 步从原任务提交一次导出。若只接受末步，则保留末步待验。已发布或发布中的行占用名额，平台拒绝时保存原请求号。收到 `output=true` 后，沿所选行等到 `SUCCEEDED` 并核实模型目录，再按实际步数部署和评测。分别报告原任务终态、原末步以及找回的中间步。[北京 Checkpoint 管理](https://help.aliyun.com/zh/model-studio/list-checkpoints-api)

   部分北京文本强化学习任务在运行期间会暂时省略最新一步的快照。如果训练记录确认第 16 步保存成功，而公开列表为空，交付时记录“第 16 步已保存，公开列表 0 条，发布待核”。仅有保存耗时或预留输出名时，如实记录对应观察。沿原任务继续查询；成功终态后，按可见快照的步数和发布状态核对实际模型 ID，再在原空间确认该模型可用。 [Checkpoint 管理](https://help.aliyun.com/zh/model-studio/list-checkpoints-api)

2. **选 checkpoint。** 用户已指定快照时，直接核对该任务上对应的 `checkpoint`、`step`、状态和 `expire_time`。要找“验证效果最好的一步”时，先确认验证指标及排序方向，例如验证损失取最小值。按原任务分页查齐指标，`page` 从 1 开始，按回执的 `page_no`、`page_size` 和 `total` 核对覆盖范围。只有训练指标或漏页时，说明还缺什么。 [Checkpoint 管理](https://help.aliyun.com/zh/model-studio/list-checkpoints-api)

   ```bash
   bl finetune checkpoints --config "$profile" --job-id "$job_id" --output json
   bl finetune metrics --config "$profile" --job-id "$job_id" --page "$page" --output json
   ```

   把验证指标的步数与可用快照逐一匹配。例如验证损失在第 240 步最低，但只保存了第 200、300 步，就报告“最佳步 240 未保存”，列出两份候选及各自实测值。相邻快照不能沿用第 240 步的分数。若用户要“已保存快照中最好的一份”，按各快照自己同一步的验证值排名；并列时列出并列项，缺测时标明比较范围。只授权导出最佳步且没有精确匹配，就停在候选选择。语音等复合步数以该模态的标识核对。

3. **核对要交付的模型 ID。** 列表中的 `SUCCEEDED` 和 `model_name` 是查找线索。成功任务缺少可列举的快照时，接口可能补出名为 `checkpoint-1` 的一行，模型名取自展示名。已删除模型的历史行也可能继续显示成功和原名。

   - 要末次产物，查成功任务详情的 `output_model` 或末次发布回执，按精确 ID 在原空间的[我的模型](https://help.aliyun.com/zh/model-studio/my-model-center)核对模型仍存在。适用的文本模型也可分页查[可部署模型目录](../deployment/overview.md#查精确产物和模板)。
   - 要指定的中间产物，核对同一任务、所选 checkpoint 和发布的模型 ID，再核实该模型仍存在。任务默认输出可能指向另一个 checkpoint。来源不明时保留待核项；若模型已删除且原快照行仍为 `SUCCEEDED`，标准导出会拒绝再次发布同一快照。交付其他已核实可用的候选；用户必须找回原模型时，保留原任务、checkpoint 和删除回执，请平台核实能否恢复。

4. **需要新导出时再发布。** 已核实的现有产物可直接交付。要手动导出另一个有效 checkpoint，核对已有授权覆盖的源任务、checkpoint、目标名称或版本、发布影响和费用。与原方案一致即可执行，超出范围时只确认变化项。

   ```bash
   bl finetune export --config "$profile" --job-id "$job_id" \
     --checkpoint "$checkpoint" --model-name "$display_name" --output json
   ```

   这里的 `checkpoint` 取自选中行；`display_name` 是要展示的导出名称。返回 `output=true` 表示请求已受理。回查同一任务的 checkpoint，等所选行就绪，按第 3 步核实返回的模型。响应不明时沿原任务查询，保留请求 ID；过期、失败或没有可用模型 ID 时停在本步。 [导出与查询字段](https://help.aliyun.com/zh/model-studio/list-checkpoints-api) · [我的模型](https://help.aliyun.com/zh/model-studio/my-model-center)

   已在发布中的快照继续查同一行。若返回已达到发布数量上限，核对本任务已发布和发布中的快照，两者都占名额。模型已删除而快照行仍为成功时，该行仍占名额。只列出可核实的候选供用户选择。

交付原地域与空间、`job_id`、所选 checkpoint 和步数、已核实且仍存在的模型 ID、基模版本、已知训练方式与核对时间。用户只要训练产物时，到此结束。用户要为这个产物选部署方案或询价时，再沿用同一产物进入[部署总览](../deployment/overview.md)。选了中间 checkpoint 时始终使用该行产物，即使任务详情另有默认输出。继续训练时，另按[下一轮训练](retrain.md)检查该产物能否作为训练起点。

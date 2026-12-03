# 从推理日志准备回流数据

日志回流把推理请求与应答整理成文本训练集或评测集。用户只问“上周这个模型有多少日志可以回流”时，直接核对投递和候选数。已有同一空间、时段和筛选条件的有效回执时直接解读。只查数量用计数命令即可，保留日志正文在原空间。

## 核对投递和候选数

1. 沿用[认证阶段](../setup/authentication.md)核实的 profile、工作空间、站点和地域。回流支持北京和新加坡，时间窗口限最近 30 天（含当天）。把“上周”按用户时区换成前一个自然周的起止时间，用带时区偏移的 ISO 时间或毫秒时间戳传参。超出窗口时说明可覆盖的日期，保留用户指定的原范围。
2. 在同一空间查询审计日志和推理日志投递。以下命令使用 CLI 的 Console 认证。投递就绪时，`slrAuthorized` 为 `true`，`audit` 与 `inference` 各自的 `openStatus` 为 `true`、`instanceStatus` 为 `Ready`，两个开关 `auditSwitch` 和 `inferenceSwitch` 均为 `true`。回执缺字段时将该项标为待核。推理日志投递依赖审计日志。状态未就绪时说明具体缺项；只读检查保留现有授权和开关。当前开关本身不能判定历史时段的条数。

   ```bash
   bl log status --config "$profile" --workspace-id "$workspace_id" \
     --console-site "$console_site" --console-region "$console_region" --output json
   ```

3. 用户已授权查询指定时段时，用同一空间、时段及模型做只读计数。指定“其他 Key”时，使用原空间控制台的排除筛选回执，当前 CLI 没有对应计数条件。指定具体 API Key 时，追加 `--api-key-id "$api_key_id"`，使用标识而非密钥值。未限定 Key 时省略此参数。回流每次最多选择 10 个模型。

   ```bash
   bl log inference count --config "$profile" --workspace-id "$workspace_id" \
     --console-site "$console_site" --console-region "$console_region" \
     --start-time "$start_time" --end-time "$end_time" --model "$model" --output json
   ```

4. 从成功回执的 `count` 取候选日志数，连同时区、起止时间、模型、Key 筛选和当前投递状态交付。`count: 0` 表示该范围和条件下查到零条。鉴权失败或取不到有效计数时标为未知，保留报错，核对原空间与授权后按原条件复查。只问数量时交付原范围的完整候选数，即使超过单次回流上限 10 万条也保留原数，并说明上限。

## 要求生成或追加数据集

保留用户指定的文本训练集或评测集、筛选条件、候选数及存储位置。要求分批回流且候选数超过单次 10 万条时，按不重叠的较短时段重新计数，使各批符合上限。默认使用平台存储，要求存到自有 OSS 时按[数据集存储挂载](versions.md#把数据集存到自有-oss)核对。当前 `bl` 可查投递与候选数，缺少提交回流、创建或追加回流版本的命令。没有任务回执时交付准备结果和所缺的提交动作。

在原控制台调整时间范围后，Key 筛选会回到“全部”，模型选择会清空。先恢复用户选定的 Key 和模型，再对新时段计数。切换数据类型、训练场景或训练方式也会重置存储位置和导入方式，提交前重新核对。

按 Key 筛选时区分“全部”“逐个指定”和“其他”。“其他”排除列表中已列的 Key，可能包含已删除 Key 或其他工作空间产生的记录。当前计数命令能传明确的 Key ID；用户只要“其他”时，保留该条件和原空间控制台的筛选回执，不能用未筛选的总数替代。追加日志时，挂载存储走原数据集的导入入口；平台存储还可新增版本。[日志回流筛选与追加](https://docs.bailian.console.aliyun.com/zh/model-studio/model-log-backflow)

已有回流任务或版本回执时，用[版本查询](versions.md#查询已有数据集版本)核对原版本的导入状态、实收条数和发布状态。平台存储在导入完成后自动发布；OSS 挂载的回流结果不自动发布，追加走同一挂载数据集的导入流程。用目标版本回执确认最终可用的数据量。[日志回流范围、授权和结果](https://help.aliyun.com/zh/model-studio/model-log-backflow)

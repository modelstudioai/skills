# 常见报错与口径库（按步骤）

> 以下报错原文均来自源案例实测观察（2026-11-16，bailian-cli 2.6.2，cn-beijing）；本包 2026-12-02 在 2.15.0 复核了相关命令与 flag 仍存在。除 §0 鉴权报错于本轮以 2.15.0 重新触发外，其余报错未重新触发。处置分界（改参重试 vs 停手问人）见 SKILL.md「六、成功判据与失败处理」。

## 0. 前置与鉴权分面

- `Console session is not logged in or has expired.`（exit 3）：本链路 monitor / log / quota / alert / usage 命令在 2.15.0 help 中统一声明 Console 鉴权，纯 API Key 会话不可用。处置：交用户完成控制台浏览器登录（见 SKILL.md「三」，用户侧动作本包不代为执行）；**不要**自行换 API Key 重试。
  本包 2026-12-02 以 2.15.0 重新触发，JSON 输出原文：`{"error":{"code":3,"message":"Console session is not logged in or has expired.","hint":"Run \`bl auth login --console\` to sign in or refresh your console session."}}`；注意 `bl auth status` 显示 `console` 字段存在（source config）也不保证会话未过期，以业务命令实际返回为准。
- `bl auth status --output json` 要看的不止 `authenticated`：还有 `config`、`console`（region/site）是否存在。只有 api_key、没有 console 字段 = 不满足本案例前提。

## 1. 步骤 1（首层查询）

- `Error: Missing required flag: --metric`：`monitor metrics` 必须带指标名，首层趋势用 `model_call_count`。
- `No failures found in this range.`：`monitor errors` 窗口内无失败时的**正常返回**，不是命令失败；如实写入报告即可。
- 输出是 JSON 不是表格：非交互环境默认 JSON，人读加 `--output text`。

## 2. 步骤 2（峰值定位）

- `--days` 直查的桶按查询窗口起点对齐（源案例实测为 14:30 起步），**不是**自然日/整点边界；要按日历日或自然小时精确统计，改用显式 `--start-time` / `--end-time`（ISO 格式，建议带 `+08:00` 时区）。
- 小时级 429 序列可能大幅欠采样：源案例峰值日当日小时级仅 2 个非零点、合计 3,650，远小于日级值 473,000。小时序列只用于**相对峰值定位**，不做量的对账；跨粒度对不上时以日级值定峰值日，并在报告注明。
- 不带时区的时间按运行机器本地时区解释：在非东八区机器上执行会与北京时间偏移，建议始终带 `+08:00`。

## 3. 步骤 3（错误码与日志采样）

- `No logs found in this range.`：窗口内无该状态码请求，或已超出审计日志 168 小时保留期。回 `monitor errors` 的构成确认错误码族后调整 `--status-code`（SERVER_ERROR 对应 5xx），**不要**改其他参数重试。
- 失败发生在保留期外（源案例实测：失败在 09-15，超出 168 小时保留期后查询返回 `totalCount=0`）：如实写明"证据只到错误码粒度"，不编造报错原文与来源 Key；补证动作是开启推理日志后重新执行（写操作，交由相关人员执行）。
- `--status-code` 多值用逗号分隔（如 `CLIENT_ERROR,SERVER_ERROR`），斜杠写法会报错（源案例 2.6.2 实测）。
- 仅当 `log inference list` 行内 `supportedInferenceLog=true` 时，`log inference get` 才可能返回请求/响应正文；失败请求（如限流阶段即被拒者）往往仅保留错误码与错误文本，甚至仅有元数据——取不到正文时在报告注明证据粒度。

## 4. 步骤 4（交叉核对）

- `quota check` 全为 0/0：当下 5 分钟无调用属正常，**不代表配额健康**；该命令返回的是瞬时值，历史峰值应以步骤 2 的小时值折算。返回无 status 字段，余量看用量/限额列。
- `quota history` 有变更记录但都在窗口外：不构成失败根因，如实注明即可，不引申。
- 非默认空间的监控返回默认空间数据（平台限制，源案例 2.6.2 实测观察）：只汇总能独立查询的空间，其余写进报告的覆盖说明，不要混口径。2.15.0 是否仍如此本轮未复测。
- 规则表中没有覆盖失败模型 429/5xx/失败率的规则：即「高失败率却无告警」的原因；补建告警写入建议（写操作，交由相关人员执行）。

## 5. 模型名与定性

- 真实账号模型名常带账号专属哈希后缀（形如 `-<12位hex>`）：一律从 `monitor models` 返回值复制全名，手拼裸名会命中"模型名/地域不对"假定性。
- 定性只看该模型最高频错误码（判据表见 SKILL.md 步骤 5 链接的文件）；把低频错误码写进结论属于"个别掩盖整体"，按禁止项处理。

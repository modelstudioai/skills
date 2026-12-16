# 固定窗口重放与独立复核

重放要复用原报告的业务对象和事件窗口。当前状态会随时间变化，重放时的观察区间必须重新记录。不要把旧日报、期望的活跃 ID 或计数交给巡检 Agent。

## 重放同一个 24 小时窗口

优先新开巡检 Session，沿用手工试跑的四个运行变量。将原来的 prompt 换成下列完整多行消息，示例日期请替换为报告中的真实窗口。

```text
执行本轮会话巡检并生成 Markdown 报告。
WINDOW_START=2026-06-01T02:00:00+08:00
WINDOW_END=2026-06-02T02:00:00+08:00
```

如需用已有的**独立测试 Deployment** 验证版本绑定，先确认它没有定时触发，在其 `initial_events` 的 user.message 中临时写入以上三行。保存原声明，按入口中的变更流程展示计划并确认后应用。核对绑定的巡检 Agent 版本、目标、环境、Vault 和启动消息后再预览。

```bash
bl managed-agent deployment get --deployment-id "$DEPLOYMENT_ID" --output json
bl managed-agent deployment run --deployment-id "$DEPLOYMENT_ID" --dry-run --output json
```

用户确认此次运行及可能产生的费用后，将 `--dry-run` 换成 `--yes`。记录返回的 `run_id`，再由 Run 详情取巡检 Session ID。若 `session_id` 尚未生成，检查此 Run 的状态，不重复触发。完成或失败后都要核查测试配置，按授权和原计划恢复通用启动消息。不能把固定日期留在定时部署上。此次手动 Run 不计入定时验收。

## 从 CLI 重新计算

1. 在本地创建全新的私有临时目录，显式切换到该目录。沿用已确认的 Profile、目标业务 ID 和完整 `BAILIAN_BASE_URL`。以下导入只写临时 State，禁止对生产项目执行。若只是查看现有报告，不做此步骤。
2. 逐条执行。`state show` 的 `remote_id` 必须与 `TARGET_AGENT_ID` 一致。若有出入，停止并核对工作空间。

```bash
bl managed-agent init --agent-name target
bl managed-agent state import --address bailian.agent.target --remote-id "$TARGET_AGENT_ID" --output json
bl managed-agent state show --address bailian.agent.target --output json
```

3. 从真实报告取带时区的 START 和 END。枚举指向目标的全部会话。只对事件限制时间。每个业务 SID 都要查详情，独立于事件查询是否成功。

```bash
bl managed-agent session list --agent target --limit 100 --output json
bl managed-agent session event list --session-id "$SID" --created-at-gte "$START" --created-at-lte "$END" --order asc --limit 100 --output json
bl managed-agent session get --session-id "$SID" --output json
```

两种列表各自维护游标。每次从各自上一页取 `next_page`，原样传递，包括上一页为空的情况。仅在有游标时使用下列续页形式。

```bash
bl managed-agent session list --agent target --limit 100 --page "$NEXT_PAGE" --output json
bl managed-agent session event list --session-id "$SID" --created-at-gte "$START" --created-at-lte "$END" --order asc --limit 100 --page "$NEXT_PAGE" --output json
```

- 按退出码、完整 stdout JSON、数组类型、布尔值 `has_more` 和游标进展检查每页。末页必须 `has_more=false` 且无游标。失败最多再试两次，不重复提交数据。记录未完成范围，禁止用缺页得出零事件结论。
- 会话按 ID 去重，核对归属。事件仅在同一 SID 内按稳定 ID 去重，缺 ID 时按已接受的数组元素计数。对每个 SID 存储完整性、条数、错误证据、详情结果与观察起止，最多并发 4 个请求。
- 对每个 SID 检查详情的 `id` 和 `agent_id`。从详情顶层 `status` 和 `attributes.stop_reason.type` 分组，缺字段写「未提供」，失败或未读写「未知（详情未取得）」。不要用列表的旧状态回填详情失败项。
- 校验枚举数等于活跃数、无事件数与事件未完成数之和，也等于详情成功数加失败或未查数，且等于各状态组之和。对比活跃 ID 集合、每个 ID 的事件数、事件总数、窗口错误和当前待办。两次观察间新增会话或状态切换要按实际时间解释，保留两份结果。
- 可见的 error、非零退出码或异常才支撑错误条目。检查审批批次和调用标识是否相符。缺字段不能推断审批超时、停滞或原操作已恢复。对 02:00 边界的同一事件，区分本窗口计数与跨日新增。

## 验收记录

| 检查 | 通过条件 |
|---|---|
| 文件来源 | Run 的 deployment_id 匹配，session_id 对应巡检会话，文件 scope.id 和文件名同时匹配。下载到独立目录，UTF-8 可读，含规定五节。 |
| 固定重放 | 业务目标和 24 小时窗口相同，枚举与事件计数有独立依据。跨轮观察标记为独立重放。 |
| 观察时间 | 两端带 +08:00，开始不晚于结束。Run 有实际起止时，转换后核对「Run 开始 ≤ 最早详情读取 ≤ 最晚详情返回 ≤ Run 结束」，考虑时间精度。没有详情查询时按实记录。 |
| 触发来源 | 在 Run 详情及其 attributes 中找真实来源字段和 started_at、finished_at。缺项写待核实，不能用 created_at、触发时刻或 cron 倒推。手工 Session 无 Run 时不做 Run 区间断言。 |
| 持续运行 | 连续两天有独立、成功、来源为 scheduled 的 Run，窗口在北京时间 02:00 衔接，均有本次报告。调度延迟不顺延窗口。 |
| 差异处置 | 原件原样保留。另记业务 SID、字段、两次取值和读取时刻、受影响范围、证据和下一步。缺页或可见性不足时不得判为全部通过。 |

日常先看「采集限制」和「需要介入的会话」。按业务正常处理时长调整阈值时，同时更新提示词、验收要求和部署绑定的版本，重新以固定窗口核验。

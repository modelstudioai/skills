# 实测问题与排错

## 问题 1：Managed Agent API 404 —— 端点错误

**症状**：`GET https://dashscope.aliyuncs.com/api/v1/agentstudio/agents` → `HTTP 404`。

**原因**：`agentstudio` 不在主域名上。

**处理**：用工作空间专属端点
`https://<workspace_id>.<region>.maas.aliyuncs.com/api/v1/agentstudio`
（`workspace_id` 形如 `llm-xxxx`，region 如 `cn-beijing`）。填 `bailian.baseUrl` 或 `bailian.workspaceId`。

---

## 问题 2：`--skill-dir` 报 "Create-only cannot adopt or reconcile existing skill"

**症状**：上传本地 zip/dir 时，当**远端已存在同名 skill**（自己刚传过、或上一次重试已成功），报

```
Scoped create failed: Create-only cannot adopt or reconcile existing skill "xxx" on provider 'bailian'.
Choose a new name, or use a normal apply/import workflow to manage the existing resource.
```

**原因**：定向创建（`agent create` / `skill create`）是
**create-only** 语义：远端同名资源存在时，它**按设计拒绝复用**并报上面这条错。
可查 `@openagentpack/sdk` 的 `adoptOnConflict()` / `createOnlyExistingResourceError()`：
`opts.createOnly` 为真且遇 ConflictError 时直接抛错；仅**全量 apply** 会经 `findExistingByNames` → `resource_adopted` 自动接管（adopt）。
而 SDK 的 `createSkill()` 对一份 skill 只发**一次** `POST /skills`（只有 `SKILL_FILE_NOT_FOUND` 会退避重试 1/2/4/8s），不存在"两次 POST"。

**三种正确处理**：
1. **改名**（新 skill 才走上传）：把 SKILL.md frontmatter 的 `name` 换成新名字 → `--skill-dir` 就能创建。
2. **按 id 绑定已有**（推荐）：`bl managed-agent skill list --source all --all --output json` 找到 `id`，然后 `agent create --skill <id>`（官方加 `--type official`）。
3. **走 IaC 领养**：`bl managed-agent state import --address bailian.skill.<key> --remote-id <id>` 后用常规 `plan` / `apply`。

**本项目怎么做**：默认用 `scripts/upload_skill_api.js`——自己 `POST /files` → 轮询 `available` → `POST /skills`，
拿到 `skill_id` 后用 `--skill <skill_id>` 建 Agent；同名且 **active** 时直接复用，天然幂等。
状态机与官方 SDK 对齐：文件 `available`=就绪 / `rejected|type_rejected`=失败，超时 120s；
skill 版本 `active`=就绪 / `rejected|deleted`=失败，超时 360s——与 `@openagentpack/sdk` 的 `classifyFileScan` / `classifySkillScan` 一致。）

**混合类型例外**：一个 Agent 同时挂载**官方 + 自定义** skill 时，必须使用 `--skill-dir`；详见问题 7。
命令细节与“为什么这样设计”以 `bailian-managed-agent` skill 的「Scoped single-resource create」为准。

**附带现象**：失败重试会在 `agents.yaml` 留下 `xxx-2/-3` 待创建声明，跑 `scripts/cleanup.js` 清掉
它**只改本地 YAML**，既不是 `state rm` 也不是 `destroy`，不动远端。

---

## 问题 3：`--instructions` 传 Windows 绝对路径 → 系统提示词被写成路径字符串

**症状**：远端 Agent 的 `system` 字段是 `D:\...\instructions\nature-reader.md` 而不是提示词内容。

**原因**：CLI 只解析 `./`、`../` 或 POSIX 绝对路径；Windows 反斜杠绝对路径被当成字面文本。

**处理**：一律传**相对路径**：`--instructions ./instructions/<slug>.md`（相对 `agents.yaml` 所在目录）。
批量跑完可用 `bl managed-agent plan` 复核，必要时修正后 `apply --yes` 更新。

---

## 问题 4：`session run` 环境问题

| 症状 | 原因 | 处理 |
|---|---|---|
| `Agent 'x' has no environment declared and --environment was not specified` | Agent 不绑环境，环境在会话期传入 | 加 `--environment <env名>` |
| `POST /sessions` → `404 {"code":"not_found"}` | `environment_id` 传错或传了名称 | 使用真实 id（`GET /environments`）；CLI 表格中的 id 列会被**截断显示**，不可手工誊抄 |

另外 `POST /agents/{id}/archive` 是**归档**（没有 DELETE，会 405）；归档后从列表消失，等同于清理。

---

## 问题 5：钉钉附件签名 URL 2 小时过期

**症状**：`curl` 下来的是 XML：`<Code>AccessDenied</Code><Message>Request has expired</Message>`，
`unzip` 报 `End-of-central-directory signature not found`。

**处理**：批量前重跑 `discover.js` 刷新链接；`prepare.js` 已内置"下载失败→重取单条记录→重试一次"。

---

## 问题 6：CLI 会话 600s 客户端超时，服务端仍在执行

**症状**：`Exit code: 5`，`Session did not complete within the timeout (600 seconds)`。
此时若直接按"失败"处理，会漏掉一条已完成任务，且**成本按中途快照记账偏低**。

**处理**：用状态判断，而不是 CLI 退出码：

```
会话跑通 = status == "idle" && stop_reason.type == "end_turn" && usage.output_tokens > 0
skill 真被读取 = 事件里有 tool_call 且 JSON 中出现 "skills/"
```

`pipeline.js recover` 补回结论，`pipeline.js costs` 补正成本就是干这个。

---

## 问题 7：多 Skill Agent —— `--type` 为**全局**参数，混合类型必须改用其他命令形式

**症状**：一个 Agent 同时挂官方 skill 与自定义 skill，如果写成
`--skill <官方id> --type official --skill <自定义id>`，自定义那个也会被当成 `official`；
plan 阶段**不报错**（schema 仅校验 `type ∈ {official,custom}`），延至 apply 阶段才暴露（如 `Skill不存在`）。

**依据**：官方文档明确 “`--type` applies to every `--skill` value (default: custom)”；
而 YAML/API 是**逐条带 type** 的（`skills: [ { type: official, skill_id: X }, { type: custom, skill_id: Y } ]`）。

**处理**（本项目 `pipeline.js` 已自动选路，可用 `node scripts/pipeline.js argv` 核对）：

| 组合 | 命令形式 |
|---|---|
| 全官方 | `--skill A --skill B --type official` |
| 全自定义 | `--skill A --skill B`（默认 custom） |
| **混合** | 官方 `--skill A --type official` + 自定义 **`--skill-dir <相对目录>`**（文档保证 `--skill-dir` 恒为 custom，且 `--type` 不作用于它） |

混合模式下**不得**预先上传自定义 skill：一旦预上传，将触发问题 2 的 create-only 报错。

---

## 问题 8：必须使用游标（`--all`），单页会静默丢失数据

- `environment list`：本工作空间实测 **152 个**环境，而 REST `/environments?limit=50` 只给第一页 50 个
  （带 `next_page`）。只看第一页就可能在“找不到 dev”时随使挑第一个。→ 用 `--all`，或自己翻页。
- 同理适用：`agent list` / `skill list` / `session event list`（长会话事件可能超 200 条）。
- 所有游标都是**不透明字符串**，只能原样回传 `--page <cursor>`，不要当页码递增。
- JSON 信封形状各异：`agent list → {agents, has_more, next_page}`；`skill list → {source, skills}`；
  `session run → {session_id, provider, agent, events}`。

---

## 问题 9：绑定的 skill 版本 ≠ catalog 的 `latest_version`

Agent 实际绑定的是**最新 active 版本**（CLI 在 create/update 时会 `GET /skills/{id}/versions` 挑最新 active）。
实测：`video-remake` catalog 显示 `latest_version=1.3`（状态 `checking`），而实际绑定的是 **1.2**。

→ 回填「关联Skill」/「版本」不要用 catalog 的 `latest_version`，改用远端真值：
`bl managed-agent agent get --agent-id <id> --output json` → `skills[].version` / `version`。
另外：**非 active** 的同名 skill（`rejected` / `deleted` / `checking`）不能复用，本项目已过滤
（实测工作空间里有 48 个非 active 同名项，含 `rejected` 的 `travel`、`k12-smart-teacher`）。

---

## 问题 10：`轮播图intros` 无法回填 —— 需**永久图片 URL**，四种方案均不可行

`轮播图intros` 存的是 `[{"img":"<永久URL>","tag":"<标签>"} × 3]`（前 33 行是人工上传到阿里云 CDN 的 `img.alicdn.com` 链接）。
生成的图**没法直接填进去**，实测四条通道：

| 通道 | 实测结果 |
|---|---|
| 表格附件单元格的 `url`（alidocs2.oss…） | **签名 URL，2 小时后过期**（`Expires` 参数），写进去会失效 |
| 附件单元格的 `resourceUrl`（/core/api/resources/img/…）+ `alidocs.dingtalk.com` | HTTP 200 但返回 **“暂无权限访问”占位图**（552×424），需要鉴权 |
| 生图返回的 URL | 48 小时临时链接 |
| 钉钉 MCP 工具 | 只有 `prepare_attachment_upload`，返回 uploadUrl 与 fileToken与 `prepare_import_upload`，**没有永久 URL 接口** |

**处理**：`介绍轮播图N效果`（附件列）与头像照常自动回填；`轮播图intros` 与 `介绍轮播图N`（url 列，需永久图床）留给用户
——需要先有**稳定图床**（自有 CDN/OSS，或平台的资源上架接口），再把 URL 写进该列。
脚本会在「上架备注」里写明"待补"，不要用会过期的链接充数。

---

## 问题 11：Quick Start 混入英文（Skill 用例为英文所致）

「快速开始（Quick Start）」与「快速开始ability_prompts」为面向使用者的上架文案，**不应出现英文**。
英文来源：`buildPrompts` 直接引用 SKILL.md 中的用例（多数官方 skill 的用例为英文，例如 “Conducting systematic literature review”），
另外 JSON 形式的 `ability_prompts` 里键名 `icon/name/prompt` 也是英文。

**处理**：
- `ability_prompts` 的 JSON **键名必须保留**（结构），只把**值**中文化。
- 英文文案须转为**等义中文**：专有名词改用中文译名或中文描述（SolidWorks→三维建模软件、HTML/CSS/JS→网页样式与脚本、
  Nature→《自然》期刊、Results→结果部分、Logo→标志、API→接口、IRAC→争议—规则—适用—结论框架…）；
  **URL/链接不算英文文案，原样保留**。
- 生成阶段：**默认开启**（`publish.zhText.enabled=true`）——回填前检测到英文即调用文本模型做等义中文化（一次调用覆盖两列；纯中文输入不消耗）。置 false 则仅打印告警、不翻译。
- 存量数据修复：`node scripts/zh_text.js scan`（只读）→ `fix --commit [--only slug]`（分批 LLM 重写 + 写回）。
- 实测：97 行中 **115 个单元格**含英文（48 行 Quick Start + 69 行 ability_prompts，含 URL 与英文用例）。

---

## 其他实测数据（供预估成本用）

- 单个测试会话成本跨度很大：文本类 ¥0.2~3；工程/长流程类 ¥9~30（会跑 20~30 次工具调用、上下文上百万 token）。
- 64 条实测合计约 **¥195**。跑批前须与用户确认预算，不得默认成本低廉。
- 两条超长会话实测：665s / 1265s，输入 189 万 / 227 万 tokens。

---

## 幂等与断点续跑

- `work/run_state.json`：已成功"建+测"的 slug 及其证据 → 重跑自动复用，不重建、不重测。
- `work/written.json`：已回填的 slug → 行记录 id，重跑不重复写行。
- 真的重复了怎么办：按 `标题` 找重复行，用 `delete_records` 删多余的那条
  （本项目误触一次重跑，产生了 14 条重复行，就是这么清掉的）。
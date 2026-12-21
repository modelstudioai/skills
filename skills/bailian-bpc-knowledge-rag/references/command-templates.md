# 未试跑命令模板与参数映射

本文件只供阅读，执行对应步骤时加载。以下是手动命令模板；2026-12-15 对 bailian-cli 2.22.0 做了 help 存在性与 `bash -n` 语法检查，2026-12-16 另用合成测试资料在 **document 分支单库**实跑过一轮（含参数面 `--dry-run`），对应回执标注见「删除与字段检查」一节。multimedia 分支、XLSX 转换、真实业务素材与账单金额仍属未验证；源文档自述 2026-11-13 在 2.9.0 验证但未附逐命令回执，不标成 sourced-case。≥2.8.0 是包声明，2.22.0 的观察不证明该区间内所有版本兼容。

## 目录

- [使用边界与变量](#使用边界与变量)
- [上传与创建](#上传与创建)
- [状态、服务与问答](#状态服务与问答)
- [删除与字段检查](#删除与字段检查)
- [放行与停止条件](#放行与停止条件)

## 使用边界与变量

执行前确认本轮授权、当前版本对应命令帮助和真实参数。模板是 bash/zsh 手动用法；Agent 用参数数组或安全的原生引用传递用户文本，不把文件名或问题拼接为 shell 代码。没有实际值或用户确认时不能执行。参数面核对可用全局 `--dry-run`：它只打印请求计划（含 `<leaseId>` 一类占位）而不发起写入，2026-12-16 实测 `doc upload --dry-run` 不产生数据中心文件。

下列大写变量表示本轮已核实值，不提供任何默认个人值：CONFIG、WORKSPACE_ID；DOC_FILE_A/B、MEDIA_FILE_A/B（批准的本地文件）；DOC_ID_A/B、MEDIA_ID_A/B（各自上传返回 fileId）；DOC_KB_NAME、MEDIA_KB_NAME、DOC_SERVICE_NAME、MEDIA_SERVICE_NAME（本轮命名）；CHUNK_SIZE（已确认）；INDEX_ID、JOB_ID、AGENT_ID（同一分支本次真实返回）；QUESTION（本次已定验收题）。两文件仅示例，按白名单调整数量，不要求固定五个文件。

ID 只使用本次实际返回值，形态占位符为：文件 `file_<32位hex>_<工作区后缀>`、知识库 `<pipelineId>`、导入任务 `<ingestionId>`、服务 `aid-<实际返回后缀>`。它们只是结构占位符，不作为可执行实值，也不跨库复用。

每个业务命令使用同一已核实 config 与 workspace，不自动写全局配置或切默认环境。本文件的裸命令用于用户手动填写；调用归因走全局 `--biz-from <source>`（2026-12-16 实测存在），按单次调用传入技能名与版本，不在全局 shell 环境保留归因。

## 上传与创建

仅上传注册，不带 index-id、wait 或 category 自动扩围。help 声明 file 与 tag 可重复；主流程只按批准文件传递 file。

**上传前置门**：`DOC_FILE`／`MEDIA_FILE` 只能来自当前已批准清单，不接受执行中新发现的目录文件。调用前核对 `execution-plan.json` 的 `manifest_sha256` 与保留的批准清单字节摘要一致，并对本次拟上传的每个条目逐项复核路径、类型、范围、大小与内容摘要。任一项不符或复核不足就不调用上传，也不用当前重算的摘要覆盖批准值。

Agent 只按复核通过的条目构建 argv：一个文件对应一个 `--file` 参数值，不使用目录、通配符或拼接 shell 字符串。下面两段双文件模板只是数量示例——零文件不运行，单文件或多文件按已批准条数生成。

离线前置门的执行顺序（是流程约束，不是新增 CLI 命令）：

```text
读取批准计划与其清单，不修改旧确认记录
校验保存的清单字节摘要 == 计划中的 manifest_sha256
对每个 approved 条目：用获准本地能力复核路径/类型/范围/大小/内容摘要
任一复核不足或发生实质变化 -> 停止，保存差异；不发送上传
仅用复核通过且属于当前分支的条目构造 argv，调用一次既有上传命令
保存实际回执；只有映射与成功状态全部满足才允许下游
```

```bash
bl knowledge doc upload \
  --config "$CONFIG" --workspace-id "$WORKSPACE_ID" \
  --file "$DOC_FILE_A" --file "$DOC_FILE_B" \
  --tag "业务文档" --output json
```

```bash
bl knowledge doc upload \
  --config "$CONFIG" --workspace-id "$WORKSPACE_ID" \
  --file "$MEDIA_FILE_A" --file "$MEDIA_FILE_B" \
  --tag "音视频" --output json
```

先检查每个文件的真实返回，再使用它们的 fileId；模板不能保证返回结构在以后版本不变。2026-12-16 实测返回 `files[]`（`path`/`fileId`）与 `skipped[]`，fileId 形如 `file_<32位hex>_<工作区后缀>`，与批准路径可按 path 一一对应。

```bash
bl knowledge create \
  --config "$CONFIG" --workspace-id "$WORKSPACE_ID" \
  --name "$DOC_KB_NAME" --description "经批准的文档资料问答" \
  --knowledge-type document --knowledge-scene basic_document_qa \
  --chunk-size "$CHUNK_SIZE" \
  --doc-id "$DOC_ID_A" --doc-id "$DOC_ID_B" --output json
```

```bash
bl knowledge create \
  --config "$CONFIG" --workspace-id "$WORKSPACE_ID" \
  --name "$MEDIA_KB_NAME" --description "经批准的音视频内容问答" \
  --knowledge-type multimedia --knowledge-scene basic_multimedia_qa \
  --doc-id "$MEDIA_ID_A" --doc-id "$MEDIA_ID_B" --output json
```

create 的 doc-id 可重复，且与 category-id 互斥；本包不使用 category 导入，防止夹带未批准文件。知识库名称 help 为 1–20 字符、工作区内唯一；描述为 1–500 字符。每库至少一个数据源；创建与导入一旦返回 ID 即记录，不因尚未就绪重复建库。

2026-12-16 实测补充：除 `data.pipelineId`/`data.ingestionId`/`data.status` 外，响应还带顶层 `resources[]`（含现成的 `cleanup.command`）与 `notices[]`；`KNOWLEDGE_BILLING` 与 `KNOWLEDGE_RESOURCE_CREATED` 出现在 **stderr**，其中明确提示“后续步骤失败也仍计费”。退出码 0 时这两条也可能同时出现，按已创建资源记录，不当作失败，也不当作回滚。

## 状态、服务与问答

INDEX_ID 为当前库 pipelineId，JOB_ID 为这个库本次 ingestionId，不能只传其一。两库分别执行，不能交换任务 ID。

```bash
bl knowledge doc status \
  --config "$CONFIG" --workspace-id "$WORKSPACE_ID" \
  --index-id "$INDEX_ID" --job-id "$JOB_ID" --output json
```

上述是单次只读查询。需分页时按实际总量使用当前 help 的 page-number/page-size，取齐全部文件；需要等待时先约定窗口与间隔，非零退出立即停，不盲目增大 timeout。不能仅按源文档的固定“30 分钟”判断失败或重建。

必要且获授权的单库文件状态补查：

```bash
bl knowledge doc list \
  --config "$CONFIG" --workspace-id "$WORKSPACE_ID" \
  --index-id "$INDEX_ID" --page-number 1 --page-size 100 --output json
```

doc list 默认每页 10，help 声明普通模式最大 100；第一页示例不是全量结果，按实际总量继续分页。有 details 时 page-size 最大 10，不能沿用 100。

```bash
bl knowledge service create \
  --config "$CONFIG" --workspace-id "$WORKSPACE_ID" \
  --name "$DOC_SERVICE_NAME" --scene chat \
  --description "经批准的资料范围内问答" \
  --index-id "$INDEX_ID" --output json
```

多媒体服务采用同构命令，替换为 MEDIA_SERVICE_NAME 及媒体库 INDEX_ID；不能绑定尚未就绪或未授权的库。选 chat 不是 search；不带未知模型设置，服务端默认也不等于质量已验证。

```bash
bl knowledge chat \
  --config "$CONFIG" --workspace-id "$WORKSPACE_ID" \
  --agent-id "$AGENT_ID" --agent-version beta \
  --message "$QUESTION" --output json
```

每题一次真实模型调用，消耗额度或计费。help 声明问答使用 API Key、beta 调用草稿配置；默认正式版与 beta 不混用。输出可能为 SSE/流式事件，需解析本次实际结构并收集完整最终答复、真实引用及存在的 usage，不把单个中间事件当最终答案。

2026-12-16 实测：`--output json` 聚合为 `answer`/`docs[]`/`tools[]`/`phases[]`/`usage`/`events[]`/`request_id`。**必须把 stderr 重定向留存**——出现过一次 exit 1 且 stdout 为 0 字节的瞬时失败，报错只走 stderr，丢弃后无法归因。重试不是根因修复，且每次重复调用都要计入预算并写进回执。草稿服务默认 `enable_citation=false`，`answer` 正文可能不含内联引用标记，引用改从 `docs[]`（含 `file_id`、`title`、`content`、`knowledge_base_id`）取证。

## 删除与字段检查

删除属于可选后续操作，未取得具体资源 ID、范围与不可逆后果的确认时不执行。当前 help 要求高风险确认，且删库不影响数据中心文件、也不删问答服务。下面不是主流程自动收尾：

```bash
# 仅在用户已明确确认本库的永久删除后使用 yes
bl knowledge delete \
  --config "$CONFIG" --workspace-id "$WORKSPACE_ID" \
  --index-id "$INDEX_ID" --yes --output json
```

2026-12-16 实测：`knowledge create` 会自动附带一个 `<库名>_知识问答` 服务并直接置为 deployed（无需 deploy 调用），所以清理至少要覆盖三类资源——库、自动附带的服务、手动创建的草稿服务；数据中心文件另算。

```bash
# 均仅在用户已明确确认对应资源与不可逆范围后使用 yes
bl knowledge service delete \
  --config "$CONFIG" --workspace-id "$WORKSPACE_ID" \
  --agent-id "$AGENT_ID" --yes --output json
bl knowledge file delete \
  --config "$CONFIG" --workspace-id "$WORKSPACE_ID" \
  --file-id "$FILE_ID" --yes --output json
```

删除结果用只读命令复核，不只看退出码：`knowledge info` 应返回 not found，`service get` 应返回 “rag-agent not exist”，`file get` 应返回 “Cant find out file”。注意 `service list` 必须带 `--scene chat|search`，否则 exit 2 且错误只出现在 stderr。

响应材料必须标来源层级：`source_example` 是历史文档给出的结构样例，`synthetic_fixture` 是离线合成的测试响应，`live_receipt` 是本次真实请求的回执。前两者不能证明当前账户、当前 CLI 或服务端支持该结构；只有 `live_receipt` 才能记录实际观察到的 envelope、字段与事件形态。下表结构源自 `source_example`；2026-12-16 的 document 分支单库实跑已把上传、建库、导入状态、服务创建与问答五行升级为 `live_receipt`，但仅限该账号、该地域、该分支，multimedia 与 XLSX 行仍无 live 证据。

| 动作 | 来源文档给出的响应样例（source_example） | 必须核对 |
| --- | --- | --- |
| 上传 | files 数组中 path/fileId；skipped 数组 | 与批准路径一一对应，失败/跳过不算成功 |
| 建库 | data.pipelineId、data.ingestionId、data.status | 两 ID 为真实返回；PENDING 不代表就绪 |
| 导入状态 | ingestion_message、rows 中 doc_name/status/message | 优先用 `rows[].doc_id` 做映射，`doc_name` 会去重或同名；`total_count` 给分母，仍要逐页取齐 |
| 服务创建 | data.agent_id、agent_name、agent_status | 真实服务 ID、当前库绑定、draft/beta 状态；绑定用 `service get` 只读确认 `kb_search_configs[].id` |
| 问答 | 文本或流式事件 | 完整答案、真实引用（`docs[]`）、可用用量 `usage.input/output/total_tokens`；费用另核验 |

上表只是源案例的结构示例，以实际返回为准，不是本轮观察到的服务端 JSON 契约。字段漂移或必需值缺失时保存脱敏原响应，标注不能核验的动作并停止对应下游；不依次猜 `data`／`result`／`body` 等 envelope，不给缺失 ID 填默认值，也不为“探结构”发送未经授权的写请求。模拟响应不得进入“实际资源 ID”栏；后续真实验证只更新实际观察到的字段与日期，不把整张表一次性改成“已验证”。

## 放行与停止条件

以下是处理实际响应时的判据，不是新的服务端 JSON 契约，也不新增重试、模型或上传开关。

| 动作 | 放行条件 | 必须停止／不得判通过 |
| --- | --- | --- |
| 上传 | 按实际响应建立 `entry_id`/摘要 → 路径 → `fileId` 映射；每个计划文件各成功一次，分支不混用 | `skipped` 非空、缺 `fileId`、路径对不上、出现未请求文件或部分失败——即使 exit 0 也停下游；映射不唯一时记录并核实，不把同一 ID 复制给其他文件 |
| create | 数据源只来自当前分支批准且上传成功的 `fileId`；实际返回 `pipelineId` 与 `ingestionId` 后立即存档 | 缺任一 ID、来源跨分支或状态不确定；不靠名字猜 ID、不换名重复创建。PENDING 只表示仍待就绪 |
| status/list | 本库本任务对应、实际分页取齐；计划文件全部可对应且 FINISH，总任务 COMPLETED | 少页、漏文件、数量不符、同名无法区分或非终态；不能仅按 `doc_name` 或“行数等于计划数”判覆盖正确 |
| service create | 真实服务 ID、草稿状态及当前库绑定有实际响应或已授权只读证据支持 | 没有绑定证据时不得只凭请求参数宣称绑定已核实；不虚构服务字段、不自行发布 |
| chat | 读取实际事件结构，收齐最终答案与引用；结合调用前预期逐题判定，有 usage 则记录 | 只有中间事件、无最终答复、引用不支撑或事实错误；exit 1 且 stdout 为空按失败停手，不静默重试；usage 未知写未知，不当成成功答案或零费用 |
| delete | 具体库/服务/文件 ID 与范围已确认，且有成功回执及只读复核支持 | exit 7、报错或仅有确认提示都不算删除成功；删库不等于删服务或数据中心文件；不承诺所有数据已清空或费用立即归零 |

若当前响应不足以区分两个同名文件，就把覆盖标为未核验并等待针对性只读授权，不自行调用未验证的命令去补字段。create 已返回 ID 但导入未就绪时，不得继续 service create。

源码案例的分段限制、文件大小、地域、耗时、额度和价格必须按执行时实际接口或明确的当前资料核对。help 只证明命令/flag 存在，不证明跨 flag 组合被接受、服务权限有效、额度可用或结果正确。

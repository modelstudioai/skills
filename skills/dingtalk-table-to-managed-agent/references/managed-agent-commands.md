# bl managed-agent 命令与易错点：本流程用到的部分

> **本文件只是本流程的命令速查，不是 `bl managed-agent` 的完整文档。**
> 完整命令、flags、`agents.yaml` 结构、Safety guardrail、Credential / Deployment / Session 用法，
> **详细请参考 `bailian-managed-agent` skill**：`~/.pi/agent/skills/bailian-managed-agent/SKILL.md`
> 及其 `reference/index.md`、`reference/managed-agent.md`（安装 bl CLI 时随 `bl skill init` 一并安装）。
> 两者不一致时，以 `bailian-managed-agent` 为准。

## 1. 本项目 agents.yaml 的形态

脚本在 `projectDir`（默认 `<workDir>/agents-project`）里维护 `agents.yaml` + `agents.state.json`：
`agents.yaml` 是声明，事实源，`agents.state.json` 记录已创建的远端 id。**所有 bl 命令都在这个目录下执行。**

`scripts/lib.js` 里的 `ensureEnvironment()` 会在首次运行时写入：

```yaml
version: "1"
providers:
  bailian:
    api_key: ${DASHSCOPE_API_KEY}
    base_url: ${BAILIAN_BASE_URL}
defaults:
  provider: bailian
environments:
  dev:                       # 复用工作空间已有环境，避免 apply 时重复创建
    environment_id: env_xxx
    config: { type: cloud, networking: { type: unrestricted } }
agents: {}
skills: {}
```

关键点：**environment 用 `environment_id` 显式"认领"已有环境，并且 `state import` 一次**，否则
`bl managed-agent plan/apply` 会显示 `+ environment.dev`，否则会尝试再建一个。

## 2. 创建单个 Agent（scoped create）

```bash
bl managed-agent agent create \
  --name "显示名" --model performance \
  --description "描述" \
  --instructions ./instructions/<slug>.md \      # 相对路径（见问题 3）
  --skill <official_skill_id> --type official \  # 绑官方 skill（用 id，不是 display name）
  --tool bash --tool read --tool write --tool edit --tool glob --tool grep \
  --yes
```

- **不带 `--yes` 只预览**：生成 YAML key 与定向 plan。高风险写操作，必须先给用户看预览再 `--yes`。
- 绑定已有自定义 skill：`--skill skill_xxxx`（默认 custom）。
- 本地 zip/目录上传并绑定：`--skill-dir <dir|zip>` —— 仅当该名字在远端**不存在**时可用；已存在会报
  create-only 错（见问题 2、问题 7）。`--type` 仅作用于 `--skill` 的 id，对 `--skill-dir` 无效。
- **多 skill**：`--skill` / `--skill-dir` 都可重复；但 **`--type` 是全局的**，混官方+自定义时必须
  官方走 `--skill --type official`、自定义走 `--skill-dir`（本项目由 `pipeline.js` 自动选路）。

用本项目脚本核对将要执行的完整命令（只读，不联网）：

```bash
node scripts/pipeline.js argv                # 打印每条记录的 bl 命令行
```

**安全闸门**：`pipeline.js run` 在**首个** Agent 正式创建前，会先执行一次**不带 `--yes`** 的
scoped plan 预览并打到日志，不写 YAML、不建资源，对齐 `bailian-managed-agent` 的
“先展示预览再让用户确认”。可用 `run.previewFirst=false` 关掉。

## 3. 跑会话：真实测试会话

```bash
bl managed-agent session run --agent "<agents.yaml 里的 key>" --environment <env名> \
  --prompt "..." --no-stream --output json
```

- `--output json` 会返回 `{ session_id, provider, agent, events }` —— **直接拿 `session_id`**，
  不用再用 `/sessions?agent_id=` 反查（那是竞态来源；本项目已改为直读 session_id，REST 仅作兜底）。
- 必须给 `--environment`，否则报 `Agent 'xxx' has no environment declared`。
- 会流式等到会话结束；**长任务可能 600s 客户端超时**（`Exit code: 5`），此时服务端通常仍在跑并会正常结束 → 用 `pipeline.js recover` / `costs` 从 API 补回结论与成本。
- `--agent` 传的是 **YAML 里的 key**（中文标题或规范化后的 key，如 `高质感-html质感ppt-4`），不是远端 display name。

## 4. 其他有用命令

| 目的 | 命令 |
|---|---|
| 看差异 | `bl managed-agent plan` |
| 应用变更 | `bl managed-agent apply --yes`（高风险，需用户确认） |
| 清理本地跟踪 | `bl managed-agent state rm --address bailian.agent.<key> --yes`（只改本地 state，**不是** destroy） |
| 认领远端已有资源 | `bl managed-agent state import --address bailian.environment.dev --remote-id env_xxx`（skill 同理：`bailian.skill.<key>`） |
| 读单个 Agent 真值 | `bl managed-agent agent get --agent-id <id> --output json` → `version` 与 `skills[].version` |
| 列 Agent | `bl managed-agent agent list --all --output json` → `{agents, has_more, next_page}` |
| 列会话事件 | `bl managed-agent session event list --session-id <id> --all --output json`（`session events` 是兼容别名） |
| 列环境 | `bl managed-agent environment list --all --output json`（**必须 `--all`**，见问题 8） |
| 列官方/自定义 skill | `bl managed-agent skill list --source all --all --output json` → `{source, skills}`；自定义目录的 source 值是 `custom` |
| 下载 skill 内容 | `bl managed-agent skill download --skill-id <id> --skill-version <v> --output-file x.zip [--force]`（默认不覆盖已有文件） |
| 诊断导出 | `bl managed-agent session export --session-id <id>`（只导元数据，会脱敏凭证字段） |

> 本项目 `lib.js` 的 `listRemoteSkills()` / `ensureEnvironment()` / `getAgent()` 都优先走上面这些官方命令
> （沿用 `bl` 的鉴权链，支持 `--api-key`/profile，自动跟随游标）；命令不可用时回退 REST。

## 5. REST 直连：脚本里在用的部分

仅在官方命令不可用的场景使用（主要为 **skill 上传**，见问题 2）。base = `<专属端点>/api/v1/agentstudio`：

| 用途 | 方法与路径 |
|---|---|
| 传文件 | `POST /files`（multipart，字段名 `file`）→ 轮询 `GET /files/{id}` 直到 `status=available`（超时 120s） |
| 建 skill | `POST /skills` body `{"file_id":"..."}`（可能先 500 `SKILL_FILE_NOT_FOUND`，需退避重试 1/2/4/8s）→ 轮询 `GET /skills/{id}/versions/{v}` 到 `active`（超时 360s） |
| 列 skill | `GET /skills?source=official\|customer&limit=100[&page=<next_page>]`（自定义目录参数就是 `customer`，与 CLI 实现一致） |
| 列 Agent / 会话 | `GET /agents?limit=100`、`GET /sessions?agent_id=<id>&limit=5`、`GET /sessions/{id}` |
| 会话事件 | `GET /sessions/{id}/events?limit=200`；`tool_call` 事件证明 skill 真被读取 |
| 列环境 | `GET /environments?limit=100[&page=...]`（**必须翻页**） |
| 归档 Agent | `POST /agents/{id}/archive`（**没有 DELETE**，405） |

REST 直连是官方命令的兜底（上传 skill、按最终用量校正成本、判定会话是否真的跑通）。
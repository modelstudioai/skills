# 百炼 CLI（bl）安装与鉴权 —— 前置条件之二

## 1. 安装

```bash
npm install -g bailian-cli     # 本项目用 2.3.0 验证
bl --version
bl skill init                  # 整包安装 bailian-* skills（含 bailian-protocol / bailian-managed-agent）
```

- Node.js ≥ 18.17.0；**只用 npm**（不要 pnpm/yarn）。
- `bl skill init` 是整包安装。只装单个业务 skill 会导致 `bailian-protocol` 缺失，后续相对路径读取失败。
- 装完后应能看到 **`bailian-managed-agent`**（本流程建/测托管 Agent 的权威参考）：

  ```bash
  bl skill list --output json | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{const j=JSON.parse(s);
    for (const k of ["bailian-managed-agent","bailian-protocol","bailian-cli"])
      console.log(k, (j.skills.find(x=>x.name===k)||{}).status)})'
  ```

  `installed` = 已装且最新；`outdated` = 已装但 registry 有新版（**不算缺失**，可照常跑；想更新执行 `bl skill update`，先问用户）；
  `not-installed` / 找不到 = 真的缺，执行 `bl skill init`。
- 该 skill 位于 agent 的 skills 目录（如 `~/.pi/agent/skills/bailian-managed-agent/`），内含 `SKILL.md` + `reference/index.md` + `reference/managed-agent.md`；
  `bl managed-agent` 的完整命令、flags、Safety guardrail 以它为准。`scripts/check_env.js` 会校验它是否已安装。

## 2. 版本预检（每次开工前）

skill 里记录的版本（本目录 `SKILL.md` frontmatter 的 `metadata.version`）应与 CLI 一致：

```bash
bl --version
npm view bailian-cli version
```

- 若本地旧于 npm 最新：**先问用户是否 `bl update`**，不要静默升级。
- `bl update` 会顺带刷新已装 skills。

`scripts/check_env.js` 会做这个比对并在不一致时给出提示。

## 3. 鉴权

```bash
bl auth status
bl auth login --api-key <key>            # 普通 API Key / Token Plan
bl auth login --console                  # 浏览器登录：国内站；国际站加 --console-site international
```

- Managed Agent 走 **API Key**（`--api-key` > `DASHSCOPE_API_KEY` > `bl auth login` 的 active profile）。
- 本 skill 的脚本从以下位置取 API Key：环境变量 `DASHSCOPE_API_KEY` → `~/.bailian/config.json` 的 `api_key`。
- `bl config show --output text` 打印的是**脱敏** key（`sk-9...795a`），不能用来当密钥，需读配置文件或环境变量。

## 4. Managed Agent 端点：最常见问题

`agentstudio` 系列 API **不在** `dashscope.aliyuncs.com` 上，而在**工作空间专属端点**：

```
https://<workspace_id>.<region>.maas.aliyuncs.com/api/v1/agentstudio
```

- `workspace_id` 形如 `llm-example`（`bl config show` 里的 `workspace_id`，或控制台工作空间 ID）。
- region 常见为 `cn-beijing`。
- 对照排错：
  - `https://dashscope.aliyuncs.com/api/v1/agentstudio/agents` → **404**
  - `https://<ws>.<region>.maas.aliyuncs.com/api/v1/agentstudio/agents` → **200**：正确端点

在配置里填 `bailian.baseUrl` 或 `bailian.workspaceId`（脚本会自动拼出上面的 URL）。

## 5. 常用查询

```bash
bl managed-agent agent list                     # 已有 Agent
bl managed-agent skill list --source official   # 官方 skill
bl managed-agent skill download --skill-id <id> --skill-version <v> --output-file x.zip
bl managed-agent environment list               # 运行环境
bl managed-agent state list                     # 本地跟踪的资源
```

（这些命令的细节与更多用法见本目录 `managed-agent-commands.md`。）
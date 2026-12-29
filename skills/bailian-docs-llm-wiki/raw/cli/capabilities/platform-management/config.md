---
source_url: https://help.aliyun.com/zh/model-studio/cli/config
---

# 配置与工具

阿里云百炼 CLI 鉴权配置、Profile 管理、模型市场、文件上传等通用工具命令速查。

在终端管理 CLI 鉴权配置、切换 Profile、浏览模型市场、上传文件以及使用其他通用工具。

> **重要**
>
> 任意命令追加 `--help` 可查看完整参数说明，例如 `bl config show --help`。全部接受文件 URL 的参数也接受本地路径——CLI 会自动上传到临时存储（有效期 48 小时），无需手动托管为 URL。全局参数可放在完整命令路径之前，例如 `bl --config token-plan auth status`；命令专属参数和凭证参数仍需放在命令路径之后。本文命令明细以 bl 2.16.0 为基准核实；`bl update` 行为以 bl 2.24.0 为基准核实；`bl workspace init` 行为以 bl 2.25.0 为基准核实；`bl file url` 以 bl 2.25.0 为基准核实；`bl ticket` 行为以 bl 2.27.0 为基准核实；`bl doctor` 行为以 bl 2.30.0 为基准核实；`bl auth login --oauth` 会话恢复与只读查询重试以 bl 2.27.1 为基准核实；固定共享域名时的业务空间地址校验以 bl 2.28.0 为基准核实。

<a id="鉴权管理"></a>

## 鉴权管理

<a id="bl-auth-login-oauth"></a>

### bl auth login --oauth

使用阿里云 OAuth 授权登录，获取控制台与 OpenAPI 凭据。无需鉴权。该方式需要 CLI 2.16.0 及以上版本。

**语法**

<a id="code-block"></a>

```bash
bl auth login --oauth [--console-region <region>] [--no-browser] [--client-id <id>] [--authorization-url <url>] [--scope <scope>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--oauth` | switch | 是 | 使用阿里云 OAuth 登录 |
| `--console-region <region>` | string | 否 | 控制台地域，默认 cn-beijing |
| `--no-browser` | switch | 否 | 不打开浏览器，打印授权链接；授权后把完整回调 URL 粘回当前 CLI 会话 |
| `--client-id <id>` | string | 否 | 覆盖内置的 OAuth 应用 ID |
| `--authorization-url <url>` | string | 否 | 覆盖内置的 OAuth 授权地址 |
| `--scope <scope>` | string | 否 | OAuth 授权范围；高级参数，通常无需修改 |

**示例**：登录

<a id="code-block-2"></a>

```bash
bl auth login --oauth
```

**示例**：在无法打开浏览器的环境中登录

<a id="code-block-3"></a>

```bash
bl auth login --oauth --no-browser
```

-   OAuth 应用 ID、授权地址和换票端点已内置，首次登录无需再传 `--client-id` 和 `--authorization-url`；需要覆盖时再使用。
-   命令使用授权码与 PKCE 获取 OAuth 凭据，再换取 STS；STS 同时用于控制台和 OpenAPI 调用。
-   浏览器模式使用本机回环地址，端口可能随机，但协议、主机和路径必须匹配，CLI 仅接受 `/oauth/callback`。`--no-browser` 默认使用 `http://127.0.0.1:12345/oauth/callback`，不监听本地端口，浏览器提示连接失败属正常；把地址栏中完整回调 URL（含 `code` 和 `state`）粘回同一个 CLI 会话即可。SSH 使用 `ssh -t user@host 'bl auth login --oauth --no-browser'`，Docker 使用 `docker exec -it`。这是交互式人工授权，不是设备码登录或无人值守的 CI 鉴权；终端无法隐藏回显时，回调 URL 可能显示在终端。
-   自 CLI 2.22.0 起，在类 Unix 系统上使用 `--oauth --no-browser` 时，可在隐藏输入的回调 URL 提示处按 `Ctrl+Z` 取消本次登录并恢复终端。
-   该方式不会创建模型 API Key；模型调用仍需配置 API Key。
-   OAuth 凭据以明文保存在配置目录的 `oauth/` 下，请妥善保管，不要共享或备份到不受保护的位置；`bl auth logout --aliyun` 可撤销。
-   OAuth 刷新被中断后，下次命令会重新读取已保存的凭证，优先采用其他进程已续期的会话；仅剩旧令牌时会自动再试一次，只有服务端拒绝令牌时才需要重新登录。

<a id="bl-auth-login"></a>

### bl auth login

使用 API Key、控制台浏览器登录、OpenAPI AK/SK 或阿里云 OAuth 进行认证（多种凭证可共存）。无需鉴权。

**语法**

<a id="code-block-4"></a>

```bash
bl auth login --api-key <key> | --console [--no-browser | --token-stdin --console-region <region>] | --open-api [--no-browser] [--console-site <site>] [--access-key-id <id> --access-key-secret <secret>] | --oauth [--console-region <region>] [--no-browser]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--api-key <key>` | string | 否 | 要校验并保存的模型 API Key |
| `--base-url <url>` | string | 否 | 与 --api-key 一并校验并保存的模型 API Base URL |
| `--console` | switch | 否 | 通过浏览器登录。需要时使用 --console-site international。登录时不创建 API Key；首次模型调用会自动创建普通 API Key 并解析业务空间地址，显式传入 --api-key、--base-url 或凭据参数时不会自动创建。订阅计划必须使用 --api-key 登录 |
| `--no-browser` | switch | 否 | 与 --console、--open-api 或 --oauth 同用，只打印地址和提示信息，不自动打开浏览器；配合 --oauth 时把完整回调 URL 粘回当前 CLI 会话 |
| `--token-stdin` | switch | 否 | 与 --console 同用，从标准输入读取并校验一个控制台访问令牌；需要 --console-region，不拉起浏览器或本地服务 |
| `--console-region <region>` | string | 否 | 控制台网关地域，例如 cn-beijing、ap-southeast-1 |
| `--console-site <site>` | string | 否 | 控制台站点：domestic、international；同时作用于 --console 和 --open-api 引导 |
| `--open-api` | switch | 否 | 打开 AK/SK 配置引导页；同时提供 --access-key-id 和 --access-key-secret 时直接校验并保存凭证 |
| `--oauth` | switch | 否 | 使用阿里云 OAuth 登录；OAuth 应用 ID 和端点已内置 |
| `--access-key-id <id>` | string | 否 | 要保存的阿里云 Access Key ID |
| `--access-key-secret <secret>` | string | 否 | 要保存的阿里云 Access Key Secret |

**示例**：通过浏览器登录

<a id="code-block-5"></a>

```bash
bl auth login --console
```

**示例**：打开 AK/SK 配置引导页

<a id="code-block-6"></a>

```bash
bl auth login --open-api
```

**示例**：保存已有的 AK/SK

<a id="code-block-7"></a>

```bash
bl auth login --open-api --access-key-id LTAI5txxxxxxxxxxxxxxxx --access-key-secret xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

-   AccessKey ID 和 Secret 都未提供时，`--open-api` 打开 AK/SK 配置引导页；两者都提供时直接校验并保存。只提供其中一个时会报错。
-   引导页需要账号具备 RAM 管理员权限。每个 RAM 用户最多创建 2 个 AccessKey，达到上限时先在 RAM 控制台删除一个。
-   无法打开浏览器时，加 `--no-browser` 只打印引导地址和后续命令；国际站加 `--console-site international`。
-   `bl auth status` 和需要 OpenAPI 凭据的命令在凭据缺失时会提示 `bl auth login --open-api`。
-   无法拉起浏览器时，可使用 `bl auth login --console --no-browser` 打印登录链接，或通过 `--token-stdin` 从标准输入导入访问令牌。
-   自 CLI 2.23.0 起，`bl auth login --console` 不再在登录时创建 API Key。保存控制台登录后，首次模型调用会自动创建一个普通 API Key 并存入当前 Profile，同时为 HappyWan、Prime 等模型解析业务空间地址；显式传入 `--api-key`、`--base-url` 或凭据参数时不会自动创建。需要立即拿到 Key 的脚本，可先运行一次模型命令，或用 `bl auth login --api-key` 导入。
-   OpenAPI AK/SK 按“命令参数 → `BAILIAN_ACCESS_KEY_ID` / `BAILIAN_ACCESS_KEY_SECRET` → 百炼配置 → `ALIBABA_CLOUD_ACCESS_KEY_ID` / `ALIBABA_CLOUD_ACCESS_KEY_SECRET`”的顺序整组解析，不跨来源拼接字段。STS 令牌使用同一来源的 `BAILIAN_SECURITY_TOKEN`、配置项 `security_token` 或 `ALIBABA_CLOUD_SECURITY_TOKEN`。
-   控制台业务命令不接受临时 AK/SK 参数。控制台令牌缺失或过期时，CLI 会用可用的 AK/SK 自动获取令牌；每个请求最多换取一次。
-   控制台令牌在请求中被服务端拒绝时，只读查询（工作空间列表、免费额度、模型列表、套餐用量）会用同一 OAuth 身份重新换取令牌并重试一次；写操作和其他请求不会自动重试，下次命令再准备凭证。
-   当模型需要业务空间专属地址（例如 `bl music`、`bl speech generate`、使用 HappyWan 的 `bl video generate` 或 `bl video ref`，以及 Prime 模式）且 Profile 中固定了共享域名作为 base URL 时，CLI 会在自动创建 API Key 之前报用法错误，不会先创建 Key 再失败。请改用 `--base-url` 指定业务空间的 API Host，或登录控制台并指定业务空间 ID。

<a id="bl-auth-status"></a>

### bl auth status

显示当前认证状态。无需鉴权。

**语法**

<a id="code-block-8"></a>

```bash
bl auth status
```

该命令仅支持全局参数。

**示例**：以 JSON 输出当前认证状态

<a id="code-block-9"></a>

```bash
bl auth status --output json
```

-   展示阿里云 OAuth 会话，以及 OAuth 托管的控制台与 OpenAPI 凭证。

<a id="bl-auth-logout"></a>

### bl auth logout

清除已保存的凭证；完整退出还会清除模型 Base URL，并撤销 OAuth 会话。无需鉴权。

**语法**

<a id="code-block-10"></a>

```bash
bl auth logout [--console | --open-api | --aliyun] [--dry-run]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--console` | switch | 否 | 仅清除控制台 access\_token，保留 api\_key |
| `--open-api` | switch | 否 | 仅清除 OpenAPI AK/SK/STS 凭证，保留其他凭证 |
| `--aliyun` | switch | 否 | 仅撤销并清除阿里云 OAuth 会话 |

**示例**：仅清除控制台凭证

<a id="code-block-11"></a>

```bash
bl auth logout --console
```

**示例**：仅撤销阿里云 OAuth 会话

<a id="code-block-12"></a>

```bash
bl auth logout --aliyun
```

<a id="bl-auth-generate-access-token"></a>

### bl auth generate-access-token

使用 OpenAPI 凭据生成 CLI Access Token。无需鉴权。默认复用已保存的 OpenAPI 凭证（含 OAuth 托管会话）；仅在未保存凭证时需要通过参数提供 AK/SK。

**语法**

<a id="code-block-13"></a>

```bash
bl auth generate-access-token [--access-key-id <id>] [--access-key-secret <secret>] [--security-token <token>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--access-key-id <id>` | string | 否 | 阿里云 Access Key ID；仅在未保存 OpenAPI 凭证时需要 |
| `--access-key-secret <secret>` | string | 否 | 阿里云 Access Key Secret；仅在未保存 OpenAPI 凭证时需要 |
| `--security-token <token>` | string | 否 | 要保存的阿里云 STS Security Token（可选） |

**示例**：复用已保存的 OpenAPI 凭证生成 CLI 访问令牌

<a id="code-block-14"></a>

```bash
bl auth generate-access-token
```

**示例**：使用 AK/SK 生成 CLI 访问令牌

<a id="code-block-15"></a>

```bash
bl auth generate-access-token --access-key-id LTAIxxxxx --access-key-secret xxxxx --security-token <token>
```

<a id="配置管理"></a>

## 配置管理

<a id="bl-config-set"></a>

### bl config set

设置配置项。无需鉴权。

**语法**

<a id="code-block-16"></a>

```bash
bl config set --key <key> --value <value>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--key <key>` | string | 是 | 配置项名称（language、base\_url、output、output\_dir、timeout、watermark、api\_key、api\_key\_capabilities、access\_token、access\_key\_id、access\_key\_secret、security\_token、default\_\*\_model、workspace\_id、skill\_fanout） |
| `--value <value>` | string | 是 | 要设置的值 |

**示例**：设置语言为中文

<a id="code-block-17"></a>

```bash
bl config set --key language --value zh-CN
```

-   `skill_fanout` 设为 `false` 后，`bl skill init`、`bl skill add` 和 `bl skill update` 只安装到 `~/.bailian/skills`，不链接编程 Agent；显式指定 `--agent` 时仍会安装到该 Agent。

<a id="bl-config-show"></a>

### bl config show

显示当前配置。无需鉴权。

**语法**

<a id="code-block-18"></a>

```bash
bl config show
```

该命令仅支持全局参数。

**示例**：以 JSON 输出当前配置

<a id="code-block-19"></a>

```bash
bl config show --output json
```

-   展示 API Key 与 Base URL 的生效来源。请求使用的两者来自不同配置源时，会给出提示。

<a id="bl-config-list"></a>

### bl config list

列出配置 Profile 并显示当前激活项。无需鉴权。

**语法**

<a id="code-block-20"></a>

```bash
bl config list
```

该命令仅支持全局参数。

**示例**：以 JSON 输出配置概览

<a id="code-block-21"></a>

```bash
bl config list --output json
```

<a id="bl-config-use"></a>

### bl config use

设置当前激活的配置 Profile。无需鉴权。

**语法**

<a id="code-block-22"></a>

```bash
bl config use --name <name>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <name>` | string | 是 | 已有 Profile 名称，或 default |

**示例**：切换到指定配置文件

<a id="code-block-23"></a>

```bash
bl config use --name token-plan
```

<a id="bl-config-ui"></a>

### bl config ui

打开用于管理配置 Profile 的本地 Web UI。无需鉴权。

**语法**

<a id="code-block-24"></a>

```bash
bl config ui [--port <port>] [--no-open]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--port <port>` | number | 否 | 监听端口（默认：随机可用端口） |
| `--no-open` | switch | 否 | 不自动打开浏览器 |

**示例**：启动本地配置管理界面

<a id="code-block-25"></a>

```bash
bl config ui --port 8787
```

<a id="bl-config-agent"></a>

### bl config agent

配置编程 Agent 使用 DashScope API。无需鉴权。

**语法**

<a id="code-block-26"></a>

```bash
bl config agent --agent <name> (--base-url <url> | --region <region>) (--api-key <key> | --key <encoded>) --model <model>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--agent <name>` | string | 是 | 目标 Agent：claude-code, qwen-code, opencode, openclaw, hermes, codex, pi |
| `--base-url <url>` | string | 否 | API Base URL |
| `--region <region>` | string | 否 | 模型服务地域（例如 cn-beijing、ap-southeast-1）；将转换为 --base-url。仅用于 Token Plan |
| `--api-key <key>` | string | 否 | API Key |
| `--key <encoded>` | string | 否 | 来自 Web 控制台的混淆 API Key（以 "o1\_" 开头）；将解码为 --api-key |
| `--model <model>` | string | 是 | 默认模型名称 |
| `--context-window <tokens>` | number | 否 | 仅 OpenClaw：模型上下文窗口 Token 数（默认：256000） |
| `--wire-api <api>` | string | 否 | 仅 Codex：通信协议（默认：responses）。"chat" 仅适用于旧版 Codex <= 0.80.0 |

**示例**：配置 Agent 使用 DashScope API

<a id="code-block-27"></a>

```bash
bl config agent --agent claude-code --base-url https://dashscope.aliyuncs.com/apps/anthropic --api-key sk-xxxxx --model qwen3-max
```

-   Codex 默认使用 responses 协议，通过 `~/.codex/bailian-cli-provider-auth.mjs` 读取专用凭证文件 `~/.codex/bailian-cli-auth-<id>.json`，不再写入 Codex 全局 `~/.codex/auth.json`。需要 Codex ≥ 0.118.0 且 PATH 中有 Node.js；已配置旧版时重跑 `bl config agent --agent codex` 完成迁移。
-   `--wire-api chat` 仅用于旧版 Codex ≤ 0.80.0，密钥写入 `config.toml`，请妥善保护该文件。
-   版本探测不执行项目目录或相对 PATH 条目中的 `codex`（含符号链接目标）；此类安装按版本未知处理。

<a id="输出与诊断"></a>

## 输出与诊断

默认输出格式为 text。使用 `--output json`、`DASHSCOPE_OUTPUT=json` 或在配置中设置 `output` 切换到 JSON。

-   JSON 模式在 stdout 返回完整业务结果。警告、诊断信息和错误以 JSONL 单独写入 stderr，便于脚本和 Agent 分别解析。
-   quiet 模式只隐藏进度和过程提示，保留完整结果、警告及错误。设置 `DASHSCOPE_QUIET=1` 可以开启 quiet。原先依赖 quiet 提取 ID、路径或回答的脚本，改为读取 JSON 字段。
-   `--introspect` 输出机器可读的命令结构（JSON）后退出，便于 Agent 发现命令和参数。
-   `bl alert`、`bl monitor` 和 `bl log` 的业务结果默认使用 JSON，即使 Profile 配置为 text。需要文本输出时显式传入 `--output text` 或设置 `DASHSCOPE_OUTPUT=text`。
-   交互式登录、本地配置 UI 和 Pipeline 事件流使用 text 输出。语音流式输出需要 JSON 时，通过 `--out` 指定保存文件。

<a id="诊断与支持"></a>

## 诊断与支持

以下命令用于问题诊断与阿里云工单管理。`bl ticket` 各命令需要阿里云 OpenAPI 凭证：交互使用优先执行 `bl auth login --oauth`，其 STS 凭证可用；也可传入 `--access-key-id`、`--access-key-secret` 和可选的 `--security-token`，对应环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID`、`ALIBABA_CLOUD_ACCESS_KEY_SECRET`、`ALIBABA_CLOUD_SECURITY_TOKEN`。`--uid <uid>` 指定工单所属的阿里云账号，默认当前调用账号。工单端点跟随 `--console-site`：国内站使用 `workorder.aliyuncs.com`，国际站使用 `workorder.ap-southeast-1.aliyuncs.com`，两站工单不互通。

<a id="bl-doctor"></a>

### bl doctor

离线执行本机体检。无需鉴权。

**语法**

<a id="code-block-28"></a>

```bash
bl doctor [flags]
```

该命令仅支持全局参数。

-   检查 PATH、版本、兼容性、配置与凭证存在性，并读取磁盘上的 Agent 技能链接与托管 MCP 注册。
-   离线设计：不探测凭证有效性、网络可达性或 MCP 连通性。
-   JSON 报告的 `findings[]` 使用固定 `id`、`status`、`reasonCode`；`pass`、`warn`、`fail` 的 `reasonCode` 为 null，`unknown` 说明未判断原因。仅顶层 `fail` 令退出码为 1，退出码 0 不代表每项已验证。

**示例**：输出 JSON 格式的本机体检报告

<a id="code-block-29"></a>

```bash
bl doctor --output json
```

<a id="bl-doctor-account"></a>

### bl doctor account

以只读查询报告账号侧字段。按来源需要 API Key 鉴权。

**语法**

<a id="code-block-30"></a>

```bash
bl doctor account [--model <model>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model>` | string | 否 | 检查该精确模型的免费额度、限流与近期样本 |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API Base URL |
| `--console-region <region>` | string | 否 | 控制台网关地域（例如 cn-beijing、ap-southeast-1） |
| `--console-site <site>` | string | 否 | 控制台站点：domestic、international |
| `--console-switch-agent <uid>` | number | 否 | 委托访问时切换的 Agent UID |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：`BAILIAN_WORKSPACE_ID`） |
| `--access-key-id <key>` | string | 否 | 阿里云 Access Key ID（环境变量：`ALIBABA_CLOUD_ACCESS_KEY_ID`） |
| `--access-key-secret <key>` | string | 否 | 阿里云 Access Key Secret（环境变量：`ALIBABA_CLOUD_ACCESS_KEY_SECRET`） |
| `--security-token <token>` | string | 否 | 阿里云 STS Security Token（环境变量：`ALIBABA_CLOUD_SECURITY_TOKEN`） |

**示例**：查询账号身份、工作空间与额度

<a id="code-block-31"></a>

```bash
bl doctor account --output json
```

-   未指定工作空间时只读取第一页；席位与共享套餐明细受分页影响。账号 ID 来自 Console loginInfo。
-   控制台字段需要已持有的会话（静态令牌或 OAuth 缓存）；不会换取或刷新 Console 令牌，缺少会话时报告 not\_run。单个字段失败不遮蔽其他字段。
-   未传 `--model` 时免费额度读取有上限的目录样本，而非全部模型。
-   近期用量、日志与指标投递等遥测字段仅在支持的控制台地域提供；其他地域显示为不适用。

<a id="bl-doctor-agent"></a>

### bl doctor agent

检查技能安装链接与托管 MCP 注册（离线）。无需鉴权。

**语法**

<a id="code-block-32"></a>

```bash
bl doctor agent [--host <id>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--host <id>` | string | 否 | 按 ID 检查单个 Agent 宿主（取值未知时列出已知 ID） |

**示例**：检查指定 Agent 宿主的技能链接与托管 MCP 注册

<a id="code-block-33"></a>

```bash
bl doctor agent --host claude-code
```

-   离线设计：从磁盘读取技能链接与托管 MCP 注册，不启动任何 Agent、不安装或重新链接技能、不探测 MCP 连通性。

<a id="bl-doctor-auth"></a>

### bl doctor auth

在线核对百炼凭证。按来源需要 API Key 鉴权。

**语法**

<a id="code-block-34"></a>

```bash
bl doctor auth [--type <api-key|console|openapi>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--type <type>` | string | 否 | 要核验的凭证类型：api-key \| console \| openapi（默认：全部） |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API Base URL |
| `--console-region <region>` | string | 否 | 控制台网关地域（例如 cn-beijing、ap-southeast-1） |
| `--console-site <site>` | string | 否 | 控制台站点：domestic、international |
| `--console-switch-agent <uid>` | number | 否 | 委托访问时切换的 Agent UID |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：`BAILIAN_WORKSPACE_ID`） |

**示例**：核验 API Key

<a id="code-block-35"></a>

```bash
bl doctor auth --type api-key
```

-   会访问网络：探针为只读且不计费（模型列表与单个工作空间页），不刷新令牌，也不写入配置。
-   缺少、过期、不可读和权限拒绝分别报告；凭证存在性由 `bl doctor` 检查，服务端有效性由本命令核对。
-   OpenAPI 凭证暂无可用的安全探针，报告为未核验，而非视为有效。

<a id="bl-doctor-ask"></a>

### bl doctor ask

从一条消息完成百炼咨询与报错诊断。未配置 API Key 且消息包含错误码或 HTTP 状态码时，基于已安装的 `bailian-docs-llm-wiki` 完全离线路由；配置 API Key 时由 qwen4-max 规划取证并自动选定 1–30 天的回溯窗口，属于付费调用，结论附带文档引用。

**语法**

<a id="code-block-36"></a>

```bash
bl doctor ask [<question>] [--message <text>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--message <text>` | string | 否 | 要诊断的问题、错误码或服务端报错原文（原样保留）；位置参数 `<question>` 等价于 `--message` |
| `--api-key <key>` | string | 否 | API Key |
| `--base-url <url>` | string | 否 | API Base URL |
| `--console-region <region>` | string | 否 | 控制台网关地域（例如 cn-beijing、ap-southeast-1） |
| `--console-site <site>` | string | 否 | 控制台站点：domestic、international |
| `--console-switch-agent <uid>` | number | 否 | 委托访问时切换的 Agent UID |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：`BAILIAN_WORKSPACE_ID`） |

**示例**：诊断限流报错

<a id="code-block-37"></a>

```bash
bl doctor ask --message "Why are my calls failing with 429?"
```

**示例**：直接输入问题

<a id="code-block-38"></a>

```bash
bl doctor ask "Does qwen4-max support prime mode?"
```

-   回溯窗口由 Agent 在 1–30 天内自动选定（默认 7 天），没有时间参数。
-   未命中错误码时不臆测解释；离线模式不发起网络请求。
-   每条回答末尾会附一条按问题预填的工单命令，仅在对回答不满意时执行，提交时会要求确认。

<a id="bl-doctor-export"></a>

### bl doctor export

从最近一次或指定的诊断报告导出脱敏支持包。无需鉴权。

**语法**

<a id="code-block-39"></a>

```bash
bl doctor export [--report <path>] [--out <path>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--report <path>` | string | 否 | 要导出的报告 JSON（默认：最近一次保存的诊断） |
| `--out <path>` | string | 否 | 输出文件（默认：bailian-doctor-export.json） |

**示例**：导出最近一次诊断的支持包

<a id="code-block-40"></a>

```bash
bl doctor export
```

**示例**：从指定报告导出支持包

<a id="code-block-41"></a>

```bash
bl doctor export --report ./report.json --out ./support-package.json
```

-   支持包仅包含错误码、请求 ID 与检查摘要，不包含请求/响应体和鉴权头，导出前可预览检查。

<a id="bl-ticket-product"></a>

### bl ticket product

列出接受工单的阿里云产品，按产品目录分组。

**语法**

<a id="code-block-42"></a>

```bash
bl ticket product [--name <keyword>] [--lang <zh|en|jp>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <keyword>` | string | 否 | 按产品名称模糊匹配 |
| `--lang <zh\|en\|jp>` | string | 否 | 名称与标签的响应语言（默认跟随 CLI 语言） |

**示例**：查询百炼相关产品

<a id="code-block-43"></a>

```bash
bl ticket product --name 百炼
```

<a id="bl-ticket-category"></a>

### bl ticket category

列出指定阿里云产品的问题分类；创建工单时必须提供分类。

**语法**

<a id="code-block-44"></a>

```bash
bl ticket category [--product <id|name>] [--name <keyword>] [--lang <zh|en|jp>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--product <id\|name>` | string | 否 | 来自 `bl ticket product` 的产品 ID 或精确产品名称 |
| `--name <keyword>` | string | 否 | 按分类名称模糊匹配 |
| `--lang <zh\|en\|jp>` | string | 否 | 名称与标签的响应语言（默认跟随 CLI 语言） |

**示例**：查询百炼产品的欠费分类

<a id="code-block-45"></a>

```bash
bl ticket category --product 百炼 --name 欠费
```

<a id="bl-ticket-create"></a>

### bl ticket create

创建阿里云工单。属于高风险操作；提交前可先加 `--dry-run` 预览。

**语法**

<a id="code-block-46"></a>

```bash
bl ticket create --product <id|name> --category <id|name> --title <title> --description <text> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--product <id\|name>` | string | 是 | 来自 `bl ticket product` 的产品 ID 或精确产品名称 |
| `--category <id\|name>` | string | 是 | 来自 `bl ticket category` 的问题分类 ID 或精确名称 |
| `--title <title>` | string | 是 | 工单标题 |
| `--description <text>` | string | 是 | 工单描述（纯文本） |
| `--severity <normal\|urgent>` | string | 否 | 严重程度：normal（默认）或 urgent |
| `--email <email>` | string | 否 | 本工单的联系邮箱 |
| `--creator-id <uid>` | string | 否 | 提交账号的 UID（仅代理商场景） |
| `--lang <zh\|en\|jp>` | string | 否 | 名称与标签的响应语言（默认跟随 CLI 语言） |
| `--yes` | switch | 否 | 确认执行此高风险操作 |

**示例**：预览创建工单

<a id="code-block-47"></a>

```bash
bl ticket create --product 18550 --category 53812 --title "ECS backup failed" --description "Backup failed at 02:00" --dry-run
```

**示例**：确认后创建工单

<a id="code-block-48"></a>

```bash
bl ticket create --product 18550 --category 53812 --title "..." --description "..." --severity urgent --yes
```

-   创建请求限每分钟 5 次，暂不支持附件；未加 `--yes` 时不会提交，脚本应停止并请求确认。

<a id="bl-ticket-list"></a>

### bl ticket list

列出阿里云工单。

**语法**

<a id="code-block-49"></a>

```bash
bl ticket list [--status <s,...>] [--keyword <keyword>] [--created-from <date> --created-to <date>] [--ticket-id <id,...>] [--page-number <n>] [--page-size <n>] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--status <s,...>` | string | 否 | 按状态筛选，逗号分隔：assigned、dealing、wait\_feedback、feedback、wait\_confirm、confirmed；支持标签与序号 |
| `--keyword <keyword>` | string | 否 | 按工单描述模糊匹配 |
| `--created-from <date\|ms>` | string | 否 | 创建时间下限，仅在同时传入 `--created-to` 时生效（2026-01-01、2026-01-01 10:00、ISO 8601 或毫秒时间戳） |
| `--created-to <date\|ms>` | string | 否 | 创建时间上限，仅在同时传入 `--created-from` 时生效（格式同上） |
| `--ticket-id <id,...>` | string | 否 | 只返回指定工单 ID，逗号分隔 |
| `--page-number <n>` | number | 否 | 页码（默认：1） |
| `--page-size <n>` | number | 否 | 每页数量（默认：10，范围 10–100） |

**示例**：查看待反馈工单

<a id="code-block-50"></a>

```bash
bl ticket list --status wait_feedback
```

<a id="bl-ticket-get"></a>

### bl ticket get

查看单个阿里云工单的详情。

**语法**

<a id="code-block-51"></a>

```bash
bl ticket get <ticket-id> [flags]
```

**示例**：查看指定工单

<a id="code-block-52"></a>

```bash
bl ticket get 0005PYGCW
```

<a id="bl-ticket-notes"></a>

### bl ticket notes

查看阿里云工单的沟通记录。

**语法**

<a id="code-block-53"></a>

```bash
bl ticket notes <ticket-id> [flags]
```

**示例**：查看工单沟通记录

<a id="code-block-54"></a>

```bash
bl ticket notes 0005PYGCW
```

<a id="bl-ticket-reply"></a>

### bl ticket reply

回复阿里云工单。属于高风险操作；提交前可先加 `--dry-run` 预览。

**语法**

<a id="code-block-55"></a>

```bash
bl ticket reply <ticket-id> (--content <text> | --content-file <path>) [--encrypt] [--yes] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--content <text>` | string | 否 | 纯文本回复内容 |
| `--content-file <path>` | string | 否 | 从 UTF-8 文本文件读取内容（优先于 `--content`） |
| `--encrypt` | switch | 否 | 加密回复内容 |
| `--yes` | switch | 否 | 确认执行此高风险操作 |

**示例**：预览回复工单

<a id="code-block-56"></a>

```bash
bl ticket reply 0005PYGCW --content "The issue is still happening" --dry-run
```

<a id="bl-ticket-reopen"></a>

### bl ticket reopen

填写原因重新打开已关闭的阿里云工单。属于高风险操作；提交前可先加 `--dry-run` 预览。

**语法**

<a id="code-block-57"></a>

```bash
bl ticket reopen <ticket-id> (--content <text> | --content-file <path>) [--yes] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--content <text>` | string | 否 | 纯文本原因 |
| `--content-file <path>` | string | 否 | 从 UTF-8 文本文件读取内容（优先于 `--content`） |
| `--yes` | switch | 否 | 确认执行此高风险操作 |

**示例**：预览重新打开工单

<a id="code-block-58"></a>

```bash
bl ticket reopen 0005PYGCW --content "The problem came back" --dry-run
```

-   重开请求限每分钟 10 次。

<a id="bl-ticket-close"></a>

### bl ticket close

关闭阿里云工单。属于高风险操作；关闭后技术支持将停止处理该工单，可使用 `bl ticket reopen` 重新打开。

**语法**

<a id="code-block-59"></a>

```bash
bl ticket close <ticket-id> [--yes] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--yes` | switch | 否 | 确认执行此高风险操作 |

**示例**：预览关闭工单

<a id="code-block-60"></a>

```bash
bl ticket close 0005PYGCW --dry-run
```

<a id="bl-ticket-evaluate"></a>

### bl ticket evaluate

评价已完成的阿里云工单。属于高风险操作。

**语法**

<a id="code-block-61"></a>

```bash
bl ticket evaluate <ticket-id> --solved <true|false> --score <1-5> [--content <text>] [--yes] [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--solved <true\|false>` | string | 是 | 工单是否解决该问题 |
| `--score <1-5>` | number | 是 | 星级评分，1–5 |
| `--content <text>` | string | 否 | 评价内容 |
| `--yes` | switch | 否 | 确认执行此高风险操作 |

**示例**：预览评价工单

<a id="code-block-62"></a>

```bash
bl ticket evaluate 0005PYGCW --solved true --score 5 --content "Thanks" --dry-run
```

<a id="通用工具"></a>

## 通用工具

<a id="bl-file-upload"></a>

### bl file upload

将本地文件上传到 DashScope 临时存储（保留 48 小时）。需要 API Key 鉴权。

**语法**

<a id="code-block-63"></a>

```bash
bl file upload --file <path> --model <model>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--file <path>` | string | 是 | 要上传的本地文件（图片、视频或音频） |
| `--model <model>` | string | 是 | 目标模型名称（文件将与该模型绑定） |

**示例**：上传图片文件并绑定模型

<a id="code-block-64"></a>

```bash
bl file upload --file photo.jpg --model qwen3-vl-plus
```

-   根据当前模型 Endpoint 选择上传服务。官方临时上传仅支持北京和新加坡地域；不支持的地域和 Token Plan 会明确报错。
-   显式指定自定义上传代理时，不再按 Key 类型提前拒绝。
-   本地文件上传到临时 OSS 时遵循 `--timeout`。

<a id="bl-file-url"></a>

### bl file url

将控制台业务文件 Key 解析为文件 URL。需要 Console 鉴权。

**语法**

<a id="code-block-65"></a>

```bash
bl file url --file-key <key>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--file-key <key>` | string | 是 | 控制台业务文件 Key，不是已有的 URL 或 oss:// URI |
| `--console-region <region>` | string | 否 | 控制台网关地域（例如 cn-beijing、ap-southeast-1） |
| `--console-site <site>` | string | 否 | 控制台站点：domestic、international |
| `--console-switch-agent <uid>` | number | 否 | 切换代理访问的 Agent UID |
| `--workspace-id <id>` | string | 否 | 工作空间 ID（环境变量：BAILIAN\_WORKSPACE\_ID） |

**示例**：解析控制台业务文件 Key

<a id="code-block-66"></a>

```bash
bl file url --file-key example-file-key
```

**示例**：预览解析请求

<a id="code-block-67"></a>

```bash
bl file url --file-key example-file-key --dry-run
```

-   使用控制台域鉴权和选定的控制台范围。
-   业务文件 Key 不是 `bl file upload` 返回的 DashScope 临时 `oss://` URI。
-   如果已经有文件 URL，直接使用即可，无需运行此命令。
-   仅解析地址并返回服务字段，不下载文件、不写本地文件，也不计算固定过期时间。
-   选定的工作空间会在业务请求前解析为控制台身份，覆盖本次调用的 `--console-switch-agent`。解析失败会中止查询；dry-run 仅预览此步骤。

<a id="bl-model-list"></a>

### bl model list

浏览百炼模型市场中的模型系列，或查看模型详细信息。无需鉴权。

**语法**

<a id="code-block-68"></a>

```bash
bl model list [--model <model>] [--page <n>] [--page-size <n>] [--provider <p>] [--capability <c>] [--feature <f>] [--input-modality <m>] [--output-modality <m>] [--include-deprecated] [--enrich]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model>` | string | 否 | 显示指定模型系列的完整详情（切换到详情模式） |
| `--page <n>` | number | 否 | 页码（默认：1） |
| `--page-size <n>` | number | 否 | 每页结果数（默认：10） |
| `--provider <p>` | array | 否 | 按提供商筛选（可重复，例如 --provider alibaba --provider deepseek） |
| `--capability <c>` | array | 否 | 按能力代码筛选（TG、Reasoning、VU、IG、VG、TTS、ASR 等） |
| `--feature <f>` | array | 否 | 按特性筛选（function-calling、web-search、structured-outputs 等） |
| `--context-window <w>` | array | 否 | 按上下文窗口范围筛选 |
| `--input-modality <m>` | array | 否 | 限定输入模态（可重复：Text、Image、Video、Audio） |
| `--output-modality <m>` | array | 否 | 限定输出模态（可重复：Text、Image、Video、Audio） |
| `--include-deprecated` | switch | 否 | 包含已下线的模型（默认隐藏） |
| `--enrich` | switch | 否 | 同时获取主干模型的输入参数 Schema（predictConfig，仅详情模式） |

**示例**：筛选阿里云提供的模型

<a id="code-block-69"></a>

```bash
bl model list --provider alibaba
```

-   模型目录和 --enrich 使用的参数 Schema Endpoint 均为公开接口，无需登录控制台。
-   浏览模式会隐藏已下线的模型，可用 --include-deprecated 包含它们；详情模式（--model）始终列出全部版本并标注状态。

<a id="bl-model-search"></a>

### bl model search

按关键词搜索模型目录，按相关度排序。无需鉴权。

**语法**

<a id="code-block-70"></a>

```bash
bl model search --keyword <kw> [--limit <n>] [--provider <p>...] [--capability <c>...] [--feature <f>...] [--context-window <w>...] [--input-modality <m>...] [--output-modality <m>...] [--include-deprecated]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--keyword <kw>` | string | 是 | 与模型 ID、名称、能力、特性和描述匹配的关键词 |
| `--limit <n>` | number | 否 | 最大返回条数（默认：20） |
| `--provider <p>` | array | 否 | 按提供商筛选（可重复，例如 --provider alibaba --provider deepseek） |
| `--capability <c>` | array | 否 | 按能力代码筛选（TG、Reasoning、VU、IG、VG、TTS、ASR 等） |
| `--feature <f>` | array | 否 | 按特性筛选（function-calling、web-search、structured-outputs 等） |
| `--context-window <w>` | array | 否 | 按上下文窗口范围分桶筛选 |
| `--input-modality <m>` | array | 否 | 要求输入模态（Text、Image、Video、Audio） |
| `--output-modality <m>` | array | 否 | 要求输出模态（Text、Image、Video、Audio） |
| `--include-deprecated` | switch | 否 | 包含已下线模型 |

**示例**：搜索名称包含 qwen 的模型

<a id="code-block-71"></a>

```bash
bl model search --keyword qwen
```

-   搜索会扫描完整目录，但默认隐藏已下线模型；传入 --include-deprecated 可包含。
-   模型目录接口公开，无需控制台登录。

<a id="bl-model-code"></a>

### bl model code

输出可直接运行的 SDK 调用示例。无需鉴权。

**语法**

<a id="code-block-72"></a>

```bash
bl model code --model <model> [--sdk <sdk>] [--api <style>] [--lang <lang>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--model <model>` | string | 是 | 要生成示例的模型 |
| `--sdk <sdk>` | string | 否 | SDK 类型：openai（默认）或 dashscope |
| `--api <style>` | string | 否 | API 风格：completions（默认）或 responses |
| `--lang <lang>` | string | 否 | 代码片段语言（默认：python）；传入不支持的值可查看可用列表 |

**示例**：生成 qwen-max 的 Python 示例

<a id="code-block-73"></a>

```bash
bl model code --model qwen-max
```

**示例**：生成 qwen-max 的 curl 示例

<a id="code-block-74"></a>

```bash
bl model code --model qwen-max --lang curl
```

-   文本输出只包含代码片段，可直接重定向到文件；使用 --output json 可同时获取元数据。
-   示例 Base URL 包含 `[workspace-id]` 占位符，需替换为实际 Workspace ID，或设置 BAILIAN\_WORKSPACE\_ID 后使用 DashScope Endpoint。
-   可用组合由模型决定；传入不支持的值可查看该模型的可用列表。

<a id="bl-advisor-recommend"></a>

### bl advisor recommend

为你的使用场景推荐最佳模型（意图分析 → 候选召回 → LLM 排序）。需要 API Key 鉴权。

**语法**

<a id="code-block-75"></a>

```bash
bl advisor recommend --message <text> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--message <text>` | string | 是 | 描述你的需求 |
| `--top <n>` | number | 否 | 推荐数量（默认：3） |
| `--model <model>` | string | 否 | 用于全部阶段的 LLM：Agent、意图分析、评分和解释（默认：qwen-flash-2025-07-28） |
| `--no-agent` | switch | 否 | 跳过 Agent 循环，直接运行确定性推荐引擎 |
| `--trace` | switch | 否 | 把完整的路由和性能追踪写入 stderr |
| `--think` | switch | 否 | 把引擎决策过程写入 stderr |
| `--no-thinking` | switch | 否 | 已弃用的兼容参数，不产生效果；推荐调用始终关闭思考模式 |

**示例**：根据需求预览模型推荐结果

<a id="code-block-76"></a>

```bash
bl advisor recommend --message "我需要一个能够理解图片的聊天机器人"
```

**示例**：跳过 Agent 澄清，直接运行推荐引擎

<a id="code-block-77"></a>

```bash
bl advisor recommend --message "搭建数字人直播" --no-agent
```

-   推荐流程为意图分析 → 路由 → 候选召回 → 评分 → 排序。交互式终端中支持 Agent 澄清和多步骤推荐，推荐结果保留原有 JSON 主结构。
-   `--trace` 和 `--think` 只写入 stderr，不改变 stdout 的推荐结果。

<a id="bl-pipeline-run"></a>

### bl pipeline run

运行 Pipeline 工作流定义。无需鉴权。

**语法**

<a id="code-block-78"></a>

```bash
bl pipeline run --file <path> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--file <path>` | string | 是 | Pipeline 定义文件（YAML/JSON） |
| `--input <json>` | string | 否 | 内联 JSON 格式的运行时输入 |
| `--input-file <path>` | string | 否 | 来自 JSON 文件的运行时输入 |
| `--concurrency <n>` | number | 否 | 最大并行步骤数（默认：1） |
| `--events <format>` | string | 否 | 输出生命周期事件：jsonl |
| `--step-timeout <seconds>` | number | 否 | 默认步骤超时时间，单位为秒 |

**示例**：运行指定工作流定义并传入输入参数

<a id="code-block-79"></a>

```bash
bl pipeline run --file workflow.yaml --input '{"brief":"你好"}'
```

-   `--events jsonl` 使用 text 输出模式，Pipeline 事件流与其他输出格式不能混用。

<a id="bl-pipeline-validate"></a>

### bl pipeline validate

验证 Pipeline 定义但不执行。无需鉴权。

**语法**

<a id="code-block-80"></a>

```bash
bl pipeline validate --file <path>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--file <path>` | string | 是 | Pipeline 定义文件（YAML/JSON） |

**示例**：预览工作流定义验证结果

<a id="code-block-81"></a>

```bash
bl pipeline validate --file workflow.yaml
```

<a id="bl-plugin-install"></a>

### bl plugin install

安装或升级白名单内的 Command Pack。无需鉴权。

**语法**

<a id="code-block-82"></a>

```bash
bl plugin install --package <name[@version]>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--package <name[@version]>` | string | 是 | 白名单内的 Command Pack 包名，以及可选的版本或 Tag |

**示例**：安装指定 Command Pack 包

<a id="code-block-83"></a>

```bash
bl plugin install --package @ali/bailian-plugin-agent
```

<a id="bl-plugin-list"></a>

### bl plugin list

列出已安装的 Command Pack 及其加载状态。无需鉴权。

**语法**

<a id="code-block-84"></a>

```bash
bl plugin list
```

该命令仅支持全局参数。

**示例**：输出已安装插件的 JSON 列表

<a id="code-block-85"></a>

```bash
bl plugin list --output json
```

<a id="bl-plugin-remove"></a>

### bl plugin remove

移除已安装的 Command Pack。无需鉴权。

**语法**

<a id="code-block-86"></a>

```bash
bl plugin remove --name <package>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--name <package>` | string | 是 | 白名单内的 Command Pack 包名 |

**示例**：移除指定 Command Pack 插件

<a id="code-block-87"></a>

```bash
bl plugin remove --name @ali/bailian-plugin-agent
```

<a id="bl-plugin-link"></a>

### bl plugin link

链接白名单内的本地 Command Pack 用于开发。无需鉴权。

**语法**

<a id="code-block-88"></a>

```bash
bl plugin link --path <directory>
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--path <directory>` | string | 是 | 本地 Command Pack 包目录 |

**示例**：链接本地 Command Pack 用于开发

<a id="code-block-89"></a>

```bash
bl plugin link --path ../bailian-plugin-agent
```

<a id="bl-workspace-init"></a>

### bl workspace init

初始化百炼 Workspace 并开通后付费服务。需要 OpenAPI 凭证（AK/SK 或阿里云 OAuth），属于高风险操作。

**语法**

<a id="code-block-90"></a>

```bash
bl workspace init [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--yes` | switch | 否 | 确认执行此高风险操作；未指定时阻断执行（退出码 7） |
| `--access-key-id <key>` | string | 否 | 阿里云 Access Key ID（环境变量：`ALIBABA_CLOUD_ACCESS_KEY_ID`） |
| `--access-key-secret <key>` | string | 否 | 阿里云 Access Key Secret（环境变量：`ALIBABA_CLOUD_ACCESS_KEY_SECRET`） |
| `--security-token <token>` | string | 否 | 阿里云 STS Security Token（环境变量：`ALIBABA_CLOUD_SECURITY_TOKEN`） |

**示例**：预览初始化影响

<a id="code-block-91"></a>

```bash
bl workspace init --dry-run
```

**示例**：确认后初始化百炼 Workspace

<a id="code-block-92"></a>

```bash
bl workspace init --yes
```

**示例**：使用显式密钥初始化百炼 Workspace

<a id="code-block-93"></a>

```bash
bl workspace init --access-key-id <id> --access-key-secret <secret> --yes
```

-   此操作将初始化工作空间、配置权限，并可能开通后付费服务。使用 `--dry-run` 预览，执行时须加 `--yes`；脚本未加 `--yes` 时阻断执行（退出码 7）。
-   默认使用当前已保存的 OpenAPI 凭证（AK/SK 或阿里云 OAuth）；传入 `--access-key-id` 和 `--access-key-secret` 时使用显式密钥。
-   使用线上 OAuth 时，登录时需配置 `--bailiancontrol-host`。若尚未登录控制台，CLI 会使用已保存的 OpenAPI 凭证换取令牌并登录控制台。

<a id="bl-workspace-list"></a>

### bl workspace list

列出全部 Workspace。

**语法**

<a id="code-block-94"></a>

```bash
bl workspace list [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--list <n>` | string | 否 | 限制结果数量 |

**示例**：预览前 5 个 Workspace 列表

<a id="code-block-95"></a>

```bash
bl workspace list --list 5
```

<a id="bl-console-call"></a>

### bl console call

通过 CLI Gateway 调用百炼控制台 API。

**语法**

<a id="code-block-96"></a>

```bash
bl console call --api <api> --data <json> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--api <api>` | string | 是 | API 名称（例如 zeldaEasy.broadscope-bailian.memory-library.getLibraries） |
| `--data <json>` | string | 是 | JSON 字符串格式的请求数据 |

**示例**：调用百炼控制台 API 并传入请求数据

<a id="code-block-97"></a>

```bash
bl console call --api zeldaEasy.bailian-commerce.freeTrial.queryFreeTierQuota --data '{"queryFreeTierQuotaRequest":{"models":["qwen3-max"]}}'
```

<a id="bl-update"></a>

### bl update

将 CLI 更新到最新版本或指定版本。无需鉴权。

**语法**

<a id="code-block-98"></a>

```bash
bl update [--to <version>]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--to <version>` | string | 否 | 安装指定版本而不是最新版本，并持续固定该版本，直到下次不带 `--to` 的更新 |

**示例**：更新到最新版本

<a id="code-block-99"></a>

```bash
bl update
```

**示例**：安装并固定指定版本

<a id="code-block-100"></a>

```bash
bl update --to 0.1.14
```

-   自 CLI 2.23.0 起，`bl update --to <version>` 会持续固定所选版本，后续普通命令不会自动升级该版本；运行不带 `--to` 的 `bl update` 可解除固定并恢复自动更新。
-   普通命令仅在交互式终端中自动更新；CI、管道和 Agent 等非交互运行会保留已安装版本并只提示，需要升级时显式运行 `bl update`。
-   升级失败或无法获取最新版本时返回非零退出码，便于脚本和 Agent 检测失败。
-   查看 JSON 输出中的 `status` 确认更新结果：`updated` 表示已更新，`up-to-date` 表示已是最新，`restored` 表示已恢复旧版本（版本见 `version`），`unchanged` 表示未改动（原因见 `reason`）。命令成功退出不代表已升级到目标版本。
-   不带 `--to` 更新时，若当前版本已被撤回，会替换为仍在发布的最新正式版；若已安装版本更新且仍在发布，则保持不变（`status: unchanged`，`reason: ahead`）。
-   npm 安装更新使用当前配置的 npm registry（`npm_config_registry`、个人级或全局 npmrc，未配置时使用官方源）；版本检查与手动恢复命令同样使用该 registry。二进制安装的版本发现仍走 CDN，未命中时回退官方 npm。
-   撤回版本仅由官方 npm 版本表确认，镜像同步滞后不会触发降级；安装目标须同时存在于当前镜像与官方 npm。
-   镜像发现新版本但官方 npm 不可达时，普通命令只提示、不自动安装，提示 details 带 `official_confirm_required: true`；`bl update` 不安装未确认目标，返回 `status: unchanged`。
-   Windows 的 PowerShell（`.ps1`）入口通过 PowerShell 启动，更新失败时会恢复全部已发布的二进制文件。

运行 `bl --help` 可查看全部命令分组。

<a id="bailian-pre"></a>

### BAILIAN\_PRE

设置环境变量 `BAILIAN_PRE=1` 可将 CLI 路由到预发环境。CLI 会自动将已知的 DashScope、batch DashScope 和工作空间 MaaS 主机改写为对应的预发域名，入口不再拦截命令；如果预发后端未就绪，会按普通请求错误暴露。

-   中国站与国际站均支持该变量，但预发域名不同。
-   例外：`finetune rl` 和 `opd` 在 `BAILIAN_PRE` 下仍使用沙箱 SDK 自带的线上管理面网关。
-   该变量仅影响网络路由，不会修改鉴权凭证或配置项。

**示例**：在预发环境中执行文本对话

<a id="code-block-101"></a>

```bash
BAILIAN_PRE=1 bl text chat --message "测试预发环境"
```

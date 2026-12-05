# 在预发使用百炼训练 CLI

## 识别当前环境，切到预发或切回生产

`bl` 每次启动都读取该进程的 `BAILIAN_PRE`。取值 `1`、`true` 选择预发，未设置、空值、`0`、`false` 选择生产。CLI 忽略首尾空格和大小写，其他值会让业务命令报错。`--config` 选择该环境中的 profile。即使两个环境都使用名为 `pre-cn` 的 profile，也要单独指定环境。

在实际运行任务的终端或 Agent 子进程中，先执行第一行识别继承的环境。后两行分别演示如何为单条命令指定目标。三个探针都只读取本地配置，只输出控制面配置路径。

```bash
bl config show --output json | jq -er '.config_file'
BAILIAN_PRE=1 bl config show --output json | jq -er '.config_file'
BAILIAN_PRE=0 bl config show --output json | jq -er '.config_file'
```

预发路径以 `/pre/control-pre.json` 结尾，生产路径以 `/config.json` 结尾。用户选定环境后，给后续**每条** `bl` 命令加上对应前缀，包括查询、提交和轮询。只授权预发时，命令受限就按下表处理。切回生产用 `BAILIAN_PRE=0`，即使父进程已经导出 `BAILIAN_PRE=1` 也能生效。

访问预发 Console 时，同时选择已确认的站点、地域和网关。下例用已有的北京预发 profile 只读列出工作空间，确认目标空间可见。

```bash
BAILIAN_PRE=1 BAILIAN_PRE_CONSOLE_GATEWAY=https://pre-bailian-cs.console.aliyun.com \
  bl workspace list --config "$profile" --console-site domestic --console-region cn-beijing
```

国际站使用 `--console-site international --console-region ap-southeast-1`，网关设为 `https://pre-bailian-singapore-cs.alibabacloud.com`。使用 `bl auth login --console` 打开原生网页登录时，还须给同一条命令设置 `BAILIAN_PRE_CONSOLE_ORIGIN`，北京为 `https://pre-bailian.console.aliyun.com`，新加坡为 `https://pre-modelstudio.console.alibabacloud.com`。OAuth 和已适配的 OpenAPI 使用对应站点的预发端点。

控制面配置路径只能确认 CLI 选中了哪个环境。模型 API 继续从普通模型配置或环境变量解析 API Key，实际请求地址还取决于 CLI 构建、命令和域名。提交前按下节核对。[CLI 环境选择源码](https://github.com/modelstudioai/cli/blob/457544bf/packages/core/src/config/control-plane.ts#L96-L115)

## 在预发使用 OAuth

CLI 支持中国站北京和国际站新加坡的预发 OAuth。已有同站点、同地域的预发会话时，可先列出工作空间。首次登录先预演，确认本机 CLI 识别目标环境和网关。以北京为例，`pre-cn` 是本例使用的 profile 名。

```bash
BAILIAN_PRE=1 BAILIAN_PRE_CONSOLE_GATEWAY=https://pre-bailian-cs.console.aliyun.com \
  bl auth login --oauth --config pre-cn --console-site domestic --console-region cn-beijing --dry-run --output json
```

查看 `environment` 是否为 `pre`、`plan.console_region` 和 `plan.console_gateway` 是否匹配目标，以及 `missing` 是否为空。缺网关时补同站点的 `BAILIAN_PRE_CONSOLE_GATEWAY`。若预演未返回预发环境或端点与目标不符，先核对当前 CLI 的版本与预发支持，再发起登录。新加坡将 profile、站点、地域、网关分别换为 `pre-sg`、`international`、`ap-southeast-1` 和 `https://pre-bailian-singapore-cs.alibabacloud.com`。浏览器打开该站点的常规阿里云登录域名是预期行为，换票和管理面请求走预发端点。[CLI 预发 OAuth 端点选择](https://github.com/modelstudioai/cli/blob/ae2c61fe/packages/commands/src/commands/auth/aliyun.ts#L146-L222)

用户选择 OAuth 且预演符合预期后，沿用同一条命令，移去 `--dry-run --output json`，由本人在浏览器授权。再用相同的环境变量、profile、站点和地域运行上方的 `bl workspace list`，核对目标 `workspaceId`。预演验证路由，实际空间查询验证访问权限。OAuth 管理 Console 和 OpenAPI 身份；查训练参数等模型 API 时，另行核对[目标空间的模型 API Key](authentication.md#为训练配置模型-api-key)。

## 先确认本机的路由行为

在同一个终端查看 `bl --version`，再用本次学生模型预演只读参数查询。下例的 `profile` 是本次配置名，`base_model` 是目标学生模型。

```bash
BAILIAN_PRE=1 bl finetune opd params --config "$profile" --base-model "$base_model" --dry-run
```

- **返回“此命令没有已确认的预发控制面路由”**。该构建仍有入口限制。RL 和 OPD 的 `authorize` 走预发 Console；下表其余 14 项在入口即被拦截。此时模型 API 也没有统一的自动预发改写，普通 `bl finetune params` 即使允许执行，默认仍可能请求生产域名。`bl dataset validate` 可以在本地校验文件；`bl dataset upload`、`bl finetune text create` 和 `bl deploy text create` 在此类构建中也受入口限制。需要受限能力时联系客户经理，保留预发开关。
- **构建已包含预发路由改写**。按下表核实具体命令。CLI 将已识别的 DashScope、Batch 和工作空间 MaaS 域名分别改写到 `pre-dashscope`、`pre-batch.dashscope` 和 `pre-maas`。国际站和美国站的已识别 DashScope 模型域名也映射到同一个 `pre-dashscope`，未识别的自定义域名会原样保留。预演成功只说明入口接受参数；执行写操作前要核实目标网关、工作空间和该操作在预发的可用性。[CLI 路由变更](https://github.com/modelstudioai/cli/pull/370)

## 已包含路由改写的构建

以下是 `bl finetune` 后的子命令。生产授权与预发授权分别核对。

| 子命令 | 实际路径 | 只授权预发时如何处理 |
| --- | --- | --- |
| `rl run`、`rl cancel` | 沙箱内的 Python SDK 使用内置生产网关，会提交或取消生产任务 | 停止，联系客户经理处理预发需求。 |
| `rl get`、`rl list`、`rl logs` | 同一 SDK 读取生产任务详情、列表或日志 | 不能用于预发取证。有原任务 ID 且只需状态时，可在核实预发端点后用 `rl watch`。需要预发列表或日志时联系客户经理。 |
| `rl watch`、`rl delete` | CLI 直接访问训练 API，使用已识别的预发端点 | 可查询预发状态；删除前核对原任务 ID 和删除授权。 |
| `opd run`、`opd cancel`、`opd delete`、`opd get`、`opd watch`、`opd logs`、`opd params` | 纯模型 OPD 由 CLI 直接访问训练 API，使用已识别的预发端点 | 查询和提交均沿用预发工作空间。提交、取消和删除各按原授权办理。 |
| `rl authorize`、`opd authorize` | 预发 Console 网关 | 默认查询准入情况。显式加 `--authorize` 涉及开通，须已获相应授权。 |

前五项只把模型 API Key 传给沙箱 SDK。修改 CLI 的 `--base-url` 或 Console 网关不能改变这五项的目标。联系客户经理时提供站点、地域、工作空间、CLI 构建、所需子命令，已有任务可附任务 ID。[SDK 调用入口](https://github.com/modelstudioai/cli/blob/9d58a6bf/packages/commands/src/commands/finetune/rl-shared.ts#L68-L89)

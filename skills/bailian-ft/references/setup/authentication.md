# 认证与工作空间检查

先确定这次要做哪项操作。查询控制台数据集版本或报价时，用目标工作空间的 Console 身份，先复用可用身份；生产环境需要新授权时，请用户选择下表中的方式。查询微调参数、上传文件、查询训练任务或调用模型时，用支持该操作的目标空间百炼 API Key。仅做本地格式校验时可直接进入[本地全量校验](../data/files.md#全量校验并上传)。用户只要求验明某项权限时，完成该项探测即交付。 [百炼 CLI 鉴权](https://help.aliyun.com/zh/model-studio/cli/config)

## 鉴权失败后继续原任务

1. **说明哪项查询失败。** 保留原命令、执行环境、profile、站点、地域、工作空间和错误码，附本指南链接。检查 CLI 缺凭证提示、HTTP 401/403 以及 HTTP 200 回包里的业务错误。只读查询失败时结果未知，预发与生产之间的网络连通性需另行验证。
2. **生产缺少或拒绝凭证，且用户尚未选授权方式。** 在当前这条回复先指出失败的原操作，再逐项展示[下表三种生产授权方式](#选择生产控制台授权方式)，各给用途和登录入口，请用户选择。适用于 `API key (model): not configured`、`No API key found`、`401 InvalidApiKey` 和缺 Console 登录态，包括同一 profile 的 `bl workspace list` 已成功、`bl finetune params` 失败的情况。模型面缺 Key 时，同时说明需要原空间有效的模型 API Key；Key 无效时还需核对端点和权限。若已选 OAuth，或状态已显示 Console/OpenAPI 由 OAuth 托管，保留该身份，直接[为训练配置模型 API Key](#为训练配置模型-api-key)，跳过登录方式选择。已选 RAM、网页登录或只要求修复现有 Key 时同样沿用原选择。已有 Key 被拒时先核对其来源、空间与端点。
3. **控制台已登录，目标空间拒绝访问。** 例如业务回包给出 `BailianGateway.Workspace.NotAuthorised`，直接请用户从原站点核对该身份的空间成员资格及评测等业务权限，必要时由管理员补授权，然后转第 5 步。沿用已有登录态，无需重新选择登录方式。 [百炼错误码](https://help.aliyun.com/zh/model-studio/error-code-start)
4. **按站点和用户选择继续。** 预发 CLI 可选[北京或新加坡的 OAuth](pre-release.md#在预发使用-oauth)；需要在北京预发网页续办原托管评测时，沿用[原浏览器会话](#北京预发控制台登录态)。生产先看 `bl auth login --help`，在三项旁注明本机支持情况；缺少入口时说明升级后可用。选定后才启动对应流程。账号登录与 MFA 由本人完成，OAuth 完整回调只粘贴回发起登录的可信终端。
5. **回到原命令。** 在同一 profile、端点和工作空间重试原只读查询，以实际业务回执确认成功。对创建、上传或发布请求，若上次受理情况未知，先按原对象查回执，明确未受理且原授权仍有效时才继续。登录成功页只能确认登录这一步。

## 选择生产控制台授权方式

`bl` 按接口使用三类凭证。**Console 网关**（包括 Zelda 接口，如工作空间列表）接受 CLI 控制台访问令牌。**阿里云 OpenAPI**（如 `GenerateCLIAccessToken`）用 RAM AK/SK 或临时 STS 签名。**DashScope 模型 API**（如微调超参查询）用目标工作空间的普通百炼 API Key 作为 Bearer 凭证。OAuth 授权服务的 access token 用来换 STS，CLI 再用 STS 换 Console 令牌，两种令牌用途不同。

| 生产授权方式与适用场景 | Console 和阿里云 OpenAPI 如何鉴权、续期 | 登录时如何处理普通模型 API Key |
| --- | --- | --- |
| [OAuth 委托](#oauth-委托登录) · `bl auth login --oauth`。本人首次授权，之后定时执行 | 授权码换 OAuth access token 和 refresh token，再换临时 STS。STS 用于 OpenAPI 签名，也用于调用 `GenerateCLIAccessToken` 取得 Console 令牌。CLI 在请求需要时续期，委托失效后由本人重新授权。 | 保留已有模型 Key。OAuth 登录不校验或创建模型 Key。训练、上传或推理需要 Key 时，先复用目标空间的有效 Key，缺少时单独配置。 |
| [RAM 机器身份](#用-ram-aksk-无人值守访问生产控制台) · `bl auth login --open-api` 打开配置指引。适合无人值守作业 | 用已授权 AK/SK 签名调用 OpenAPI，换取并校验 Console 令牌。后续请求可复用令牌，缺失或会话过期时按需再换。长期 AK 由持有方轮换，外部提供的 STS 由上游续供。 | 使用 AK/SK 的 CLI 登录步骤只换控制台令牌，不会签发或轮换模型 Key。已有模型 Key 可继续用，缺少时与 OAuth 一样单独配置。 |
| [控制台网页登录](#控制台网页登录) · `bl auth login --console`。适合本人临时操作 | 浏览器回传 Console 令牌。单独使用网页登录时，按 24 小时会话使用，到期由本人重新登录。需要直接签名调用 OpenAPI 时另用 RAM 或 OAuth。 | 生产环境下，当前 profile 尚未保存模型 Key 时，CLI 会请求登录页一并提供普通 Key（`needapikey=true`）。页面可按权限引导创建，回调带回 Key 才保存。若只带回令牌，训练仍需补 Key。有已存 Key 时，CLI 不再主动请求创建。 |

只查控制台工作空间，匹配到原 `workspaceId` 即可。既要查空间又要跑训练，使用同一目标空间分别验证 `bl workspace list` 和 `bl finetune params`。前者成功、后者缺 Key 时，保留原登录方式，[补模型 Key 并重试超参查询](#为训练配置模型-api-key)。管理面令牌续期不会轮换普通模型 Key。[OAuth 换取 STS 和 Console 令牌](https://github.com/modelstudioai/cli/blob/457544bf/packages/commands/src/commands/auth/aliyun.ts#L741-L779) · [RAM 换取令牌](https://github.com/modelstudioai/cli/blob/457544bf/packages/commands/src/commands/auth/login.ts#L558-L585) · [网页登录回调](https://github.com/modelstudioai/cli/blob/457544bf/packages/commands/src/commands/auth/login-console.ts#L578-L609)

生产首次从训练进入且尚未选过管理面授权方式时，第一条答复可以这样写。答复中的指南链接要换成本次读到的绝对路径，项目级 Pi 安装也可以用从项目根开始的 `.pi/skills/bailian-ft/references/setup/authentication.md`。命令沿用原 profile、站点和地域。

> `bl finetune params` 缺少目标空间的模型 API Key。你已能查询工作空间，可以沿用当前登录，只补这个 Key。
>
> 如需配置生产授权，有三种方式可选。
> 1. 网页登录 · `bl auth login --console`，适合本人临时使用。
> 2. RAM AK/SK · `bl auth login --open-api` 打开配置指引，适合用专用身份无人值守运行。
> 3. OAuth 委托 · `bl auth login --oauth`，本人首次授权，后续 CLI 按需续期。
>
> OAuth 和 RAM 续期的是管理面凭证。查训练参数还需要该空间的模型 API Key。你想沿用现有身份只补 Key，还是选以上哪种授权方式？

把下面这行作为可点击的 Markdown 链接随答复交付。

```markdown
[打开百炼认证指南](authentication.md)
```

生产网页登录流程可能同时创建普通 Key，先说明并取得同意。补好后重试[原模型参数查询](#查询目标模型参数)。

### OAuth 委托登录

先[核对 profile、站点和地域](#核对所选-profile)。将 `profile`、`console_site`（中国站 `domestic`、国际站 `international`）和 `console_region` 替换为本次核对的值。不同站点或地域使用各自的 profile。

```bash
bl auth login --oauth --config "$profile" --console-site "$console_site" --console-region "$console_region" --output text
```

**首次需要本人授权。** 有浏览器时，CLI 打开官方页面并在本机等待回调。无浏览器的执行机在同一命令末尾加 `--no-browser`，本人在另一台设备打开 CLI 给出的授权地址。授权后将浏览器地址栏的**完整回调 URL** 粘贴回发起登录的可信交互终端；页面提示无法连接本机端口时仍可复制地址。此流程不监听本地端口。回调含授权码，仅在该终端输入。

**之后可无人值守。** 定时任务沿用首次授权的执行账号、受限且持久的 CLI 配置目录及同一 profile。授权有效时，CLI 在管理面请求需要时自动续期。使用 OAuth 的作业避免在命令或环境中同时注入另一组 RAM AK/SK，以免切换实际身份。用 `bl auth status --config "$profile" --output json` 在本地核对 `aliyun_oauth` 的 Console/OpenAPI 状态。`access_token_expires_at` 和 `sts_expires_at` 是短期凭证到期时间；整段委托的期限由服务端授权与撤销策略决定。刷新授权失效、被撤销或刷新中断且状态不确定时，停止后台重试，请本人按原 profile 重新授权。 [OAuth 登录说明](https://github.com/modelstudioai/cli/releases/tag/v2.16.0)

**以原查询验收。** 登录成功后[列出工作空间](#查询目标工作空间)并精确核对原 `workspaceId`，再重试原只读操作。空间不可见或权限不足时核对成员与业务授权。仅查工作空间时，到这里即可交付。若原任务是上传、训练或模型调用，接着按下节核对模型 Key。 [CLI 认证命令](https://github.com/modelstudioai/cli/blob/main/skills/bailian-cli/reference/auth.md)

### 为训练配置模型 API Key

同一 profile 的 `bl workspace list` 成功只验证了控制台访问。OAuth 登录保留已有的模型 Key；首次登录时若没有 Key，OAuth 不会签发。看到 `API key (model): not configured` 或原训练查询返回 `No API key found`，告诉用户“OAuth 已可用，训练还缺目标工作空间的普通百炼 API Key”，然后接着处理这一项。

1. **确定 Key 属于哪个空间。** 沿用已确认的账号、地域和工作空间。用户尚未指定且有多个可见空间时，先请用户确认目标。已有可用 Key 时直接复用。没有可用 Key 时，由有权限的用户在目标地域的百炼控制台进入「API Key」，选定业务空间后创建普通 Key。[获取百炼 API Key](https://help.aliyun.com/zh/model-studio/get-api-key/)
2. **让实际运行训练的进程使用 Key。** 可由宿主凭证管理器向该进程注入 `DASHSCOPE_API_KEY`。若希望保存到已选的 OAuth profile，可在自己的受控终端运行下方命令。`DASHSCOPE_API_KEY` 由凭证工具提供，`model_base_url` 用目标地域已核对的官方模型端点。Key 只在受控执行机使用，勿发到对话中。

   ```bash
   bl auth login --api-key "$DASHSCOPE_API_KEY" --config "$profile" --base-url "$model_base_url"
   ```

3. **验证训练访问。** 在同一执行环境沿用原 profile、空间、基模和训练方式，重试[查询目标模型参数](#查询目标模型参数)。收到对应参数才报告训练访问已就绪。只做本地校验或控制台查询时无需这一步。

### 控制台网页登录

在有浏览器的电脑运行 `bl auth login --console`。如需固定账号配置和站点，将下方 `profile` 换成用户选定的配置名，`console_site` 用中国站 `domestic` 或国际站 `international`。

```bash
bl auth login --console --config "$profile" --console-site "$console_site" --output text
```

在官方页面确认账号并完成登录或 MFA，等待终端收到浏览器回调。浏览器没有自动打开时，在同一台机器运行上述命令并加 `--no-browser`，手动打开本次打印的地址。当前 profile 缺少普通模型 API Key 时，官方流程还可能引导创建 Key，请先说明并由有权用户决定。登录后[列出工作空间](#查询目标工作空间)并核对目标 ID。24 小时针对 CLI 控制台会话；实际失效或提前撤销时用同一命令重新登录，再重试原查询。 [官方登录说明](https://help.aliyun.com/zh/model-studio/cli/installation)

### 用 RAM AK/SK 无人值守访问生产控制台

**首次取得 AK/SK。** 没有可用的 RAM AccessKey 时，让管理员或有权用户在可信终端运行下方命令，按官方引导创建或选择专用 RAM 身份和 AccessKey。将 `profile` 和 `console_site` 换成本次已核对的配置名、站点（中国站 `domestic`，国际站 `international`）。没有浏览器的机器可追加 `--no-browser`，在可登录的浏览器打开打印的官方地址。命令打开引导，账号授权和创建由本人完成。已有授权 AK/SK 时直接进入登录步骤。

```bash
bl auth login --open-api --config "$profile" --console-site "$console_site"
```

按用途核对[最小权限](#最小权限与-api-key-来源)。换取 CLI 管理令牌时核对 `modelstudio:GenerateCLIAccessToken`。再按目标业务空间授予本次查询或操作所需权限。仅为换令牌的执行身份无需授予创建模型 API Key 的权限。

**先对齐换令牌的地域。** CLI 优先使用 profile 的 `console_region`，缺省时从有效的模型端点推导。仅传 `--console-site international` 仍可能向北京换令牌。新建的新加坡 profile 在登录前执行下列命令。已有 profile 先[核对生效地域和端点](#核对所选-profile)，若与任务冲突，使用该地域的专用配置。

```bash
bl config set --config "$profile" --key base_url --value https://dashscope-intl.aliyuncs.com
```

**在执行机登录一次。** 由用户在自己的可信终端或由其受控作业执行。通过凭证管理器提供下方两个同组变量，使用仅运行账号可访问的 CLI 配置目录。保持 `--open-api`，CLI 签名换取管理令牌，验证后将凭证保存到指定 profile。后续请求先复用有效令牌。令牌缺失，或控制台报告会话过期时，CLI 会用有效 AK/SK 换取新令牌，单次请求最多换取一次。AK 被禁用、删除、轮换或权限被收回时，需要更新执行身份并复验。

```bash
: "${BAILIAN_ACCESS_KEY_ID:?缺少 RAM AccessKey ID}" "${BAILIAN_ACCESS_KEY_SECRET:?缺少 RAM AccessKey Secret}" &&
bl auth login --open-api --access-key-id "$BAILIAN_ACCESS_KEY_ID" \
  --access-key-secret "$BAILIAN_ACCESS_KEY_SECRET" --config "$profile" --console-site "$console_site"
```

只向用户展示变量名和命令模板。关闭命令跟踪，避免把真实密钥放入对话、历史或日志。登录时变量值会出现在 CLI 子进程参数中，只在受控执行机使用。共享执行机可由凭证管理器直接向业务命令注入同组 RAM 环境变量。使用临时 STS 时，直接注入 `BAILIAN_ACCESS_KEY_ID`、`BAILIAN_ACCESS_KEY_SECRET`、`BAILIAN_SECURITY_TOKEN` 三项，按[隔离验证指定 RAM 凭证](#隔离验证指定-ram-凭证)检查。

**登录后接回原任务。** 用同一 profile、站点和地域运行下方的工作空间查询，确认原 `workspaceId` 精确匹配。非零退出或空间不匹配时先处理原错误。训练、上传和模型调用另用同空间的百炼 API Key；如果只缺这个 Key，就只向相应 CLI 进程注入 `DASHSCOPE_API_KEY`，重跑原模型和训练方式的超参查询。凭证已就绪时直接复验并继续原授权任务。

## 首次访问与补配

首次只查一项权限时，先在指定 profile 实际运行该项只读命令，再依据回执决定是否补配。即使本地 AK/SK 两栏为空，也要运行原站点、原地域的 `bl workspace list`：CLI 可能复用已有的 Console 令牌。只有配置状态或命令帮助时，权限仍待核。原空间可见就交付空间匹配结果；这次调用不能单独证明发生过 RAM 换令牌。只查空间的答复到此结束，不引导用户签发、填写或检查模型 API Key。只查模型超参时同理，以 `bl finetune params` 的实际回执为准。

Agent 沿用用户已选的 profile、地域和工作空间。先[核对配置来源](#核对所选-profile)，再按本次操作运行下表的只读检查。已有身份可用就继续。一个任务涉及两类身份时，分别记录结果，只请用户补失败且确实缺少的那一项。

| 本次要做什么 | Agent 的只读检查 | 缺少身份时如何补配 |
| --- | --- | --- |
| 查训练参数、准备上传或开训 | 对原基模与训练方式[查询超参](#查询目标模型参数)。 | 尚未选择管理面身份时按[鉴权失败后继续原任务](#鉴权失败后继续原任务)说明三种授权方式和独立的模型 Key 要求。已选或已配置 OAuth 时，跳过三选一，直接[补模型 Key 并复验](#为训练配置模型-api-key)。 |
| 查平台数据集版本、报价等管理面信息 | [列出工作空间](#查询目标工作空间)，精确匹配原 `workspaceId`。已有可用的 Console 身份可直接复用。 | 生产按[已发布的控制台授权方式](#选择生产控制台授权方式)选用；预发 CLI 可按[预发 OAuth](pre-release.md#在预发使用-oauth)授权；在北京预发网页续办时按[浏览器登录态](#北京预发控制台登录态)恢复。 |

空间不可见、权限被拒、端点或网络异常时，先按对应原因核对空间成员权限、操作授权或地域与连接。只读检查成功仅证明该次请求可用；验证期间不上传、不提交训练，也不签发新 Key。

## 北京预发控制台登录态

使用 CLI 办理时，可选择[预发 OAuth](pre-release.md#在预发使用-oauth)。在北京预发操作控制台或托管评测时，使用已授权的预发浏览器会话。生产 OAuth 与生产 RAM 的控制台令牌均绑定原环境。仅更换模型 API 的 Base URL 不会切换 Console 网关。此处沿用已在原预发空间核实的浏览器流程。预发训练和推理的 API Key 仍按各自端点核对。

1. 在预发控制台的原账号下列出工作空间，核对目标 `workspaceId` 精确匹配。要续接托管评测，再进入该空间读取评测列表或指定任务详情。两次查询都要检查业务回执。HTTP 200 或 `loginInfo` 成功不足以确认会话有效。
2. 若出现登录页或业务错误 `BailianGateway.Login.NotLogined`，助手主动刷新原预发控制台页面一次，用浏览器已有的登录态恢复会话。若仍要求登录，打开预发站点提供的登录入口。需要密码、扫码或多因素验证时，由用户在浏览器中本人完成。Cookie 和 Token 始终留在浏览器中。若已登录但空间不可见或操作被拒，核对账号及空间权限。
3. 刷新或重新登录后再做第 1 步，通过后直接接续原操作。已知任务 ID 时查询该任务，从缺失的报告页继续。若创建已发出且回执不明，先按原空间、唯一任务名和请求记录只读对账；受理情况未查清时保持待核，避免重复创建。

## 核对所选 profile

优先沿用用户指定的 `profile`。用户未指定时，从配置列表的 `active_config` 取当前名称，全新安装默认为 `default`。核对名称后再查看该配置。

```bash
bl config list --output json
bl config show --config "$profile" --output json | python3 -c '
import json, sys
from urllib.parse import urlsplit
cfg = json.load(sys.stdin)
active = cfg.get("active", {})
url = cfg.get("DASHSCOPE_BASE_URL") if active.get("base_url") == "env" else cfg.get("base_url")
print({k: cfg.get(k) for k in ("config", "console_site", "console_region", "workspace_id")})
print({"endpoint_host": urlsplit(url or "").hostname, "base_url_source": active.get("base_url"),
       "api_key_source": active.get("api_key"), "capability_routes": bool(cfg.get("api_key_capabilities"))})
'
```

- 核对 Console 站点和网关地域（`console_site`、`console_region`）、目标 `workspace_id`，以及模型 API 实际生效的 Base URL 和 Key 来源。参考 `active.base_url`、`active.api_key` 判断环境变量是否覆盖了 profile。模型端点和工作空间须与用户选择的作用域一致。 [百炼地域和接入域名](https://www.alibabacloud.com/help/zh/model-studio/regions)
- profile 缺少站点或地域时，按其生效端点和目标空间核对对应的官方 Console 站点和网关地域，无法确定时请用户补全后再查询。用本次核对结果设置 `console_site`、`console_region` 和 `workspace_id`，在后续命令里沿用同一套选择。环境覆盖须与本次选择一致。如果命名 profile 带有可能回退到默认 profile 的 `api_key_capabilities`，先使用作用域明确的专用训练 profile。
- 检查结果只保留 profile、站点、地域、工作空间、端点和凭证来源等非密字段。Agent 在本地提取这些字段再展示，凭证和原始配置输出留在本机。

## 查询目标工作空间

```bash
bl workspace list --config "$profile" \
  --console-site "$console_site" --console-region "$console_region" --output json
```

在返回列表中精确核对 `workspaceId`，确认目标工作空间对本次 Console 身份可见。同一 profile 中已存在的 Console 令牌可用于日常检查。需要验证某组 AK/SK 的换令牌能力时，走下面的隔离路径。

### 取得原空间的管理面身份

需要显式传 `--console-switch-agent` 时，可复用同一身份、站点、地域及空间已核实的映射。`bl workspace list --output json` 返回空间摘要（`workspaceId`、`name`、`default`），可用于确认目标空间可见。需要取得 `tenantId` 时，用同一 Console 身份显式查询下方的原始分页列表。北京站从第一页开始。

```bash
bl console call --config "$profile" --console-site "$console_site" --console-region "$console_region" \
  --workspace-id "$workspace_id" --api zeldaEasy.bailian-dash-workspace.space.listMyWorkSpaces \
  --data '{"reqDTO":{"pageNo":1,"pageSize":100}}' --output json
```

在本地检查网关和内层业务回执均成功，取业务分页对象的 `list`、`total`。累计读到 `total` 行为止，后续页递增 `pageNo`，保持每页 100 行。全量中原 `workspaceId` 恰好出现一次，且该行 `tenantId` 是正的安全整数或其十进制字符串时，才将它作为 `switch_agent` 用于本次管理请求。提前空页、总数不符、重复匹配、值缺失或身份变更时，保留映射待核，停止依赖此映射的请求。对客回执只需记录所核空间及匹配结果。[CLI 空间身份解析](https://github.com/modelstudioai/cli/blob/cd88751d74cb9cd6d5a8408ca0ff2dc9afa713ab/packages/commands/src/commands/shared/workspace.ts)

### 隔离验证指定 RAM 凭证

由可信终端或宿主环境注入同一来源的 `BAILIAN_ACCESS_KEY_ID`、`BAILIAN_ACCESS_KEY_SECRET`，STS 时同时注入同一组的 `BAILIAN_SECURITY_TOKEN`。在 Bash 或 zsh 的子 shell 中使用新建的空配置目录，显式传入前面核对过的站点和地域。

```bash
(
  set +x
  : "${BAILIAN_ACCESS_KEY_ID:?请通过宿主注入 RAM AccessKey ID}"
  : "${BAILIAN_ACCESS_KEY_SECRET:?请通过宿主注入 RAM AccessKey Secret}"
  probe_config=$(mktemp -d) || exit 1
  trap 'rm -rf -- "$probe_config"' EXIT
  unset ALIBABA_CLOUD_ACCESS_KEY_ID ALIBABA_CLOUD_ACCESS_KEY_SECRET ALIBABA_CLOUD_SECURITY_TOKEN
  unset DASHSCOPE_API_KEY
  BAILIAN_CONFIG_DIR="$probe_config" bl workspace list --config default \
    --console-site "$console_site" --console-region "$console_region" --output json
)
```

这次查询从空配置开始，由 CLI 使用注入的 RAM 凭证换取 Console 令牌。按同一 `workspaceId` 判定结果，结束时清理临时配置。模型面的查询回到用户选定的配置环境。

## 查询目标模型参数

按配方实际选择填写 `base_model` 和 `training_type`。在原配置环境中使用所选 profile 或获准的同空间 API Key。用子 shell 清除继承的 RAM 环境变量，避免将两类临时凭证带进同一条查询。

```bash
(
  unset BAILIAN_ACCESS_KEY_ID BAILIAN_ACCESS_KEY_SECRET BAILIAN_SECURITY_TOKEN
  unset ALIBABA_CLOUD_ACCESS_KEY_ID ALIBABA_CLOUD_ACCESS_KEY_SECRET ALIBABA_CLOUD_SECURITY_TOKEN
  bl finetune params --config "$profile" --workspace-id "$workspace_id" \
    --base-model "$base_model" --training-type "$training_type" \
    --param-type hyper --output json
)
```

确认请求成功且 `output.hyper_params` 非空。按两条实际查询分别报告空间可见和模型参数可查，报价、上传和提交权限各自按实际操作核对。若目标地域的 CLI 或模型组合未提供该查询，记录具体缺口并停在预检。 [百炼微调参数查询](https://help.aliyun.com/zh/model-studio/cli/finetune#bl-finetune-params)

## 最小权限与 API Key 来源

管理员可用下面的单动作自定义策略作为换令牌的起点，按目标账号核实支持的资源和条件。策略附加给专用 RAM 身份，AccessKey 继承该身份的有效权限，创建前也要核对已有授权。目标空间的成员权限另按业务操作配置。

```json
{
  "Version": "1",
  "Statement": [
    {"Effect": "Allow", "Action": "modelstudio:GenerateCLIAccessToken", "Resource": "*"}
  ]
}
```

| 用途 | 需要核对的授权 |
| --- | --- |
| CLI 换取或续期 Console 令牌 | 从 `modelstudio:GenerateCLIAccessToken` 核对换令牌权限。官方列出了该操作，资源和条件粒度由管理员在目标账号核实。空间内的报价与数据操作分别检查。 [RAM 操作说明](https://help.aliyun.com/zh/ram/user-guide/accesskey-restrictive-protection-description) |
| 为目标空间首次签发 API Key | 平台签发普通工作空间 Key 涉及 `modelstudio:CreateApiKey`，授权表列出的资源为 `*`。先核对本机 `bl` 的命令帮助。若只有 Token Plan 席位 Key 的签发入口，普通工作空间 Key 仍需由有权用户通过其已有渠道取得。 |
| 日常训练和模型调用 | 优先复用现有目标空间 Key，由本机凭证设施或宿主以受控方式提供。 |

[ModelStudio RAM 操作清单](https://api.aliyun.com/document/ModelStudio/2026-02-10/ram) · [CreateApiKey 授权](https://api.aliyun.com/document/ModelStudio/2026-02-10/CreateApiKey)

用户只配置 AK/SK 时，先核对现有 profile 或宿主是否已有可复用 Key。如无可用 Key，报告模型面操作缺少的凭证和目标空间；获准的 Key 经本机凭证设施提供后，再运行模型面检查。报告使用脱敏结果，凭证值留在隐藏输入、凭证存储或宿主注入路径中。

首次签发与保存是独立操作。遇到令牌过期时保留原运行范围，生产管理面按[原授权方式](#选择生产控制台授权方式)重新登录、换取令牌或重新授权，预发 CLI 按[预发 OAuth](pre-release.md#在预发使用-oauth)恢复，北京预发网页任务沿用[浏览器登录态](#北京预发控制台登录态)，模型面单独核对 Key 和空间权限。

交付已核实的 profile、站点、地域、空间、探测动作和结果。若从某个业务步骤进入，在同一空间回到该步骤，复用原文件、数据集版本或任务 ID；首次准备训练时进入[训练方案](../training/select-model.md)。

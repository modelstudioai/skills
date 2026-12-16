# 站点配置与自动路由

**站点决定查哪套文档、用哪个账号入口。地域决定查哪里的能力、访问哪里的资源。** 例如“国际站北京”查国际站文档，能力目录和模型请求都选北京。只改模型 Base URL 不会切换公开训练目录。

## 先确定目标

1. **只查文档**时按用户指定的站点或原文所属站点选目录。中国站用[百炼目录](https://docs.bailian.console.aliyun.com/llms.txt)，国际站用[Model Studio 目录](https://docs.modelstudio.console.alibabacloud.com/llms.txt)。包内直链指向另一站时，按标题或模型在目标站重查，打开正文核对地域。用户用中文也可以查国际站。未指定站点且结论有差异时，分站说明。无需读取本机配置。
2. **查能力或操作资源**时，先区分[预发与生产](pre-release.md)。预发沿用该页的网关和命令限制。以下仅适用于生产。逐项取本次明确的站点、地域、空间和 profile，缺项沿用原资源回执。续办任务与原回执冲突时保留原 ID，先澄清要续办还是另建。
3. **自动选 profile**。用户要求换账号时，优先按[同一站点切换账号](#同一站点切换账号)选定目标，不走当前配置优先的规则。按[配置检查](authentication.md#核对所选-profile)列出名称，只看候选的非密字段。指定的 profile 必须在列表中且匹配目标，缺失或冲突时不替换。未指定时优先用原资源绑定的配置，再看符合条件的当前配置。当前配置不匹配时，只有一个符合目标且身份已核实的候选就用它。多个账号或空间仍无法区分时，只问缺少的选择。不要从名称、语言、模型域名猜账号站点。
4. **固定本次选择**。逐条显式传 `--config "$profile"`。仅在用户明确要[更改默认配置](#在中国站和国际站之间切换)或需恢复本次登录改变的原默认项时执行 `bl config use`。交接时记录环境、配置目录、站点、地域、profile、空间和模型端点主机。更换终端或配置后重新核对。不要因无结果或无权限换站重试。

只说“国际站”时，查文档可直接继续。要查特定地域的能力时，优先沿用已核实的空间地域。既没有原空间也没有匹配配置时，可分地域列出公开结果。要操作资源且目标仍有歧义时再请用户选择，不自动把国际站绑定到新加坡。

## 同一站点切换账号

**先确定要用谁的身份，再选配置。** 中国站和国际站都适用。以下以生产中国站北京为例，原账号 A 的配置叫 `cn-a`，目标账号 B 的配置叫 `cn-b`。名称仅为示例，先按实际安装核实。只问方法时不登录、不写配置。

### 切换时的 API Key 提醒

每次通过 OAuth 或 RAM 新增、切换、重新授权或恢复身份，**在给用户的切换说明里主动提醒**，同时说明本次账号和默认项。换站、换空间或改配置目录也适用。只查控制台时无需用户立刻配 Key。按实际核验结果选一句：

- **只验证了控制台**。“已切到 B。OAuth 或 RAM 登录不会自动更新模型 API Key。训练或推理前请确认使用 B 对应地域和工作空间的 Key。”
- **仍在用 A 的 Key，或归属不明**。“控制台已切到 B，模型 API Key 还需切到 B 的目标空间。模型请求已暂停，请提供凭证配置名或在本机更新，不要发密钥。”
- **已分别验证**。“已切到 B。模型 API Key 不随登录自动切换，本次已单独验证 B 的空间和 Key，无需重新生成。”

切回时也恢复原有的模型凭证来源。临时切换仅在本次命令中选择对应的 Key，不覆盖原配置或全局环境。只有在需要模型操作且凭证已核实时，才用[原空间只读请求](authentication.md#为训练配置模型-api-key)复验。不要把管理面登录成功当成 Key 可用的证据。

### 我现在用哪个账号

1. 记录实际配置目录和 `bl config list --output json` 的 `active_config`、`profiles`。区分终端默认配置与本次命令的 `--config`。两个目录都有 `default` 时，按[目录和配置名一起选](#两个目录中的配置都叫-default)。
2. 按[配置检查](authentication.md#核对所选-profile)核对站点、地域、空间和覆盖来源。对已有候选用下例只取本地凭证来源。身份依据是用户已确认的账号与配置对应关系，或能绑定该身份的原始回执。配置名、浏览器当前账号、相同地域、可见同一空间、`authenticated=true` 都不能单独证明是谁。无法确认时只报告已知的配置和待确认项。

```bash
profile=cn-b
bl auth status --config "$profile" --output json | python3 -c '
import json, sys
s = json.load(sys.stdin)
print(s.get("config"), {k: (s.get(k) or {}).get("source") for k in ("console", "openapi", "api_key")})
'
```

### 用户说换个账号

- **目标未定。** 先排除当前账号及已知指向它的其他配置，列出已有候选的配置名、站点、地域及脱敏空间。若仍不明确，只问一次“当前用的是 cn-a。这次用已配置的 cn-b，还是登录一个新账号？”没有候选时直接引导新增。未选定前不登录、不改默认、不发业务请求。指定配置缺失、身份不符或已失效时，告知缺项，不能回退到 A。只换空间时先核对原身份的空间权限。
- **只在本次任务用 B。** 每条业务命令都显式指定 B，按下例通过路由脚本执行。即使两个账号同站同地域，也不能只传站点和地域。下例的脚本会为控制台请求补齐站点和地域。仅要求切换时，交付本次选择与原默认项，并附上[模型 Key 提醒](#切换时的-api-key-提醒)。要查空间时才执行例中的只读查询。任务结束或用户说“切回去”时结束临时选择，复核原默认项。向用户说明“本次用 cn-b，终端默认仍是 cn-a”。
- **以后默认用 B。** 仅在明确要求后，先用 `bl config use --name cn-b --dry-run --output json` 验证 `would_activate`，再执行 `bl config use --name cn-b`。回读 `active_config` 和目标字段。要恢复时，在原目录用记录的原名同样预演、执行和回读，如 `bl config use --name cn-a`。不清楚原默认或发现已被其他人更改时先核对，不猜测、不覆盖。

```bash
python3 "$skill_dir/scripts/resolve_route.py" --site domestic --region cn-beijing \
  --profile cn-b --run -- bl workspace list --config cn-b --output json
```

### 新增账号并保留原账号

1. 确认站点与地域，选未占用的独立配置名。保留 A，不在 A 上重新登录、不退出 A、不复制 A 的 Key。按[选择授权方式](authentication.md#选择生产控制台授权方式)让用户选择。以下仅适用于已选 OAuth 的中国站北京用户。在授权页核对当前身份是 **B**，若仍是 A，先切换浏览器账号再同意。回调和凭证留在本人终端。若受阻，按[其他登录方式](authentication.md#oauth-走不通时怎么选)继续使用 B 的独立配置。

   ```bash
   bl auth login --oauth --config cn-b --console-site domestic --console-region cn-beijing
   ```

2. **登录或补配后都回读默认项，失败或中断后也检查。** 登录可能自动激活 B。临时使用时若本次操作把 A 改成 B，立即按上面的恢复步骤还原 A，再显式指定 B。恢复失败要告知当前实际默认项，停止依赖默认的操作。若用户要求默认用 B，核对确已激活。原账号的任务、空间、费用授权不随配置转移。
3. **分开验证。** 先按[站点配置](#配置生产站点)核对 B 的地域与模型端点。需要控制台时，用 B 的登录回执和空间列表核对身份与目标空间。需要训练参数、上传或推理时，另核实 B 的空间、端点与[普通模型 API Key](authentication.md#为训练配置模型-api-key)，按原任务做[只读复查](authentication.md#查询目标模型参数)。OAuth 不签发或替换模型 Key。即使 B 尚未保存 Key，也须核实环境凭证确属 B。原账号注入的 `DASHSCOPE_API_KEY`、RAM 凭证、`BAILIAN_WORKSPACE_ID` 或端点仍可能生效。来源不明、配置允许回退默认 Key 或覆盖冲突时暂停受影响的操作。只在隔离子进程中去除已确认的错误覆盖或注入已核实的 B 凭证，再复查。不要改全局环境或向用户索取密钥。控制台已验证但缺少模型 Key 时，明确报告两项状态。

## 在中国站和国际站之间切换

**先分清当前默认和本次目标。** 用户可以直接说“这次用国际站新加坡查可训练模型”或“以后默认用中国站北京”。只问方法时用示例说明，不改配置。只查文档时直接按站点选文档。

1. **确认用户在看哪个站。** 浏览器中的 [中国站控制台](https://bailian.console.aliyun.com/) 和 [国际站控制台](https://modelstudio.console.alibabacloud.com/) 可以帮助用户认站。浏览器与终端可能登录了不同账号。北京和新加坡在两个站点都能选，不能凭地域或 API 地址认站。
2. **核对终端。** 在实际使用的配置目录运行 `bl config list --output json`，记下原来的 `active_config`。按[配置检查](authentication.md#核对所选-profile)只提取候选配置的非密字段。`console_site` 为 `domestic` 表示中国站，`international` 表示国际站。再核对 `console_region` 和 `workspace_id`。只有名字或字段缺失时，不推断账号归属。
3. **确定目标。** 沿用[上面的选择顺序](#先确定目标)。用户无需知道配置名。只有多个候选仍无法区分时，列出站点、地域和脱敏空间供选择。只有一套配置且缺少目标站时，先看是否已有独立目录，否则按[首次配置](#配置生产站点)新增专用配置，保留原配置。只查公开能力仍可用[临时目录](#用脚本核对并执行生产命令)。

### 同一目录有多个配置

下例假定已核实 `cn` 是中国站北京，`intl` 是国际站新加坡。用实际配置名替换示例名，不能按名称猜站点。

| 用户说 | 怎么做 |
| --- | --- |
| “切到国际站”“这次用国际站” | 默认只为当前任务选择目标。每条业务命令用路由脚本固定站点、地域和配置，不改 `active_config`。只要求切换时只核对配置，未指定业务就不发业务请求。 |
| “两个站都查一下” | 分别用两套目标运行只读查询，按站点和地域分列结果。某站失败时保留该站错误。 |
| “以后默认用国际站” | 先核对目标配置，再执行下面的默认切换。影响使用同一目录、未显式指定配置的后续命令。 |
| “切回去” | 临时选择到此结束，核对原默认项即可。需要撤销上次默认变更时，按当时记录的目录和原配置名恢复。没有原记录且目标不明时先询问。 |

例如本次查国际站新加坡的公开训练能力。预览时省略 `--run`，核对输出中的站点、地域、配置名和 `executed=false`。要执行查询，在 `--` 前加 `--run`，将完整的 `bl` 命令原样放在 `--` 后。`--profile` 和 `--config` 指定同一配置，省略后者时脚本会自动补上。

```bash
# 仅预览
python3 "$skill_dir/scripts/resolve_route.py" --site international --region ap-southeast-1 \
  --profile intl -- bl finetune capability --config intl --training-type sft-lora --output json

# 确认目标后查询
python3 "$skill_dir/scripts/resolve_route.py" --site international --region ap-southeast-1 \
  --profile intl --run -- bl finetune capability --config intl --training-type sft-lora --output json
```

明确更改默认时，先用 `bl config use --name intl --dry-run --output json` 核对 `would_activate`。匹配后执行 `bl config use --name intl`，再查 `bl config list --output json` 和目标的站点、地域、空间。若原配置确为 `cn`，恢复时执行 `bl config use --name cn` 并同样回读。激活只改变默认选择，登录和工作空间权限仍需单独核验。[CLI 配置命令](https://help.aliyun.com/zh/model-studio/cli/config)

### 两个目录中的配置都叫 default

先确认两个配置目录的实际位置。例如日常目录和国际站专用目录里都只有 `default`。`bl config use --name default` 只能在当前目录选配置，无法切换目录。对国际站命令单独指定已核实的 `BAILIAN_CONFIG_DIR`，不修改外层终端环境。下面的 `intl_dir` 指向已有的国际站配置目录。

```bash
(
  set -eu
  test -d "$intl_dir"
  export BAILIAN_CONFIG_DIR="$intl_dir"
  bl config list --output json
  python3 "$skill_dir/scripts/resolve_route.py" --site international --region ap-southeast-1 \
    --profile default -- bl finetune capability --training-type sft-lora --output json
)
```

同一任务后续命令沿用对应目录，切回时恢复原目录。要在当前终端持续使用另一个目录，可按用户要求记录旧值后设置 `export BAILIAN_CONFIG_DIR="$intl_dir"`，恢复时还原旧值，原先未设置才用 `unset BAILIAN_CONFIG_DIR`。说明生效范围，不把临时验收目录当成长期配置，不复制登录凭证。

**切换后告诉用户本次目标、默认项和[模型 Key 状态](#切换时的-api-key-提醒)。** 例如“本次查询用国际站新加坡（`intl`）。终端默认仍是中国站北京（`cn`），查询结束后无需切回。” 要上传、训练或部署时，另核对目标工作空间、管理身份和模型端点。环境变量覆盖到其他空间或身份时停止对应操作。旧任务仍在原站原空间，切换配置不会迁移资源。

## 配置生产站点

**首次同时配置两站时**，已有可用配置就保留，只补缺少的一套。两套都没有且用户选择 OAuth 时，下例可分别用 `cn / domestic / cn-beijing / https://dashscope.aliyuncs.com` 和 `intl / international / ap-southeast-1 / https://dashscope-intl.aliyuncs.com` 作为四个变量的值。按用户实际地域调整。分开登录、绑定各自的[工作空间](authentication.md#查询目标工作空间)并核验。若只为单次任务新增配置，登录改变了原激活项时恢复原选择，本次仍显式指定新配置。

下表依据 [Console 网关映射](https://github.com/modelstudioai/cli/blob/main/packages/core/src/console/gateway.ts)。用本机子命令的 `--help` 核对可用参数。表中用常见的 DashScope 主机举例。每种组合的训练、部署权限和型号仍按目标地域核实。

| 站点 `console_site` | 地域 `console_region` | Console 主机 | 模型 API 主机示例 |
| --- | --- | --- | --- |
| 中国站 `domestic` | 北京 `cn-beijing` | `bailian-cs.console.aliyun.com` | `dashscope.aliyuncs.com` |
| 国际站 `international` | 新加坡 `ap-southeast-1` | `bailian-singapore-cs.alibabacloud.com` | `dashscope-intl.aliyuncs.com` |
| 国际站 `international` | 北京 `cn-beijing` | `bailian-cs.console.alibabacloud.com` | `dashscope.aliyuncs.com` |
| 中国站 `domestic` | 新加坡 `ap-southeast-1` | `modelstudio-cs.console.aliyun.com` | `dashscope-intl.aliyuncs.com` |

首次配置示例适用于已选国际站新加坡、同意新建专用 profile 并选择 OAuth 的用户。先检查名称未被占用。带 `--config` 登录成功可能激活该配置。只做选路或预览时仅运行下面的预演，核对计划中的站点、地域和网关。

```bash
profile=ft-sg
console_site=international
console_region=ap-southeast-1
model_base_url=https://dashscope-intl.aliyuncs.com
bl auth login --oauth --config "$profile" --console-site "$console_site" --console-region "$console_region" --dry-run --output json
```

需要登录时按[本人授权](authentication.md#oauth-委托登录)执行同一条命令，去掉 `--dry-run`。已有身份直接复用。选择 [RAM 或网页登录](authentication.md#选择生产控制台授权方式)时，先核实专用 profile 的地域，缺项可由用户在 `bl config ui` 补齐。普通网页登录和 RAM 登录不接受 `--console-region`，不要照搬 OAuth 参数。登录后复读配置，确认两个 Console 字段。此版本的 `bl config set` 不接受 `console_site`、`console_region`。

已获准为新 profile 设置模型端点时执行下行，训练另验[同空间的模型 Key](authentication.md#为训练配置模型-api-key)。

```bash
bl config set --config "$profile" --key base_url --value "$model_base_url" --output json
```

## 按命令选路

**新加坡微调任务成功后，单独核对部署资格。** 成功快照、续训参数和账号额度不能证明该产物有可用模板。国际站新加坡的 `deploy text create --plan mu` 正式执行前，路由脚本分页查询原空间目录，要求精确模型 ID、后付模板和容量匹配。找不到时停止创建。`--dry-run` 只构造本地请求，不能证明可部署。[部署资格与故障处理](../deployment/mu.md#创建失败后如何接续)

| 本次动作 | 执行依据 |
| --- | --- |
| [公开训练能力](../training/select-model.md#筛出能按原方案训练的候选) | `bl finetune capability` 只靠所选配置提供站点和地域，不接受 `--console-site`、`--console-region` 或 `--base-url`。缺站点默认中国站，缺地域默认北京。缺省仅在与已知目标一致时可用。只有模型端点时按下方临时查询，无需授权。 |
| [工作空间](authentication.md#查询目标工作空间)、报价等管理请求 | 在子命令支持时同时传 `--console-site "$console_site" --console-region "$console_region"`，核对原空间。仅查管理面无需模型 Key。 |
| [模型参数](authentication.md#查询目标模型参数)、文件、推理 | 核对实际使用的端点和空间。模型地址依次取 `--base-url`、`DASHSCOPE_BASE_URL`、profile 的 `base_url`，缺省北京。空间依次取 `--workspace-id`、`BAILIAN_WORKSPACE_ID`、profile 的 `workspace_id`。工作空间专属域名另核对其中的空间与地域。[官方地域和接入域名](https://www.alibabacloud.com/help/en/model-studio/regions/) |
| 上传训练数据、开训或其他跨接口操作 | 核对所用各接口的生效地域、原空间及凭证来源。训练目录与实际模型端点冲突、地域未识别、专属域名空间不符或配置会回退其他账号时，先停下受影响的操作。报告目标、实际值和覆盖来源，复用已核实的配置或在原环境纠正后复查。自定义端点按其实际映射核实。 |

`bl finetune params` 和文本创建还可能先查 Console 训练选项。配置了 Console 身份时，一并核对其目标。缺少 Console 会话时，参数接口仍可用模型 Key 单独验证，`precheck.performed=false` 表示选项预检被跳过。创建预演不能代替能力核验。

例如，国际站新加坡的 Console 配置配上了北京的 `DASHSCOPE_BASE_URL`，可以查新加坡公开目录，训练参数请求和上传需等端点纠正。目录返回 `error`、缺型号或与同站文档冲突时，即使退出码为 0 也标“待核”，按目标空间复核。

## 用脚本核对并执行生产命令

**国际站和跨站任务经[生产路由脚本](../../scripts/resolve_route.py)执行。** 以下命令在 Bash 中运行，`skill_dir` 指向已加载的 Skill。把各页示例里的整条 `bl` 命令放在 `--` 后。只核对路由时省略 `--run`，输出 `executed=false`。加上 `--run` 后脚本重新核对并执行一次，保留原命令的 `--dry-run` 和输出。路由通过只说明目标配置一致，业务权限、费用和动作授权仍分别核对。失败时保留目标和错误，不能绕开脚本改发原始命令。

**只查公开能力**时不需要凭证。无匹配配置时脚本为本次查询创建临时目录，退出后清理。指定了不存在或冲突的 profile 时停止。可把 `--base-model` 换成 `--training-type sft-lora` 查同地域候选。

```bash
route=(python3 "$skill_dir/scripts/resolve_route.py" --site international --region ap-southeast-1)
"${route[@]}" --run -- bl finetune capability --base-model "$base_model" --output json
```

**已有工作空间**时沿用目标 profile 和空间 ID，支持 `ws-` 和 `llm-`。先按原认证方式检查同一空间的身份。使用受控环境注入的凭证时，可在新目录初始化隔离配置，脚本只写站点、地域、空间和官方模型地址，拒绝覆盖现有目录。下例在子进程中运行，`new_config_dir` 必须尚不存在。已有同空间配置时跳过初始化与目录切换，选定其实际名称。

```bash
(
  set -eu
  "${route[@]}" --workspace-id "$workspace_id" --init-dir "$new_config_dir"
  export BAILIAN_CONFIG_DIR="$new_config_dir"
  target=("${route[@]}" --workspace-id "$workspace_id" --profile default)
  "${target[@]}" -- bl finetune params --base-model "$base_model" --training-type sft-lora
  "${target[@]}" --run -- bl finetune params --base-model "$base_model" --training-type sft-lora --param-type hyper --output json
)
```

- 登录、本机配置、帮助和本地校验仍用原入口。换账号必须先确定目标并显式传入配置。未指定 profile 时，脚本优先匹配当前配置，再选唯一匹配项。接续原任务时通过 `--profile` 固定原配置。发布、查询、续训和释放也沿用该配置。调用内部会执行多条 CLI 命令的配方前，先核对每种命令，使用同一隔离配置和环境。
- 脚本通过本机子命令的 `--introspect` 区分 Console 和模型 API，无法核实时停止。脚本核对命名 profile、凭证来源、命令行与环境覆盖和专属域名。存在跨空间、跨地域、模糊身份或自定义域名时停止。公开目录不受模型域名影响。不要把密钥或令牌放在命令参数里。
- 新加坡微调需核实工作空间的部署范围为 **International**。**Global** 不支持微调。只列出空间 ID 不能确认范围。原型号未命中时记录该型号的目录、同空间超参和官网证据。超参列表为空时先停下该组合，不能自动换基模。部署用精确产物查模板，不能假定共享 LoRA 可用。[地域与部署范围](https://www.alibabacloud.com/help/en/model-studio/regions/) · [新加坡训练支持表](https://www.alibabacloud.com/help/en/model-studio/model-training-overview) · [部署 API](https://www.alibabacloud.com/help/en/model-studio/create-deployment-api)
- 直接读取 OSS 时明确填写桶的 `--oss-region`。国际站报价核对原始币种和计价单位，不能从 CLI 字段名推断人民币。对固定北京的模型导入、仅北京开放的压缩等入口，保留地域限制。其他地域、预发、未识别命令和自定义代理按各自证据处理，不能改走北京。

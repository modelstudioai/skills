---
source_url: https://help.aliyun.com/zh/model-studio/cli/installation
---

# 安装与鉴权

安装阿里云百炼 CLI 与 Skills，完成鉴权配置并校验。

本页介绍如何安装阿里云百炼 CLI、安装配套 Skills，以及完成鉴权配置。

<a id="前置条件"></a>

## 前置条件

-   能访问网络（npm registry 或 `bailian.aliyun.com`，取决于下方选择的安装方式）。
-   若选择 npm 安装：**Node.js ≥ 18.17.0**（执行 `node -v` 确认）与 **npm**（执行 `npm -v` 确认）。若本机没有 Node.js 或版本过低，可直接用下方的二进制安装脚本，无需装 Node。

<a id="安装-cli"></a>

## 安装 CLI

<a id="sec-tabs"></a>

<a id="npm-已有-node-js-环境"></a>

<a id="npm-已有-node-js-环境-h4"></a>

#### npm（已有 Node.js 环境）

<a id="code-block"></a>

```bash
npm install -g bailian-cli
```

即使本机已安装 pnpm / yarn，安装 `bailian-cli` 时仍需使用 npm；不要改用 pnpm / yarn 安装 CLI。

<a id="二进制脚本-无需-node-js"></a>

<a id="二进制脚本-无需-node-js-h4"></a>

#### 二进制脚本（无需 Node.js）

macOS / Linux：

<a id="code-block-2"></a>

```bash
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
```

Windows（PowerShell）：

<a id="code-block-3"></a>

```powershell
irm https://bailian.aliyun.com/cli/install.ps1 | iex
```

安装成功后，PATH 中会新增两个命令：`bl`（短别名）与 `bailian`（全名）。校验：

<a id="code-block-4"></a>

```bash
bl --version
which bl   # Windows 可用 where bl
```

后续可随时执行 `bl update` 检查并更新 CLI 到最新版本。普通命令仅在交互式终端中自动更新；CI、管道和 Agent 等非交互运行会保留已安装版本并只提示，需要升级时显式运行 `bl update`。

> **说明**
>
> 若提示 `command not found`，检查全局 bin 目录是否在 PATH 中：npm 安装执行 `npm config get prefix`，其下的 `bin` 目录需加入 PATH；二进制安装按脚本输出提示的路径加入 PATH。

<a id="通过阿里云-cli-调用"></a>

## 通过阿里云 CLI 调用

已安装阿里云 CLI 时，可以通过 `aliyun bl` 调用同一套命令：

<a id="code-block-5"></a>

```bash
aliyun bl --version
aliyun bl auth status
```

帮助、示例、操作指引和结构化命令会按 `aliyun bl` 入口显示。阿里云 CLI 宿主提供的 AccessKey 按阿里云环境变量处理，不需要在 `bl` 配置中重复保存。

<a id="安装-skills"></a>

## 安装 Skills

CLI 校验通过后，安装配套 Skills，让 Agent 具备完整的阿里云百炼能力调度。首选内置的一键安装命令：

<a id="code-block-6"></a>

```bash
bl skill init
```

该命令一次装齐 registry 中全部 `bailian-*` Skills（含共享协议 `bailian-protocol`），是官方推荐的安装方式。若 `bl skill init` 不可用，可改用 skills 工具（需要本机有 Git；最新 skills 要求 Node.js ≥ 22.20，Node.js 18 环境请固定 `skills@1.5.18`）：

<a id="code-block-7"></a>

```bash
npx skills@1.5.18 add modelstudioai/cli --skill '*' -g
```

只安装某个 Skill 时，把 `--skill '*'` 换成具体名称；`--list` 可查看仓库内的全部 Skill。

> **警告**
>
> `bl skill remove --name all` 会移除本地已安装的 CLI Skills，相关 Agent 将无法继续使用；通过 `npx skills` 安装的 Skill 需用该工具移除。

<a id="鉴权配置"></a>

## 鉴权配置

安装后必须完成鉴权才能调用 API。根据环境选择下列任一方式。

<a id="sec-tabs-2"></a>

<a id="阿里云-oauth-推荐"></a>

<a id="阿里云-oauth-推荐-h4"></a>

#### 阿里云 OAuth（推荐）

1.  1
    
    <a id="oauth-check-version"></a>
    
    确认 CLI 版本
    
    运行 `bl --version`，确认版本不低于 2.16.0。低于 2.16.0 时请先升级。
    
2.  2
    
    <a id="oauth-first-login"></a>
    
    登录并完成授权
    
    运行以下命令。命令使用内置的 OAuth 应用：
    
    <a id="code-block-8"></a>
    
    ```bash
    bl auth login --oauth
    ```
    
    命令会打开浏览器。完成授权后，CLI 用授权码和 PKCE 换取 STS，同时用于控制台和 OpenAPI 调用。OAuth 应用 ID、授权地址和换票端点已内置；需要覆盖时再使用 `--client-id` 和 `--authorization-url`。
    
3.  3
    
    <a id="oauth-no-browser"></a>
    
    无法打开浏览器时登录
    
    在 SSH、容器等环境中，加 `--no-browser`，在电脑或手机上打开链接完成授权，再把地址栏中完整的回调 URL（含 `code` 和 `state`）粘回同一个 CLI 会话：
    
    <a id="code-block-9"></a>
    
    ```bash
    bl auth login --oauth --no-browser
    ```
    
    回调地址为 `http://127.0.0.1:12345/oauth/callback`，不监听本地端口，浏览器提示连接失败属正常；SSH 使用 `ssh -t user@host 'bl auth login --oauth --no-browser'`，Docker 使用 `docker exec -it`。这是交互式人工授权，不是设备码登录或无人值守的 CI 鉴权；终端无法隐藏回显时，回调 URL 可能显示在终端。
    
    自 CLI 2.22.0 起，在类 Unix 系统上，可在隐藏输入的回调 URL 提示处按 `Ctrl+Z` 取消本次登录并恢复终端。
    
4.  4
    
    <a id="oauth-reuse-and-revoke"></a>
    
    复用登录与退出
    
    后续登录执行同一命令：
    
    <a id="code-block-10"></a>
    
    ```bash
    bl auth login --oauth
    ```
    
    需要撤销 OAuth 会话时执行：
    
    <a id="code-block-11"></a>
    
    ```bash
    bl auth logout --aliyun
    ```
    
    该方式不会创建模型 API Key；模型调用仍需配置 API Key。OAuth 凭据以明文保存在配置目录的 `oauth/` 下，请妥善保管，不要共享或备份到不受保护的位置。
    

<a id="api-key-普通-token-plan"></a>

<a id="api-key-普通-token-plan-h4"></a>

#### API Key（普通/Token Plan）

1.  1
    
    <a id="api-key-get"></a>
    
    获取 API Key
    
    -   普通 API Key：在[阿里云百炼控制台 API Key 页](https://bailian.console.aliyun.com/cn-beijing/?tab=app#/api-key)获取。
    -   Token Plan：在 [Token Plan](https://bailian.console.aliyun.com/cn-beijing?tab=plan#/efm/subscription/overview) 订阅页获取。
    
    适用于无法拉起浏览器的环境（远程 SSH、CI 调试等）。
    
2.  2
    
    <a id="api-key-login"></a>
    
    登录并保存 Key
    
    普通 API Key：
    
    <a id="code-block-12"></a>
    
    ```bash
    bl auth login --api-key <你的_API_Key>
    ```
    
    Token Plan：
    
    <a id="code-block-13"></a>
    
    ```bash
    bl auth login --config token-plan --api-key <你的_API_Key>
    ```
    
    登录命令会先测试 Key 可用性，通过后才保存。`token-plan` Profile 已内置默认 Base URL，无需额外配置接入地址。通过 Token Plan Key 重新登录会把 Profile 预设重写为默认文本模型 `qwen4-max` 和视频默认模型 `happywan`（原 `qwen3.8-max` 与 `happyhorse-1.1` 系列）；已保存的 Profile 不重新登录则保持不变。沿用旧模型请在登录后显式设置。
    

<a id="open-api"></a>

<a id="open-api-h4"></a>

#### Open API

<a id="sec-tabs-3"></a>

<a id="ak-sk-引导页"></a>

<a id="ak-sk-引导页-h4"></a>

#### AK/SK 引导页

1.  1
    
    <a id="openapi-open-guide"></a>
    
    打开 AK/SK 配置引导页
    
    需要 Token Plan 席位管理等 OpenAPI 能力时，运行以下命令：
    
    <a id="code-block-14"></a>
    
    ```bash
    bl auth login --open-api
    ```
    
2.  2
    
    <a id="openapi-complete-guide"></a>
    
    按页面提示完成配置
    
    页面会引导创建 RAM 用户 `BailianAdmin-CLI-user`，并将该用户加入百炼账号管理，业务空间和权限由引导页预填。如果该用户已存在，按页面提示确认即可。引导页需要账号具备 RAM 管理员权限。
    
3.  3
    
    <a id="openapi-save-keys"></a>
    
    回到命令行保存 AK/SK
    
    执行页面提示的命令，填入 AccessKey：
    
    <a id="code-block-15"></a>
    
    ```bash
    bl auth login --open-api --access-key-id LTAI5txxxxxxxxxxxxxxxx --access-key-secret xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
    ```
    
    CLI 会先校验 AccessKey，通过后保存。AccessKey Secret 仅在创建时显示，请及时保存；丢失后需在 RAM 控制台删除该 AccessKey 并重新创建。
    
4.  4
    
    <a id="openapi-alternatives"></a>
    
    已有 AK/SK 或无法打开浏览器
    
    已有 AK/SK 时可直接执行保存命令，跳过引导。无法打开浏览器时，使用 `--no-browser` 打印引导地址和后续命令。引导页地址为 `https://bailian.console.aliyun.com/aksk-guide`；国际站追加 `--console-site international`。
    
    每个 RAM 用户最多创建 2 个 AccessKey；提示数量已达上限时，先在 [RAM 控制台 AccessKey 页](https://ram.console.aliyun.com/manage/ak) 删除一个再重试。
    

<a id="ak-sk-临时令牌"></a>

<a id="ak-sk-临时令牌-h4"></a>

#### AK/SK 临时令牌

1.  1
    
    <a id="temp-token-prepare"></a>
    
    准备 OpenAPI 凭据
    
    适用于生成 CLI 访问令牌的场景（如与 Postman 等工具配合）。已保存 OpenAPI 凭证（含 OAuth 托管会话）时可直接生成；需要临时指定时，再准备 AccessKey ID 和 AccessKey Secret，使用 STS 临时凭证时同时准备 Security Token。
    
2.  2
    
    <a id="temp-token-generate"></a>
    
    生成临时访问令牌
    
    运行以下命令。命令默认复用已保存的 OpenAPI 凭证，生成的临时访问令牌可用于后续调用，避免长期暴露 AK/SK：
    
    <a id="code-block-16"></a>
    
    ```bash
    bl auth generate-access-token
    ```
    
    需要临时指定凭据时，追加 `--access-key-id` 和 `--access-key-secret`；使用 STS 临时凭证时追加 `--security-token`。
    

<a id="控制台登录"></a>

<a id="控制台登录-h4"></a>

#### 控制台登录

1.  1
    
    <a id="console-login-authorize"></a>
    
    浏览器完成授权
    
    运行以下命令，在弹出的浏览器中完成阿里云控制台登录授权：
    
    <a id="code-block-17"></a>
    
    ```bash
    bl auth login --console
    ```
    
    此方式同时打通 `app list`、`usage free` 等控制台能力。登录时不创建 API Key；首次模型调用会自动创建一个普通模型 API Key，并为 HappyWan、Prime 等模型解析业务空间地址。显式传入 `--api-key`、`--base-url` 或凭据参数时不会自动创建。需要立即拿到 Key 的脚本，可先运行一次模型命令，或用 `bl auth login --api-key` 导入。
    
2.  2
    
    <a id="console-login-no-browser"></a>
    
    无法打开浏览器时
    
    使用 `--no-browser` 打印登录链接，或通过 `--token-stdin` 从标准输入导入访问令牌：
    
    <a id="code-block-18"></a>
    
    ```bash
    bl auth login --console --no-browser
    ```
    

**其他方式：环境变量**

不落盘到配置文件，通过环境变量注入凭证。

<a id="sec-tabs-4"></a>

<a id="模型调用"></a>

<a id="模型调用-h4"></a>

#### 模型调用

在 shell 中设置 `DASHSCOPE_API_KEY` 即可（接入地址可通过 `BAILIAN_BASE_URL` 覆盖）。适合 CI / 非交互环境，通过密钥管理注入，避免在脚本中硬编码。

<a id="openapi-与控制台"></a>

<a id="openapi-与控制台-h4"></a>

#### OpenAPI 与控制台

设置 `BAILIAN_ACCESS_KEY_ID`、`BAILIAN_ACCESS_KEY_SECRET` 和可选的 `BAILIAN_SECURITY_TOKEN`。AK/SK 按“命令参数 → 百炼环境变量 → 百炼配置 → 阿里云环境变量”整组解析，不跨来源拼接字段。控制台令牌缺失或过期时，CLI 会用可用的 AK/SK 自动获取。

<a id="校验配置"></a>

## 校验配置

登录命令本身已完成可用性测试，通过后只需确认配置状态：

<a id="code-block-19"></a>

```bash
bl auth status --output json
```

无需再执行重复的模型调用测试。若登录失败，可根据输出中的 `hint` 或 `message` 排查（网络、Key 无效、`base_url` 等）。

> **警告**
>
> 汇报鉴权状态时只使用 masked 字段，切勿回显完整 API Key，也不要把真实 Key 写入仓库、日志或聊天记录的可公开部分。

<a id="退出登录"></a>

## 退出登录

需要清除本地凭证、退出登录状态时，执行：

<a id="code-block-20"></a>

```bash
bl auth logout
```

<a id="卸载-cli"></a>

## 卸载 CLI

> **警告**
>
> 以下操作只影响本地环境，不会删除控制台 API Key 或订阅。如需保留配置和凭据，卸载前先备份 `~/.bailian`（Windows 为 `%USERPROFILE%\.bailian`），恢复时放回原路径；备份包含凭据，请妥善保管。删除该目录会一并清理本地配置和凭据。

<a id="sec-tabs-5"></a>

<a id="npm"></a>

<a id="npm-h4"></a>

#### npm

<a id="code-block-21"></a>

```bash
npm uninstall -g bailian-cli
```

<a id="二进制脚本"></a>

<a id="二进制脚本-h4"></a>

#### 二进制脚本

macOS / Linux：

<a id="code-block-22"></a>

```bash
rm -f "$HOME/.local/bin/bl" "$HOME/.local/bin/bailian"
rm -r "$HOME/.local/share/bailian-cli"
```

Windows（PowerShell）：

<a id="code-block-23"></a>

```powershell
Remove-Item -Recurse "$env:LOCALAPPDATA\bailian-cli"
```

<a id="常见问题"></a>

## 常见问题

<a id="accordion-各鉴权方式有什么区别"></a>

各鉴权方式有什么区别？

推荐优先使用 OAuth：一次授权同时覆盖控制台与 OpenAPI 管控两类命令，票据过期自动续期，可打开和无法打开浏览器的环境都能用。

CLI 命令按所需凭证分四类：模型调用类（模型对话、生图／生视频等，需模型 API Key）、控制台类（控制台侧查询与管理，需控制台票）、OpenAPI 管控类（Token Plan 席位等管控操作，需 AK/SK 或 STS）、免鉴权类（版本／帮助等本地命令，无需任何凭证即可调通）。

| 方式 | 可调通的命令类型 | 有效期与续期 | 说明 |
| --- | --- | --- | --- |
| OAuth（推荐） | 控制台类、OpenAPI 管控类；不含模型 API Key，模型调用类需另行配置 API Key | 一次授权后可连续多天保持有效，过期自动续期，期间无需手动重登；有效期结束后重新授权一次 | 可打开浏览器、无法打开浏览器均适合：有浏览器时同意一次即完成登录；无浏览器时加 `--no-browser`，把授权后完整 URL 粘回 CLI；权限与授权时所用账号一致 |
| API Key（普通 / Token Plan） | 模型调用类；不覆盖控制台类与 OpenAPI 管控类 | Key 长期有效、不自动过期；轮转与吊销需在控制台手动操作 | 可打开浏览器、无法打开浏览器均适合，尤其适合 CI 等手里已有 Key 的场景；含普通与 Token Plan 两种 Key，命令覆盖相同；可用环境变量提供 Key，不存到本地文件 |
| OpenAPI（AK/SK 引导页 / AK/SK 临时令牌） | OpenAPI 管控类；存在有效 AK/SK 时 CLI 可自动获取控制台登录凭证，连带覆盖控制台类 | AK/SK 长期有效、需手动轮转；临时令牌短期有效，过期后重新执行生成命令 | 引导页仅支持可打开浏览器的环境，引导创建专用子账号、只授予最小必要权限；临时令牌支持无法打开浏览器的环境，适合 CI 等自动运行场景 |
| 控制台登录 | 控制台类、模型调用类（首次模型调用时自动创建一个普通模型 API Key）；不覆盖 OpenAPI 管控类 | 登录状态仅 1 天有效，过期需重新登录；自动创建的模型 API Key 长期有效 | 适合可打开浏览器的环境临时调试；无法打开浏览器时可用 `--no-browser` 或 `--token-stdin` 登录 |

多种凭证可以共存。执行 `bl auth status --output json` 查看当前各凭证来源，执行 `bl config use --name <profile>` 切换 Profile。

<a id="accordion-bl-command-not-found"></a>

bl: command not found

全局 bin 目录不在 PATH 中。执行 `npm config get prefix`，将其下的 `bin` 目录加入 PATH 后重试。

<a id="accordion-安装报错-engines"></a>

安装报错 engines

Node.js 版本过低。升级到 ≥ 18.17.0 后重新安装。

<a id="accordion-401-鉴权失败"></a>

401 / 鉴权失败

未登录或 API Key 无效。按 Key 类型重新执行对应的登录命令（普通 API Key 或 Token Plan）。

<a id="accordion-为什么-cli-调用模型没有扣减-token-plan"></a>

为什么 CLI 调用模型没有扣减 Token Plan？

当前生效的凭据是普通 API Key（`default` Profile）。Token Plan 需使用订阅的 API Key 并登录到 `token-plan` Profile；可用 `bl auth status --output json` 查看当前生效的凭据来源。

<a id="accordion-如何让-cli-调用模型时使用-token-plan"></a>

如何让 CLI 调用模型时使用 Token Plan？

使用订阅 API Key 登录 Token Plan Profile：`bl auth login --config token-plan --api-key <sk-sp-Key>`。已有该 Profile 时，用 `bl config use --name token-plan` 将其切换为当前生效配置。

<a id="accordion-只配置-token-plan-api-key-能否使用全部-cli-功能"></a>

只配置 Token Plan API Key 能否使用全部 CLI 功能？

不能。模型调用类命令可用；控制台类命令（如 `app list`、`usage free`、`workspace`）需要先完成控制台登录（`bl auth login --console`），Token Plan 席位管理等命令还需要阿里云 OpenAPI AK/SK 凭据（通过 `bl auth login --open-api` 配置）。鉴权方式见[鉴权配置](#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。

<a id="accordion-提示-no-openapi-ak-sk-credentials-found"></a>

提示 No OpenAPI AK/SK credentials found

当前没有可用的 OpenAPI 凭据。执行 `bl auth login --open-api` 打开配置引导页，完成引导后按页面提示填入 AccessKey；已有 AccessKey 时直接执行 `bl auth login --open-api --access-key-id <id> --access-key-secret <secret>`。`bl auth status` 提示 `OpenAPI (AK/SK) is not configured` 时同理。

<a id="accordion-如何查看和切换当前生效的-api-key"></a>

如何查看和切换当前生效的 API Key？

执行 `bl auth status --output json` 查看当前凭据（脱敏输出）；执行 `bl config list` 查看全部 Profile，`bl config use --name <profile>` 切换当前 Profile。

<a id="accordion-企业网络无法访问-npm"></a>

企业网络无法访问 npm

需配置镜像或代理。配置 registry 或代理后再安装。

<a id="accordion-本机只有-pnpm-没有-npm"></a>

本机只有 pnpm、没有 npm

改用二进制安装脚本（无需 Node.js/npm）：`curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash`；也可以先安装或修复 npm 再用 `npm install -g bailian-cli`，但不要改用 pnpm / yarn 安装 CLI。

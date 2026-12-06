# 首次使用百炼微调 Skill

## 检查本机运行条件

要操作百炼或检查工具版本时，在实际执行任务的终端运行 `command -v bl` 和 `bl --version`。按本次任务用子命令的 `--help` 核对所需入口和参数，例如托管评测用 `bl console call --help`。找不到 `bl` 时，检查已知安装目录是否只是缺少 PATH；已有可执行文件就按绝对路径验证。确实缺失时，按下文准备。 [百炼 CLI 安装说明](https://help.aliyun.com/zh/model-studio/cli/installation)

只核对已有本地回执时可直接读材料。运行包内脚本时按该步骤核对解释器和工具。用户另行提供配方或要求检查其他工具时，按其说明核对所需依赖，例如用 `uv --version` 读取当前版本。

只问环境时，交付实际工具路径、版本和缺项，到此结束。安装 Skill、准备环境或执行需要 CLI 的任务时，接着准备 CLI。首次访问百炼时按[认证与工作空间](authentication.md)核对所需身份。生产首次缺少管理面身份且尚未选择方式时，展示[三种授权方式](authentication.md#选择生产控制台授权方式)，请用户选择。训练查询缺少模型 Key 时，直接[配置目标空间的模型 API Key](authentication.md#为训练配置模型-api-key)，接回原参数查询。

## 安装 Skill 时准备 CLI

向用户提供可复制的安装提示词时，保留官方说明的完整 URL：

```text
请按照 https://bailian.aliyun.com/cli/install.md 检查并安装百炼 CLI，再为当前编程助手安装或启用官方 bailian-ft Skill。完成后告诉我 bl --version 的实际结果，并确认当前助手能读取这个 Skill。
```

在宿主实际执行任务的终端完成准备。macOS/Linux 将 `skill_dir` 设为已注册的 `bailian-ft` 目录并运行[包内脚本](../../scripts/ensure_bl.sh)。

```bash
bash "$skill_dir/scripts/ensure_bl.sh"
```

脚本先查 PATH、用户安装目录和 npm 全局目录。发现 `bl` 就用同一路径验证 `--version` 和 `finetune --help`。确实缺失时安装到用户目录，再做相同验证。两项成功后，安装回执记录输出的 `bl_path` 和 `bl_version`。后续工具调用可直接使用这个绝对路径。CLI 验证失败时，报告失败步骤，修正后重跑即可复用已注册的 Skill。

Windows 运行本页的 [PowerShell 安装步骤](#windows-powershell)，在同一次安装请求中完成复用或安装和验证。

## 执行机上没有 bl

只要求检查时，报告缺失和可用安装方式，到此结束。远端执行者需要分步指令时，可按下面的步骤准备。安装阶段无需百炼凭证。

1. **先找现有 CLI。** macOS/Linux 用 `uname -s`、`uname -m` 确认系统和架构。先查 PATH 和上面列出的已有安装位置。确实缺失时，能运行 `node --version`、`npm --version` 就用 `npm view bailian-cli@latest version engines --json` 核对 Node 是否满足包要求。符合时用 npm，否则用官方二进制安装器。
2. **安装 CLI。** macOS/Linux 的 npm 示例在用户目录安装，跳过 npm 生命周期脚本，避免附带注册其他 Skills；以下命令在同一 shell 执行，任一步失败即停止。

   ```bash
   cli_prefix="$HOME/.local/share/bailian-ft/cli"
   npm install --global --prefix "$cli_prefix" --engine-strict --ignore-scripts bailian-cli@latest &&
     export PATH="$cli_prefix/bin:$PATH" &&
     command -v bl && bl --version && bl finetune --help
   ```

   无兼容 npm 时，macOS/Linux 使用下面的官方二进制安装器。仅安装 CLI，随后按安装器给出的绝对路径校验。[官方安装说明](https://help.aliyun.com/zh/model-studio/cli/installation)

   ```bash
   installer=$(mktemp) &&
     curl -fsSL https://bailian.aliyun.com/cli/install.sh -o "$installer" &&
     BAILIAN_SKIP_SKILL_INIT=1 bash "$installer"
   ```

3. **在实际执行任务的环境复验。** 从安装目录运行 `bl --version` 和 `bl finetune --help`，有业务任务时另查本次叶子命令的 `--help`。例如，用户想确认远端能创建文本训练任务，验证命令为 `bl finetune text create --help`。macOS/Linux 的 npm 示例对应 `"$cli_prefix/bin/bl"`。报告路径、实际版本和可用入口。不同工具调用未必共享 PATH，后续用已经验证的绝对路径。网络、包源、权限或架构出错时，保留具体错误与已完成步骤，解决后从该步接续。首次访问百炼再按[所需操作核对身份](authentication.md)。


### Windows PowerShell

在 Agent 的 PowerShell 终端运行以下命令。先使用已有的 `bl`，同时检查 npm 前缀与官方二进制目录。缺少时优先使用 npm 的用户级安装；Node 引擎不兼容或缺少 npm 时使用官方二进制安装器。遇到本机执行策略限制，按安装错误处理。

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $prefix = Join-Path $env:LOCALAPPDATA 'bailian-cli'
    $binaryRoot = if ($env:BAILIAN_SHARE_DIR) { $env:BAILIAN_SHARE_DIR } else { $prefix }
    $binary = Join-Path $binaryRoot 'bin/bl.exe'
    $npmBl = Join-Path $prefix 'bl.cmd'
    $bl = (Get-Command bl -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1).Source
    $npm = (Get-Command npm.cmd -CommandType Application -ErrorAction SilentlyContinue).Source
    if (-not $bl) {
        $bl = @($npmBl, $binary) | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
    }
    if (-not $bl -and $npm) {
        & $npm --version | Out-Null
        if ($LASTEXITCODE -ne 0) { $npm = $null }
    }
    if (-not $bl -and $npm) {
        $globalPrefix = & $npm prefix --global
        if ($LASTEXITCODE -eq 0 -and $globalPrefix) {
            $globalBl = Join-Path $globalPrefix 'bl.cmd'
            if (Test-Path -LiteralPath $globalBl -PathType Leaf) { $bl = $globalBl }
        }
    }
    if (-not $bl -and $npm -and (Get-Command node -CommandType Application -ErrorAction SilentlyContinue)) {
        $npmLog = New-TemporaryFile
        try {
            # Windows PowerShell 将部分原生命令的 stderr 转成错误流；按 npm 自身退出码判定。
            $ErrorActionPreference = 'Continue'
            & $npm install --global --prefix $prefix --engine-strict --ignore-scripts bailian-cli@latest 2> $npmLog.FullName
            $ErrorActionPreference = 'Stop'
            if ($LASTEXITCODE -eq 0) { $bl = $npmBl }
            elseif (-not (Select-String -LiteralPath $npmLog.FullName -Pattern 'code EBADENGINE' -Quiet)) {
                throw (Get-Content -LiteralPath $npmLog.FullName -Raw)
            }
        } finally { Remove-Item -LiteralPath $npmLog.FullName }
    }
    if (-not $bl) {
        $installer = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString() + '.ps1')
        $previous = $env:BAILIAN_SKIP_SKILL_INIT
        try {
            Invoke-WebRequest -UseBasicParsing -Uri https://bailian.aliyun.com/cli/install.ps1 -OutFile $installer
            $env:BAILIAN_SKIP_SKILL_INIT = '1'
            & powershell.exe -NoProfile -File $installer
            if ($LASTEXITCODE -ne 0) { throw "百炼 CLI 二进制安装失败 ($LASTEXITCODE)" }
            $bl = $binary
        } finally {
            $env:BAILIAN_SKIP_SKILL_INIT = $previous
            if (Test-Path -LiteralPath $installer) { Remove-Item -LiteralPath $installer }
        }
    }
    $version = & $bl --version
    if ($LASTEXITCODE -ne 0 -or -not $version) { throw "验证失败 $bl --version" }
    # CLI 可将正常帮助写到 stderr，Windows PowerShell 也须按退出码与正文核对。
    $ErrorActionPreference = 'Continue'
    $helpText = (& $bl finetune --help 2>&1 | Out-String)
    $helpStatus = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
    if ($helpStatus -ne 0 -or $helpText -notmatch 'finetune') {
        throw "验证失败 $bl finetune --help`n$helpText"
    }
    "bl_path=$bl"
    "bl_version=$version"
    "bl finetune --help: OK"
}
```

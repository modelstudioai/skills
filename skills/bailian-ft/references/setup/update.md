# 更新已安装的 bailian-ft

用户可以直接说“检查一下百炼微调 Skill 有没有新版”，也可以说“更新我当前使用的 bailian-ft，保留本地修改，更新后验证”。

**先分清意图。** 问方法就解释。只检查时只读查询和比较，不安装、不切换入口。明确要求更新时才执行更新。日常训练、推理或评测时不主动升级。整个流程只处理 `bailian-ft`，保持百炼 CLI、站点、工作空间、其他 Skill 和 MCP 配置不变。

## 找到正在用的副本

1. 从宿主本次加载的 `SKILL.md` 确认入口和实际路径，解析符号链接。记录宿主、项目根目录、项目级或用户级、原安装来源以及更新前的提交号或内容摘要。只查看与这个 Skill 相关的安装记录。不要输出凭证。
2. 用路径和安装记录一起确定下表中的一行。用户点名了项目或全局就按指定范围处理。两份同名时优先选择明确指定或正在加载的那份。仍无法定位、两种工具同时声明管理同一路径，或共享目录会连带改变未授权的其他副本时，列出受影响的路径并请用户选择。
3. 核对原来源和版本固定设置。比对安装时的文件清单、内容摘要或原提交。若有本地编辑、新增文件、固定版本、来源改变或无法确认归属，保留现场并说明还需确认什么。不要强制覆盖、解锁、自动换源或重复安装。

| 能核实的安装记录 | 下一步 |
| --- | --- |
| 百炼 CLI 的安装记录与实际路径、宿主、范围一致 | [百炼公共源](#百炼公共源) |
| 项目 `skills-lock.json` 或用户级 `skills` 锁记录能对应到这个入口、仓库和子目录 | [npx skills](#npx-skills) |
| 入口直接指向专用于安装的 Git 检出中的 `skills/bailian-ft/` | [Git 检出](#git-检出) |
| 独立复制、压缩包或宿主导入，有原始包或交付记录 | [独立目录](#独立目录) |

## 百炼公共源

以 Codex 用户级安装为例。先查本机帮助，核对 `installations` 中的 `agent`、`scope`、`installed_path`、`locked_version` 和 `install_state`。只按实际支持的宿主与范围替换参数，不从目录名猜测。项目级命令在对应项目根目录执行。使用私有或工作空间源时沿用原来源与标识，禁止改用公共源。

```bash
bl skill get --name bailian-ft --with-mcp false --output json
bl skill update --source oss --name bailian-ft --agent codex --scope user --diff --dry-run --output json
```

只有目标唯一、来源一致、确有新版且用户要求更新时才运行下一条，随后重复上面的 `get`。预演可能提示需下载才能比较，甚至返回 `UPDATED`，只表示计划。收到 `NOT_INSTALLED` 只说明本次选择没有对应的托管记录，继续核对原入口，不能直接改用 `add`。遇到 `MODIFIED_CONFLICT` 或 `SOURCE_MISMATCH` 停止写入。

```bash
bl skill update --source oss --name bailian-ft --agent codex --scope user --output json
```

检查目标行状态和原因。实际执行的 `UP_TO_DATE` 记为已是最新版，`DELISTED` 或未命中目标不能这样报告。没有版本号时与原源发布的 `content_hash`、本地安装记录和文件内容核对。

## npx skills

在项目根目录核对[本机工具支持的参数](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-update)。用原安装记录里的来源，确认记录的仓库、子目录和作用域。每次只选一行，省略范围可能更新两份。缺少按名称和范围更新的能力时停下说明，禁止改用全量更新。

| 目标 | 只检查 | 用户已要求更新且检查通过 |
| --- | --- | --- |
| 当前项目 | `npx skills check bailian-ft -p` | `npx skills update bailian-ft -p` |
| 当前用户全局 | `npx skills check bailian-ft -g` | `npx skills update bailian-ft -g` |

`check` 退出码 1 可能表示有新版、本地有改动或来源无法核实，读明细后再决定。全局锁缺少可比文件摘要时，从记录的原提交取同一子目录与本地逐文件比对。更新后在原范围复查锁记录、实际目录和 `check` 结果。不要跳过安装工具的安全提示。

## Git 检出

只对原安装专用检出操作。核实原仓库、分支和入口，确认工作树干净且没有本地独有提交。仅检查时用 `git ls-remote --heads origin "refs/heads/$branch"` 比较目标。明确更新后，在该检出根目录按已核实的分支执行。分支名用原安装记录中的值，不替换成仓库默认分支。

```bash
(
  set -eu
  test "$(git branch --show-current)" = "${branch:?请指定原安装分支}"
  test -z "$(git status --porcelain --untracked-files=all)"
  git fetch origin "refs/heads/$branch"
  target=$(git rev-parse FETCH_HEAD)
  git merge-base --is-ancestor HEAD "$target"
  git merge --ff-only --no-overwrite-ignore "$target"
  test "$(git rev-parse HEAD)" = "$target"
)
```

非快进、分支不符或与开发工作区共用时，保留原检出。若宿主用的是拷贝，只更新仓库不会更新拷贝。

## 独立目录

从原安装记录确认来源，在独立位置取得同一渠道的新版，先验证包和原版差异。确认旧目录无本地修改后，完整备份到宿主扫描目录外，再通过原宿主导入或整体替换这一份目录。验证失败时恢复原副本。没有来源或原版证据时，先请用户指定原始包或确认迁移方式。不要将手动目录直接交给另一种包管理器覆盖。

## 验证与回执

- 从原入口重新打开 `SKILL.md`，核对相对引用和包内脚本，例如 `references/setup/overview.md`、`scripts/ensure_bl.sh` 和本次变更的文件。与目标发布包的文件清单和内容或锁定的提交核对。只看退出码、预演、上游提交或 CLI 版本都不足以证明本地已更新。
- 运行 `bl --version` 和 `bl finetune --help` 检查兼容性。CLI 无法使用时单独说明。重载宿主或在新会话核实发现的副本，未能验证时明确写“文件已更新，宿主加载待验证”。
- 告知用户实际路径、来源和范围、前后版本或摘要、是否发生写入、验证结果及保留的其他副本。区分可更新、已更新、已是最新版和未更新的具体原因。

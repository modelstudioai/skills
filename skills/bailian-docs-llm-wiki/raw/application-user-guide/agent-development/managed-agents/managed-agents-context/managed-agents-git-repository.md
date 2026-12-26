---
source_url: https://help.aliyun.com/zh/model-studio/managed-agents-git-repository
---

# 挂载 Git 仓库

创建会话时挂载 Git 仓库，智能体可在沙箱中读取指定分支或提交的代码。

<a id="支持范围"></a>

<a id="h-git-scope"></a>

## 支持范围

-   创建会话时绑定，不能运行时追加或单独卸载。
-   支持同时挂载多个仓库，单个会话最多 10 个。
-   控制台提供**通用 Git 仓库**类型，适用于 GitLab、Gitee、Bitbucket、阿里云 Codeup 等 HTTPS Git 服务。
-   通过 API 创建带 Git 仓库的会话时，必须同时传入 `sandbox.enable_snapshot=true` 和整数 `snapshot_persistent_seconds`（86400～2592000 秒），API 不会自动补齐。

> **说明**
>
> Git 仓库只能在创建会话时绑定。创建后不能修改仓库地址、挂载路径或检出目标；访问令牌可以通过 API 更新。

<a id="控制台操作"></a>

<a id="h-git-console"></a>

## 控制台操作

1.  在智能体详情页点击**新建会话**。
2.  在**资源**区点击 **+**，选择 **Git 仓库**。
3.  填写仓库地址、密码或访问令牌，并选择检出模式。公开仓库可以不填令牌。
4.  需要多个仓库时重复添加；创建前可点击资源卡片上的删除按钮。
5.  添加 Git 仓库后，**沙箱持久化**自动开启并锁定，设置快照保留时长。
6.  点击**创建会话**。

<a id="字段说明"></a>

<a id="h-git-fields"></a>

### 字段说明

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| 仓库类型 | 是 | 固定为**通用 Git 仓库** |
| 仓库地址 | 是 | HTTPS 克隆地址。使用密码或访问令牌时必须包含用户名，例如 `https://username@gitlab.com/group/project.git`；不能包含密码或 Token |
| 密码或访问令牌 | 否 | 公开仓库可不填；私有仓库按服务商要求填写。需要推送时，令牌需具备写入权限 |
| 检出模式 | 否 | 支持分支检出和提交检出。分支检出留空使用仓库默认分支，也可填写 `main`、`feature/demo` 等分支名；提交检出填写完整提交 SHA |

<a id="校验规则"></a>

<a id="h-git-validation"></a>

### 校验规则

-   仓库地址必须是合法的 HTTPS 地址，不支持 HTTP、SSH、FTP 等协议。
-   仓库地址中不能包含密码或 Token。
-   分支名仅支持字母、数字、`.`、`_`、`-`、`/`，不允许连续 `..`，不能以 `/` 开头或结尾。分支格式非法时，创建会话会返回 400。
-   同一仓库地址和同一检出目标不能重复挂载；不同分支或提交可以分别挂载。
-   分支或提交必须存在于仓库中。格式合法但目标不存在时，会话可能创建成功，首次运行时准备失败。

<a id="挂载路径"></a>

<a id="h-git-path"></a>

### 挂载路径

控制台自动生成挂载路径，通常在 `/workspace/<仓库名>`；指定非默认分支时可能带分支后缀。实际路径以会话返回的资源信息为准。

Git 仓库在创建会话时检出到沙箱，每个会话使用独立检出。

智能体在工具调用中按实际路径访问。可以在系统提示词中直接告知路径，例如：仓库位于 `/workspace/project`。

<a id="通过-api-挂载"></a>

<a id="h-git-api"></a>

## 通过 API 挂载

创建会话时，将 Git 仓库放在 `resources` 数组中，并同时设置 `sandbox.enable_snapshot=true` 和整数 `snapshot_persistent_seconds`（86400～2592000 秒）。API 不会自动补齐这两个字段：

<a id="code-block"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/sessions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent": {"type": "agent", "id": "agent_xxx"},
    "environment_id": "env_xxx",
    "title": "代码分析会话",
    "sandbox": {
      "enable_snapshot": true,
      "snapshot_persistent_seconds": 259200
    },
    "resources": [
      {
        "type": "git_repository",
        "url": "https://username@gitlab.com/group/project.git",
        "authorization_token": "glpat-xxxxxxxxxxxxxxxxxxxx",
        "mount_path": "/workspace/project",
        "checkout": {"type": "branch", "name": "main"}
      }
    ]
  }'
```

使用 `authorization_token` 时，`url` 必须包含用户名，例如 `https://username@gitlab.com/group/project.git`。密码或 Token 只通过 `authorization_token` 传递，不能写进 `url`。

`authorization_token`、`mount_path`、`checkout` 都可以省略：

-   公开仓库省略 `authorization_token`。
-   省略 `mount_path` 时，服务端按仓库名生成路径，实际路径以响应中的 `mount_path` 为准。自定义路径必须以 `/workspace/` 开头，`/workspace/` 后不能为空，同一会话内不能重复。
-   省略 `checkout` 时使用仓库默认分支，响应中的 `checkout` 为 `null`。

<a id="检出模式"></a>

<a id="h-git-checkout"></a>

### 检出模式

控制台和 API 都支持分支检出和提交检出：

检出分支：

<a id="code-block-2"></a>

```json
{"type": "branch", "name": "feature/example"}
```

检出提交：

<a id="code-block-3"></a>

```json
{"type": "commit", "sha": "0123456789abcdef0123456789abcdef01234567"}
```

<a id="挂载多个仓库"></a>

<a id="h-git-multi"></a>

### 挂载多个仓库

在 `resources` 数组中添加多个 Git 项即可。每个仓库的 `mount_path` 必须不同。API 允许同一仓库地址和同一检出目标挂载到不同路径；控制台会阻止同一仓库地址和同一检出目标重复挂载。

<a id="查询与更新凭据"></a>

<a id="h-git-query"></a>

## 查询与更新凭据

创建会话后，可以通过以下接口查询 Git 资源：

-   [获取 Session](../../../../application-api-reference/managed-agents-api/session-api/session-get.md)：响应的 `resources` 包含 Git 仓库的地址、挂载路径和检出目标。
-   [列出会话资源](../../../../application-api-reference/managed-agents-api/session-api/session-resources-api/session-resource-list.md)：分页列出全部资源。
-   [查询会话资源详情](../../../../application-api-reference/managed-agents-api/session-api/session-resources-api/session-resource-get.md)：查询单条资源。

需要轮换访问令牌时，使用[更新 Git 仓库凭据](../../../../application-api-reference/managed-agents-api/session-api/session-resources-api/session-resource-update.md)：

<a id="code-block-4"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/sessions/sesn_xxx/resources/sesrsc_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"authorization_token": "glpat-xxxxxxxxxxxxxxxxxxxx"}'
```

接口只接受 `authorization_token`，不能为空，也不能同时修改其他字段。查询接口不会返回令牌。

<a id="限制"></a>

<a id="h-git-limits"></a>

## 限制

-   Git 仓库只能在创建会话时挂载，不能通过运行时资源接口追加，也不能单独卸载。
-   更新 Session 的接口不能修改 `resources`；仓库地址、挂载路径和检出目标创建后不可改绑。需要更换仓库时，新建会话。
-   删除会话时，Git 仓库配置与凭据引用一并清除。归档会话仍可查询资源信息。
-   挂载 Git 仓库的会话必须开启沙箱持久化，快照保留时长为 1～30 天。
-   首次运行时如果提示 Git 仓库准备失败，可以重试；持续失败时检查仓库地址、分支或提交是否存在、令牌权限和网络可达性。

<a id="安全建议"></a>

<a id="h-git-security"></a>

## 安全建议

-   只为令牌授予完成任务所需的最小权限。只读取代码时使用只读权限；需要推送时再授予写入权限。
-   使用密码或访问令牌时，仓库地址需要包含用户名；不要把密码或 Token 写进地址，密码或 Token 使用 `authorization_token` 单独提交。
-   定期轮换令牌，使用[更新 Git 仓库凭据](../../../../application-api-reference/managed-agents-api/session-api/session-resources-api/session-resource-update.md)替换。
-   查询接口不返回令牌，但仍需妥善保管创建时使用的令牌。

<a id="相关文档"></a>

<a id="h-git-related"></a>

## 相关文档

-   [文件上传与挂载](managed-agents-file.md)：上传文件并挂载到会话。
-   [记忆库](managed-agents-memory-store.md)：跨会话保留智能体的工作笔记。
-   [发起会话](../managed-agents-session/managed-agents-session-event.md)：创建会话时指定挂载资源。
-   [更新 Git 仓库凭据](../../../../application-api-reference/managed-agents-api/session-api/session-resources-api/session-resource-update.md)：轮换访问令牌。

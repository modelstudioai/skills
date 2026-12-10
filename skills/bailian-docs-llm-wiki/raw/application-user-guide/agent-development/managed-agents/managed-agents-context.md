---
source_url: https://help.aliyun.com/zh/model-studio/managed-agents-context
---

# Agent 上下文管理

通过挂载资源扩展智能体在会话中可访问的数据。文件和记忆库独立管理；Git 仓库在创建会话时绑定。

<a id="挂载资源"></a>

<a id="h-ctx-resources"></a>

## 挂载资源

文件和记忆库独立管理，可挂载到一个或多个会话，生命周期与会话解耦。Git 仓库在创建会话时绑定，随会话存在。

| 资源类型 | 说明 |
| --- | --- |
| [文件上传与挂载](managed-agents-context/managed-agents-file.md) | 上传到平台的文件，挂载后以副本形式出现在会话沙箱的指定路径。单个文件不超过 50 MB |
| [Git 仓库](managed-agents-context/managed-agents-git-repository.md) | 创建会话时检出的代码仓库，智能体可在沙箱中读取指定分支或提交。创建后不可改绑 |
| [记忆库](managed-agents-context/managed-agents-memory-store.md) | 跨会话持久化的文件树，挂载后智能体通过文件工具读写，内容跨会话保留 |

> **重要**
>
> 通过阿里云百炼 CLI 发起会话时，也可在配置文件中声明需要挂载的资源。详见[使用 CLI](https://help.aliyun.com/zh/model-studio/managed-agents-cli)。

<a id="资源与会话的关系"></a>

<a id="h-ctx-lifecycle"></a>

## 资源与会话的关系

<a id="挂载时机"></a>

<a id="h-ctx-mount-time"></a>

### 挂载时机

-   **创建会话时挂载**：在 `resources` 字段中指定资源列表和挂载路径。
-   **运行时追加**：通过 **POST** `/sessions/{session_id}/resources` 追加，实时生效，无需重启会话。仅文件支持此方式；记忆库和 Git 仓库只能在创建会话时挂载，创建后不可新增或卸载，挂载配置不可修改；Git 仓库访问令牌可通过 API 更新。
-   **Git 仓库额外要求**：挂载 Git 仓库的会话必须开启沙箱持久化，即在创建时设置 `sandbox.enable_snapshot=true`。

<a id="路径约定"></a>

<a id="h-ctx-path"></a>

### 路径约定

-   文件挂载在 `/mnt/session/uploads` 前缀下，路径自行填写。
-   记忆库挂载在 `/mnt/memory/<名称>`，路径由服务端按记忆库名称生成。
-   Git 仓库挂载在 `/workspace/<路径>`。控制台自动生成路径；API 可省略 `mount_path` 由服务端生成，实际路径以响应为准。

在系统提示词中可直接引用完整路径，智能体即可通过工具访问。

<a id="会话隔离"></a>

<a id="h-ctx-isolation"></a>

### 会话隔离

文件挂载时，平台做一份内部拷贝放入会话沙箱，会话内的修改不影响原始资源，也不影响挂载了同一资源的其他会话。记忆库不做拷贝：读写挂载的修改直接写回记忆库，供后续会话复用；只读挂载不产生修改。Git 仓库在创建会话时检出到沙箱，每个会话使用独立检出。

<a id="下一步"></a>

## 下一步

-   [文件上传与挂载](managed-agents-context/managed-agents-file.md)：上传文件并挂载到会话。
-   [挂载 Git 仓库](managed-agents-context/managed-agents-git-repository.md)：创建会话时检出代码仓库。
-   [记忆库](managed-agents-context/managed-agents-memory-store.md)：跨会话保留智能体的工作笔记。
-   [发起会话](../../../application-api-reference/managed-agents-api/session-api/session-create.md)：创建会话时指定挂载资源。
-   [定义 Agent](managed-agents-agent/managed-agents-agent-definition.md)：配置系统提示词和工具。

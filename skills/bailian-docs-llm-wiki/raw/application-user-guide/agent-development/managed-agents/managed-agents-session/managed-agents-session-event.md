---
source_url: https://help.aliyun.com/zh/model-studio/managed-agents-session-event
---

# 发起会话

会话承载智能体的一次运行实例，全部消息、工具调用与状态变更以事件形式实时记录。

<a id="会话-session"></a>

<a id="0daf2cd71e8dd"></a>

## 会话（Session）

会话是智能体的一次运行实例，承载多轮消息、工具调用与状态变更。控制台**新建会话**用于调试；生产环境通过 API 创建与驱动，详见 [Session API](../../../../application-api-reference/managed-agents-api/session-api.md)。

<a id="新建会话"></a>

<a id="session-create"></a>

### 新建会话

在智能体详情页点击**新建会话**，绑定运行环境（必选）后进入会话页面。创建时服务端快照当时的智能体配置，后续编辑智能体不影响已有会话。

通过 API 创建会话时，需绑定智能体与运行环境，服务端自动快照当前智能体配置。完整参数与响应字段详见[创建 Session API](../../../../application-api-reference/managed-agents-api/session-api/session-create.md)。

绑定的环境配置了预装包时，需等待预热完成，准备中的环境无法创建会话，详见[环境预热](../managed-agents-environment/managed-agents-cloud-hosting.md#h-env-warmup)。

<a id="fig-code-group"></a>

<a id="fig-code-group-bash-tab"></a>

bash

<a id="code-code-group-bash"></a>

```bash
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sessions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent": {"type": "agent", "id": "agent_xxx"},
    "environment_id": "env_xxx",
    "title": "Q3 销售数据分析",
    "resources": [
      {"type": "file", "file_id": "file_xxx", "mount_path": "/workspace/data.csv"}
    ]
  }'
```

<a id="fig-code-group-python-tab"></a>

python

<a id="code-code-group-python"></a>

```python
session = client.sessions.create(
    agent={"type": "agent", "id": "agent_xxx"},
    environment_id="env_xxx",
    title="Q3 销售数据分析",
    resources=[
        {"type": "file", "file_id": "file_xxx", "mount_path": "/workspace/data.csv"},
    ],
)
print(session.id, session.status)
```

<a id="fig-code-group-java-tab"></a>

java

<a id="code-code-group-java"></a>

```java
Session session = client.sessions().create(SessionCreateParam.builder()
    .agent(SessionAgent.ofOverride(Map.of("type", "agent", "id", "agent_xxx")))
    .environmentId("env_xxx")
    .title("Q3 销售数据分析")
    .resources(List.of(SessionResource.builder()
        .type("file")
        .fileId("file_xxx")
        .mountPath("/workspace/data.csv")
        .build()))
    .build());
System.out.println(session.getId() + " " + session.getStatus());
```

<a id="沙箱持久化"></a>

<a id="session-sandbox-persistence"></a>

### 沙箱持久化

创建会话时可开启沙箱持久化，保留沙箱的工作文件和环境修改，默认关闭。适合任务除最终产物外还有较多中间文件的场景。

在控制台**新建会话**页面的**配置**区域，打开**沙箱持久化**并设置**快照保留时长**（默认 3 天，支持 1–30 天）。通过 API 创建会话时，在请求体中传入 `sandbox`：`enable_snapshot` 控制是否开启，`snapshot_persistent_seconds` 指定单份快照的保留时间（单位秒，`172800` 表示 2 天）。完整字段见[创建 Session API](../../../../application-api-reference/managed-agents-api/session-api/session-create.md#h-sc-req)。

保留、释放与保存范围见[管理会话](managed-agents-session-operations.md#h-sandbox-persistence)。

<a id="会话级配置与-mcp-请求头"></a>

<a id="session-override"></a>

### 会话级配置与 MCP 请求头

创建会话时通过 `agent` 对象可覆盖本会话的系统提示词、工具、MCP Server 与技能，只传 `id` 则仅引用智能体；`mcp_configs` 为指定 MCP Server 的全部请求注入自定义 Header（如租户 ID、鉴权 token）。按会话传入不同鉴权信息时，先在注册 MCP 时用 `${Header名称}` 声明动态占位符，再在创建会话时通过 `mcp_configs` 传入当前会话的真实值，完整步骤与示例见[动态传入 MCP 鉴权 Header](../../../../_short/managed-agents-custom-mcp-skills-bb2b03130058d257.md#h-cm-dynamic-header)。覆盖只作用于本会话，不改动智能体本身。

> **说明**
>
> 会话级配置目前仅支持通过 API 设置；控制台创建的会话为只读快照，在会话页面的**智能体**标签页查看。

覆盖语义与完整字段见[创建 Session API](../../../../application-api-reference/managed-agents-api/session-api/session-create.md)；会话创建后可继续修改，见[管理会话](managed-agents-session-operations.md)。

<a id="会话页面布局"></a>

<a id="event-panel"></a>

### 会话页面布局

-   **事件面板**：实时展示当轮的处理过程。左上角下拉框可按类型筛选事件（All events / User / Agent / Tool / Tool\_output / Error / Model / System）。
-   **用量标签页**：展示运行时长、交互与执行、错误数、Token 用量和**沙箱持久化配置**。
-   **右侧标签页**：**智能体**、**环境**、**环境变量**、**记忆**、**文件**、**密钥库**标签页，分别查看当前会话快照的配置；**记忆**展示会话挂载的记忆资源。
-   **输入区**：底部输入框输入消息，点击**发送**提交；处理中可点击**中断**停止当前轮。

<a id="挂载资源"></a>

<a id="resource-mount"></a>

### 挂载资源

在会话页面的**资源**区上传或挂载已有文件，智能体在工具调用中按 `mount_path` 读写。详见[文件上传与挂载](../managed-agents-context/managed-agents-file.md)。运行时也可通过 API 动态挂载、查询与卸载文件资源，详见 [Session API](../../../../application-api-reference/managed-agents-api/session-api.md)。

记忆库在创建会话时于**资源**区点击 **+** 挂载。可以选择内置记忆或百炼记忆库（需先开通百炼记忆服务），并配置记忆库、实体 ID（百炼记忆）、权限与挂载信息（说明或描述）；创建后不可新增、卸载或修改。具体配置与限制详见[记忆库](../managed-agents-context/managed-agents-memory-store.md)。

Git 仓库在创建会话时于**资源**区点击 **+** 后选择 **Git 仓库**挂载，填写仓库地址、密码或访问令牌，并选择检出模式（分支或提交）；使用密码或访问令牌时，仓库地址需要包含用户名。添加后沙箱持久化自动开启并锁定。Git 仓库只能在创建时绑定，创建后不能改绑或单独卸载。详见[挂载 Git 仓库](../managed-agents-context/managed-agents-git-repository.md)。

<a id="归档与删除"></a>

<a id="a1b854f16dtaq"></a>

### 归档与删除

会话支持归档和删除两种操作：

-   **归档**：状态变为 `terminated`（终态），事件历史保留可查。适用于已完成的会话。
-   **删除**：硬删除，会话元数据、事件历史、内部拷贝的资源全部清除，不可恢复。如需保留事件历史请改用归档。

> **说明**
>
> 归档或删除会话时，系统会触发该会话快照资源的释放。快照清理失败不会阻塞会话的归档或删除，资源实际释放可能存在短暂延迟。

<a id="下一步"></a>

## 下一步

-   [管理会话](managed-agents-session-operations.md)：了解状态机、工具调用流程与归档删除。
-   [会话事件流（SSE）](managed-agents-event-stream.md)：了解全部事件类型与 SSE 订阅。
-   [Session API](../../../../application-api-reference/managed-agents-api/session-api.md)：用 API 创建会话、发消息、订阅事件流。

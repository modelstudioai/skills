---
source_url: https://help.aliyun.com/zh/model-studio/managed-agents-integration
---

# 接入管理

通过接入模板保存发起会话的启动配置，在控制台调试，并通过 API 接入业务。

<a id="概念"></a>

<a id="h-ig-concept"></a>

## 概念

接入模板将发起会话所需的配置（智能体、环境、环境变量、密钥库、资源和沙箱持久化）保存为可复用的模板。创建后生成接入模板 ID，可以在控制台调试，也可以通过 API 传入消息启动会话并获取回复。

控制台侧边栏的“接入管理”页是接入模板的管理入口。每次调试或通过 API 发起调用都会创建一个会话；会话的管理方式见[管理会话](managed-agents-session-operations.md)。

<a id="创建接入模板"></a>

<a id="h-ig-create"></a>

## 创建接入模板

在控制台[“接入管理”](https://bailian.console.aliyun.com/cn-beijing/managed-agent/integrations)页面点击**创建接入模板**，在创建页配置以下内容：

| 配置项 | 说明 |
| --- | --- |
| 接入模板名称 | 必填，用于标识模板。 |
| 接入模板描述 | 可选，说明模板用途。 |
| 智能体 | 必填，模板启动的智能体。 |
| 环境 | 可选，不选时使用默认运行环境。 |
| 环境变量 | 可选，点击**添加**，按行填写名称和值，注入会话运行时；详情页展示变量名称。 |
| 密钥库 | 可选，绑定密钥库，注入密钥。 |
| 资源 | 可选，点击**添加**，选择文件、记忆或 Git 仓库并挂载到会话。 |
| 沙箱持久化 | 可选，保留沙箱工作文件和环境修改，按快照规则保存并产生额外费用；快照保留时长默认 3 天，支持 1～30 天。 |

点击**创建接入模板**，创建成功后生成 v1 版本和唯一接入模板 ID。

> **说明**
>
> 密钥类取值使用密钥库。开启沙箱持久化会产生额外费用，详见[计费说明](../../../agent-billing/managed-agents-billing.md)。

<a id="编辑-版本与删除"></a>

<a id="h-ig-manage"></a>

## 编辑、版本与删除

-   **编辑**：在模板详情页点击**编辑配置**，修改后点击**保存接入模板**。每次保存生成一个新版本，详情页显示当前版本以及智能体、环境的版本号。
-   **删除**：在模板详情页的**更多操作**菜单中选择**删除接入模板**并确认。

> **警告**
>
> 删除后接入模板 ID 不可继续使用，操作不可恢复。

<a id="从已有会话创建接入模板"></a>

<a id="h-ig-from-session"></a>

## 从已有会话创建接入模板

在会话详情页右上角点击**去接入**，进入创建接入模板页。原会话的智能体和环境会自动带入，确认或补充配置后点击**创建接入模板**。

<a id="调试接入模板"></a>

<a id="h-ig-debug"></a>

## 调试接入模板

在模板详情页的**调试**页签，按以下方式验证模板：

1.  **开启新会话**：点击**开启新会话**，系统按当前已保存的模板配置创建一个独立会话。
2.  **发送消息**：在输入框输入消息并发送，可切换**对话视图**和**调试视图**查看回复与事件。
3.  **新建会话**：点击**新建会话**基于同一模板创建新的独立会话；已创建的会话保留在[会话](https://bailian.console.aliyun.com/cn-beijing/managed-agent/sessions)列表中。

每次新建会话生成新的会话 ID。调试会话与 API 接入创建的会话互相独立。

<a id="通过-api-调用"></a>

<a id="h-ig-api"></a>

## 通过 API 调用

在模板详情页的**集成**页签查看请求地址、鉴权方式并复制调用示例。使用接入模板 ID 替换请求地址中的 `SESSION_TEMPLATE_ID`：

<a id="code-block"></a>

```text
POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v2/apps/agent/{SESSION_TEMPLATE_ID}/completions
```

首次调用示例：

<a id="fig-code-group"></a>

<a id="fig-code-group-bash-tab"></a>

bash

<a id="code-code-group-bash"></a>

```bash
curl -sS -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v2/apps/agent/{SESSION_TEMPLATE_ID}/completions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "input": [
      {
        "role": "user",
        "type": "message",
        "content": [{"type": "text", "text": "你好，介绍一下你自己"}]
      }
    ],
    "stream": false
  }'
```

首次调用不传 `session_id`，服务端按模板当前配置创建会话并在响应中返回 `session_id`；后续轮次在请求中传入上一轮的 `session_id`。完整参数与响应字段、流式输出和多模态输入见[调用接入模板 API](../../../../application-api-reference/managed-agents-api/integration-api/integration-complete.md)。

<a id="下一步"></a>

<a id="h-ig-next"></a>

## 下一步

-   [调用接入模板 API](../../../../application-api-reference/managed-agents-api/integration-api/integration-complete.md)：启动会话、多轮对话、流式输出与多模态输入的完整接口。
-   [发起会话](managed-agents-session-event.md)：不使用接入模板时，直接创建和驱动会话。
-   [计费说明](../../../agent-billing/managed-agents-billing.md)：沙箱持久化等计费项说明。

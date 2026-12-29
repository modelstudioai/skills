---
source_url: https://help.aliyun.com/zh/model-studio/managed-agents-builtin-tools
---

# Agent 工具配置

Managed Agents 提供内置工具、多模态创作工具与自定义工具，覆盖任务规划、命令执行、文件操作、网络访问、知识检索、多模态内容生成与业务系统集成。内置工具在会话绑定的运行环境中执行，知识检索与多模态模型由平台调用，自定义工具由应用执行。

<a id="工具列表"></a>

<a id="h-bt-overview"></a>

## 工具列表

在智能体编辑页的**工具**区按需勾选。勾选的工具对该智能体的全部会话生效。

| 工具 | 作用 | 典型用途 |
| --- | --- | --- |
| `bash` | 在沙箱中执行 shell 命令 | 运行脚本、安装包、调用 CLI |
| `write` | 写入文件 | 生成报告、保存中间结果 |
| `read` | 读取文件内容 | 查看挂载的 CSV、日志、配置文件 |
| `edit` | 按字符串替换修改文件 | 小范围改动比全量写入更安全 |
| `glob` | 按模式查找文件 | 定位目标文件，例如 `*.csv` |
| `grep` | 在文件中搜索文本 | 日志排查、关键词定位 |
| `web_search` | 搜索互联网信息，返回相关网页的标题、链接和内容摘要 | 查询实时资讯与时效性信息（如天气、新闻）、检索外部资料 |
| `web_fetch` | 读取指定网页地址的正文内容，转换为文本 | 结合搜索结果深入阅读网页、提取页面正文 |
| `todo_write` | 维护结构化的待办列表，记录任务步骤与状态 | 拆解长任务、跟踪多步骤任务的执行进度 |
| `mark_artifacts` | 标记智能体产出的结果文件，返回其 `file_id` | 供业务侧按需下载或展示最终交付物；产出物超过 200 个（平台自动上传限制）时，建议开启，用于手动交付 |

> **说明**
>
> `search_knowledgebases` 不在**工具**列表中展示，通过**知识库-检索策略**配置，详见[知识检索](#h-bt-knowledge)。

> **说明**
>
> `web_search` 与 `web_fetch` 单独计费：`web_search` 按调用次数计费（0.03 元/次）；`web_fetch` 限时免费，后续收费计划以控制台展示为准。计费口径详见[计费说明](../../../agent-billing/managed-agents-billing.md)。

<a id="执行机制"></a>

<a id="h-bt-exec"></a>

## 执行机制

`search_knowledgebases` 调用平台知识检索服务，多模态创作工具由平台调用多模态模型，会话沙箱用于读取素材和保存产物；其余内置工具在会话绑定的[运行环境](../managed-agents-environment.md)中执行。工具产生的文件、安装的依赖在该会话生命周期内持久保留。

智能体根据系统提示词和当前消息自主决定调用哪个工具，调用过程通过事件面板实时可见。

<a id="多模态创作工具"></a>

<a id="h-bt-multimodal"></a>

## 多模态创作工具

在智能体创建或编辑页的**工具**区，切换到**多模态创作工具**页签，按需启用工具。可以为每个工具选择模型，设置是否启用和调用前是否需要审批。保存后，新建会话即可使用。

| 工具 | 能力 | 模型 ID 示例 |
| --- | --- | --- |
| 视频生成 `video_generate` | 生成视频，按模型能力支持编辑和续拍 | `happywan` |
| 图像生成 `image_generate` | 生成图片、编辑或合成参考图 | `qwen-image-3.0` |
| 语音识别 `speech_recognition` | 将录音转为文字 | `qwen-audio-3.1-asr-flash` |
| 语音合成 `speech_synthesis` | 将文本朗读为语音 | `qwen-audio-3.1-tts-flash` |

四项工具共用一个 `multimodal_toolkit` 工具包，每个智能体最多配置一个。单个工具的启用状态和审批策略可单独覆盖默认值，审批规则见[审批策略](#h-bt-approval)。通过 API 配置时，在 `tools` 数组中添加 `multimodal_toolkit`。以下配置仅启用视频生成，并要求主智能体每次调用前询问：

<a id="code-block"></a>

```json
{
  "tools": [
    {
      "type": "multimodal_toolkit",
      "default_config": {"enabled": false},
      "configs": [
        {
          "name": "video_generate",
          "enabled": true,
          "permission_policy": {"type": "always_ask"},
          "params": {"model": "happywan"}
        }
      ]
    }
  ]
}
```

多模态创作工具默认关闭，审批策略默认 `always_allow`。`configs[].params.model` 指定工具使用的模型 ID；省略时使用工具默认模型，实际可选型号以所在地域的工具配置页为准。

<a id="知识检索"></a>

<a id="h-bt-knowledge"></a>

## 知识检索

`search_knowledgebases` 用于检索[知识检索服务](../../../agent-context/knowledge-base/service/rag-knowledge-retrieval.md)中的知识库。启用后，模型按需调用，并结合多轮对话生成检索问题；未启用时不进行检索。一个智能体最多配置一个该工具。

在智能体编辑页的**知识库-检索策略**区域点击**配置**或**立即配置**，在**配置检索服务**面板中选择检索服务并点击**关联**，然后保存智能体。通过 API 配置时，在 `builtin_toolkit.configs[]` 中启用 `search_knowledgebases`，并通过 `params.knowledge_application_id` 指定知识检索服务：

<a id="code-block-2"></a>

```json
{
  "tools": [
    {
      "type": "builtin_toolkit",
      "configs": [
        {
          "name": "search_knowledgebases",
          "enabled": true,
          "params": {
            "knowledge_application_id": "aid-xxxxxxxx"
          }
        }
      ]
    }
  ]
}
```

-   `knowledge_application_id` 是知识检索服务 ID（形如 `aid-...`），不是单个知识库 ID。
-   `params` 与 `name`、`enabled`、`permission_policy` 同级；启用该工具时必须提供非空的 `knowledge_application_id`，缺少或为空时创建 Agent 返回 400。
-   `permission_policy` 可省略。通过 API 配置时沿用[审批策略](#h-bt-approval)的规则；控制台的**知识库-检索策略**区域不单独提供该工具的审批设置。

更新已有智能体时，保留其他仍在使用的工具配置。

<a id="自定义工具"></a>

<a id="h-bt-custom"></a>

## 自定义工具

自定义工具让智能体在对话中调用已有的业务功能，查询实时数据或执行操作。业务系统只能从内网访问，或操作需要以调用者的身份和权限执行时，可以通过自定义工具接入。

在 Agent 中声明函数的用途和参数。智能体根据对话内容选择函数并生成调用参数，应用负责校验参数、执行函数，再将结果发回会话。业务系统的访问凭证由应用保管。

例如，提问“订单 A123 发货了吗？”时，智能体请求调用 `get_order_status`，并传入订单号 A123。应用确认调用者有权查看该订单后，从内网订单系统查询发货状态并回填结果。智能体据此回答“订单 A123 已发货，预计明天送达。”

| 收到的事件 | 谁执行工具 | 应用发送什么 |
| --- | --- | --- |
| `function_call`（自定义工具） | 应用校验参数和权限并执行函数 | 用 `function_call_output` 返回执行结果，关联 `call_id` |

自定义工具仅支持 Managed Agent 异步会话的主线程，包括多智能体场景中的协调器主线程。子智能体无法调用该函数。

在控制台的智能体创建或编辑页，**工具**区的**自定义工具**区域可以查看函数声明。点击**添加自定义工具**，填写名称、工具描述和参数定义；名称仅支持 1–64 位字母、数字、下划线和连字符。通过 API 配置时，在 `tools` 数组中为每个函数添加一个对象，详见[在 Agent 中声明函数](#h-bt-custom-declare)。

<a id="在-agent-中声明函数"></a>

<a id="h-bt-custom-declare"></a>

### 在 Agent 中声明函数

调用[创建 Agent](../../../../application-api-reference/managed-agents-api/agent-api/agent-create.md)或[更新 Agent](../../../../application-api-reference/managed-agents-api/agent-api/agent-update.md)接口时，在 `tools` 数组中为每个函数添加一个对象。函数可以和 `builtin_toolkit`、`mcp_toolkit` 并列。将名称、描述和参数直接写在该对象中，无需再套一层 `function` 或放入 `configs`。

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `type` | string | 是 | 固定为 `function`。 |
| `name` | string | 是 | 函数名，不能为空或全为空白字符。同一 Agent 中须唯一，不能与任何内置工具或已启用的 MCP 工具重名。即使未启用内置工具，也须避开其名称。 |
| `description` | string | 是 | 描述何时调用函数以及返回什么，便于模型选择函数。不能为空或全为空白字符。 |
| `parameters` | object | 是 | 描述入参的 JSON Schema。根节点的 `type` 必须为 `object`。无入参时可传 `{"type":"object"}`。 |
| `parameters.properties` | object | 否 | 各参数的名称和定义。 |
| `parameters.required` | `string[]` | 否 | 必填参数名列表。 |

按[认证](../../../../application-api-reference/managed-agents-api/managed-agents-api-authentication.md)配置 `DASHSCOPE_API_KEY` 和 `AGENTSTUDIO_URL`。例如，华北 2（北京）的接口基址为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio`，请替换工作空间 ID。以下示例使用 Bash 和 curl，请选用工作空间已开通的模型。

<a id="code-block-3"></a>

```bash
curl -sS -X POST "$AGENTSTUDIO_URL/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "order-assistant",
    "model": {"id": "qwen3.7-max"},
    "system": "询问订单状态时，调用 get_order_status，根据查询结果回答。查询失败时说明原因。",
    "tools": [
      {
        "type": "function",
        "name": "get_order_status",
        "description": "根据订单号查询发货状态和预计送达日期。",
        "parameters": {
          "type": "object",
          "properties": {
            "order_id": {"type": "string", "description": "订单号，如 A123"}
          },
          "required": ["order_id"]
        }
      }
    ]
  }'
```

保存响应中的 `id` 和 `version`。更新已有 Agent 时，请携带当前 `version` 并在 `tools` 中一并传入需保留的工具。传入数组会整体替换工具列表，传入 `[]` 会清空列表。已创建的会话仍使用原来绑定的版本。要使用新函数，请创建绑定新版本的会话。

<a id="审批策略"></a>

<a id="h-bt-approval"></a>

## 审批策略

在智能体编辑页的**工具**区展开某个工具，可单独设置该工具的**审批策略**，控制其被调用前是否需要人工确认：

| 策略 | 行为 |
| --- | --- |
| 总是允许 | 默认值。智能体调用该工具时直接执行，不打断流程 |
| 每次询问 | 每次调用前暂停，等待在会话中确认后才继续执行 |

对高风险工具（如 `bash`）设为**每次询问**，可在保留自动化能力的同时，对敏感操作保留人工闸门。当工具被设为每次询问时，智能体在会话中调用它会先暂停并等待确认。通过 API 集成时，如何在事件流中接收审批请求并回应，详见[会话事件流](../managed-agents-session/managed-agents-event-stream.md#%E5%B7%A5%E5%85%B7%E5%AE%A1%E6%89%B9)。

<a id="审批的适用范围"></a>

### 审批的适用范围

工具审批仅支持主智能体，不支持在子智能体中使用。

> **警告**
>
> **自定义工具（`type=function`）**不参与这套审批机制，其执行由应用自行控制。

此外，**会话在创建时锁定当时的 Agent 版本**。修改 Agent 的审批策略不会追溯影响已存在的会话，需**新建会话**才会使用新配置。

<a id="通过-api-配置审批策略"></a>

### 通过 API 配置审批策略

除控制台外，审批策略也可在创建 / 更新 Agent 时通过 `tools` 字段声明。在 `builtin_toolkit` 项的 `default_config` 中设置工具包默认策略，并可在 `configs[]` 中对单个工具单独覆盖：

<a id="code-block-4"></a>

```json
{
  "tools": [
    {
      "type": "builtin_toolkit",
      "default_config": {
        "enabled": true,
        "permission_policy": {"type": "always_allow"}
      },
      "configs": [
        {
          "name": "bash",
          "enabled": true,
          "permission_policy": {"type": "always_ask"}
        }
      ]
    }
  ]
}
```

配置规则：

-   `permission_policy` **只接受对象形态** `{"type": "always_allow"}` 或 `{"type": "always_ask"}`，不能传字符串，否则返回参数错误。
-   `configs[]` 中单个工具的策略**覆盖** `default_config` 的同名配置；某工具未在 `configs[]` 指定时，沿用 `default_config`。
-   MCP 工具的审批策略配置在 `tools[]` 中 `type` 为 `mcp_toolkit` 的项的 `default_config` / `configs` 字段，**不在** `mcp_servers[]` 中设置。
-   全部省略时，默认策略为 `always_allow`。

字段完整定义详见 [Agent API](../../../../application-api-reference/managed-agents-api/agent-api.md)。

<a id="下一步"></a>

## 下一步

-   [定义 Agent](managed-agents-agent-definition.md)：在智能体编辑页勾选需要的工具。
-   [Agent MCP](managed-agents-mcp.md)：通过 MCP 协议接入更多外部工具。
-   [发起会话](../managed-agents-session/managed-agents-session-event.md)：在会话中观察工具调用过程。

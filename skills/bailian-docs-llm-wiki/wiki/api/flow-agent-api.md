# flow agent api

Flow Agent API 是阿里云百炼平台面向智能体应用与工作流应用的编程接口集合，涵盖**应用调用**和**组件管理**两大类。应用调用支持 [DashScope 原生协议](../concepts/dashscope-native-protocol.md)与 OpenAI 兼容的 Responses API 两种模式；组件管理则通过阿里云 OpenAPI 提供 Prompt 模板、长期记忆等资源的 CRUD 操作。两类接口的鉴权方式不同，开发者需根据场景选择对应的接入方式。

---

## 接口分类与调用入口

### 应用调用接口

用于调用已发布的智能体或工作流应用，获取模型推理结果。提供两套协议：

| 协议 | Endpoint | 适用场景 |
|------|----------|----------|
| **DashScope API** | `POST https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion` | 功能最全，支持新版智能体（Agent 2.0）及旧版智能体/工作流 |
| **Responses API（同步）** | `POST https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses` | 兼容 OpenAI SDK，适合实时交互 |
| **Responses API（异步）** | 同上，设置 `background=true` | 耗时任务（报告生成、多步工具调用），先提交后轮询 |

> **注意**：[概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md)中提到的 Base URL 为 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，而 [DashScope API](../../raw/_short/new-agent-application-api-reference-be3bf785ec80b8bd.md) 和 [Responses API](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/synchronous-call-api-reference.md) 实际使用的 endpoint 均为 `dashscope.aliyuncs.com`。请以各接口文档中的具体地址为准。

所有应用调用接口当前**仅适用于华北2（北京）地域**。

### 组件类接口（OpenAPI）

通过阿里云 OpenAPI 网关（`bailian.{regionId}.aliyuncs.com`）调用，按业务空间路径组织，包括：

- **Prompt 模板**：创建 / 获取 / 更新 / 删除 / 列表
- **长期记忆（旧）**：记忆体与记忆片段的完整 CRUD
- **其他**：临时文件上传许可、支付宝打赏相关

---

## 认证方式

两类接口鉴权机制完全不同，详见[认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md)。

| 接口类型 | 鉴权方式 | 说明 |
|----------|----------|------|
| 应用调用 | `Authorization: Bearer <API-Key>` | 在百炼控制台「密钥管理」创建 API Key |
| 组件类（OpenAPI） | AccessKey 签名（`ACS3-HMAC-SHA256`） | 不支持 Bearer Token；推荐使用阿里云 SDK 或 OpenAPI Explorer 免签名调用 |

---

## 前置准备：获取 APP ID 与 Workspace ID

调用任何应用都需要 `APP_ID`；若应用位于子业务空间，还需提供 `Workspace ID`。获取方式参见[获取APP ID和Workspace ID](../../raw/application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md)。

- **APP ID**：在控制台「应用管理」页面的应用卡片上复制。
- **Workspace ID**：
  - 控制台右上角图标弹窗查看当前空间 ID；
  - 「业务空间管理」页面查看全部空间（需主账号或授权子账号）；
  - CLI 命令 `bl workspace list` 列出所有空间。

---

## 应用调用：关键参数

### DashScope API 请求参数

以新版智能体为例（[新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-be3bf785ec80b8bd.md)），核心参数如下：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `app_id` | string | 是 | HTTP 调用时放入 URL 路径；Java SDK 中为 `appId` |
| `prompt` | string | 是 | 用户输入指令；HTTP 调用时放入 `input` 对象 |
| `session_id` | string | 否 | 云端对话历史标识，连续 **1 小时**无请求后自动失效 |
| `workspace` | string | 否 | 子业务空间 ID；HTTP 调用时通过 Header `X-DashScope-WorkSpace` 传递 |
| `stream` | boolean | 否 | 是否流式输出，默认 `false` |

工作流与旧版智能体还额外支持 `messages` 数组，用于手动传入多轮对话上下文。

### Responses API 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `input` | string / array | 是 | 简单字符串或消息数组（含 system/user/assistant 角色） |
| `background` | boolean | 否 | 设为 `true` 启用异步模式，立即返回任务 ID |
| `stream` | boolean | 否 | 流式输出（异步模式下**不支持**） |

> **注意**：Responses API 的 `pre_response_id` 和 `conversation_id` 上下文管理功能尚未上线，目前需在每次请求中传递完整对话历史。

---

## 应用调用：使用示例

### DashScope SDK（Python）

```python
from dashscope import Application
import os

response = Application.call(
    app_id='YOUR_APP_ID',
    prompt='你好',
    api_key=os.getenv('DASHSCOPE_API_KEY')
)
print(response.output.text)
```

### Responses API 异步调用（Python）

```python
from openai import AsyncOpenAI
import os, asyncio

app_id = 'YOUR_APP_ID'
client = AsyncOpenAI(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    base_url=f'https://dashscope.aliyuncs.com/api/v2/apps/agent/{app_id}/compatible-mode/v1/'
)

async def main():
    # 1. 提交异步任务
    task = await client.responses.create(input="规划三天北京行程", background=True)
    # 2. 轮询状态
    while True:
        result = await client.responses.retrieve(task.id)
        if result.status in ('completed', 'failed', 'cancelled'):
            print(result)
            break
        await asyncio.sleep(2)

asyncio.run(main())
```

---

## 组件类接口速查

### Prompt 模板

RESTful 风格，路径前缀 `/{workspaceId}/promptTemplates`。

| 操作 | 方法 | 路径 | RAM Action |
|------|------|------|------------|
| 创建 | POST | `/{workspaceId}/promptTemplates` | `sfm:CreatePromptTemplate` |
| 获取 | GET | `/{workspaceId}/promptTemplates/{id}` | `sfm:GetPromptTemplate` |
| 更新 | PATCH | `/{workspaceId}/promptTemplates/{id}` | `sfm:UpdatePromptTemplate` |
| 删除 | DELETE | `/{workspaceId}/promptTemplates/{id}` | `sfm:DeletePromptTemplate` |
| 列表 | GET | `/{workspaceId}/promptTemplates` | `sfm:ListPromptTemplates` |

模板内容支持 `${variable}` 占位符，列表接口支持按 `name` 关键字搜索和 `type`（System/Custom）过滤，分页使用 `nextToken` + `maxResults`。

> **注意**：CreatePromptTemplate 暂不支持文生图 Prompt 模板的创建。

### 长期记忆（旧）

分为**记忆体（Memory）**和**记忆片段（MemoryNode）**两层资源。

| 资源 | 操作 | 方法 | 路径 |
|------|------|------|------|
| Memory | 创建 | POST | `/{workspaceId}/memories` |
| Memory | 获取 | GET | `/{workspaceId}/memories/{memoryId}` |
| Memory | 更新 | PUT | `/{workspaceId}/memories/{memoryId}` |
| Memory | 删除 | DELETE | `/{workspaceId}/memories/{memoryId}` |
| Memory | 列表 | GET | `/{workspaceId}/memories` |
| MemoryNode | 创建 | POST | `/{workspaceId}/memories/{memoryId}/memoryNodes` |
| MemoryNode | 获取/更新/删除/列表 | GET/PUT/DELETE/GET | `.../{memoryNodeId}` 或 `.../memoryNodes` |

关键约束：
- 记忆体描述长度 1~50 字符；记忆片段内容长度 1~200 字符。
- CreateMemory **不具备幂等性**，其余接口具备幂等性。
- 删除记忆体会级联删除其下所有记忆片段，**不可逆**。
- 调用应用时传入 `memoryId`，系统会根据对话自动创建记忆片段。
- 所有长期记忆接口要求**两次请求间隔至少 1 秒**，否则触发限流。

### 其他接口

| 接口 | 用途 |
|------|------|
| ApplyTempStorageLease | 申请临时文件上传许可（仅限高代码部署场景） |
| GetAlipayUrl | 获取应用绑定的支付宝打赏链接 |
| GetAlipayTransferStatus | 查询打赏订单状态 |

---

## 错误处理

两类接口的错误响应格式不同，详见[Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md)：

- **应用调用接口**：返回错误码 + 错误信息 + `request_id`。
- **组件类接口**：遵循阿里云 OpenAPI 统一结构，错误信息在 `Code` 与 `Message` 字段。

常见 HTTP 状态码：

| 状态码 | 含义 |
|--------|------|
| 400 | 参数缺失或格式错误 |
| 401 | 凭证无效 / 签名错误 |
| 403 | 无操作权限 |
| 404 | 资源不存在 |
| 429 | 请求过于频繁（限流） |
| 500 | 服务内部异常 |

组件类接口的业务错误码示例：`PromptTemplate.TemplateNotFound`（404）、`Memory.MemoryIdNotFound`（404）、`Memory.DescriptionInvalid`（400）等。

---

## 限制与注意事项

1. **地域限制**：应用调用接口（DashScope API 与 Responses API）当前仅支持华北2（北京）地域。
2. **Session 过期**：`session_id` 在连续 1 小时无请求后自动失效，需重新建立会话。
3. **异步不支持流式**：Responses API 异步模式（`background=true`）下不可设置 `stream=true`。
4. **长期记忆限流**：所有 Memory/MemoryNode 接口需保证请求间隔 ≥ 1 秒。
5. **RAM 权限**：组件类接口需要对应的 `sfm:*` Action 授权；查询全部业务空间需 `AliyunBailianFullAccess` 或 `AliyunBailianControlFullAccess` 权限。
6. **临时文件上传**：ApplyTempStorageLease 仅适用于高代码部署场景，获取许可后需自行完成文件上传。

## 来源文档

- [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-errors)
- [应用调用](../../raw/application-api-reference/flow-agent-api/application-call.md) · [官网](https://help.aliyun.com/zh/model-studio/application-call)
- [获取APP ID和Workspace ID](../../raw/application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md) · [官网](https://help.aliyun.com/zh/model-studio/obtain-the-app-id-and-workspace-id)
- [DashScope API](../../raw/application-api-reference/flow-agent-api/application-call/application-dashscope-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-dashscope-api-reference)
- [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-be3bf785ec80b8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/new-agent-application-api-reference)
- [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-ab48d043a951dcb2.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-and-workflow-application-api-reference)
- [Responses API](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-responses-api)
- [同步调用 API 参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/synchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/synchronous-call-api-reference)
- [异步调用API参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/asynchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/asynchronous-call-api-reference)
- [Prompt 模板](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-prompt-engineering.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-prompt-engineering)
- [GetPromptTemplate - 获取Prompt模板](../../raw/_short/api-bailian-2023-12-29-getprompttemplate-33268b72d11a1cac.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getprompttemplate)
- [DeletePromptTemplate - 删除Prompt模板](../../raw/_short/api-bailian-2023-12-29-deleteprompttemplate-e7dac02713c2120e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteprompttemplate)
- [ListPromptTemplates - 获取Prompt模板列表](../../raw/_short/api-bailian-2023-12-29-listprompttemplates-16aa76e6889fef61.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listprompttemplates)
- [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-long-term-memory)
- [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememory)
- [GetMemory - 获取长期记忆体](../../raw/_short/api-bailian-2023-12-29-getmemory-93a2074c0e9ce4e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemory)
- [UpdateMemory - 更新长期记忆体](../../raw/_short/api-bailian-2023-12-29-updatememory-b92bc2a2bf604c38.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememory)
- [DeleteMemory - 删除长期记忆体](../../raw/_short/api-bailian-2023-12-29-deletememory-2e39ced8c987fad3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememory)
- [UpdatePromptTemplate - 更新Prompt模板](../../raw/_short/api-bailian-2023-12-29-updateprompttemplate-e09e2567b2b8646d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateprompttemplate)
- [ListMemories - 获取长期记忆体列表](../../raw/_short/api-bailian-2023-12-29-listmemories-ca86cf5601eec468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemories)
- [CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememorynode)
- [GetMemoryNode - 获取记忆片段](../../raw/_short/api-bailian-2023-12-29-getmemorynode-c43110862c1879b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemorynode)
- [UpdateMemoryNode - 更新记忆片段](../../raw/_short/api-bailian-2023-12-29-updatememorynode-c71c6bef92b1ecc3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememorynode)
- [DeleteMemoryNode - 删除记忆片段](../../raw/_short/api-bailian-2023-12-29-deletememorynode-21f72ddcbaecd822.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememorynode)
- [ListMemoryNodes - 获取记忆片段列表](../../raw/_short/api-bailian-2023-12-29-listmemorynodes-ec6bee0a62fb4cb8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemorynodes)
- [其他](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-others.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-others)
- [GetAlipayTransferStatus - 查询支付宝打赏状态](../../raw/_short/api-bailian-2023-12-29-getalipaytransferstatus-1e6bc508cb390a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipaytransferstatus)
- [GetAlipayUrl - 获取支付宝打赏URL](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-others/api-bailian-2023-12-29-getalipayurl.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipayurl)
- [ApplyTempStorageLease - 申请临时文件上传许可](../../raw/_short/api-bailian-2023-12-29-applytempstoragelease-23a13524c8ed9f9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applytempstoragelease)
- [CreatePromptTemplate - 创建Prompt模板](../../raw/_short/api-bailian-2023-12-29-createprompttemplate-5d322a6c80396e15.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createprompttemplate)
- [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-overview)
- [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-authentication)



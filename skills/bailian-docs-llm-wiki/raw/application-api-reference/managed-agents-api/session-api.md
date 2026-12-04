---
source_url: https://help.aliyun.com/zh/model-studio/session-api
---

# Session and Event

Session 是智能体的一次运行实例，绑定智能体与环境快照，由平台驱动状态机。Event 是会话内的原子记录，由客户端写入或经订阅服务端推送。

<a id="状态机"></a>

<a id="h-session-state"></a>

## 状态机

会话状态字段为 `status`，状态变化通过 SSE 的 `session_status` 事件推送，详见[订阅 Event SSE 事件流](session-api/event-sse-stream.md)。

| 状态 | 触发条件 | 下一状态 | 可执行操作 |
| --- | --- | --- | --- |
| `idle` | 会话创建完成，或上一轮处理结束 | 收到消息后进入 `running` | 发送消息、归档、删除 |
| `running` | 收到用户消息，智能体开始处理 | 完成后进入 `idle`；不可恢复时进入 `terminated` | 中断、审批工具调用、回填函数结果 |
| `terminated` | 归档调用、或不可恢复错误 | 终态 | 查询事件历史、删除会话 |

<a id="会话操作"></a>

<a id="h-session-ops"></a>

## 会话操作

| 操作 | 端点 | 说明 |
| --- | --- | --- |
| [创建 Session](session-api/session-create.md) | `POST /sessions` | 创建会话，绑定智能体快照与运行环境，初始状态 `idle` |
| [获取 Session](session-api/session-get.md) | `GET /sessions/{session_id}` | 获取会话详情，含智能体快照与当前状态 |
| [列出 Session](session-api/session-list.md) | `GET /sessions` | 分页列出工作空间下的会话 |
| [更新 Session](session-api/session-update.md) | `POST /sessions/{session_id}` | 更新会话元数据（标题、metadata 等） |
| [归档 Session](session-api/session-archive.md) | `POST /sessions/{session_id}/archive` | 软归档；会话进入 `terminated` 终态 |
| [删除 Session](session-api/session-delete.md) | `DELETE /sessions/{session_id}` | 硬删除；事件历史一并清除，不可恢复 |

<a id="会话资源操作"></a>

<a id="h-session-resource-ops"></a>

## 会话资源操作

| 操作 | 端点 | 说明 |
| --- | --- | --- |
| [运行时挂载文件](session-api/session-resource-create.md) | `POST /sessions/{session_id}/resources` | 会话运行期间动态挂载一个文件，服务端复制内部副本；此操作不产生会话事件 |
| [列出会话资源](session-api/session-resource-list.md) | `GET /sessions/{session_id}/resources` | 分页列出会话当前已挂载的资源 |
| [查询会话资源详情](session-api/session-resource-get.md) | `GET /sessions/{session_id}/resources/{resource_id}` | 查询会话中单个已挂载资源的详情 |
| [更新 Git 仓库凭据](session-api/session-resource-update.md) | `POST /sessions/{session_id}/resources/{resource_id}` | 更新 Git 仓库资源的 authorization\_token；其他字段不可修改 |
| [卸载会话文件](session-api/session-resource-delete.md) | `DELETE /sessions/{session_id}/resources/{resource_id}` | 从会话卸载指定文件资源并清除其内部副本；Git 仓库和记忆库不能单独卸载 |

<a id="事件操作"></a>

<a id="h-event-ops"></a>

## 事件操作

| 操作 | 端点 | 说明 |
| --- | --- | --- |
| [发送 Event](session-api/event-post.md) | `POST /sessions/{session_id}/events` | 向会话注入事件（用户消息、中断、工具审批、回填函数结果等） |
| [列出 Event](session-api/event-list.md) | `GET /sessions/{session_id}/events` | 分页列出会话内的事件历史 |
| [订阅 Event SSE 事件流](session-api/event-sse-stream.md) | `GET /sessions/{session_id}/events/stream` | SSE 长连接订阅实时事件，含 `session_status` 状态变更 |

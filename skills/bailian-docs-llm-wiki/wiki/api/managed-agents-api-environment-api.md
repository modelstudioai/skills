# managed agents api environment api

Environment API 用于定义和管理智能体工具调用的执行沙箱，支持配置预装依赖、网络策略及作用域。环境独立于智能体生命周期管理，可被多个会话复用，提供创建、查询、更新、归档及删除等完整 CRUD 操作能力。

## 核心概念与功能

运行环境（Environment）是工具执行的隔离容器。通过 [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md) 文档可知，环境主要包含以下关键属性：
*   **类型**：目前仅支持 `cloud`（云端容器），创建后不可修改。
*   **依赖管理**：支持按包管理器分组预装依赖，包括 `apt` (Debian/Ubuntu)、`pip` (Python) 和 `npm` (Node.js)。
*   **网络策略**：当前仅支持 `unrestricted`，即放行全部出站访问。
*   **作用域**：默认为 `organization`，表示工作空间内所有成员可见并可复用。

## 关键参数说明

在调用接口时，需重点关注请求体中的配置字段。以 [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) 为例，核心参数如下：

| 参数 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `name` | string | 是 | 工作空间内唯一标识 |
| `config.type` | string | 否 | 固定为 `cloud`，未传入时服务端默认补全 |
| `config.packages` | object | 否 | 预装依赖对象，键为包管理器名称，值为包名数组 |
| `config.networking` | object | 否 | 网络策略，结构为 `{"type": "unrestricted"}` |
| `scope` | string | 否 | 作用域，默认 `organization` |
| `metadata` | object | 否 | 业务自定义键值对，不影响运行行为 |

> **注意**：安装预装依赖可能需要预热时间，在依赖安装完成前，该环境不可被新会话绑定。

## 使用方式

### 1. 创建环境
使用 `POST /environments` 接口创建新的运行环境。

```bash
curl -X POST "$AGENTSTUDIO_URL/environments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-sandbox",
    "config": {
      "type": "cloud",
      "packages": {
        "pip": ["pandas", "numpy"]
      },
      "networking": {"type": "unrestricted"}
    }
  }'
```

### 2. 获取与列出环境
*   **获取单个环境**：`GET /environments/{environment_id}`，返回完整的 Environment 对象。
*   **列出环境**：`GET /environments`，支持分页查询。默认按 `created_at` 倒序排列，且不包含已归档的环境。可通过 `include_archived=true` 查询已归档项。详见 [列出 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-list.md)。

### 3. 更新环境
使用 `POST /environments/{environment_id}` 进行部分更新。
*   **语义**：传入的字段会被更新，未传字段保留原值。
*   **不可变字段**：`config.type` 一旦创建不可修改，传入异于原值的类型将报错。
*   **替换逻辑**：`config.packages` 和 `metadata` 传入即整体替换原值，不做键级合并。例如，若原环境有 `pandas`，更新时只传 `numpy`，则 `pandas` 将被移除。

### 4. 归档与删除
*   **归档**：`POST /environments/{environment_id}/archive`。软归档操作，环境保留但默认不出现在列表中，已绑定的会话继续可用。
*   **删除**：`DELETE /environments/{environment_id}`。硬删除操作，环境配置一并清除且**不可恢复**。若需保留配置以便后续复用或审计，请优先使用归档接口。

## 限制与注意事项

1.  **依赖预热延迟**：创建或更新环境后，系统需要时间拉取并安装 `packages` 中定义的依赖。在此期间尝试绑定会话可能会失败或导致工具调用异常。
2.  **网络策略单一性**：目前网络策略仅支持 `unrestricted`，无法配置白名单或禁止特定域名访问。
3.  **ID 格式差异**：
    > **注意**：不同文档中对 Environment ID 格式的示例描述存在细微差异。[创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) 响应示例中显示为 `env_<base64 编码字符串>`，而 [获取 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-get.md) 等其他文档中描述为 `env_<ULID>`。实际开发中请以 API 返回的具体 `id` 字段为准，通常遵循 `env_` 前缀加唯一标识符的规则。
4.  **会话快照机制**：更新环境配置不会影响正在运行的会话，这些会话继续使用绑定时的环境快照。只有新创建的会话才会应用更新后的配置。

## 来源文档

- [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-create)
- [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-api)
- [获取 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-get)
- [列出 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-list)
- [归档 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-archive)
- [删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-delete)
- [更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-update)



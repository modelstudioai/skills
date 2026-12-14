# managed agents api environment api

Environment API 用于定义和管理智能体工具调用的执行沙箱，支持配置预装依赖、网络策略及作用域。环境独立于智能体生命周期管理，可被多个会话复用，提供创建、查询、更新、归档及删除等全生命周期操作接口。

## 核心概念与功能

运行环境（Environment）是智能体执行代码或调用外部工具的隔离容器。通过 [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md)，开发者可以标准化不同任务所需的运行时依赖，确保执行环境的一致性。

主要功能包括：
*   **沙箱类型**：目前仅支持 `cloud`（云端容器），创建后不可修改。
*   **依赖预装**：支持按包管理器分组预装依赖，包括 `apt` (Debian/Ubuntu)、`pip` (Python) 和 `npm` (Node.js)。
*   **网络策略**：控制出站访问权限，当前仅支持 `unrestricted`（放行全部）。
*   **作用域管理**：支持 `organization` 级别共享，工作空间内成员可见并可复用同一环境。

> **注意**：预装依赖的安装可能需要预热时间，在依赖安装完成前，该环境无法被新会话绑定使用。

## Environment 对象结构

所有接口返回的 Environment 对象包含以下关键字段：

| 字段 | 类型 | 说明 |
| :--- | :--- | :--- |
| `id` | string | 环境唯一标识，格式为 `env_<ULID>` 或 `env_<base64>` |
| `name` | string | 工作空间内唯一的环境名称 |
| `description` | string | 环境用途说明 |
| `scope` | string | 作用域，默认为 `organization` |
| `config.type` | string | 固定为 `cloud` |
| `config.packages` | object | 预装依赖映射，键为包管理器 (`apt`/`pip`/`npm`)，值为包名数组 |
| `config.networking` | object | 网络策略，结构为 `{"type": "unrestricted"}` |
| `metadata` | object | 业务自定义键值对，不影响运行行为 |
| `archived_at` | string/null | 归档时间，未归档时为 `null` |
| `created_at` | string | ISO 8601 格式的创建时间 |
| `updated_at` | string | ISO 8601 格式的最近更新时间 |

## API 接口详解

### 1. 创建 Environment

通过 POST `/environments` 创建新的运行环境。请求体需指定名称、配置及可选的描述和元数据。详细参数定义参见 [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md)。

**关键参数：**
*   `name` (必填): 环境名称。
*   `config.packages`: 例如 `{"pip": ["pandas", "numpy"]}`。
*   `config.networking`: 例如 `{"type": "unrestricted"}`。

**示例 (Python):**
```python
env = client.environments.create(
    name="data-sandbox",
    config={
        "type": "cloud",
        "networking": {"type": "unrestricted"},
        "packages": {
            "apt": ["ffmpeg"],
            "pip": ["pandas", "numpy", "matplotlib"],
        },
    },
    description="数据分析沙箱",
    scope="organization",
)
```

### 2. 获取与列出 Environment

*   **获取单个环境**: GET `/environments/{environment_id}`。根据 ID 返回完整配置信息，详见 [获取 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-get.md)。
*   **列出环境**: GET `/environments`。分页返回当前工作空间下的环境列表，默认按 `created_at` 倒序排列。支持 `limit` (最大 100)、`page` (游标) 和 `include_archived` (是否包含已归档) 参数。详见 [列出 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-list.md)。

### 3. 更新 Environment

通过 POST `/environments/{environment_id}` 更新环境配置。采用**部分更新**语义：传入的字段会被更新，未传字段保留原值。

**重要约束：**
*   `config.type` 不可变，尝试修改将报错。
*   `config.packages` 传入即**整体替换**原值。若只传入 `pip` 列表，原有的 `apt` 或 `npm` 配置将被移除。
*   `metadata` 传入即**整体替换**原值，不做键级合并。
*   已绑定该环境的运行中会话使用绑定时的快照，不受更新影响；新会话将使用更新后的配置。

### 4. 归档与删除 Environment

*   **归档 (Archive)**: POST `/environments/{environment_id}/archive`。软删除操作。归档后环境默认不出现在列表中（除非设置 `include_archived=true`），但仍可通过 ID 获取。已绑定的会话继续可用。详见 [归档 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-archive.md)。
*   **删除 (Delete)**: DELETE `/environments/{environment_id}`。硬删除操作。环境配置一并清除，**不可恢复**。若需保留配置以便后续复用或审计，请使用归档接口而非删除接口。详见 [删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md)。

## 限制与注意事项

1.  **依赖安装延迟**：创建或更新环境时指定的 `packages` 需要时间安装。建议在创建环境后轮询状态或预留预热时间，再启动依赖该环境的会话。
2.  **网络策略单一性**：当前版本仅支持 `unrestricted` 网络策略，不支持白名单或黑名单模式。
3.  **更新语义陷阱**：更新 `config.packages` 和 `metadata` 时务必注意“整体替换”逻辑，避免意外丢失其他包管理器或元数据配置。
4.  **ID 格式差异**：在不同文档示例中，环境 ID 可能展示为 `env_<base64>` 或 `env_<ULID>`，实际开发中请以 API 响应返回的具体字符串为准，通常遵循 `env_` 前缀规范。

## 来源文档

- [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-create)
- [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-api)
- [列出 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-list)
- [获取 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-get)
- [更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-update)
- [删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-delete)
- [归档 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-archive)



# openai compatible agents api openai compatible agents api environment

百炼平台的 OpenAI 兼容 Agents API 提供了托管运行环境（Environment）的管理能力，支持创建、查询和配置隔离的容器化执行环境。开发者可以通过该接口预装依赖包、配置网络策略、挂载文件及 Skill，为 Agent 提供安全且可复用的运行时上下文。

## 核心功能与资源管理

托管环境是 Agent 执行代码或工具调用的基础载体。系统支持通过 [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md) 接口进行全生命周期管理，包括环境的创建、状态获取以及列表查询。每个环境具有唯一 ID，并处于 `pending`、`ready`、`connected` 等状态流转中。只有当环境状态变为 `ready` 时，才能成功创建引用该环境的 Session。

为了简化重复配置，平台引入了**环境模板（Environment Templates）**机制。模板允许用户预先定义包依赖、网络规则和初始文件结构，并在创建新环境时通过 `environment_template_id` 引用。关于模板的详细 CRUD 操作，请参考 [Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md)。

## 关键参数配置

在调用 `POST /agents/environments` 创建环境时，请求体中的 `environment` 对象包含以下核心配置项：

*   **type**: 固定为 `openai_hosted`。
*   **packages**: 预装软件包，支持按 `python`、`npm`、`system` 分组指定版本或名称。
*   **network**: 网络访问策略。
    *   `access`: 可选值为 `enabled`（默认）、`disabled` 或 `restricted`。
    *   `allowed_domains`: 当 `access=restricted` 时必填，仅接受主机名，不支持通配符或端口。
*   **files**: 初始文件列表。需先通过 File API 上传源文件获取 `file_id`，然后在环境中指定目标绝对路径（必须在 `/workspace/` 下）。
*   **skills**: 关联的技能引用。最多支持 32 个 Skill，通过 `skill_reference` 类型绑定具体的 `skill_id` 和版本。
*   **env**: 环境变量配置。变量名需符合 `[A-Za-z_][A-Za-z0-9_]*` 格式，禁止使用保留前缀或 `PATH`。
*   **setup_commands**: 初始化命令序列，按顺序执行，默认工作目录为 `/workspace`。

> **注意**：当前版本中，`desktop.enabled=true` 和 `plugins` 非空数组均不被支持，传入这些值将导致 `400` 错误。此外，若挂载了 `unrestricted` Credential，网络策略必须强制设置为 `restricted` 且域名白名单非空。

## 文件与资产处理

环境内的文件管理分为“源文件上传”和“写入环境”两个独立步骤。开发者首先需要通过 [Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md) 相关接口将本地文件上传至百炼存储，获得 `file_id`。随后，在创建环境或更新环境时，将该 `file_id` 映射到环境内的具体路径。

对于已存在的环境，可以使用 `POST /agents/environments/{environment_id}/files` 动态写入新文件。需要注意的是，文件写入成功仅代表数据落盘，并不保证模型能立即读取；同时，删除源文件不会影响已写入环境的副本，但会导致后续基于该源文件的新环境创建失败。

## 使用方式示例

以下是使用 Python SDK 创建一个带有 Pandas 库的托管环境的示例：

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=os.environ["BASE_URL"],
)

# 创建环境
environment = client.beta.agents.environments.create(
    environment={
        "type": "openai_hosted",
        "packages": {"python": ["pandas"]},
        "network": {
            "access": "restricted",
            "allowed_domains": ["example.com"]
        }
    },
)

print(f"Environment ID: {environment.id}, Status: {environment.status}")
```

创建后，建议轮询 `GET /agents/environments/{id}` 直到状态变为 `ready`，再启动 Agent Session。

## 限制与注意事项

1.  **幂等性支持**：创建环境接口支持 `Idempotency-Key` Header。在同一工作空间内，使用相同的键和请求正文会返回已有资源；若键相同但正文不同，则返回 `409 Conflict`。
2.  **分页查询**：列出环境和模板时，默认每页 20 条，最大 100 条。游标分页使用 `after` 参数（指向上一页的 `last_id`），注意 `before` 参数在当前实现中可能返回 `400` 错误，请避免使用。
3.  **异步准备**：`201 Created` 响应表示环境已登记并开始异步准备，而非立即可用。务必检查 `status` 字段。
4.  **安全元数据**：获取环境详情时，`files` 和 `skills` 字段仅返回安全元数据（如路径、大小、ID），不返回文件内容或 Skill 包源码。

## 来源文档

- [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment)
- [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-create)
- [获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-get)
- [列出 Environment](../../raw/_short/openai-compatible-agents-api-environment-list-2ccb9f3fc3b5aa73.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-list)
- [写入 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-cr-f8552f442d3bb910.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-create)
- [Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file)
- [列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-list)
- [上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-upload)
- [列出 Source file](../../raw/_short/openai-compatible-agents-api-file-list-45adbe83c4f7a3a3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-list)
- [获取 Source file](../../raw/_short/openai-compatible-agents-api-file-get-572640a7021f1ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-get)
- [Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template)
- [获取 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-0956f7383f1407d1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-get)
- [列出 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-57ac33ca0eb5db9a.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-list)
- [更新 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-ff846778733aebd9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-update)
- [删除 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-da103561e1267a78.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-delete)
- [删除 Source file](../../raw/_short/openai-compatible-agents-api-file-delete-3188884ce9554c75.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-delete)
- [创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-create)



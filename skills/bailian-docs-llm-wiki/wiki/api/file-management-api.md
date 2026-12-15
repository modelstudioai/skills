# file management api

百炼平台提供文件管理 API，支持文件的上传、查询、列举和删除操作。该接口主要用于兼容历史场景，官方推荐优先使用 OpenAI 兼容的 File 接口以获得更好的生态兼容性。通过此 API 管理的文件可复用于模型微调、内容分析及批量任务等场景。

## 核心功能与接口

文件管理 API 主要包含以下三个核心操作，所有请求均需携带 `Authorization: Bearer ${DASHSCOPE_API_KEY}` 头部信息。

### 1. 上传文件
通过 `POST /api/v1/files` 接口上传文件，支持多文件并发上传。上传成功后返回 `file_id`，可用于后续任务引用。

*   **参考文档**：[上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md)
*   **关键参数**：
    *   `files`: 必选，multipart/form-data 格式的文件流。
    *   `purpose`: 可选，指定文件用途（如 `fine-tune`, `file-extract`, `batch`）。建议明确指定以便后续管理。
    *   `descriptions`: 可选，文件描述信息。

### 2. 查询与管理文件
通过 `GET /api/v1/files/{file_id}` 获取单个文件详情，或通过 `GET /api/v1/files` 列举当前用户下的所有文件。

*   **参考文档**：[查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)
*   **列举文件分页参数**：
    *   `page_no`: 必选，当前页码，最小值为 1。
    *   `page_size`: 必选，每页数量，范围 1-100，默认 10。
*   **文件对象属性**：返回数据中包含 `file_id`、`name`、`size`、`md5`、`url`（临时下载链接）、`gmt_create` 及 `purpose` 等字段。

### 3. 删除文件
通过 `DELETE /api/v1/files/{file_id}` 接口删除指定文件。删除后文件将不可恢复，且不再占用存储配额。

## 支持的用途 (Purpose)

在上传文件时，`purpose` 参数决定了文件的适用场景及大小限制：

| Purpose | 描述 | 单文件大小限制 |
| :--- | :--- | :--- |
| `fine-tune` | 用于模型微调训练数据 | 最大 300MB (视频/图像生成模型需 .zip 格式，单包不超过 1GB) |
| `file-extract` | 用于内容分析提取 | 最大 150MB |
| `batch` | 用于创建 Batch 批量推理任务 | 最大 500MB |

> **注意**：不传 `purpose` 时文件仍可上传成功，但建议明确指定以便按用途管理。通过 `fine-tune` 上传的文件在控制台模型调优页面可见可用。

## 限制与注意事项

在使用文件管理 API 时，请严格遵守以下配额和地域限制：

1.  **存储配额**：有效文件（未删除）总使用空间上限为 **100GB**。
2.  **数量配额**：有效文件（未删除）总数量上限为 **10000个**。
3.  **地域限制**：当前 DashScope 原生文件管理 API 仅在北京 Region (`cn-beijing`) 开放。若使用其他 Region，请通过对应区域的百炼控制台完成文件管理操作。
4.  **接口推荐**：鉴于历史兼容性原因，DashScope 原生接口 (`/api/v1/files`) 并非首选方案。

> **注意**：根据 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 和 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 中的重要提示，当前接口主要用于兼容历史场景。**强烈建议新接入项目优先使用 [OpenAI 兼容的 File 接口](../toolkits-and-frameworks/openai-file-interface.md)**，以简化迁移成本并享受更标准的 API 行为。

## 来源文档

- [文件管理](../../raw/model-api-reference/file-management-api.md) · [官网](https://help.aliyun.com/zh/model-studio/file-management-api)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-file-api)
- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/upload-file-api)



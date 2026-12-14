# 异步任务管理

百炼平台的异步任务管理是一种针对耗时较长模型调用（如视频生成、3D建模、文档解析等）的标准交互机制。开发者需先提交任务获取唯一标识符，随后通过轮询或事件通知的方式查询执行状态并获取最终结果。

## 应用场景

在百炼平台中，以下核心能力均强制或推荐采用异步任务管理模式：

*   **视频生成**：包括文生视频、图生视频及视频编辑。所有请求必须携带 `X-DashScope-Async: enable` 头，流程分为“创建任务”和“轮询获取结果”。
*   **3D 内容生成**：基于 Tripo 模型的端到端 3D 网格生成、Gaussian Splatting 重建及动画绑骨等全流程后处理。仅支持华北2（北京）地域，遵循标准的异步工作流。
*   **图像生成（部分模型）**：虽然多数图像模型支持同步调用，但高分辨率或复杂编辑场景（如可灵 Kling V4 图像生成）需使用异步模式以避免超时。
*   **文档解析与抽取 (ParseX)**：将 PDF、Word、音视频转换为结构化数据（Markdown/JSON）。通过提交任务获取 `biz_id`，再轮询查询解析或抽取结果。

## 标准工作流程

异步任务的生命周期通常包含以下三个阶段：

1.  **提交任务 (Submit)**
    *   发送 POST 请求至对应服务的 Endpoint。
    *   响应返回 `task_id`（通用模型 API）或 `biz_id`（ParseX API）。
    *   此时任务进入 `PENDING` 或 `init` 状态。

2.  **查询状态 (Polling / Query)**
    *   **通用模型 API**：调用 `GET /api/v1/tasks/{task_id}`。
    *   **ParseX API**：调用对应的 `/parse/result` 或 `/extract/result` 接口。
    *   检查返回的状态字段：
        *   `RUNNING` / `processing`：任务进行中，继续轮询。
        *   `SUCCEEDED` / `success`：任务完成，读取结果 URL 或数据。
        *   `FAILED` / `failed`：任务失败，查看错误码排查原因。

3.  **获取结果 (Retrieve)**
    *   成功状态下，从响应体中提取输出文件 URL（如视频链接、3D 模型文件）或结构化数据（如 JSON 抽取结果）。
    *   **注意**：结果数据有保留期限（通常为 24 小时至 30 天不等，具体取决于服务类型），过期后自动清理，需及时下载或持久化存储。

## 关键配置与参数

### 1. 必选请求头
对于大多数异步模型 API（特别是视频和 3D 生成），必须在 HTTP Header 中添加：
```http
X-DashScope-Async: enable
```
若缺少此头，系统将报错：“current user api does not [support](../guides/support.md) synchronous calls”。

### 2. 轮询策略优化
*   **限流约束**：通用任务查询接口 (`/api/v1/tasks/{task_id}`) 的限流为 **20 QPS**。建议根据任务预估时长设置合理的轮询间隔（如初始 5s，逐步退避至 30s），避免触发限流。
*   **SDK 内置逻辑**：DashScope SDK（Python/Java）通常已封装轮询逻辑，开发者可直接调用等待方法。若自行实现 HTTP 请求，需手动处理重试和间隔。

### 3. 高级方案：事件驱动通知
在高并发或对实时性要求较高的场景下，频繁轮询会消耗资源且可能受限流影响。百炼支持通过 **EventBridge** 接收异步任务完成通知：
*   **HTTP 回调**：配置公网/VPC 可访问的 URL，任务完成后由事件总线主动 POST 通知。
*   **RocketMQ**：适用于对消息可靠性要求极高的企业级场景。
*   **优势**：不限流、不占用业务系统轮询线程、实时性更高。

## 注意事项

*   **地域一致性**：确保 API Key、Endpoint URL 和模型所属地域一致。例如，Tripo 3D 生成仅支持华北2（北京），跨地域调用将失败。
*   **临时文件有效期**：若使用百炼提供的临时存储空间上传输入文件（URL 以 `oss://` 开头），文件有效期仅为 **48 小时**。生产环境建议使用阿里云 OSS 等稳定存储服务。
*   **批量任务处理**：对于 ParseX 等支持离线批量的服务，需对列表中的每个子任务独立执行轮询流程。部分子任务失败不影响其他任务的处理。

## 关联主题页

- [video generation api](../api/video-generation-api.md)
- [image generation](../api/image-generation.md)
- [3d generation](../api/3d-generation.md)
- [parse api overview](../api/parse-api-overview.md)
- [more about models](../api/more-about-models.md)



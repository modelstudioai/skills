# preparations

百炼平台 API 使用前的准备工作涵盖 API Key 获取、SDK 安装、Base URL 配置等关键步骤。本文档汇总了开发者在调用模型 API 前需要完成的各项准备事项，帮助快速搭建开发环境并排查常见问题。

## 核心准备流程

根据 [使用 API](../../raw/model-api-reference/preparations.md) 文档，API 使用的准备工作按以下逻辑顺序组织：

### 1. 获取与配置 API Key

调用百炼平台任何模型 API 的前提是拥有有效的 API Key。开发者需要在控制台创建并妥善管理密钥，确保在请求中正确传递认证信息。

### 2. Base URL 配置

不同模型和服务可能对应不同的接入地址。开发者需根据所调用的模型类型选择正确的 Base URL，以确保请求路由到正确的服务端点。

### 3. 安装 SDK

百炼提供官方 SDK 以简化 API 调用流程。当前推荐使用最新版 DashScope SDK，同时平台也保留了历史版本的兼容参考。

### 4. 错误码参考

在集成和调试过程中，开发者可查阅错误码文档快速定位问题原因，减少排障时间。

## 关键资源索引

| 准备事项 | 说明 |
|---------|------|
| API Key 获取与配置 | 认证凭据的创建与管理 |
| Base URL 总览 | 各服务接入地址汇总 |
| SDK 安装 | 官方 SDK 的安装与初始化 |
| SDK Expert | SDK 高级用法与最佳实践 |
| SDK 1.x 历史用法参考 | 旧版 SDK 兼容性说明 |
| 错误码 | API 返回错误码及处理建议 |

> **注意**：SDK 1.x 为历史版本，新项目建议直接使用最新版 SDK。如需从旧版迁移，请参阅 [使用 API](../../raw/model-api-reference/preparations.md) 中的 SDK 1.x 历史用法参考部分。

## 限制和注意事项

- API Key 属于敏感凭据，不应硬编码在客户端代码或公开仓库中，建议通过环境变量注入。
- 不同地域或模型服务的 Base URL 可能不同，切换模型时需确认端点地址是否匹配。
- SDK 版本升级可能涉及接口变更，升级前应阅读对应版本的迁移说明。

完整的准备事项清单及子文档链接详见 [使用 API](../../raw/model-api-reference/preparations.md)。

## 来源文档

- [使用 API](../../raw/model-api-reference/preparations.md) · [官网](https://help.aliyun.com/zh/model-studio/preparations)



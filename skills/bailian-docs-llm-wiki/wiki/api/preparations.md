# preparations

百炼平台 API 使用前的准备工作涵盖 API Key 获取与配置、SDK 安装、Base URL 选择以及错误码参考等核心环节。开发者在调用模型 API 之前，需完成这些基础配置以确保请求能够正确鉴权和路由。本文汇总了准备阶段涉及的关键资源与注意事项，帮助开发者快速进入集成开发。

## 准备工作概览

根据 [使用 API](../../raw/model-api-reference/preparations.md) 文档，API 使用的准备流程包含以下几个模块：

| 模块 | 说明 |
|------|------|
| **获取与配置 API Key** | 申请并安全存储用于鉴权的 API Key |
| **安装 SDK** | 安装 DashScope SDK（支持 Python / Java 等语言） |
| **Base URL 总览** | 了解各服务对应的请求入口地址 |
| **错误码** | 查阅常见错误码及排查方式 |
| **SDK Expert** | SDK 高级用法与最佳实践 |
| **SDK 1.x 历史用法参考** | 旧版 SDK 的兼容性说明 |

## 关键步骤

### 1. 获取与配置 API Key

API Key 是调用百炼平台所有模型服务的凭证。开发者需在控制台创建 Key，并通过环境变量或配置文件注入到运行环境中，避免硬编码到源码中。

### 2. 安装 SDK

百炼提供官方 DashScope SDK，封装了鉴权、请求构建和响应解析逻辑。建议优先使用 SDK 而非裸 HTTP 调用，以降低集成复杂度。详细安装方式参见 [使用 API](../../raw/model-api-reference/preparations.md) 中的 SDK 安装指引。

### 3. 确认 Base URL

不同模型服务和部署区域可能对应不同的 Base URL。开发者应根据实际使用的模型和地域，选择正确的请求端点。

> **注意**：SDK 1.x 与当前版本在接口签名和默认行为上可能存在差异。如果项目中仍在使用 1.x 版本，请参考 [使用 API](../../raw/model-api-reference/preparations.md) 中的历史用法参考文档，评估是否需要升级迁移。

## 限制与注意事项

- **API Key 安全**：切勿将 Key 提交至公开代码仓库，推荐使用环境变量 `DASHSCOPE_API_KEY` 进行配置。
- **SDK 版本兼容**：1.x 历史版本的用法与新版存在不兼容变更，混用可能导致运行时异常。
- **错误处理**：建议在集成初期即对接错误码体系，对鉴权失败、限流、参数错误等场景做防御性处理。

## 来源文档

- [使用 API](../../raw/model-api-reference/preparations.md)



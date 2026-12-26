---
source_url: https://help.aliyun.com/zh/model-studio/connector/mcp-clients
---

# 接入客户端

在控制台查看 Qoder、Claude、Codex、Cursor 等客户端的接入指引，或手动接入其他兼容 MCP 的客户端。

Connector 支持任意兼容 MCP 的客户端。控制台 **连接客户端** 页面为下列客户端提供接入指引，在控制台单击对应客户端卡片查看安装说明，按步骤完成配置即可，不必手写配置。

<a id="支持的客户端"></a>

## 支持的客户端

> **重要**
>
> 想一键安装？前往 [Connector 控制台首页](https://bailian.console.aliyun.com/cn-beijing/connector/home) 的 **客户端** 区域，选择对应客户端即可一键安装。

-   **Qoder**：面向真实软件开发的 Agentic 编码平台
-   **Qoder Work**：面向团队协作的 Qoder 版本
-   **千问办公**：通义面向办公场景的客户端
-   **Qwen Code**：开源命令行 AI 编码工具
-   **New Qoder**：新版 Qoder 桌面客户端
-   **Claude**：Anthropic 的 AI 助手与编码工具
-   **Codex**：OpenAI 推出的命令行编程工具
-   **Cursor**：AI 原生代码编辑器
-   **Antigravity**：Google 推出的 Agentic 开发平台
-   **Dify**：开源 LLM 应用开发平台
-   **TraeCode/TraeWork**：AI 原生 IDE 与团队协作版本
-   **WorkBuddy**：桌面 AI Agent 工作台
-   **豆包工作**：豆包面向办公场景的客户端
-   **Coze**：AI Agent 开发平台
-   **DeepSeek Harness**：开源插件化 Agent 框架，Web UI 与命令行双模式
-   **Comate**：百度推出的智能编码助手

<a id="手动接入其他客户端"></a>

## 手动接入其他客户端

不在上述列表中的客户端，按 [MCP 接入](../mcp-overview.md)的服务地址与配置示例手动添加 MCP 服务器，替换业务空间 ID 与 API Key 两个变量后保存。

> **说明**
>
> 部分客户端的配置字段名不同，例如把 `type` 写作 `transport`，或用单独的字段配置请求头。以客户端自身的文档为准，地址和鉴权方式保持一致即可。

<a id="安装后没看到工具"></a>

## 安装后没看到工具

按顺序确认：

1.  客户端已重启或刷新。
2.  MCP 服务器状态为已连接。状态异常时按[排查连接问题](../mcp-overview.md)处理。
3.  当前业务空间下至少有一个已连接且访问许可有权访问的实例。没有实例时先去[Apps 目录](../apps-guide/apps-overview.md)建连接器；已有实例时核对[访问许可](../permissions-overview/permissions-api-keys.md)和[实例授权](../permissions-overview/permissions-instances.md)。
4.  配置中的业务空间 ID 与你创建连接器的空间一致。

> **重要**
>
> 安装完成后，直接在客户端里提一个和你数据相关的问题，比翻工具列表更快确认是否可用。

---
source_url: https://help.aliyun.com/zh/model-studio/mcp-external-calls
---

# 外部调用

阿里云百炼提供了全周期 MCP 服务，既支持在平台内部（如智能体、工作流）进行配置，也支持通过外部调用集成至第三方应用或个人项目。针对外部调用场景，可以选择以下两种方式：

-   集成至第三方应用：支持将 MCP 服务安装到 Qoder、Codex、Claude Code 和 Grok Build，也可手动添加到其他 MCP 客户端。
-   集成至个人项目：通过 MCP SDK 调用，实现灵活编码和深度定制。

> **重要**
>
> 也可通过阿里云百炼 CLI 外部调用 MCP 服务：`bl mcp list` 查看已开通服务，`bl mcp call --target <名称>.<工具>` 直接调用。详见[使用 CLI](../../../cli/capabilities/agent-infrastructure/mcp-skill.md)。

> **重要**
>
> 需要通过 API 管理 MCP 服务时，可使用 [MCP API](../../../application-api-reference/overview-1e06e5e20b81f10d.md) 查询、创建、开通、启停服务和调用工具。

<a id="开通-mcp-服务"></a>

<a id="17e41c39a9fnf"></a>

## 开通 MCP 服务

> **说明**
>
> 阿里云百炼 MCP 服务已从旧版 SSE 协议升级为新版 Streamable HTTP 协议。请根据实际情况选择对应的操作步骤。

<a id="sec-tabs"></a>

<a id="首次开通"></a>

<a id="首次开通-h4"></a>

#### 首次开通

1.  前往[阿里云百炼 MCP 广场](https://bailian.console.aliyun.com/cn-beijing/store/mcp)选择 MCP 服务。以 Amap Maps 服务为例，点击卡片。
    
2.  点击**立即开通**，点击**确认开通**后即可开通 Amap Maps MCP 服务。
    
    > **说明**
    >
    > 阿里云百炼已部署云端的 Amap Maps MCP 服务，开通试用服务无需填写**AMAP\_MAPS\_API\_KEY**。如需商业化服务定制，也支持使用个人**AMAP\_MAPS\_API\_KEY**。
    
    如果涉及输入敏感信息，需通过创建 KMS 凭据进行加密。
    

<a id="升级协议-已开通"></a>

<a id="升级协议-已开通-h4"></a>

#### 升级协议（已开通）

1.  前往[阿里云百炼 MCP 广场](https://bailian.console.aliyun.com/cn-beijing/store/mcp)选择 MCP 服务。以 Amap Maps 服务为例，点击卡片。
2.  点击右侧**取消开通**，再点击**立即开通**，**确认开通**后即可更新 Amap Maps MCP 服务。

<a id="外部调用-mcp-服务"></a>

<a id="d2191f2d44yj5"></a>

## 外部调用 MCP 服务

<a id="集成至第三方应用"></a>

<a id="cb801800aeyz3"></a>

### 集成至第三方应用

阿里云百炼支持将 MCP 服务安装到 Qoder、Codex、Claude Code 和 Grok Build。以 Amap Maps 服务为例。

<a id="sec-tabs-2"></a>

<a id="qoder"></a>

<a id="qoder-h4"></a>

#### Qoder

1.  前往 [Amap Maps MCP](https://bailian.console.aliyun.com/cn-beijing/store/mcp/detail/amap-maps) 服务详情页，在**安装**区域选择**客户端**。
2.  点击 **Qoder** 图标，复制安装命令。
3.  将命令中的 `${DASHSCOPE_API_KEY}` 替换为实际 API Key，或先设置同名环境变量，再执行命令。
4.  在 Qoder 中确认 MCP 服务已添加并启用。

<a id="codex"></a>

<a id="codex-h4"></a>

#### Codex

1.  前往 [Amap Maps MCP](https://bailian.console.aliyun.com/cn-beijing/store/mcp/detail/amap-maps) 服务详情页，在**安装**区域选择**客户端**。
2.  点击 **Codex** 图标，复制安装命令。
3.  将命令中的 `${DASHSCOPE_API_KEY}` 替换为实际 API Key，或先设置同名环境变量，再执行命令。
4.  在 Codex 中确认 MCP 服务已添加并启用。

<a id="claude-code"></a>

<a id="claude-code-h4"></a>

#### Claude Code

1.  前往 [Amap Maps MCP](https://bailian.console.aliyun.com/cn-beijing/store/mcp/detail/amap-maps) 服务详情页，在**安装**区域选择**客户端**。
2.  点击 **Claude Code** 图标，复制安装命令。
3.  将命令中的 `${DASHSCOPE_API_KEY}` 替换为实际 API Key，或先设置同名环境变量，再执行命令。
4.  在 Claude Code 中确认 MCP 服务已添加并启用。

<a id="grok-build"></a>

<a id="grok-build-h4"></a>

#### Grok Build

1.  安装 [Grok Build](https://cursor.com/)。
2.  前往 [Amap Maps MCP](https://bailian.console.aliyun.com/cn-beijing/store/mcp/detail/amap-maps) 服务详情页，在**安装**区域选择**客户端**。
3.  点击 **Grok Build** 图标，在打开的 Grok Build 界面中确认 MCP Server 配置，按提示完成安装。
4.  若配置中的 API Key 为 `${DASHSCOPE_API_KEY}` 占位符，替换为实际 API Key。

> **说明**
>
> Cherry Studio、Cline 等客户端暂不支持一键安装。安装对应客户端后，在**安装**区域复制 MCP 服务地址，在客户端中手动添加 MCP 服务（类型选择 Streamable HTTP，地址以 `/sse` 结尾时选择 SSE），并在请求头中添加 `Authorization: Bearer ${DASHSCOPE_API_KEY}`。

> 若模型无法调用 MCP，请参考[常见问题](mcp-external-calls.md#71be503ed7ucy)。

<a id="通过-sdk-进行开发集成"></a>

<a id="99a0ff9464u4l"></a>

### 通过 SDK 进行开发集成

通过 MCP SDK 调用阿里云百炼 MCP 服务，编码更加灵活。

以下示例使用 Python（OpenAI SDK + MCP SDK）或 Java（Spring AI）调用阿里云百炼联网搜索（WebSearch）MCP 服务，实现联网搜索。

1.  安装依赖。
    
    <a id="sec-tabs-3"></a>
    
    <a id="python"></a>
    
    <a id="python-h4"></a>
    
    #### Python
    
    <a id="code-block"></a>
    
    ```bash
    pip install openai mcp
    ```
    
    <a id="java"></a>
    
    <a id="java-h4"></a>
    
    #### Java
    
    示例使用 Spring Boot 3.5.9 和 Spring AI 1.1.5（Streamable HTTP 客户端自 Spring AI 1.1.0 起支持）。创建 Spring Boot 项目，在 `pom.xml` 中添加以下依赖：
    
    <a id="code-block-2"></a>
    
    ```xml
    <properties>
        <java.version>17</java.version>
        <spring-ai.version>1.1.5</spring-ai.version>
    </properties>
    
    <dependencyManagement>
        <dependencies>
            <dependency>
                <groupId>org.springframework.ai</groupId>
                <artifactId>spring-ai-bom</artifactId>
                <version>${spring-ai.version}</version>
                <type>pom</type>
                <scope>import</scope>
            </dependency>
        </dependencies>
    </dependencyManagement>
    
    <dependencies>
        <dependency>
            <groupId>org.springframework.ai</groupId>
            <artifactId>spring-ai-starter-model-openai</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.ai</groupId>
            <artifactId>spring-ai-starter-mcp-client</artifactId>
        </dependency>
    </dependencies>
    ```
    
2.  [配置阿里云百炼 API Key 到环境变量](../../../model-api-reference/preparations/get-api-key.md#20b17d4430qvt)。
    
3.  代码示例如下：
    
    <a id="sec-tabs-4"></a>
    
    <a id="python-2"></a>
    
    <a id="python-2-h4"></a>
    
    #### Python
    
    <a id="code-block-3"></a>
    
    ```python
    # -*- coding: utf-8 -*-
    # 使用 OpenAI SDK + MCP SDK 调用阿里云百炼联网搜索（WebSearch）MCP 服务
    import os
    import asyncio
    import json
    from openai import OpenAI
    from mcp.client.streamable_http import streamablehttp_client
    from mcp import ClientSession
    
    async def main():
        api_key = os.getenv("DASHSCOPE_API_KEY")
        if not api_key:
            print("错误：请设置环境变量 DASHSCOPE_API_KEY")
            return
        mcp_url = "https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/mcp"
        headers = {"Authorization": f"Bearer {api_key}"}
        # 1. 连接 MCP Server，获取可用工具列表
        async with streamablehttp_client(mcp_url, headers=headers) as (read, write, _):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools_result = await session.list_tools()
                # 转换为 OpenAI function calling 格式
                openai_tools = []
                for tool in tools_result.tools:
                    openai_tools.append({
                        "type": "function",
                        "function": {
                            "name": tool.name,
                            "description": tool.description or "",
                            "parameters": tool.inputSchema or {"type": "object", "properties": {}},
                        },
                    })
                # 2. 调用 DashScope（OpenAI 兼容接口）
                client = OpenAI(
                    api_key=api_key,
                    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
                )
                messages = [{"role": "user", "content": "搜索一下阿里云百炼MCP的最新进展"}]
                print("正在联网搜索...")
                print("=" * 50)
                # 3. 多轮工具调用循环
                while True:
                    response = client.chat.completions.create(
                        model="qwen-max",
                        messages=messages,
                        tools=openai_tools or None,
                    )
                    choice = response.choices[0]
                    msg = choice.message
                    if not msg.tool_calls:
                        print(msg.content)
                        break
                    messages.append(msg)
                    for tc in msg.tool_calls:
                        args = json.loads(tc.function.arguments)
                        result = await session.call_tool(tc.function.name, args)
                        tool_content = ""
                        for block in result.content:
                            if hasattr(block, "text"):
                                tool_content += block.text
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "content": tool_content,
                        })
    
    if __name__ == "__main__":
        asyncio.run(main())
    ```
    
    <a id="java-2"></a>
    
    <a id="java-2-h4"></a>
    
    #### Java
    
    `application.yml`：
    
    <a id="code-block-4"></a>
    
    ```yaml
    spring:
      main:
        web-application-type: none
      ai:
        openai:
          api-key: ${DASHSCOPE_API_KEY}
          # Spring AI 会自动拼接 /v1/chat/completions，base-url 不要带 /v1
          base-url: https://dashscope.aliyuncs.com/compatible-mode
          chat:
            options:
              model: qwen-max
        mcp:
          client:
            streamable-http:
              connections:
                websearch:
                  # url 只填协议和域名，endpoint 填 MCP 服务路径
                  url: https://dashscope.aliyuncs.com
                  endpoint: /api/v1/mcps/WebSearch/mcp
    ```
    
    将以下代码保存为 `src/main/java/demo/Application.java`：
    
    <a id="code-block-5"></a>
    
    ```java
    package demo;
    
    import io.modelcontextprotocol.client.transport.customizer.McpSyncHttpClientRequestCustomizer;
    import org.springframework.ai.chat.client.ChatClient;
    import org.springframework.ai.tool.ToolCallbackProvider;
    import org.springframework.boot.ApplicationRunner;
    import org.springframework.boot.SpringApplication;
    import org.springframework.boot.autoconfigure.SpringBootApplication;
    import org.springframework.context.annotation.Bean;
    
    @SpringBootApplication
    public class Application {
    
        public static void main(String[] args) {
            SpringApplication.run(Application.class, args);
        }
    
        // 在 MCP 请求头中添加 API Key
        @Bean
        McpSyncHttpClientRequestCustomizer authCustomizer() {
            String apiKey = System.getenv("DASHSCOPE_API_KEY");
            return (request, connectionName, uri, method, context) ->
                    request.header("Authorization", "Bearer " + apiKey);
        }
    
        // 注册 MCP 工具，并自动完成模型与工具之间的调用循环
        @Bean
        ApplicationRunner runner(ChatClient.Builder builder, ToolCallbackProvider toolCallbackProvider) {
            return args -> {
                String answer = builder
                        .defaultToolCallbacks(toolCallbackProvider)
                        .build()
                        .prompt("搜索一下阿里云百炼MCP的最新进展")
                        .call()
                        .content();
                System.out.println(answer);
            };
        }
    }
    ```
    
    `McpSyncHttpClientRequestCustomizer` 用于在 MCP 请求头中添加 `Authorization`。`ToolCallbackProvider` 由 Spring AI 自动装配，将 MCP 工具注册到 `ChatClient`；模型调用工具时，Spring AI 自动执行并回传结果。启动 `Application` 的 `main` 方法，或执行 `mvn spring-boot:run`。
    
4.  以 Python 示例为例，运行结果如下：
    

<a id="code-block-6"></a>

```text
正在联网搜索...
==================================================
阿里云百炼 MCP（Model Context Protocol）是一项新推出的服务，允许开发者在百炼平台上统一接入和管理 MCP 服务。最新进展包括：
1. 支持通过 MCP 广场一键开通多种 MCP 服务（如 Amap Maps、联网搜索等）。
2. 提供 Streamable HTTP 协议，支持外部应用通过标准 HTTP 调用。
3. 已与 Qoder、Grok Build 等主流工具集成，支持快捷安装。
4. 开发者可通过 MCP SDK 灵活编码集成至自有项目。
```

<a id="常见问题"></a>

<a id="71be503ed7ucy"></a>

## 常见问题

<a id="无法连接-mcp-服务怎么办"></a>

<a id="dd149b8c18yil"></a>

### 无法连接 MCP 服务怎么办？

1.  **未开通或者未升级 MCP 服务**：请确认已在阿里云百炼 MCP 广场开通或升级 MCP 服务，详情参见[开通 MCP 服务](mcp-external-calls.md#17e41c39a9fnf)。
2.  **API Key 错误**：请确认使用了有效的阿里云百炼通用 API Key。
3.  **额度用尽**：部分 MCP （如联网搜索）存在每月额度限制，额度用尽后自动停止。

其他报错及常见问题请参考[常见问题](mcp-faq.md)。

<a id="模型正常对话且-mcp-无报错-但无法成功地调用-mcp-怎么办"></a>

<a id="adbea1c7aaair"></a>

### 模型正常对话且 MCP 无报错，但无法成功地调用 MCP 怎么办？

大模型需要明确的指令才能准确地调用 MCP 服务。请在提示词中明确工具名称和工具能力。示例：调用阿里云百炼 Amap Maps MCP 服务，规划从杭州到上海的自驾路线。

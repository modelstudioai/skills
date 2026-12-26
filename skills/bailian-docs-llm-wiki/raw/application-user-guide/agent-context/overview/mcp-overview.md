---
source_url: https://help.aliyun.com/zh/model-studio/connector/mcp-overview
---

# MCP 接入

用一条 MCP 配置把业务空间内有权访问的 App 工具接入智能体客户端。

Connector 通过 MCP 协议对外提供服务。你只需要在客户端配置一个地址，就能访问当前业务空间内有权访问的 App 工具。实际可见的工具取决于[访问许可](permissions-overview/permissions-api-keys.md)和[实例授权](permissions-overview/permissions-instances.md)。

新增或删除连接器不需要改配置，客户端刷新后即可看到最新的工具列表。

<a id="服务地址"></a>

## 服务地址

<a id="code-block"></a>

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp
```

`{workspaceId}` 是你的百炼业务空间 ID，形如 `llm-xxxxxxxxxxxx`。在控制台的业务空间管理页面查看。

> **说明**
>
> 地址是业务空间级别的。团队按项目划分业务空间时，每个项目使用各自的地址和 API Key。

<a id="配置示例"></a>

## 配置示例

<a id="code-block-2"></a>

```json
{
  "mcpServers": {
    "bailian-connector-mcp": {
      "type": "http",
      "url": "https://${workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/connector/mcp",
      "headers": {
        "Authorization": "Bearer ${DASHSCOPE_API_KEY}"
      }
    }
  }
}
```

传输方式为 `http`，鉴权通过 `Authorization` 请求头传递 DashScope API Key。

<a id="接入步骤"></a>

## 接入步骤

1.  **找到客户端的 MCP 配置入口**
    
    在你使用的客户端中找到 MCP 或连接器配置入口。不同客户端的位置不同，通常在设置页面。
    
2.  **添加 MCP 服务器**
    
    把上面的配置片段加入客户端的 MCP 配置。
    
3.  **替换两个变量**
    
    -   `${workspaceId}` 替换为你的百炼业务空间 ID。
    -   `${DASHSCOPE_API_KEY}` 替换为你的 DashScope API Key，使用在 **用户与权限** 中创建并获得实例访问权限的[访问许可](permissions-overview/permissions-api-keys.md)。
    
    > **警告**
    >
    > API Key 属于敏感凭证，不要分享给他人或提交到代码仓库。如果客户端支持通过环境变量注入密钥，优先使用该方式，避免密钥以明文形式保存在配置文件里。例如 Codex 支持 `bearer_token_env_var = "DASHSCOPE_API_KEY"`。
    
4.  **验证连接**
    
    保存配置并重启或刷新客户端。在 MCP 服务器列表中确认 `bailian-connector-mcp` 显示为已连接，展开后能看到 Connector 提供的工具。
    

控制台 **连接客户端** 页面为 Qoder、Claude、Codex、Cursor 等客户端提供接入指引，单击客户端卡片即可跳转到对应安装说明，不必手写配置。详见[接入客户端](mcp-overview/mcp-clients.md)。

<a id="工具从哪里来"></a>

## 工具从哪里来

MCP 汇总当前业务空间内有权访问的已连接实例自动生成的工具。

客户端里看到的工具列表为空，可能是当前业务空间没有已连接的实例，或访问许可无权访问实例。没有实例时先去[Apps 目录](apps-guide/apps-overview.md)建一个连接器；已有实例时核对访问许可和实例授权。

<a id="排查连接问题"></a>

## 排查连接问题

| 现象 | 原因与处理 |
| --- | --- |
| 返回 401 | 鉴权请求头缺失，或 API Key 无效、已过期。确认请求头格式为 `Bearer <API-Key>`，并在控制台核对 Key 状态 |
| 返回 404 | 地址路径填写有误。确认路径为 `/api/v2/connector/mcp`，注意是 `v2` |
| 显示未连接 | 业务空间 ID 填错，或网络无法访问 `cn-beijing.maas.aliyuncs.com` |
| 已连接但工具列表为空 | 当前业务空间下没有已连接的实例，或访问许可无权访问已有实例 |
| 工具调用失败 | 对应连接器的凭证可能已过期。在 App 详情页确认连接器状态是否为已过期 |

> **说明**
>
> Key 更换后需要重启或刷新客户端，配置文件中的旧值不会自动生效。

> **重要**
>
> 配置完成后，在客户端里用自然语言提问，观察它是否正确选择了工具。工具选得不准时，回到连接器把描述写得更具体。

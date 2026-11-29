# agent store

agent store 是百炼平台中用于统一管理、发现和复用 Agent 能力的中心化服务，支持开发者发布、订阅和调用标准化的 Agent [技能（Skill）](../concepts/skill.md)与[模型上下文协议](../concepts/mcp.md)（MCP）实现。它不直接执行推理，而是作为能力元数据注册与分发枢纽，与 runtime 解耦。所有 Skill 和 MCP 实现均需通过 Store 注册后方可被其他应用发现和集成。

## 支持的模型/功能

- **Skill**：结构化封装的可复用业务能力（如“查天气”“生成周报”），含描述、输入 Schema、调用协议及权限配置；详见 [Store](../../raw/application-user-guide/agent-store.md)。  
- **MCP（Model Context Protocol）**：定义模型与外部系统交互的标准协议（如 `mcp://shell`、`mcp://file`），用于声明式接入工具链；其规范与实现注册机制由 [Store](../../raw/application-user-guide/agent-store.md) 统一承载。  
- 不支持直接部署或托管 LLM 模型本身；模型需通过 [Model Hub](../../raw/model-hub/overview.md) 管理，agent store 仅关联其能力接口。

## 关键参数

- `skill_id`（必填）：全局唯一标识符，格式为 `org-name/skill-name@version`，版本遵循语义化版本（如 `v1.2.0`）。  
- `mcp_server_url`（MCP 必填）：符合 MCP v0.3 规范的 HTTP 端点地址，必须启用 CORS 并返回正确 `/.well-known/mcp.json` 描述文件。  
- `visibility`：取值 `public` / `org` / `private`，控制技能可见范围；`public` 技能需通过平台审核，审核标准见 [Store](../../raw/application-user-guide/agent-store.md)。

## 使用方式

1. **注册 Skill**：调用 `POST /v1/skills`，传入 OpenAPI 3.0 格式的 `openapi.yaml`（含 `x-bailian-skill-config` 扩展字段）；示例见 [Store](../../raw/application-user-guide/agent-store.md)。  
2. **注册 MCP Server**：提交 `mcp_server_url` 及认证凭据（如 API Key），Store 将自动探测并验证协议兼容性。  
3. **调用 Skill/MCP**：在 Agent 编排 YAML 中通过 `uses: <skill_id>` 或 `tools: [{type: "mcp", name: "shell"}]` 引用，运行时由平台解析并路由至对应服务。

## 限制和注意事项

- 单个 Skill 最大描述长度为 2048 字符，`openapi.yaml` 文件上限 512 KB。  
- MCP Server 必须支持 HTTPS，且响应延迟需 < 2s（P95），超时将导致调用失败。  
- > **注意**：原始文档中提及“支持本地文件上传作为 Skill 包”，但该功能已于 v2.4.0 下线；当前仅支持远程 Git 仓库或 HTTP URL 引用 `openapi.yaml`，请以 [Store](../../raw/application-user-guide/agent-store.md) 的最新版为准。  
- Skill 的输入参数若含敏感字段（如 `api_key`），必须标记 `x-bailian-sensitive: true`，否则注册将被拒绝。

## 来源文档

- [Store](../../raw/application-user-guide/agent-store.md)



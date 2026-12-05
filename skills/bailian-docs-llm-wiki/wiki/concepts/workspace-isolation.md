# 业务空间与多租户隔离

业务空间（Workspace）是百炼平台进行资源管理、权限控制和费用分账的最小逻辑单元。它通过专属域名和 API Key 绑定实现流量与数据的严格隔离，确保不同业务线或租户在模型调用、知识库存储及监控审计上的独立性。

## 核心机制与使用场景

### 1. 身份与权限边界
*   **角色体系**：超级管理员跨空间管理；业务空间管理员仅管控本空间内的用户、页面可见性及 API Key；普通用户仅能访问被授权的空间资源。
*   **API Key 归属**：Key 的权限完全由所属业务空间决定。同一空间内所有 Key 共享该空间的模型授权列表与限流配额。**调优后的模型仅限所在空间的 Key 调用**。
*   **RAM 子账号集成**：子账号需加入目标业务空间并获授 `AliyunBailianDataFullAccess` 等策略后，方可操作该空间下的 RAG、MCP 等资源。

### 2. 网络与流量隔离
*   **专属 Endpoint**：生产环境推荐使用 `{WorkspaceId}.{region}.maas.aliyuncs.com` 格式域名。相比共享域名，专属域名提供更高的吞吐上限、更低的时延及独立的空间级流量隔离。
*   **PrivateLink 私网连接**：支持将 VPC 与特定业务空间建立单向私网通道。配置后获取私网域名 `{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`，流量全程走阿里云内网，不经过公网。
*   **地域约束**：业务空间不能跨地域存在。北京、新加坡等地域拥有独立的接入域名、模型列表和 API Key 体系，不可混用。

### 3. 数据与资源隔离
*   **RAG 知识库**：Knowledge API 的所有接口均基于 Workspace ID 路由，知识库、文档、切片及 Agent 数据严格按空间物理隔离。
*   **长期记忆**：记忆库服务地址包含 `{WorkspaceId}`，且写入时必须指定 `user_id` 实现空间内的二级用户隔离。API Key 必须属于同一业务空间才能读写记忆节点。
*   **MCP 与 Skill**：自定义 MCP 服务和 Skill 包均挂载于工作空间下，查询与管理接口强制校验 Workspace ID，防止跨租户资源泄露。
*   **文件上传**：临时文件存储虽按主账号隔离，但生成的 `oss://` URL 与指定模型绑定，且仅在创建它的业务空间上下文中有效。

### 4. 运维与成本分账
*   **监控告警**：用量统计、实时监控指标、告警规则及日志投递均以业务空间为维度聚合。支持按空间分组查看 Token 消耗与费用。
*   **预算控制**：可为高风险 API Key 设置独立月度预算，触发阈值后立即返回 429 停止计费，止损范围精确到单个 Key 而非整个账号。
*   **审计追踪**：审计日志默认开启并按空间隔离存储（保留 30 天）；推理日志投递至 SLS 时也携带空间标识，便于合规审查。

## 关键参数与配置

| 参数/配置项 | 说明 | 限制/备注 |
| :--- | :--- | :--- |
| `WorkspaceId` | 业务空间唯一标识，格式如 `llm-xxxxxxxxxxxx` | 控制台右上角复制；嵌入 Base URL 路径中 |
| 空间数量上限 | 单主账号可创建的业务空间总数 | 最多 20 个（含默认空间） |
| API Key 权限范围 | 创建 Key 时选择“自定义”可收窄权限 | IP 白名单 ≤50 条；可选模型 ≤30 个 |
| 模型级限流 | 超级管理员可在空间内逐模型设置 QPM/TPM | 时间单位 1s～60s；默认空间不支持此配置 |
| PrivateLink 关联 | 在空间高级配置中绑定私网连接 | 建议选 2 个可用区交换机以实现高可用 |
| 临时 Key 有效期 | 客户端场景使用的短期凭证 (`st-` 前缀) | 1～1800 秒，继承父 Key 的空间权限 |
| RAM 用户移出影响 | 子账号被移出空间后的 Key 状态 | Key 立即失效；重新加入空间即恢复 |

## 开发者注意事项

1.  **Base URL 匹配原则**：API Key、Endpoint 域名、计费方案三者必须同属一个地域和业务空间，否则返回 401。OpenAI 兼容模式在北京地域可使用不含 WorkspaceId 的共享域名，但其他地域及 DashScope 原生协议必须使用专属域名。
2.  **Key 生命周期变更**：2026年3月25日后创建的 API Key，删除归属 RAM 用户**不会**级联删除 Key。清理账号前务必单独清点回收，避免残留凭证产生意外费用。
3.  **异步任务解耦**：主动删除 API Key 后，已提交的异步任务仍会继续执行并计费。需在任务管理接口手动取消，或通过 EventBridge 回调确认完成后再销毁凭证。
4.  **SDK 环境变量规范**：推荐将 Key 注入 `DASHSCOPE_API_KEY` 环境变量。Python SDK 初始化 Client 时显式传入带 WorkspaceId 的 base_url，避免依赖全局默认配置导致跨空间误调。
5.  **默认空间特殊性**：默认业务空间无法设置模型级限流与授权黑名单，所有模型均可调用。生产环境强烈建议创建独立子空间进行精细化管控。

## 关联主题页

- [security and compliance](../guides/security-and-compliance.md)
- [rag api](../api/rag-api.md)
- [mcp api overview](../api/mcp-api-overview.md)
- [skill api overview](../api/skill-api-overview.md)
- [long term memory new](../api/long-term-memory-new.md)
- [model management](../api/model-management.md)
- [model monitoring](../guides/model-monitoring.md)
- [more about models](../api/more-about-models.md)
- [preparations](../api/preparations.md)




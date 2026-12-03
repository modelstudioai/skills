# agent development

百炼平台提供多种 Agent 开发范式，支持从低代码编排到高自由度沙箱执行的全栈能力。开发者可根据任务复杂度、可控性要求和运维成本选择合适类型。所有 Agent 均基于百炼统一推理服务调度，共享模型调用、工具集成与可观测性基础设施。

## 支持的模型/功能

- **Managed Agent**：面向业务逻辑封装，支持预置工具链（如知识库检索、API 调用）、多轮对话状态管理及可视化调试；适用于标准化服务场景。  
- **Flow Agent**：基于 LLM Application 的图编排框架，支持节点化流程设计（LLM 节点、条件分支、变量注入等），可导出为可复用的 YAML 流程定义。详情见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)。  
- **Harness Agent**：提供隔离沙箱环境，允许用户上传自定义 Python 代码、加载私有模型或调用外部服务，适合需要强控制力与定制化逻辑的场景。该能力在 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中明确列为独立类型。  
- **应用广场**：提供开箱即用的 Agent 模板（如客服助手、会议纪要生成器），支持一键部署与参数微调，是快速验证想法的起点——参见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)。

## 关键参数

- `agent_type`：必填，取值为 `"managed"` / `"flow"` / `"harness"`，决定底层执行引擎与配置结构。  
- `model_id`：仅 Flow Agent 和 Harness Agent 需显式指定；Managed Agent 默认绑定平台优化模型，不建议手动覆盖。  
- `tools`：数组，声明启用的工具插件（如 `"web_search"`、`"knowledge_base"`），各 Agent 类型对工具粒度支持不同（Managed Agent 仅支持平台认证工具集）。  
- `timeout_ms`：最大执行时长，默认 30000（30 秒），Harness Agent 可设至 60000，超出将触发硬中断。

## 使用方式

1. 通过控制台「Agent 开发」入口创建新 Agent，选择类型后进入对应配置页；  
2. Flow Agent 推荐使用可视化画布编辑流程，也可直接编辑 YAML 源码（格式规范详见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)）；  
3. Harness Agent 需上传 `main.py` 入口文件及依赖清单 `requirements.txt`，入口函数签名必须为 `def run(inputs: dict) -> dict:`；  
4. 所有 Agent 发布后获得唯一 `agent_id`，可通过 `/v1/agents/{agent_id}/invoke` API 同步调用。

## 限制和注意事项

- Managed Agent 不支持自定义模型或任意 Python 代码，违反将导致部署失败；其工具调用受平台白名单约束。  
- Flow Agent 的 YAML 流程中禁止使用 `eval()`、`exec()` 或系统命令调用，否则校验不通过。  
- > **注意**：原始文档中 `Harness Agent` 描述为“支持 GPU 加速推理”，但当前生产环境沙箱仅提供 CPU 资源，GPU 支持计划于 Q3 上线，实际部署前请以控制台资源规格提示为准。  
- 单次请求 `inputs` 总大小上限 2MB，Harness Agent 的 `stdout` 日志截断长度为 10KB，超长日志需主动写入云存储并返回 URI。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md)



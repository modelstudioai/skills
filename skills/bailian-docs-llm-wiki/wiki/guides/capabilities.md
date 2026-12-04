# capabilities

`capabilities`（能力参考）是百炼 CLI 文档中的能力索引入口，用于汇总平台对外提供的各类能力，并指向对应的细分文档。它本身不描述具体接口或参数，而是按「模型调用 / 模型训练与部署 / Agent 基础设施 / 平台管理与工具」四个域对能力进行归类，便于开发者按需定位。

## 能力域划分

根据 [能力参考](../../raw/cli/capabilities.md)，能力被组织为以下四个子文档：

| 能力域 | 子文档路径 | 覆盖范围（按命名归类） |
| --- | --- | --- |
| 模型调用 | `capabilities/model-invocation.md` | 模型推理/调用相关能力 |
| 模型训练与部署 | `capabilities/training-deployment.md` | 训练任务、模型部署相关能力 |
| Agent 基础设施 | `capabilities/agent-infrastructure.md` | Agent 运行所依赖的基础设施能力 |
| 平台管理与工具 | `capabilities/platform-management.md` | 平台侧管理操作与配套工具 |

> **注意**：上表「覆盖范围」一列仅依据 [能力参考](../../raw/cli/capabilities.md) 中的条目标题归纳，原文未给出各域的具体功能清单。实际支持的模型列表、接口与命令请以对应子文档为准。

## 使用方式

1. 从 [能力参考](../../raw/cli/capabilities.md) 确认目标能力所属的域。
2. 进入该域的子文档（如 `capabilities/model-invocation.md`）查阅具体命令、参数与示例。
3. 若涉及跨域流程（例如「训练 → 部署 → 调用」），需依次查阅 `training-deployment` 与 `model-invocation` 两个子文档。

## 关键参数

原文为索引页，**未定义任何参数、默认值或取值范围**。开发者在集成时不应基于本页推断参数结构，需从子文档或 API/CLI 参考中获取。

## 限制与注意事项

- 本页是目录性文档，不具备独立的实现指导价值；单独引用它无法完成任何集成工作。
- 四个子文档的内容未包含在当前原始材料中，因此无法在此校验各域之间的能力边界是否存在重叠（例如「模型部署」与「Agent 基础设施」的职责划分）。
- 能力清单可能随平台迭代变化，建议以最新版本的 [能力参考](../../raw/cli/capabilities.md) 及其子文档为唯一依据。

## 来源文档

- [能力参考](../../raw/cli/capabilities.md)



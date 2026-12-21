---
source_url: https://help.aliyun.com/zh/model-studio/agenteval-quick-start
---

# 快速开始

快速了解 Evolution 的各种功能

按当前任务选择自进化、观测、评测或优化，它们可以独立使用，不要求按固定顺序完成。

<a id="选择要体验的能力"></a>

## 选择要体验的能力

[

**体验智能体自进化**

从预设场景开始，或关联百炼智能体应用，按周期持续优化。





](#h-agenteval-qs-self-evolution)[

**观测执行过程**

配置观测与数据上报，查看 Trace、监控和限流指标。





](#h-agenteval-qs-observation)[

**评测输出与轨迹**

用已发布的评测集与评估器查看评分。





](#h-agenteval-qs-evaluation)[

**优化应用 Prompt**

基于调试、反馈或评测数据比较优化结果。





](#h-agenteval-qs-optimization)

<a id="前置准备"></a>

<a id="h-agenteval-qs-prereq"></a>

## 前置准备

1.  访问[Evolution](https://bailian.console.aliyun.com/loop/quick-start)，点击右上角的**登录**。
2.  使用阿里云账号登录。
3.  如尚未注册阿里云账号，先注册并完成登录。

<a id="自进化"></a>

<a id="h-agenteval-qs-self-evolution"></a>

## 自进化

Evolution 可以根据智能体应用的调用记录和业务反馈，定位回答中反复出现的问题，生成并验证 Prompt 或 Skill 的改进方案。

1.  从预设场景体验一次智能体进化，或关联自己的百炼智能体应用。
2.  设置进化目标、优化策略和触发周期。
3.  查看每轮进化报告，结合验证结果确认是否采纳改动。

更多详细说明，参考[场景体验](../agenteval-self-evolution/agenteval-self-evolution-scenarios.md)与[进化项目](../agenteval-self-evolution/agenteval-self-evolution-projects.md)。

<a id="观测"></a>

<a id="h-agenteval-qs-observation"></a>

## 观测

Evolution 为开发者提供全链路执行过程的可视化观测能力，完整记录从输入到输出的每个处理环节。Flow Agent 页签支持监控统计、限流统计和配置告警规则；Managed Agent 页签展示 Agent 总量、创建会话数、Token 总量、工具调用次数和 RunTime 时长。

**最小准备**：准备当前业务空间内的受支持应用或 Agent，Flow Agent 应用需已发布。应用观测支持 Flow Agent 页签中的智能体应用（Agent 1.0、Agent 2.0）和工作流应用，以及 Managed Agent 页签中的 Agent；Flow Agent 页签暂不支持通过 Assistant API 创建的智能体。首次使用先在**应用观测配置**中授权 OpenTelemetry 服务角色、开通服务并初始化 LogStore，详见[观测前提条件](../agenteval-observability/agenteval-observation.md#h-agenteval-obs-prereq)。使用主账号操作；子账号需主账号配置必要权限。

在 Flow Agent 应用列表中找到目标应用，点击**开启观测**，输入一条测试问题产生追踪数据，再进入详情页的 **Trace 列表**核对输入、输出与节点。Managed Agent 页签中，点击 Agent 的**查看会话**进入会话列表，再点击会话的**查看详情**进入 Trace 列表。数据同步以应用或 Agent 已开启观测为前提。

1.  上报&查看 调用链轨迹与模型/工具事件。
2.  Flow Agent 页签可观察请求数、Tokens、模型、工具调用等监控指标。
3.  Flow Agent 页签可查看应用 QPM、限流次数等限流指标。
4.  通过[告警管理](../agenteval-observability/agenteval-alert-management.md)为 Flow Agent 应用配置告警规则，查看告警历史。
5.  Managed Agent 页签可查看 Agent 总量、创建会话数、Token 总量、工具调用次数和 RunTime 时长，并进入会话对应的 Trace 列表。

> **说明**
>
> 在 Trace 列表中找到本次问题，并查看对应节点、模型或工具事件，即可核对观测数据已上报。Flow Agent 页签还可使用监控统计、限流统计与告警历史进一步排查运行情况。

更多详细说明，参考[应用观测](../agenteval-observability/agenteval-observation.md)与[告警管理](../agenteval-observability/agenteval-alert-management.md)。

<a id="评测"></a>

<a id="h-agenteval-qs-evaluation"></a>

## 评测

Evolution 为开发者提供系统化的评测能力，能够对应用的输出、Agent 执行轨迹与多模态内容进行评测。可以通过分析实验结果，深入研究异常案例，并进行有针对性的优化。

**最小准备**：离线评测需要准备输入样本与期望结果、对应评测集和评分维度，评测集必须[发布后再使用](../../../../_short/agenteval-evaluation-set-946c810bda606877.md#h-agenteval-set-publish)，草稿不能用于评测，并为评估器的全部变量配置映射，详见[离线评测评估器映射](../agenteval-evaluation/agenteval-evaluation-task.md#h-agenteval-task-create-grader)；在线评测需要目标应用已开启观测，并按需配置采样规则和评估器，评估器入参映射到 Trace 字段，详见[在线评测评估器配置](../agenteval-evaluation/agenteval-evaluation-task.md#h-agenteval-task-online-create)。创建任务时选择目标应用。

1.  创建和管理评测集，整理输入样本与期望结果。
2.  创建或选择评估器，配置规则或模型评分维度。
3.  创建离线评测任务并查看结果，批量运行并生成评分，分析得分分布与回归对比。
4.  创建在线评测任务，按采样规则持续评测线上 Trace，查看通过率变化。

> **说明**
>
> 任务完成后，在数据明细中核对样本、应用输出与评估器评分，再查看指标统计中的得分汇总。评分和分布用于定位异常样本；回归对比需选择可比较的评测结果。

更多详细说明，参考[评测任务](../agenteval-evaluation/agenteval-evaluation-task.md)。

<a id="优化"></a>

<a id="h-agenteval-qs-optimization"></a>

## 优化

Evolution 为开发者提供系统化的评测与优化闭环，能够基于调试结果、评测集数据与线上 Trace 反馈，对应用 Prompt 进行智能优化与人工调试。支持多版本效果对比与一键采纳，持续提升应用输出质量。

**最小准备**：准备要优化的应用当前 Prompt，以及能暴露问题的测试问题。建议确认应用已创建并发布，见[使用前准备](../agenteval-optimization.md#h-agenteval-opt-prereq)。选择调试反馈路径时，先发送测试问题，选择对应调试结果，填写具体问题与期望改进方向，再点击**开始优化**。选择评测数据路径时，准备所选评测集版本或已完成的评测任务结果；线上 Trace 路径需要已有的观测反馈。

1.  多版本效果对比调试优化应用 Prompt。
2.  基于调试结果&反馈优化应用 Prompt。
3.  基于优质评测集 & 评测任务结果，优化应用 Prompt。

> **说明**
>
> 查看生成的 Prompt 与当前 Prompt 的对比，用同一测试问题复核回复差异，再决定是否采纳。采纳会更新当前编辑中的 Prompt，不会自动发布应用。

更多详细说明，参考[应用优化](../agenteval-optimization.md)。

<a id="下一步"></a>

## 下一步

[

**接入观测并排查告警**

按完整指南配置追踪与监控，结合告警历史排查问题。





](../agenteval-observability/agenteval-observation.md)[

**创建评测任务**

配置评测集版本、评估器与字段映射。





](../agenteval-evaluation/agenteval-evaluation-task.md)[

**调试与优化 Prompt**

比较版本，选择反馈并审查优化结果。





](../agenteval-optimization.md)

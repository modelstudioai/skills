---
source_url: https://help.aliyun.com/zh/model-studio/rl-training-overview
---

# 强化学习训练概述

-   [RL 功能开发指南](rl-function-development-guide.md)
-   [RL 训练配置 — 提交与配置](rl-training-config-monitoring.md)
-   [强化学习的可观测配置与指标参考](observable-configuration-for-reinforcement-learning.md)

本文通过端到端示例帮助您快速完成第一个强化学习（RL）训练任务的提交。

<a id="accordion-如需了解-rl-训练的基本概念和适用场景-请点击这里"></a>

如需了解 RL 训练的基本概念和适用场景，请点击这里。

百炼提供的多种调优方式并不互斥，而是递进的、相辅相成的。

`CPT（可选）→ SFT → DPO（可选）→ RL（可选）`

1.  CPT (持续预训练）- 补知识 （通用模型知识的“广度”和“浅度”，无法满足专业领域的“深度”和“精度”要求）
    
    -   金融模型： `学金融术语`
    -   医疗模型： `记药品病理`
    -   法律模型： `懂法条判例`
2.  SFT (监督微调）- 学做事
    
    -   客服机器人： `学客服流程`
    -   代码助手： `学编程范式`
    -   工具调用 (Agent)： `学使用 MCP`
3.  DPO (直接偏好优化）- 做得更好
    
    -   安全与责任感： `拒有害建议`
    -   简洁与有效性： `答干脆利落`
    -   客观与中立： `评公正客观`
4.  RL（强化学习）- 学推理（通过 Reward 信号驱动模型自主探索最优策略，无需提供标准答案）
    
    -   数学推理： `解题更准`
    -   工具调用 (Agent)： `调得更稳`
    -   代码生成： `写得能跑`

<a id="rl-训练全流程概览"></a>

<a id="os6np6ijr2xye"></a>

## RL 训练全流程概览

RL 训练从环境准备到模型部署，共 5 步：

1.  **环境准备** — 安装离线 SDK、获取 API Key、完成 RL 授权
2.  **准备数据与代码** — 下载 Demo 包，了解数据格式与项目结构
3.  **提交训练任务** — 运行 Demo 一步完成函数部署、数据上传、任务提交
4.  **训练状态观测** — 查看训练状态、日志和 Reward 趋势
5.  **发布与部署模型** — 发布 Checkpoint 至"我的模型"，部署后通过 API 调用

<a id="rl-训练原理"></a>

<a id="m6vhyj97ngvb9"></a>

### RL 训练原理

RL 训练通过"生成-评分-优化"循环不断提升模型能力。每轮训练的数据流如下：

<a id="code-block"></a>

```text
训练数据（用户问题 + 参考答案）
            │
            ▼
策略采样（Rollout）：模型按当前策略生成候选结果
            │
            ▼
奖励评分（Reward）：按业务目标给出奖励信号（Demo 采用对参考答案的 0/1 判分；评分逻辑也可内嵌在 Rollout 函数中实现）
            │
            ▼
策略更新：根据奖励信号，强化高分策略、抑制低分策略
            │
            ▼
循环迭代：用更新后的模型重新采样，逐轮提升质量
```

<a id="支持的模型"></a>

<a id="ds1g4fp5fgmtb"></a>

## 支持的模型

> **说明**
>
> 请联系**商务经理**开启强化学习训练功能。

| 模型名称 | 模型 code | 是否为 MoE（混合专家）模型 | 推荐的模型训练单元数量 |
| --- | --- | --- | --- |
| 千问3.5-9B | qwen3.5-9b | 否 | IV型训练单元 \* 24 |
| 千问3.6-flash-2026-04-16 | qwen3.6-flash-2026-04-16 | 是 | IV型训练单元 \* 40 |
| 千问3.5-flash-2026-02-23 | qwen3.5-flash-2026-02-23 | 是 | IV型训练单元 \* 40 |
| 千问3.6-35B-A3B | qwen3.6-35b-a3b | 是 | IV型训练单元 \* 40 |

> **警告**
>
> 申请的模型训练单元数量（`mtu_capacity`）必须严格等于 `nnodes_rollout × n_gpus_rollout + nnodes_training × n_gpus_training`，这四个参数在 `hyper_parameters` 中配置（不同模型的推荐值不同；上表为 16k 上下文档位的推荐数量，128k 上下文为 48）。调整上述参数时须按公式同步修改，详见[推荐训练配置](rl-training-config-monitoring.md#k7m3xvq9t2w8)。

<a id="训练单元价格"></a>

<a id="oqko35akuagq7"></a>

## 训练单元价格

训练单元的购买流程、预付费任务的提交配置（instance\_id 获取）与完整使用说明，请参见[模型训练单元](https://help.aliyun.com/zh/model-studio/model-training-unit#mtu-overview-h2)（邀测）。

| 计费方式 | 说明 | 计费公式 |
| --- | --- | --- |
| 训练单元·预付费 | 按月购买模型训练单元，使用独占训练资源，**训练速度更快，无需排队等待**。 最小计费粒度：**小时**。提前退订按小时单价的 **1.2** 倍计费。 如需购买或管理预付费训练单元，可在[模型调优控制台](https://bailian.console.aliyun.com/cn-beijing/model/tuning)点击**资源池管理（预付费）**。 | `单价 × 实例数 × 购买时长` |
| 训练单元·后付费 | 使用独占训练资源，**训练速度更快，无需排队等待**。按实际使用时长计费，创建任务时直接开通，无需预先购买。 | `小时单价 × 实例数 × 实际时长（按分钟折算，最小计费粒度 1 分钟）` |

<table><thead><tr><th><p><strong>训练单元类型</strong></p></th><th><p><strong>计费方式</strong></p></th><th><p><strong>单价</strong></p></th><th><p><strong>最小计费粒度</strong></p></th></tr></thead><tbody><tr><td rowspan="2"><p>IV 型（MTU4）</p></td><td><p>预付费（包月）</p></td><td><p>19,914.00 元/月/实例</p></td><td><p>1 小时</p></td></tr><tr><td><p>后付费（按分钟）</p></td><td><p>41.00 元/小时/实例</p></td><td><p>1 分钟</p></td></tr></tbody></table>

> **说明**
>
> 预付费扩缩容、续费、退订等运营规则与具体 MTU 容量测算请联系商务经理。完整训练单元规格与计费说明请参见[训练单元计费](https://help.aliyun.com/zh/model-studio/model-training-unit-billing#mtu-billing-price-h2)。

<a id="环境准备"></a>

<a id="wjp6ghg8df9o4"></a>

## 环境准备

> **警告**
>
> RL 训练**仅支持**通过模型训练单元（MTU）计费，不支持按 Token 计费方式。

按照以下步骤完成环境配置：

1.  **获取 API Key**：在百炼控制台获取 DashScope API Key。
    
2.  **完成 RL 服务授权**：在百炼控制台的**模型调优**页面完成一键授权。首次使用 RL 训练时，控制台会提示授权**应用实时监控服务（ARMS）**、**函数计算（FC）**和**日志服务（SLS）**三项云服务。
    
3.  **设置环境变量**：以下变量由本地 SDK 读取，控制打包、上传和部署行为：
    
    -   **DASHSCOPE\_API\_KEY**（必填）：API 密钥。
    -   **LOG\_LEVEL**（可选，默认 `info`）：设为 `debug` 可输出完整请求/响应信息，便于排查提交失败等问题。
    -   **FC\_ZIP\_EXCLUDE\_PATTERNS**（可选）：上传时排除的目录或文件（逗号分隔），用于减小上传包体积，默认排除 `.git`、`data`、`__pycache__` 等。上传包大小上限为 200 MB。

<a id="code-block-2"></a>

```text
export DASHSCOPE_API_KEY="sk-your-api-key"
export LOG_LEVEL="info"
```

<a id="准备数据与代码"></a>

<a id="q1cnqj4wku12f"></a>

## 准备数据与代码

> **说明**
>
> **[下载 Demo 包 agentic-rl-example.zip](https://g-adoc.alcasset.com/media/maas_docs/sfm/zh/files/6a4b3c2d1e0f9173.zip)**——该 Demo 以 qwen3.5-9b 运行需 24 个 IV 型模型训练单元，35B 系列模型需 40 个。

**下载完成后需要安装 DashScope SDK**（要求 Python >= 3.10）：解压并进入 `agentic-rl-example/` 目录后执行以下命令（以本页为准，包内 README 的安装命令为旧版口径）：

<a id="code-block-3"></a>

```text
# 本地安装（DashScope SDK 已在 PyPI 对外发布，要求 2.1.4 及以上）：
pip install dashscope==2.1.4
```

您将获得以下项目结构：

<a id="code-block-4"></a>

```text
agentic-rl-example/
├── submit_job.py                         ← 主入口，提交训练任务
├── test_functions.py                     ← 函数注册与远程测试
├── config.yaml                           ← 可选的 YAML 配置文件
├── job.yaml                              ← YAML 提交配置（CLI run / SDK init）
├── cli.sh                                ← 本地测试与查询脚本集合
├── README.md / UserGuide.md / UserGuide-chn.md  ← 包内说明文档
├── requirements.txt                      ← 依赖清单（dashscope==2.1.4）
├── data/
│   ├── calc_train.jsonl                  ← 训练数据（完整版）
│   ├── calc_train_min.jsonl              ← 训练数据（Demo 默认使用精简版）
│   ├── calc_validation.jsonl             ← 验证数据（完整版）
│   └── calc_validation_min.jsonl         ← 验证数据（Demo 默认使用精简版）
├── functions/
│   ├── __init__.py
│   ├── rollout/
│   │   ├── rollout.py                    ← Rollout 函数（LangGraph + MCP 工具）
│   │   └── rollout_only.py              ← Rollout 函数（简单版，含追踪示例）
│   └── reward/
│       ├── reward.py                     ← Reward 函数（基础评分）
│       ├── reward_decorator.py           ← Reward 函数（装饰器风格）
│       └── group_reward.py              ← Reward 函数（分组评分）
├── resources/
│   ├── rollout_input.json               ← Rollout 测试输入
│   ├── reward_input.json                ← Reward 测试输入
│   ├── reward_decorator_input.json      ← 装饰器 Reward 测试输入
│   └── group_reward_input.json          ← 分组 Reward 测试输入
├── extra_demos/                          ← 附加示例（code / math / umath，可忽略）
└── scripts/                             ← 本地启动与查询辅助脚本（build/install/start_local_*/query_local_*/query_online_tuning/convert_parquet_to_jsonl）
```

<a id="demo-简介"></a>

<a id="wk241g1fspy1l"></a>

### Demo 简介

本 Demo 实现了一个数学计算 Agent：

-   **Rollout 函数**：调用训练中的模型，配合计算器工具回答数学问题
-   **Reward 函数**：将模型输出与参考答案对比，判定回答是否正确并评分

> **说明**
>
> Demo 中的 Rollout 函数使用 LangGraph 编排 Agent 流程，通过 **MCP**（Model Context Protocol，一种 LLM 工具调用协议）调用计算器工具。

如需编写自己的 Rollout 和 Reward 函数，请参见[强化学习开发指南](rl-function-development-guide.md)。

<a id="数据格式"></a>

<a id="5iw0jbydlzmrf"></a>

### 数据格式

训练数据采用 **JSONL** 格式，每行一个 JSON 对象，包含 `messages` 和 `rollout_extra` 两个字段：

<a id="code-block-5"></a>

```text
{"messages": [{"content": "Output the answer when you are ready. The answer should be surrounded by three sharps (`###`), in the form of ### ANSWER: <answer> ###. 6.6 minus x (3/2) times equals 5.6.", "role": "user"}], "rollout_extra": {"solution": "2/3"}}
```

-   `messages`：用户问题，格式与 ChatML 一致
-   `rollout_extra`：存放参考答案或其他业务数据，会传递给 Reward 函数用于评分（rollout\_extra 支持自定义字段）

`rollout_extra` 中的数据会透传到 Rollout 函数的 `RolloutInput.rollout_extra` 和 Reward 函数的 `RewardInput.agent_output.rollout_extra`，方便在评分逻辑中使用。该字段支持自定义 key，不限于示例中的 `solution`。

<a id="数据量建议"></a>

<a id="67zv6p8npzi5k"></a>

### 数据量建议

-   **起步**：数据量不少于 `batch_size`（Demo 为 64）条即可验证方案有效性，后续再逐步扩充。
-   **正式训练**：数据量越大效果越优，大规模数据集还支持更大的 batch\_size，有助于提升训练稳定性

<a id="提交训练任务"></a>

<a id="x97wmud07h0dc"></a>

## 提交训练任务

> **说明**
>
> 训练按训练单元小时计费，任务跑起来才报错是最贵的报错方式。首次提交（尤其是换用**自己开发的函数与数据**时）建议先过一遍[强化学习提交前自检](rl-pre-submission-checklist.md)：免费到十几元成本的分层检查，把数据、代码、配置错误在提交前拦下。

Demo 中已包含 Rollout 和 Reward 函数，运行以下命令即可一步完成函数部署、数据上传、训练任务提交：

<a id="code-block-6"></a>

```text
python submit_job.py
```

<a id="accordion-完整代码及参数说明"></a>

完整代码及参数说明

以下为训练脚本的完整代码，注释中说明了各参数的含义和取值建议：

<a id="code-block-7"></a>

```text
import asyncio
from dashscope.finetune.reinforcement import (
    RolloutFunctionComponent, RewardFunctionComponent,
    FunctionComponentModel, FunctionComponentRuntime,
    TrainingDataset, ValidationDataset, DataSourceType,
)
from dashscope.finetune.agentic_rl import AgenticRL

async def main():
    client = AgenticRL()

    # client.run() 一步完成：注册函数到 FC → 上传训练数据 → 提交训练任务
    result = await client.run(
        model="qwen3.5-9b",                              # 基座模型
        training_datasets=[TrainingDataset(              # 训练集
            data_source_type=DataSourceType.FILE_ID,
            file_name="./data/calc_train_min.jsonl",
        )],
        validation_datasets=[ValidationDataset(          # 验证集（可选）
            data_source_type=DataSourceType.FILE_ID,
            file_name="./data/calc_validation_min.jsonl",
        )],
        functions=[
            # Rollout 函数：定义模型如何执行策略采样
            RolloutFunctionComponent(
                name="rollout-1",
                timeout=600,
                fcmodel=FunctionComponentModel(
                    classpath="functions.rollout.rollout.CalcXRolloutProcessor"),
                runtime=FunctionComponentRuntime(
                    cpu=2, memory_size=4096, disk_size=512,
                    concurrency=30, capacity=30,
                    min_capacity=30, max_capacity=60,
                    memory_scale_threshold=0.6,
                    concurrency_scale_threshold=0.6,
                    env={})),                            # FC 函数环境变量
            RewardFunctionComponent(
                name="reward-1",
                weight=1.0,
                timeout=120,
                fcmodel=FunctionComponentModel(
                    classpath="functions.reward.reward.DemoRewardProcessor"),
                runtime=FunctionComponentRuntime(
                    cpu=2, memory_size=4096, disk_size=512,
                    concurrency=30, capacity=30,
                    min_capacity=30, max_capacity=60,
                    memory_scale_threshold=0.6,
                    concurrency_scale_threshold=0.6,
                    env={})),
        ],
        # MTU 计费配置
        resources={
            "charge_type": "mtu_postpaid",   # 计费方式：后付费填 mtu_postpaid；预付费填 mtu_prepaid，并需额外提供 instance_id（联系商务经理获取）
            "mtu_spec_code": "MTU4",         # 训练单元规格
            "mtu_capacity": 24,              # 本次任务占用的 MTU 数量，不必用满已购容量
        },
        # 训练超参（低成本试跑起点；未列出的参数由服务端自动补全）
        hyper_parameters={
            "algorithm": "gspo",             # 训练算法
            "batch_size": 64,                # 批大小
            "eval_steps": 1,                 # 每 N 步执行一次验证
            "kl_loss_coef": 0.002,           # KL 散度损失系数
            "learning_rate": 2e-6,           # 学习率
            "lr_scheduler_type": "linear",   # 学习率调度策略
            "max_length": 8192,              # 最大序列长度（prompt + response）
            "n_epochs": 1,                   # 训练轮数
            "n_rollouts": 8,                 # 每个样本的 Rollout 次数
            "ppo_mini_batch_size": 8,        # PPO 小批量大小
            "save_strategy": "steps",        # 保存策略（按步数保存）
        })

    if result.status_code == 200:
        print(f"训练任务已提交，Job ID: {result.output.job_id}")
    else:
        print(f"提交失败: {result}")

asyncio.run(main())
```

> **说明**
>
> 也可以通过配置文件或 CLI 提交训练任务（`dashscope rl run`），三种提交方式与字段逐项说明详见 [《训练配置 — 提交与配置》](rl-training-config-monitoring.md)。

<a id="起步技巧"></a>

<a id="akqzafaiuln0r"></a>

### 起步技巧

第一次跑通后，建议参考以下 4 项实践：

-   **先用精简数据**：Demo 默认 `calc_train_min.jsonl` + `n_epochs=1` 跑一次，确认链路通了再换完整数据集，避免拿 24 个 MTU 烧大数据集才发现配置错。
-   **超参先不动**：上面 11 项超参是 qwen3.5-9b 的低成本试跑起点（与《训练配置 — 提交与配置》「代码示例」节的低成本试跑示例一致，该示例另显式传入了 4 个可省略参数），第一次训练别调。要调时一次只动一个变量（lr 或 batch\_size），跑满 `eval_steps × 3` 个评估周期且不少于 150 步再判断趋势。
-   **盯一个核心指标**：在**指标**页签看 `critic/rewards/mean`——稳步上升说明在学；停滞或下降就停下来排查，别空跑。
-   **FAILED 先看日志**：任务失败 → **日志**页签看末尾报错，或 SDK 拉 `AgenticRL.logs(job_id="ft-xxx", lines=100)`。配置/依赖类报错通常一眼能定位。

> **说明**
>
> [算法选型](rl-training-config-monitoring.md#450zgadanz9ot)、[超参数表](rl-training-config-monitoring.md#kl137moij3u9o)、[调参决策](rl-training-config-monitoring.md#ali8hhzwdicae)详见《强化学习训练配置 — 提交与配置》；[Reward 函数设计哲学](rl-function-development-guide.md#opqty9favmolt)与 [Hacking 防御](rl-function-development-guide.md#t79iukjuhw556)详见《强化学习开发指南》；指标异常归因详见《强化学习的可观测配置与指标参考》的[问题排查决策树](observable-configuration-for-reinforcement-learning.md#4h2izjeep16wy)。

<a id="训练过程观测与分析"></a>

<a id="1zsufc1bi3ufg"></a>

## 训练过程观测与分析

任务提交后，`run()` 返回的 `job_id` 是后续查询训练状态的唯一标识。训练通常需要数十分钟到数小时，取决于数据量和模型大小。

在百炼控制台的**模型调优**页面点击任务进入详情页，包含以下 5 个页签：

| 页签 | 定位 | 主要内容 |
| --- | --- | --- |
| **详情** | 任务元数据 | 任务 ID、状态、基座模型、训练方法、起止时间、数据配置 |
| **轨迹** | Agent 行为回放 | 完整对话过程、Reward 分析（Step / Sample / Trajectory 三维度）、工具调用详情 |
| **指标** | 训练健康度 | 7 组指标图表（actor / critic / trajectory / trace / timing / perf / fully\_async），含用户自定义指标 |
| **日志** | 运行排查 | 训练过程 stdout / stderr，任务失败时用于定位报错原因 |
| **产出** | 模型资产 | Checkpoint 列表、发布状态，可将 Checkpoint 发布至"我的模型"后部署调用 |

![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5224658771/p1073270.png)

各页签的详细说明请参见[强化学习的可观测配置与指标参考](observable-configuration-for-reinforcement-learning.md)。

<a id="发布与部署模型"></a>

<a id="yggyjh89frbqa"></a>

## 发布与部署模型

训练完成后，最后一个 Checkpoint 会自动发布至**我的模型**（最佳 Checkpoint 未必是最后一个，选点方法见[Checkpoint 保留与选择](rl-training-config-monitoring.md#pwsw4eolrpy2h)）。如需发布中间 Checkpoint，前往百炼控制台**模型调优** > **产出**页面手动操作，详见[在控制台进行模型调优](../fine-tune-text-generation-model/model-training-on-console.md)。

发布后的模型可在**我的模型**页面进行部署。部署完成后即可通过 API 调用模型。详见[模型部署](../../../model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)。

如需从原任务的指定 Checkpoint 创建新任务，请参见[从 Checkpoint 继续训练](rl-training-config-monitoring.md#rl-checkpoint-resume)。

<a id="后续步骤"></a>

<a id="jpmck89e5e5sb"></a>

## 后续步骤

-   了解函数开发的完整细节 → [强化学习开发指南](rl-function-development-guide.md)
-   了解训练配置与超参 → [强化学习训练配置 — 提交与配置](rl-training-config-monitoring.md)
-   了解可观测性配置、轨迹查看与训练指标参考 → [强化学习的可观测配置与指标参考](observable-configuration-for-reinforcement-learning.md)

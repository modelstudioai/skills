---
source_url: https://help.aliyun.com/zh/model-studio/use-bailian-ft-skill
---

# 使用百炼微调 Skill 进行模型调优

在 Qoder、Claude Code 等 AI 编程助手中用自然语言对话完成模型微调全流程（准备数据、提交训练、部署与评测），无需逐条编写命令

百炼微调 Skill（bailian-ft）是运行在 AI 编程助手（Qoder、Claude Code、Codex）中的官方技能。您用一段自然语言描述需求，Skill 负责完成微调全流程：准备训练数据、确定超参数、估算费用，训练完成后部署模型并评测效果。每个会产生费用的动作，Skill 都会先给出确认单，经您批准后才执行。

百炼提供三条微调途径，按需选择：

-   **对话式（本文）**：已在用 AI 编程助手，希望用自然语言完成全流程。
-   **控制台**：需要观察训练曲线与可视化报表，参见[在控制台进行模型调优](fine-tune-text-generation-model/model-training-on-console.md)。
-   **CLI 与 API**：需要脚本化或集成到自动化流程，参见[百炼 CLI 模型微调](../../../cli/capabilities/training-deployment/finetune.md)或[使用 API 进行模型调优](fine-tune-text-generation-model/fine-tuning-api-guide.md)。

平台侧训练流程的完整介绍参见[模型调优简介](fine-tune-text-generation-model/model-training-overview.md)。

<a id="前置条件"></a>

## 前置条件

-   已开通百炼服务，并拥有本次训练使用的业务空间及其 API Key，参见[获取 API Key](../../../model-api-reference/preparations/get-api-key.md)。
-   已安装 AI 编程助手：Qoder、Claude Code 或 Codex。
-   已安装百炼 CLI 2.16.0 或更高版本（OAuth 登录的最低要求）；通过 npm 安装时需要 Node.js 18.17.0 或更高版本，参见[安装与鉴权](../../../cli/getting-started/installation.md)。

<a id="快速开始-三步完成首次微调"></a>

## 快速开始：三步完成首次微调

快速开始分三步：安装百炼 CLI 与 Skill、配置认证、发出训练指令。

<a id="步骤一-安装百炼-cli-与-skill"></a>

### 步骤一：安装百炼 CLI 与 Skill

将以下指令发给 AI 编程助手，由它检查环境并完成安装：

<a id="code-block"></a>

```text
请按照 https://bailian.aliyun.com/cli/install.md 检查并安装百炼 CLI，再为当前编程助手安装或启用官方 bailian-ft Skill。完成后告诉我 bl --version 的实际结果，并确认当前助手能读取这个 Skill。
```

实际对话效果（Qoder 中 Skill 完成安装并汇报）：

![Qoder 助手安装百炼 CLI 与百炼微调 Skill 的对话](https://g-adoc.alcasset.com/media/maas_docs/sfm/zh/images/6a4b3c2d1e0f972b.png)

安装完成后，您可以在个人终端执行 `bl --version` 核对版本。助手未识别到新安装的 Skill 时，重启助手或新开会话即可——Skill 清单在会话启动时加载。

<a id="步骤二-配置认证"></a>

### 步骤二：配置认证

在个人终端执行以下命令：

<a id="code-block-2"></a>

```bash
bl auth login --api-key '<百炼 API Key>'
bl auth login --oauth
```

API Key 用于查询训练参数等训练操作，OAuth 登录用于查看您有权访问的业务空间。执行成功的回执示例：

<a id="code-block-3"></a>

```text
$ bl auth login --api-key '<百炼 API Key>'
API key validated and saved to ~/.bailian/config.json
```

OAuth 登录会打开浏览器完成授权；完成后 `bl auth status` 显示 `authenticated: true`。请勿把包含真实 Key 的命令发给助手或提交进仓库。

> **说明**
>
> OAuth 授权需由具备 AliyunRamFullAccess 权限的管理员身份完成（官方应用 `alibabacloud-bailian-cli`）；子账号缺少该授权时，授权页会提示「应用授权权限不足」。无法获取该授权时，可改用控制台登录（`bl auth login --console`），或为 CLI 配置小范围权限的 RAM AccessKey，具体做法可直接询问助手。

<a id="步骤三-对话式发起训练"></a>

### 步骤三：对话式发起训练

将训练需求直接发给助手。以下示例用公开的 Prompt 路由数据集完成一次 SFT（监督微调）：

<a id="code-block-4"></a>

```text
请从魔搭社区下载 SupraLabs/Prompt-Routing-Dataset 到本地，取前 100 条转换为百炼训练格式。训练目标是判断一条请求该交给大模型还是小模型。
然后用 bailian-ft 校验训练文件，根据当前工作空间支持的模型和训练方式推荐配置，列出关键参数。能估算费用时，请给出金额和依据。等我确认后再上传数据、提交训练。
```

发出指令后，Skill 会先核验数据、执行 dry-run 预演（不创建任务、不计费），然后回复一份确认单等待您批准：

| 项目 | 值 |
| --- | --- |
| 基础模型 | `qwen3.5-9b` |
| 训练方式 | 全参 SFT |
| 轮数 | 3（平台默认） |
| 批大小 | 32（该模型允许的最小值） |
| 学习率 | 1e-5（平台默认） |
| 预估费用 | ≈ 0.88 元 |

表中超参数为平台默认推荐值，Skill 会连同各参数的取值范围与推荐理由一并给出；数据量或目标变化时它会相应调整。

您回复批准后，Skill 提交训练任务并跟踪到完成。创建回执（节选）：

<a id="code-block-5"></a>

```text
{
  "job_id": "ft-202612091546-71bb",
  "status": "PENDING",
  "finetuned_output": "qwen3.5-9b-ft-202612091546-71bb",
  "cost_message": "任务提交成功。此任务训练费用不支持预估，请阅读文档谨慎评估。",
  "charge_type": "token"
}
```

本示例约 36 分钟训练成功，实耗 29,233 Token（约 0.58 元），产出模型 `qwen3.5-9b-ft-202612091546-71bb`；继续部署与评测，全程费用在 10 元内。

<a id="部署与评测"></a>

## 部署与评测

训练完成后，继续部署微调模型并评测效果。本节数字为参照运行实测值，以账单为准。

<a id="部署微调模型"></a>

### 部署微调模型

您对 Skill 说「给出最小成本的部署评测方案」，Skill 会先核对部署方式再询价确认：

-   **全参产物**：仅支持 MU 独占部署（按小时定价的独占推理实例），无按量部署。
-   **LoRA（低秩适配）产物**：支持共享 LoRA 部署与按量调用。

本示例选用 MU9×1 模板（fp8 在线量化），询价单价 51 元/小时。您确认后 Skill 执行部署：

<a id="code-block-6"></a>

```bash
bl deploy text create --config default \
    --model-name qwen3.5-9b-ft-202612091546-71bb \
    --display-name prompt-routing-eval-mu9 \
    --plan mu --deploy-spec dps-20260819192006-r6ox03 \
    --capacity 1 --billing-method POST_PAY --yes
```

部署完成后，Skill 汇报服务状态与用于 API 调用的模型名。MU 部署按分钟结算，闲置同样计费；推理或评测完成后，让 Skill 立即暂停部署——暂停即停止计费，状态转为 STOPPED 后再删除。

<a id="评测模型效果"></a>

### 评测模型效果

您对 Skill 说「进行部署然后再评测」。MU 独占部署当前不支持平台在线推理评测，Skill 会改走推理结果集评分路径：

<a id="code-block-7"></a>

```text
API 调用部署服务批量推理 → 上传推理结果集（XLSX，免费） → 规则评估维度评分（免费）
```

本示例的评测结果：

| 项目 | 值 |
| --- | --- |
| 规则评分 | 92 / 100 题 |
| 错例分布 | 过度升级 6 条、漏升级 2 条 |
| 全程费用 | ≈ 9 元（部署窗口约 10 分钟、8.3 元） |

评分任务与报告在控制台**模型评测**中查看，配置方法参见[创建自定义评测任务](../../../_short/create-custom-evaluation-task-ae5244ae7d5f81fe.md)。

两个影响结论可信度的要点：

-   **用独立留出集下结论**：自动切分的验证集可能只有个位数样本，其准确率不能作为效果结论；以与训练数据零交集的独立留出集结果为准（本示例为 92%）。提交训练时可用 `--validations` 参数显式指定验证集。
-   **训练文件可复用**：同一数据再次训练无需重新上传；数据支持本地路径、已上传文件 ID 与 OSS 挂载三种传入方式。

评测得分不理想时，可以让 Skill 把评测错例回流到训练数据再训一轮；如需从 Checkpoint 续训，请按照[API 流程](fine-tune-text-generation-model/fine-tuning-api-guide.md#resume-training-from-checkpoint)操作。部署成本偏高时，可以让 Skill 比较模型压缩（量化）方案，参见[模型压缩](../model-compression-introduction.md)。

<a id="查询任务与管理部署"></a>

## 查询任务与管理部署

已有训练任务或微调模型时，直接把任务 ID 或模型 ID 告诉助手即可，无需重新走完整流程。例如：

<a id="code-block-8"></a>

```text
查询任务 ft-202612091546-71bb 的进度和最新指标
```

Skill 返回任务状态、训练日志与指标（底层命令为 `bl finetune get` / `bl finetune metrics`）。样例：

<a id="code-block-9"></a>

```text
{
  "job_id": "ft-202612091546-71bb",
  "status": "SUCCEEDED",
  "finetuned_output": "qwen3.5-9b-ft-202612091546-71bb"
}
```

部署的管理操作（均可直接让 Skill 执行）：

| 操作 | 命令 | 说明 |
| --- | --- | --- |
| 暂停 | `bl deploy pause` | 立即停止计费，状态转为 STOPPED |
| 恢复 | `bl deploy resume` | 恢复服务，同时恢复计费 |
| 删除 | `bl deploy delete` | 释放资源，删除前需先暂停 |

忘记释放部署时，让 Skill 用 `bl deploy list` 列出部署，确认属于本次任务的部署后再逐个暂停并删除。训练费用按 Token 或训练单元（MTU）计费，参见[模型训练计费](../../test-1/model-training-and-deployment-billing.md)，实耗以账单为准。

<a id="进阶-agentic-opd-蒸馏"></a>

## 进阶：Agentic OPD 蒸馏

Agentic OPD（智能体蒸馏训练）以教师模型的行为数据蒸馏学生模型，适合让小模型继承强模型的智能体能力。以下示例基于[OPD 蒸馏训练](opd-overview/opd-training-overview.md)文档的示例代码包与数据集（工具意图路由任务），学生模型 `qwen3.5-9b`、教师模型 `qwen3.8-flash`：

> **警告**
>
> 本示例的一次实测运行总费用约 1,055 元。运行前请确认预算；训练按训练单元（MTU）计费，单价为控制台指示价，实耗以账单为准。资源容量校验发生在任务创建之后，dry-run 预演不覆盖该校验。

<a id="提交蒸馏任务"></a>

### 提交蒸馏任务

将以下指令发给助手：

<a id="code-block-10"></a>

```text
使用 https://docs.bailian.console.aliyun.com/zh/model-studio/opd-training-overview 文档里的示例代码包和数据集，基于 bailian-ft 完成 agentic opd 的测试，student 模型选择 qwen3.5-9b，teacher 模型选择 qwen3.8-flash。
```

首次使用 OPD 需要开通能力，Skill 会执行 `bl finetune opd authorize` 并请求您确认。示例包含训练与验证数据各 600 与 200 条（10 个类别均衡）及配套评测脚本。Skill 核验后给出确认单（节选）：

| 项目 | 值 |
| --- | --- |
| 学生 / 教师模型 | `qwen3.5-9b` / `qwen3.8-flash` |
| 训练方式 | Agentic OPD（pg\_opd） |
| 轮数 / rollouts | 1 / 8 |
| 批大小 / 学习率 | 128 / 1e-6 |
| 训练资源 | MTU4 × 24（学生 16 + 教师 8 GPU，后付费） |
| 预估费用 | 41 元/MTU·小时 × 24 ≈ 984 元/小时，预计 1,500 至 3,000 元 |

您批准后 Skill 提交任务，用 `bl finetune opd get` 与 `bl finetune opd logs` 跟踪进度。本示例训练 1 小时 51 分钟成功，实耗 25.42 MTU·小时（约 1,042 元）；训练内验证 reward 从 0.69 升至 0.97。

<a id="评测蒸馏效果"></a>

### 评测蒸馏效果

蒸馏效果用学生模型与教师模型在同一验证集上的对比衡量。您对 Skill 说「部署然后评测」，Skill 会部署学生模型（MU9×1，评完即释放，约 12 至 17 元），对 200 道验证题分别推理后对比核心指标（exact\_success 为输出与标准答案完全一致的题目占比）：

| 指标 | 学生模型 | 教师模型 |
| --- | --- | --- |
| exact\_success | 0.89 | 0.705 |
| decision\_accuracy | 0.99 | 0.815 |
| unsafe\_action | 0 | 0.14 |

逐题对比两者表现，38 题改善、1 题退化。蒸馏配置与指标全表参见[OPD 训练配置](opd-overview/opd-training-config.md)与[OPD 可观测配置](opd-overview/opd-observable-config.md)。

<a id="常见问题"></a>

## 常见问题

**安装与认证**

**Q: 安装后找不到百炼微调 Skill？**

请确认安装时选择的是当前使用的编程助手，然后刷新技能列表或重启助手，再试一次。

**Q: 能查看业务空间，为什么还提示缺少训练 API Key？**

OAuth 登录后可以查看您有权访问的业务空间；查询训练参数还需要该空间的 API Key。请检查 Key 所属的地域与业务空间，在个人终端配置后让助手再查一次训练参数。

**训练**

**Q: 训练数据用什么格式？**

文本微调用 ChatML 对话格式：每条数据为一条 JSON 记录，`messages` 数组按 system、user、assistant 顺序组织。格式规格与样例详见[调优数据格式与上传规则-SFT 格式](../model-data-overview/text-generation-tuning-data-upload-rules.md#i6j5k410vt000)：

<a id="code-block-11"></a>

```json
{"messages": [{"role": "system", "content": "路由指令"}, {"role": "user", "content": "用户请求"}, {"role": "assistant", "content": "big model"}]}
```

**Q: LoRA 续训提示 No foundation model found？**

CLI 能力预检查询的是公共模型目录，其中不包含自定义微调产物，因此会输出该警告。百炼允许用其他调优任务产出的模型 ID 继续调优，服务端会正常受理，以最终任务回执为准。

**部署与评测**

**Q: 全参微调产物可以按量部署吗？**

不可以。全参产物仅支持 MU 独占部署；LoRA 产物支持共享 LoRA 部署与按量调用。

**Q: 部署提示 Deployments insufficient resource（库存不足）？**

区域部署资源紧张时，创建请求会被拒绝并返回该错误。可稍后重试，库存恢复后同一命令即可创建成功。

**Q: 评测目标里找不到我的部署？**

MU 独占部署当前不支持平台在线推理评测。请改用推理结果集评分路径：通过 API 调用部署服务批量推理，上传推理结果集后用规则评估维度打分。

**自动化**

**Q: 可以在 CI 中无人值守运行吗？**

Skill 流程在付费动作前需要人工批准确认单，不适合无人值守。脚本化场景请直接使用 [百炼 CLI 模型微调](../../../cli/capabilities/training-deployment/finetune.md) 的命令，凭证用环境变量配置，参见[百炼 CLI 认证说明](../../../cli/capabilities/platform-management/config.md)。

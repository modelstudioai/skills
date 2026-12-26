---
source_url: https://help.aliyun.com/zh/model-studio/evaluation-dimension-rule
---

# 规则评估

规则评估维度使用算法直接计算评分，无需裁判模型，支持字符串匹配与文本相似度两种方式，是成本最低的评测方式。

<a id="规则评估概述"></a>

<a id="h2-rule-overview"></a>

## 规则评估概述

规则评估通过 Python 代码实现的匹配规则或相似度算法直接计算评分，无需裁判模型，不产生评分费用，是成本最低、速度最快的评测方式：

-   **规则评估-字符串匹配**：程序化判定模型输出与参考文本的精确匹配关系（相等/不相等/包含），适合有确定性标准答案的场景，如 Function Calling、NL2SQL。
-   **规则评估-文本相似度**：使用算法计算模型输出与参考文本的相似度（BLEU/ROUGE/余弦等），适合开放式回答的相似度量化，如翻译、摘要、改写。

与其他维度类型的对比与选择建议请参见[评测维度](evaluation-metrics-e2db7de73abf0cc7.md)。

<a id="创建规则评估维度"></a>

<a id="h2-rule-create"></a>

## 创建规则评估维度

控制台入口与公共字段（维度名称、描述、类型）的填写参见[创建评测维度](evaluation-metrics-e2db7de73abf0cc7.md#h2-sec-create)。公共字段填写后，规则评估通过**代码配置**定义评分规则，按以下步骤完成配置：

1.  选择**评分器模板**（可选）：单击**选择预置模版**选用平台预置的算法模板（如 BLEU、ROUGE、余弦相似度等，模板内置对应 Python 实现），或直接在代码编辑器中基于默认模板修改。
2.  编写**代码配置**（Python）：实现评分函数，从评测数据中读取参考答案与模型输出并计算评分。函数签名、可用变量与返回值约定参见[代码配置接口](#h2-rule-code)。
3.  设置**评分范围**与**通过阈值**：评分达到阈值及以上判定为 Pass。取值约束以控制台为准（相似度类算法的得分通常落在 0~1 区间）。
4.  在试运行区使用**样例数据**验证评分效果（样例数据支持手动编辑，也可单击**从评测集选择样本**引用，操作与大模型评估一致，参见[大模型评估](evaluation-dimension-llm-0e79ce833f170957.md#h3-llm-run)）。验证通过后单击**确认**，维度即创建并发布（版本机制参见[维度版本管理](evaluation-metrics-e2db7de73abf0cc7.md#h3-mg-version)）。

<a id="代码配置接口"></a>

<a id="h2-rule-code"></a>

## 代码配置接口

平台对每条待评测数据调用一次评分函数，函数从入参中读取该条数据的可用内容并返回评分。最小可运行示例：

<a id="code-block"></a>

```python
from typing import Any, Dict

def evaluate(params: Dict[str, Any]) -> Dict[str, Any]:
    inputs = dict(params or {})
    prompt: str = inputs.get("prompt", "")          # 评测输入
    completion: str = inputs.get("completion", "")  # 参考回复
    output: Any = inputs.get("output", "")          # 被评测模型的实际输出
    extra: Dict[str, Any] = inputs.get("extra", {}) # 用户自定义字段

    # TODO: 按业务逻辑计算评分，如比较 output 与 completion
    score: float = 0.0
    return {"score": score}
```

入参中的平台内置变量（无需配置，按数据格式自动映射）：

-   **prompt**（str）：评测输入。prompt&completion 数据直接使用原始 prompt；ChatML 数据在运行时映射为最后一条 user 消息的 content，不会改变原始评测数据。
-   **completion**（str）：参考回复。prompt&completion 数据直接使用原始 completion；ChatML 数据在运行时映射为最后一条 assistant 消息的 content，不存在时为空字符串。
-   **output**（Any）：被评测模型本次推理的实际输出，通常为字符串。
-   **messages**（List\[Dict\[str, Any\]\]）：ChatML 原始消息数组，每个元素通常包含 role 与 content。
-   **extra**（Dict\[str, Any\]）：ChatML 样本顶层的 extra 自定义字段，是用户自定义字段的唯一入口（例如 **inputs.get("extra", {}).get("risk\_level")**）；prompt&completion 数据不支持 extra，不存在时为空对象。

返回值约定：

-   **score**（int/float，必填）：本条数据的量化得分，须处于评分范围内。
-   **reason**（str，选填）：评分说明。
-   **metrics**（Dict\[str, float\]，选填）：细分数值指标。

运行环境与依赖：

-   Python 3.10；支持 Python 标准库（re、json、math、collections、datetime 等）。
-   平台指定的第三方库：numpy、sacrebleu、rouge-score、python-Levenshtein、scikit-learn、loguru、pandas、json\_repair、pydantic、tenacity、math-verify、tqdm、fire、jieba。导入上述范围外的第三方库可能导致执行失败。
-   执行环境不能访问公网，请勿在评分代码中发起网络请求或依赖外部在线资源。

<a id="规则评估预置模板"></a>

<a id="h2-rule-preset"></a>

## 规则评估预置模板

规则评估提供 28 个预置模板，按标签分为文本相似度（14 个）与文本匹配（14 个）两类，在预置模板库中按标签筛选后单击**使用模板创建**套用，列表从系统配置动态获取。

文本相似度预置模板（14 个）：

-   **ROUGE-1/2/3/4/5 算法**：基于 1~5 gram（n 词组）重叠度计算相似度。
-   **ROUGE-L 算法**：基于最长公共子序列（LCS），常用于文本摘要评估。
-   **BLEU 算法**：基于 n-gram 精度与简短惩罚，常用于机器翻译评估。
-   **Sentence BLEU 算法**：句子级 BLEU，针对单句评估优化。
-   **GLEU 算法**：BLEU 改进版本，句子级评估更稳定。
-   **余弦算法**：基于 TF-IDF 向量化计算余弦相似度。
-   **Jaccard 算法**：基于词集合的交集与并集比值。
-   **F1 算法**：词元级精确率与召回率，支持中英文混合文本。
-   **Levenshtein 算法**：基于 Levenshtein 距离，适用于拼写纠错和近似字符串匹配。
-   **编辑距离算法**：编辑距离归一化后返回相似度分数。

文本匹配预置模板（14 个）：

-   **精确匹配**：待评估文本与参考文本完全相同。
-   **子串匹配**：待评估文本包含参考文本作为子串。
-   **前缀匹配**/**后缀匹配**：待评估文本以参考文本开头/结尾。
-   **包含全部子串**/**包含任意子串**：待评估文本包含所有/任一指定子串。
-   **正则匹配**：按正则表达式模式匹配。
-   **词重叠率**/**字符重叠率**：词级别/字符级别重叠率。
-   **数值准确性**：检查回复中的数值是否在容差范围内准确。
-   **JSON 格式校验**/**JSON 内容匹配度**：验证 JSON 格式合法性/深度对比 JSON 键值内容。
-   **推理格式校验**/**推理工具格式校验**：验证推理过程与工具调用 JSON 的格式合规性。

其中**包含全部子串**、**包含任意子串**、**正则匹配**三个模板以评测数据的 **extra** 自定义字段（见[评测集格式](../model-user-guide/model-training/model-data-overview/text-generation-tuning-data-upload-rules.md#sec-eval-set)）作为评估入参。

<a id="相似度算法选择"></a>

<a id="h2-rule-algo"></a>

## 相似度算法选择

根据评测任务类型选择合适的相似度算法：

-   翻译任务：BLEU（衡量 n-gram 精确匹配）。
-   摘要任务：ROUGE-L（衡量最长公共子序列）。
-   语义相关性：余弦相似度（衡量语义向量距离）。
-   分类任务：Accuracy（衡量精确匹配率）。
-   OCR 和语音识别：模糊匹配（Fuzzy Match）。

<a id="常见问题"></a>

<a id="h2-rule-faq"></a>

## 常见问题

<a id="accordion-问题-规则评估维度的评分不准确"></a>

问题：规则评估维度的评分不准确。

规则评估按字面或算法比对，无法理解语义等价表述。如果模型输出与参考答案语义一致但表述不同导致误判，建议改用文本相似度算法容纳表述差异，或使用[大模型评估](evaluation-dimension-llm-0e79ce833f170957.md)由裁判模型进行语义层面的评判。

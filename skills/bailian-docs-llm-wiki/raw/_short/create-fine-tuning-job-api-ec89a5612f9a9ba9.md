---
source_url: https://help.aliyun.com/zh/model-studio/create-fine-tuning-job-api
---

# 文本生成-创建调优任务

创建一个文本生成的模型微调训练任务，或从已有任务的 Checkpoint 继续训练。数据集支持通过API上传数据集或OSS挂载。

<a id="适用范围"></a>

<a id="txt-prereq-title"></a>

## 适用范围

-   **适用地域**：创建微调任务支持**华北2（北京）与新加坡地域**，从 Checkpoint 继续训练仅支持**华北2（北京）**。必须使用对应地域的[API Key](https://bailian.console.aliyun.com/model/settings/api-key)。新加坡地域支持的微调模型范围请参见[模型调优简介](../model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)。
-   **开通账号权限**：若使用[阿里云子账号](../model-user-guide/security-and-compliance/permission-management-overview.md)（[RAM用户](https://help.aliyun.com/zh/ram/user-guide/overview-of-ram-users)），需要为子账号授予模型调用、训练和部署[权限](../model-user-guide/security-and-compliance/permission-management-overview.md#3572aec7e24te)。
-   **配置环境变量**：已成功[获取 API Key](../model-api-reference/preparations/get-api-key.md)，并[配置到环境变量](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)。
-   **准备工作**：已阅读[千问模型调优](../model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model.md)，了解支持微调的模型、微调步骤、数据格式以及计费说明。
-   **RL/OPD 训练**：本接口适用于 SFT/CPT/DPO 微调。强化学习（RL）与 OPD 蒸馏训练通过 DashScope SDK/CLI 提交（`dashscope rl jobs create` 或 `AgenticRL().run()`），非 REST API，详见 [强化学习训练配置](../model-user-guide/model-training/fine-tuning/rl-overview/rl-training-config-monitoring.md) 与 [OPD 蒸馏训练配置](../model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md)。

<a id="创建微调任务"></a>

<a id="2a2f41392afai"></a>

## 创建微调任务

创建微调（SFT / DPO / CPT）训练任务。请求头需携带 `Content-Type: application/json` 与 API Key 鉴权（`Authorization: Bearer sk-xxxx`）。

<a id="地址"></a>

<a id="txt-crt-h3-addr"></a>

### 地址

<a id="code-block"></a>

```http
POST https://dashscope.aliyuncs.com/api/v1/fine-tunes
```

新加坡地域请将域名替换为 `dashscope-intl.aliyuncs.com`。

<a id="请求示例"></a>

<a id="txt-crt-h3-req"></a>

### 请求示例

使用 file\_id 数据集：

<a id="code-block-2"></a>

```bash
curl --location --request POST "https://dashscope.aliyuncs.com/api/v1/fine-tunes" \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model":"qwen3-14b",
    "training_datasets":[
        {
            "data_source_type":"file_id",
            "file_id":"<替换为训练数据集的文件id>"
        }
    ],
    "validation_datasets":[
        {
            "data_source_type":"file_id",
            "file_id":"<替换为验证数据集的文件id>"
        }
    ],
    "hyper_parameters":{
        "n_epochs":1,
        "learning_rate":"1.6e-5",
        "batch_size":32,
        "max_length":8192,
        "split":0.8
    },
    "training_type":"sft",
    "finetuned_output_suffix":"suffix"
}'
```

使用 OSS 挂载数据集：

<a id="code-block-3"></a>

```bash
curl --location --request POST "https://dashscope.aliyuncs.com/api/v1/fine-tunes" \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model":"qwen3-14b",
    "training_datasets":[
        {
            "data_source_type":"oss_mount",
            "mount_storage":{
                "region":"cn-wulanchabu",
                "bucket":"example_bucket",
                "file_path":"dataset/data.jsonl"
            }
        }
    ],
    "validation_datasets":[
        {
            "data_source_type":"oss_mount",
            "mount_storage":{
                "region":"cn-wulanchabu",
                "bucket":"example_bucket",
                "file_path":"dataset/val.jsonl"
            }
        }
    ],
    "hyper_parameters":{
        "n_epochs":1,
        "learning_rate":"1.6e-5",
        "batch_size":32,
        "max_length":8192,
        "split":0.8
    },
    "training_type":"sft",
    "finetuned_output_suffix":"suffix"
}'
```

使用 dashscope CLI：

<a id="code-block-4"></a>

```bash
export DASHSCOPE_API_KEY="your-api-key"
# 将 {WorkspaceId} 替换为业务空间ID，cn-beijing 替换为对应地域（新加坡: ap-southeast-1, 美东: us-east-1）
export DASHSCOPE_HTTP_BASE_URL="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1"
# 列出微调任务
dashscope ft list

# 创建微调任务
dashscope ft create -t <file-id> -m qwen3-4b-instruct-2507 -e 1 -b 8
```

> Windows CMD 请将`$DASHSCOPE_API_KEY`替换为`%DASHSCOPE_API_KEY%`，PowerShell请替换为 `$env:DASHSCOPE_API_KEY`

> **重要**
>
> SDK Expert 交互式助手可按自然语言完成同样的开发与排障，见
>
> [DashScope SDK Expert](../model-api-reference/preparations/dashscope-sdk-expert.md)。

<a id="请求参数"></a>

<a id="txt-crt-h3-params"></a>

### 请求参数

| 参数 | 类型 | 传参方式 | 必选 | 说明 |
| --- | --- | --- | --- | --- |
| model | String | body | 是 | 用于调优的[基础模型ID](../model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md)或其他调优任务产出的模型ID（对已经调优了的模型进行再次调优）。 |
| training\_type | String | body | 否 | 调优方法，可选值：`cpt` / `sft` / `efficient_sft` / `dpo_full` / `dpo_lora`。 |
| hyper\_parameters | Object | body | 否 | 超参数设置。不同模型支持的参数集合及其默认值不同，可通过[查询超参数定义](#txt-hp-params-h2)接口按模型与训练方式（含训练模态）查询实际值。其中 `n_epochs`、`batch_size`、`max_length` 影响调优费用，必须填写。 |
| hyper\_parameters.n\_epochs | Int | body | 是 | 训练循环次数。模型遍历训练数据的次数，请根据实际使用经验调整。数据量 < 10,000 推荐 3~5 次，数据量 > 10,000 推荐 1~2 次。该参数影响[训练计费](../model-user-guide/test-1/model-training-and-deployment-billing.md)，循环次数越多，训练时间越长，费用越高。 |
| hyper\_parameters.batch\_size | Int | body | 是 | 批次大小。一次性送入模型进行训练的数据条数，参数过小会显著延长训练时间。不同模型的默认值不同，可通过[查询超参数定义](#txt-hp-params-h2)接口获取。 |
| hyper\_parameters.max\_length | Int | body | 是 | 序列长度。单条训练数据 token 支持的最大长度。如果单条数据 token 长度超过设定值，调优会直接丢弃该条数据，不进行训练。取值范围因模型与训练方式而异（如 \[500, 16384\]、\[500, 32768\]、\[500, 65536\]、\[500, 131072\]），可通过[查询超参数定义](#txt-hp-params-h2)接口获取实际范围。字符与 token 之间的关系请参考[Token和字符串之间怎么换算](https://help.aliyun.com/zh/model-studio/billing-for-model-studio)。 |
| hyper\_parameters.learning\_rate | Float | body | 否 | 学习率。控制模型修正权重的强度，推荐使用百炼默认值。学习率过高，模型参数会剧烈变化，可能导致模型表现变差；学习率过低，模型表现不会有太大变化。 |
| hyper\_parameters.lr\_scheduler\_type | String | body | 否 | 学习率调整策略。在模型训练中动态调整学习率的策略，推荐 `linear` 或 `inverse_sqrt`。各策略详情请参考[如何选择学习率调整策略](../model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/model-training-on-console.md#a02ce123d5qc1)。 |
| hyper\_parameters.split | Float | body | 否 | 训练集在训练文件中的占比，推荐使用百炼默认值。未设置 `validation_datasets` 时，百炼会自动把训练文件中的 80% 作为训练集、20% 作为验证集；设置了 `validation_datasets` 时该参数无效。 |
| hyper\_parameters.max\_split\_val\_dataset\_sample | Int | body | 否 | 验证集数据最大数量，推荐使用百炼默认值。未设置 `validation_datasets` 时，自动分割的验证集最多 1000 条；设置了 `validation_datasets` 时该参数无效。 |
| hyper\_parameters.eval\_steps | Int | body | 否 | 验证步数。训练阶段针对模型的验证间隔步长，用于阶段性评估模型训练准确率、训练损失，影响 Validation Loss 和 Validation Token Accuracy 的显示频率。 |
| hyper\_parameters.logging\_steps | Int | body | 否 | 日志显示步数。调优日志打印的间隔步数。 |
| hyper\_parameters.warmup\_ratio | Float | body | 否 | 学习率预热比例。学习率在训练开始后由较小值线性递增至设定值，帮助模型更稳定地训练，推荐使用百炼默认值。比例过大效果与过低的学习率相同，比例过小效果与过高的学习率相同。该参数仅对学习率调整策略 `Constant` 无效。 |
| hyper\_parameters.weight\_decay | Float | body | 否 | 权重衰减（L2 正则化强度）。能在一定程度上保持模型的通用能力，数值过大会导致调优效果不明显，推荐使用百炼默认值。 |
| hyper\_parameters.freeze\_vit | Boolean | body | 否 | 是否冻结视觉主干网络。冻结视觉主干网络的参数，使其在训练过程中不更新权重。并非仅适用于视觉理解模型，但仅部分模型（视觉理解模型及部分新一代模型）支持该参数，以[查询超参数定义](#txt-hp-params-h2)接口返回为准。只有 `freeze_vit` 设置为 `true` 时，模型才能进行按[Token 用量](../model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)计费。 |
| hyper\_parameters.lora\_rank | Int | body | 否 | LoRA 秩值。LoRA 训练中低秩矩阵的秩大小，推荐值 8。秩越大调优效果越好，但训练会略慢。仅在 `training_type` 为 `efficient_sft` 或 `dpo_lora` 时生效。当对一个已经高效微调后的模型进行二次高效微调时，`lora_rank`、`lora_alpha`、`lora_dropout` 三个参数必须保持一致。 |
| hyper\_parameters.lora\_alpha | Int | body | 否 | LoRA 缩放系数。控制原模型权重与 LoRA 低秩修正项之间的结合缩放，推荐使用百炼默认值。较大的 Alpha 值会给予 LoRA 修正项更多权重，使模型更依赖微调任务的特定信息；较小的值则更倾向保留原始预训练模型的知识。仅在 `training_type` 为 `efficient_sft` 或 `dpo_lora` 时生效。 |
| hyper\_parameters.lora\_dropout | Float | body | 否 | LoRA 丢弃率。LoRA 训练中低秩矩阵值的丢弃率，推荐使用百炼默认值。使用推荐数值能增强模型通用化能力，数值过大会导致模型微调效果不明显。仅在 `training_type` 为 `efficient_sft` 或 `dpo_lora` 时生效。 |
| hyper\_parameters.beta | Float | body | 否 | DPO 偏好约束强度。beta 值越高，调优后模型与参考模型的偏差越小。默认值 0.1，取值范围 \[0.001, 1.0\]。仅在 `training_type` 为 `dpo_full` 或 `dpo_lora` 时生效，且仅部分模型（如 Qwen3-8B）支持该参数，以[查询超参数定义](#txt-hp-params-h2)接口返回为准。 |
| hyper\_parameters.rpo\_alpha | Float | body | 否 | DPO 训练中 SFT 损失项的权重，总损失 = DPO 损失 + rpo\_alpha × SFT 损失。默认值 1.0，取值范围因模型而异。仅在 `training_type` 为 `dpo_full` 或 `dpo_lora` 时生效，且仅部分模型支持该参数，以[查询超参数定义](#txt-hp-params-h2)接口返回为准。 |
| hyper\_parameters.useQwenMixedStrategy | Boolean | body | 否 | 是否开启混合训练。开启后训练数据将与百炼提供的通用数据集混合，提升训练效果，避免模型能力退化。混合数据计入总训练 Token，按标准计费。默认值 false。仅在 `training_type` 为 `efficient_sft` 或 `sft` 时出现，以[查询超参数定义](#txt-hp-params-h2)接口返回为准。 |
| hyper\_parameters.save\_strategy | String | body | 否 | 快照存储策略。可设置为 `epoch` 或 `steps`。设置为 `steps` 时，可通过 `save_steps` 参数调整保存间隔。生效的训练方式与模型组合以[查询超参数定义](#txt-hp-params-h2)接口返回为准（除 SFT 系外，部分模型在 DPO 与 CPT 下同样支持）。 |
| hyper\_parameters.save\_steps | Int | body | 否 | 存储步数。设置每训练多少步保存一次模型参数快照（Checkpoint），建议设置为 `eval_steps` 的整数倍。仅部分模型支持该参数，以[查询超参数定义](#txt-hp-params-h2)接口返回为准。 |
| hyper\_parameters.save\_total\_limit | Int | body | 否 | 快照存储数量上限。限制最多保存多少个模型参数快照（Checkpoint）用于发布，推荐值 3。生效的训练方式与模型组合以[查询超参数定义](#txt-hp-params-h2)接口返回为准（除 SFT 系外，部分模型在 DPO 与 CPT 下同样支持）。 |
| training\_datasets | Array of Object | body | 是 | 训练集文件列表，元素结构见下方各行。 |
| training\_datasets.data\_source\_type | String | body | 是 | 数据源类型：`oss_mount`（挂载 OSS 文件）或 `file_id`（由文件管理服务 API 上传的文件）。 |
| training\_datasets.mount\_storage | Object | body | 条件必选 | 数据源类型为 `oss_mount` 时必填。OSS 挂载信息，属性见下方三行。 |
| training\_datasets.mount\_storage.region | String | body | 是 | 要挂载的 OSS Bucket 所属地域。默认仅支持乌兰察布（cn-wulanchabu）；如需使用其他地域的 OSS Bucket，请联系商务经理。新加坡地域（国际站）仅支持挂载新加坡地域的 OSS Bucket。 |
| training\_datasets.mount\_storage.bucket | String | body | 是 | 要挂载的 OSS Bucket 名称。 |
| training\_datasets.mount\_storage.file\_path | String | body | 是 | 要挂载的 OSS 文件路径（object key）。对包含多个文件的数据集，使用其 data.jsonl 的文件路径。需要将未经压缩的数据集文件夹整体上传到 OSS，不支持 zip 文件。 |
| training\_datasets.file\_id | String | body | 条件必选 | 数据源类型为 `file_id` 时必填。文件 ID，由[上传文件 API](../model-api-reference/file-management-api/upload-file-api.md) 产生。 |
| validation\_datasets | Array of Object | body | 否 | 验证集文件列表。结构同 `training_datasets`。 |
| job\_name | String | body | 否 | 调优任务名称。 |
| model\_name | String | body | 否 | 调优完成后的模型名称。 |

<a id="响应示例"></a>

<a id="txt-crt-h3-resp"></a>

### 响应示例

<a id="code-block-5"></a>

```json
{
    "request_id": "9654e55a-d74b-4113-aee1-fa19c9384fcc",
    "output": {
        "job_id": "ft-202410291653-1c7f",
        "job_name": "ft-202410291653-1c7f",
        "status": "PENDING",
        "model": "qwen3-14b",
        "base_model": "qwen3-14b",
        "training_file_ids": [],
        "training_datasets": [
            {
                "data_source_type": "file_id",
                "file_id": "976bd01a-f30b-4414-86fd-50c54486e3ef"
            }
        ],
        "validation_file_ids": [],
        "validation_datasets": [],
        "hyper_parameters": {
            "n_epochs": 3,
            "batch_size": 32,
            "max_length": 8192,
            "learning_rate": "1.6e-5",
            "lr_scheduler_type": "linear",
            "split": 0.9
        },
        "training_type": "sft",
        "create_time": "2024-10-29 16:53:53",
        "workspace_id":"llm-v71tlv***",
        "user_identity": "1396993924585947",
        "modifier": "1396993924585947",
        "creator": "1396993924585947",
        "group": "llm"
    }
}
```

调用失败时返回错误响应：

<a id="code-block-6"></a>

```json
{
    "code": "InvalidParameter",
    "request_id": "BE213CDD-8A5C-59EE-9A67-055EAB0CB59B",
    "message": "Missing training files"
}
```

<a id="响应参数"></a>

<a id="txt-crt-h3-resp-params"></a>

### 响应参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| request\_id | String | 本次请求的ID。 |
| output | Object | 任务详情，属性见下方各行。 |
| output.job\_id | String | 模型微调任务唯一标识，用于查询任务详情、日志、取消或删除任务。生成规则：`ft-{yyyyMMddHHmm}-{4位uuid}`。 |
| output.job\_name | String | 模型微调任务名称。 |
| output.status | String | 微调训练任务的状态：`PENDING` 训练待开始；`QUEUING` 训练正在排队（同一时间只能运行一个微调任务）；`RUNNING` 训练正在进行中；`SUCCEEDED` 训练成功；`FAILED` 训练失败；`CANCELED` 训练已取消；`CANCELING` 训练正在取消中。 |
| output.finetuned\_output | String | 微调后产出的新模型ID。任务状态为 SUCCEEDED 时返回。 |
| output.model | String | 使用的基准模型。 |
| output.base\_model | String | 使用的基准模型。 |
| output.training\_file\_ids | Array | 兼容旧版字段，新任务始终返回空数组，请使用 `training_datasets`。 |
| output.training\_datasets | Array of Object | 训练数据集列表，元素结构同请求参数 `training_datasets`。 |
| output.validation\_file\_ids | Array | 兼容旧版字段，新任务始终返回空数组，请使用 `validation_datasets`。 |
| output.validation\_datasets | Array of Object | 验证数据集列表。若未指定验证集，为空数组。 |
| output.hyper\_parameters | Object | 实际使用的超参数。 |
| output.training\_type | String | 模型微调的训练方式。 |
| output.create\_time | String | 任务创建时间。 |
| output.end\_time | String | 任务结束时间。任务状态为 SUCCEEDED、FAILED 或 CANCELED 时返回。 |
| output.usage | Integer | 微调任务消耗的 Token 数。扣费计算公式请参考[计费说明](https://help.aliyun.com/zh/model-studio/billing-for-model-studio)。任务状态为 SUCCEEDED 或 CANCELED 时返回。 |
| output.workspace\_id | String | 调优任务所属的业务空间ID。 |
| output.user\_identity | String | 用户标识，阿里云账号ID。 |
| output.creator | String | 创建人的阿里云账号ID。 |
| output.modifier | String | 修改人的阿里云账号ID。 |
| output.group | String | 模型微调任务分组。 |
| code | String | 错误码。调用失败时返回。请参见下方错误码表。 |
| message | String | 错误详情描述。调用失败时返回。 |

<a id="从-checkpoint-继续训练"></a>

<a id="txt-resume-checkpoint-h2"></a>

## 从 Checkpoint 继续训练

适用于 SFT（全参、高效）、CPT（全参）和 DPO（全参、高效），从原任务的指定 Checkpoint 创建新任务。新任务沿用原训练配置，暂不支持修改超参。

<a id="地址-2"></a>

<a id="txt-resume-h3-addr"></a>

### 地址

完整请求前缀为 `https://dashscope.aliyuncs.com`。

<a id="code-block-7"></a>

```http
POST /api/v1/fine-tunes/{jobId}/resume/{checkpoint}
```

<a id="请求示例-2"></a>

<a id="txt-resume-h3-req"></a>

### 请求示例

将 `{jobId}` 替换为原任务 ID，将 `{checkpoint}` 替换为[列举 Checkpoint](../model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md#51ryvkmpq074r)返回项中的 `checkpoint` 短名称，不使用 `checkpoint_id` 或 `full_name`。

<a id="code-block-8"></a>

```bash
curl --location --request POST \
"https://dashscope.aliyuncs.com/api/v1/fine-tunes/"\
"{jobId}/resume/{checkpoint}" \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model_name":"my-resumed-model"
}'
```

<a id="请求参数-2"></a>

<a id="txt-resume-h3-params"></a>

### 请求参数

| 参数 | 类型 | 传参方式 | 必选 | 说明 |
| --- | --- | --- | --- | --- |
| jobId | String | path | 是 | 原调优任务 ID。 |
| checkpoint | String | path | 是 | 续训起点的 Checkpoint 短名称，通过[列举 Checkpoint](../model-api-reference/model-production/fine-tuning-jobs-api/list-checkpoints-api.md#51ryvkmpq074r)获取。 |
| model\_name | String | body | 是 | 续训产物的名称。 |

<a id="响应示例-2"></a>

<a id="txt-resume-h3-resp"></a>

### 响应示例

<a id="code-block-9"></a>

```json
{
    "request_id": "xx",
    "output": {
        "job_id": "ft-2026xxxxxxxx-xxxx",
        "job_name": "my-resumed-model",
        "status": "PENDING",
        "model": "qwen3.5-9b",
        "base_model": "qwen3.5-9b",
        "training_type": "sft",
        "model_name": "my-resumed-model"
    }
}
```

原任务不存在时返回：

<a id="code-block-10"></a>

```json
{
    "code": "NotFound",
    "request_id": "xx",
    "message": "job ft-xxx not found."
}
```

<a id="响应参数-2"></a>

<a id="txt-resume-h3-resp-params"></a>

### 响应参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| request\_id | String | 本次请求的 ID。 |
| output | Object | 续训任务详情。 |
| output.job\_id | String | 新续训任务的唯一标识，用于[查询任务详情](../model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md#faa99e295ckyg)和[日志](../model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md#e76df8eaa2vbs)。 |
| output.job\_name | String | 新续训任务的名称。 |
| output.status | String | 新任务状态，创建后通常为 `PENDING`。 |
| output.finetuned\_output | String | 续训产出的新模型 ID，用于部署，不同于请求中的 `model_name` 名称。任务状态为 `SUCCEEDED` 时返回。 |
| output.model | String | 原任务使用的模型。 |
| output.base\_model | String | 原任务使用的基础模型。 |
| output.training\_type | String | 原任务的训练方式。 |
| output.model\_name | String | 请求中指定的续训产物名称。 |

调用失败时返回 `code`、`message` 和 `request_id`，请参见[错误码](#txt-err-h2)。完整操作流程见[使用 API 或命令行进行模型调优-从 Checkpoint 继续训练](../model-user-guide/model-training/fine-tuning/fine-tune-text-generation-model/fine-tuning-api-guide.md#resume-training-from-checkpoint)。

<a id="查询超参数定义"></a>

<a id="txt-hp-params-h2"></a>

## 查询超参数定义

查询指定模型在指定训练方式（及训练模态）下支持的超参数集合（含默认值、取值范围、枚举值），用于在创建微调任务前确认 `hyper_parameters` 的可用参数与实际默认值。调用时需在请求头中携带 API Key 鉴权，格式为 `Authorization: Bearer sk-xxxx`。

<a id="地址-3"></a>

<a id="txt-hp-params-addr"></a>

### 地址

<a id="code-block-11"></a>

```http
GET https://dashscope.aliyuncs.com/api/v1/fine-tunes/fine-tunes-params
```

新加坡地域请将域名替换为 `dashscope-intl.aliyuncs.com`。

<a id="请求示例-3"></a>

<a id="txt-hp-params-req"></a>

### 请求示例

示例（以 qwen2.5-7b-instruct + SFT 为例）：

<a id="code-block-12"></a>

```bash
curl -G 'https://dashscope.aliyuncs.com/api/v1/fine-tunes/fine-tunes-params' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY' \
  --data-urlencode 'input_model=qwen2.5-7b-instruct' \
  --data-urlencode 'training_type=sft' \
  --data-urlencode 'param_type=hyper'
```

查询双态模型在视觉模态加思考模式下的参数集合（以 Qwen3.7-Plus + SFT 为例）：

<a id="code-block-13"></a>

```bash
curl -G 'https://dashscope.aliyuncs.com/api/v1/fine-tunes/fine-tunes-params' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY' \
  --data-urlencode 'input_model=qwen3.7-plus-2026-05-26' \
  --data-urlencode 'training_type=sft' \
  --data-urlencode 'hyper_parameters={"modality":"vision","reasoning_mode":"thinking"}'
```

通过百炼 CLI 查询（与以上 REST 调用等价）：

<a id="code-block-14"></a>

```bash
bl finetune params --base-model qwen2.5-7b-instruct --training-type sft
```

CLI 的 `--training-type` 取值为 `sft` / `sft-lora` / `dpo` / `dpo-lora` / `cpt`（自动映射服务端的 `efficient_sft`、`dpo_full` 等取值）；双态模型可加 `--modality` 与 `--reasoning-mode`。

> Windows CMD 请将`$DASHSCOPE_API_KEY`替换为`%DASHSCOPE_API_KEY%`，PowerShell请替换为 `$env:DASHSCOPE_API_KEY`

> 调用失败时返回 `code`（错误码）、`message`（错误详情）和 `request_id`，错误码请参见本文档[错误码](#txt-err-h2)。注意：缺少必选参数 `input_model` 或 `training_type` 时，本接口返回 `500 InternalError` 而非 `400 InvalidParameter`，请先检查查询参数是否完整。

<a id="请求参数-3"></a>

<a id="txt-hp-params-query"></a>

### 请求参数

| 参数 | 类型 | 传参方式 | 必选 | 说明 |
| --- | --- | --- | --- | --- |
| input\_model | String | query | 是 | 用于调优的基础模型 ID，同创建微调任务的 `model` 参数。 |
| training\_type | String | query | 是 | 训练方式。微调类取值同创建微调任务接口：`cpt` / `sft` / `efficient_sft` / `dpo_full` / `dpo_lora`；查询强化学习超参传 `reinforcement`，查询 OPD 蒸馏超参传 `pg_opd`（全参）或 `pg_opd_lora`（高效训练）。注意 `reinforcement`、`pg_opd` 与 `pg_opd_lora` 仅用于本查询接口，创建微调任务接口不支持这三种训练方式——强化学习请使用 DashScope SDK 的 `AgenticRL` 提交（见[强化学习训练概述](../model-user-guide/model-training/fine-tuning/rl-overview/rl-training-overview.md)），OPD 蒸馏请在 `AgenticRL.run()` 中传入 `teacher_model` 触发、训练方式经 YAML `training.type` 指定（见[OPD 训练配置](../model-user-guide/model-training/fine-tuning/opd-overview/opd-training-config.md)）。模型不支持所选训练方式时返回空列表。 |
| param\_type | String | query | 否 | 参数类别。默认 `hyper` 返回超参定义；`resource` 返回训练资源参数（微调与强化学习模型返回与 hyper 一致或为空；OPD 需配合 `mtu_spec_code` 参数，返回独立的资源参数列表）。 |
| hyper\_parameters | Object | query | 否 | 训练选项，JSON 格式，用于支持动态训练选项的模型（如 Qwen3.7-Plus）：`{"modality": "text或vision", "reasoning_mode": "instruct或thinking"}`。不同组合返回的参数集合不同（如视觉模态下会额外包含 freeze 系参数）；不支持动态训练选项的模型会忽略该参数。 |
| mtu\_spec\_code | String | query | 否 | MTU 规格编码（如 MTU4）。`param_type=resource` 时需同时传入，否则返回空列表：OPD 使用 MTU4，强化学习使用 MTU1 或 MTU2。 |

<a id="响应示例-3"></a>

<a id="txt-hp-params-resp"></a>

### 响应示例

<a id="code-block-15"></a>

```json
{
  "request_id": "08fecabc-c53f-957c-a66c-c0131f4b6ada",
  "output": {
    "hyper_params": [
      {
        "name": "batch_size",
        "recommend_value": "16",
        "defaultValue": "16",
        "type": "number",
        "data_range": ["8", "1024"],
        "support_values": [],
        "is_advanced_parameter": false,
        "editable": true,
        "group": "hyper",
        "display_name": "批次大小",
        "description": "批次大小，代表模型训练过程中……"
      }
    ],
    "resume_from_checkpoint": false
  }
}
```

<a id="响应参数-3"></a>

<a id="txt-hp-params-resp-params"></a>

### 响应参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| request\_id | String | 请求 ID。 |
| output | Object | 查询结果。 |
| output.hyper\_params | Array of Object | 超参数数组，每个元素的各字段见下方各行。 |
| hyper\_params.name | String | 超参名，提交任务时 `hyper_parameters` 中的 key。 |
| hyper\_params.recommend\_value | String | 推荐值，未显式传参时使用。 |
| hyper\_params.defaultValue | String | 默认值，未显式传参时使用。 |
| hyper\_params.data\_range | Array | 数值型参数的取值区间，区间端点的开闭由 left\_range 与 right\_range 决定（部分参数如 warmup\_ratio 为开区间，不含端点）。 |
| hyper\_params.left\_range | String | 区间左端点开闭：`include`（含端点）/ `exclude`（不含端点）。 |
| hyper\_params.right\_range | String | 区间右端点开闭：`include`（含端点）/ `exclude`（不含端点）。 |
| hyper\_params.step | String | 数值型参数的取值步长（如 batch\_size 步长为 8）。 |
| hyper\_params.support\_values | Array | 枚举型参数的可选值列表。 |
| hyper\_params.type | String | 参数类型：`number` / `select` / `input` / `intInputNumber` / `floatInputNumber`。 |
| hyper\_params.is\_advanced\_parameter | Boolean | 是否高级参数。 |
| hyper\_params.visibility | String | 参数可见性标记（服务端控制字段，取值以实际返回为准）。 |
| hyper\_params.advancedParameter | Boolean | is\_advanced\_parameter 的同义字段，取值与之一致（以 is\_advanced\_parameter 为准）。 |
| hyper\_params.editable | Boolean | 是否可编辑。 |
| hyper\_params.group | String | 参数类别，当前为 `hyper`。 |
| hyper\_params.display\_name | String | 参数展示名。 |
| hyper\_params.description | String | 参数说明。 |
| output.resume\_from\_checkpoint | Boolean | 是否为续训任务标记。 |

<a id="错误码"></a>

<a id="txt-err-h2"></a>

## 错误码

如果调用失败并返回报错信息，请参见下表进行排查。

| HTTP 状态码 | 错误码 | 解决方案 |
| --- | --- | --- |
| 400 | InvalidParameter | 参数错误，缺少参数或者参数格式问题等。根据错误信息修正您的参数。 |
| 400 | UnsupportedOperation | 当资源处于特定状态时，无法对其进行操作。待要操作的资源到达可操作状态时再进行操作。 |
| 404 | NotFound | 要查询/操作的资源不存在。检查资源ID是否错误。 |
| 409 | Conflict | 已存在同名部署实例，需要指定后缀进行区分。 |
| 429 | Throttling | 资源的创建触发平台限制。删除不再使用的模型。如您确实需要提高调优任务的并发量或保留更多调优成功的模型，请联系商务经理。 |
| 500 | InternalError | 内部错误。记录 request\_id，通过工单联系阿里云工程师进行排查。 |

<a id="下一步"></a>

<a id="txt-ft-next-h2"></a>

## 下一步

调优为异步操作，调用本接口后可通过[查询和管理调优任务](../model-api-reference/model-production/fine-tuning-jobs-api/get-fine-tuning-job-api.md)接口查询调优任务状态。

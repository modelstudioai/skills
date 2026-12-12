---
source_url: https://help.aliyun.com/zh/model-studio/wan-image-generation-finetune-guide
---

# 微调图像生成模型

当使用万相进行 图像生成 时，若通过 Prompt 优化 仍无法满足对 特定风格、IP形象或画面效果 的定制需求，请使用 模型微调 。

<a id="适用范围"></a>

<a id="94d7cc4ed97v4"></a>

## 适用范围

-   **支持微调的地域**：请使用所选地域的[API Key](https://bailian.console.aliyun.com/model/settings/api-key)。
    
    -   `qwen-image-2.0`、`qwen-image-2.0-pro`：华北2（北京）、新加坡。
    -   `qwen-image-2.1-turbo`、`qwen-image-2.1-pro`：华北2（北京）。
    -   `wan2.7-image`、`wan2.7-image-pro`：华北2（北京）。
-   **API 基础地址**：华北2（北京）（`https://dashscope.aliyuncs.com`）、新加坡（`https://dashscope-intl.aliyuncs.com`）。本文示例使用华北2（北京）地域的地址。在另一地域微调千问模型时，请改用对应地域的基础地址。如果该地域不支持部署 API，请在该地域的百炼控制台部署模型。
    
-   **开通账号权限**：若使用[阿里云子账号](../../security-and-compliance/permission-management-overview.md)（[RAM用户](https://help.aliyun.com/zh/ram/user-guide/overview-of-ram-users)），需要为子账号授予模型调用、训练和部署[权限](../../security-and-compliance/permission-management-overview.md#3572aec7e24te)。
    
-   **支持微调的方式**：SFT-LoRA高效微调。
    
-   **支持微调的模型**：
    
    -   万相图像生成（文生图/图生图）：wan2.7-image-pro、wan2.7-image。
    -   千问图像生成（文生图/图生图）：`qwen-image-2.0`、`qwen-image-2.0-pro`、`qwen-image-2.1-turbo`、`qwen-image-2.1-pro`。

> **说明**
>
> 万相与千问的微调流程、数据集格式完全一致，仅**超参数**和**训练计费公式**不同：万相按训练步数（`max_steps`）控制训练过程，千问按训练轮数（`n_epochs`）控制。两类模型均支持文生图、图生图（含多图生图）训练任务。本文示例默认以万相模型演示，千问的差异点已在对应章节中标注。

<a id="如何微调模型"></a>

<a id="abd661f456mje"></a>

## 如何微调模型

<a id="sec-tabs"></a>

<a id="文生图"></a>

<a id="文生图-h4"></a>

#### 文生图

**微调目标：训练一个人物LoRA模型**。

预期效果：输入一段提示词，模型自动生成特定人物在符合提示词场景下的描述。

<table><tbody><tr><td><strong>输入提示词</strong><p>人物在拥挤的早高峰地铁车厢内，抓着扶手，背景是模糊的乘客和车窗外的隧道灯光，身穿普通的上班族白衬衫和黑色西裤，人物站立面向镜头，半身照，写实抓拍感。</p></td><td><strong>输出图像（微调前-文生图）</strong><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/9433450871/p1075807.png" alt="7217b6ac-789d-43c3-aaa5-22647532de52_0"><blockquote><p>无参考图无法生成特定人物形象。</p></blockquote></td><td><strong>输出图像（微调后）</strong><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/9433450871/p1075796.png" alt="1_24"><blockquote><p>微调后的模型能稳定复现训练集中的特定人物形象。</p></blockquote></td></tr></tbody></table>

<a id="图生图"></a>

<a id="图生图-h4"></a>

#### 图生图

**微调目标：训练一个"末日废土红黑机甲+骨架姿势"LoRA模型**。

预期效果：输入一张人物图像，一张骨架图像，无需提示词，模型自动生成人物“**末日废土红黑机甲**”风格的图像。

<table><tbody><tr><td><strong>输入图像</strong><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/6448182871/p1084644.webp" alt="29_0-combine"></td><td><strong>输出图像（微调前）</strong><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/6448182871/p1084667.png" alt="image"><blockquote><p>无法通过提示词每次生成固定风格的“末日废土红黑机甲”特效。</p></blockquote></td><td><strong>输出图像（微调后）</strong><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/6448182871/p1084647.jpg" alt="29_1"><blockquote><p>微调后的模型无需提示词即能复现训练集中的特定“末日废土红黑机甲”特效。</p></blockquote></td></tr></tbody></table>

运行下述代码前，请[开通百炼服务](../../../model-api-reference/preparations/get-api-key.md)，并[配置API Key](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)。

<a id="步骤1-上传数据集"></a>

<a id="daf4853e56bez"></a>

### 步骤1：上传数据集

将本地的数据集（.zip 格式）上传到阿里云百炼平台，并获取文件 ID (`file_id`)。

训练集样例数据：格式请参见[训练集](wan-image-generation-finetune-guide.md#d2dc0825ca6fv)。

-   图像生成-文生图：[wan-image-t2i-training-dataset.zip](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260601/iszvtr/wan-image-t2i-training.zip)
-   图像生成-图生图：[wan-image-i2i-training-dataset.zip](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260630/iqjtin/wan-image-i2i-training-dataset.zip)

**请求示例**

> 本示例使用文生图，仅上传训练集，系统将自动从训练集中划分一部分作为验证集。

<a id="code-block"></a>

```bash
curl --location --request POST 'https://dashscope.aliyuncs.com/api/v1/files' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--form 'files=@"./wan-image-t2i-training-dataset.zip"' \
--form 'purpose="fine-tune"' \
--form 'descriptions="a fine-tune training data file for wan"'
```

**响应示例**

请保存 `file_id`，这是上传数据集的唯一标识。

<a id="code-block-2"></a>

```json
{
    "data": {
        "uploaded_files": [
            {
                "name": "wan-image-t2i-training-dataset.zip",
                "file_id": "3bff1ef7-f72d-4285-bb75-xxxxxx"
            }
        ],
        "failed_uploads": []
    },
    "request_id": "1f3f1c5b-7418-4976-aaea-xxxxxx"
}
```

<a id="步骤2-微调模型"></a>

<a id="5f849b40d59jy"></a>

### 步骤2：微调模型

<a id="bc825b6ec11y2"></a>

##### 步骤2.1 创建微调任务

使用步骤1中的文件ID启动训练任务。

**请求示例**

请将`<替换为训练数据集的文件id>`完整替换为上一步获取的`file_id`。完整参数说明与格式约束请参见[超参数](https://help.aliyun.com/zh/model-studio/wan-generation-finetune-api-reference)。

<a id="accordion-超参数"></a>

超参数

<a id="sec-tabs-2"></a>

<a id="万相"></a>

<a id="万相-h4"></a>

#### 万相

| 字段 | 类型 | 必选 | 描述 | 推荐值 |
| --- | --- | --- | --- | --- |
| max\_steps | int | 是 | **训练总步数**。控制训练时长的核心参数。max\_steps 决定训练迭代次数，max\_token\_length 决定每步处理的数据量。建议不少于 500 步以确保模型充分收敛；大数据集可适当增加步数。 | 800 |
| eval\_steps | int | 是 | **验证间隔**。取值需≥0。训练期间每隔多少个 steps 进行一次验证评估，用于阶段性评估模型训练效果。同时保存当前 step 的模型文件。 | 200 |
| learning\_rate | float | 是 | **学习率**。控制模型权重更新的幅度。过高可能导致模型变差，过低则变化不明显。推荐使用默认值。 | 3e-5 |
| generation\_type | string | 是 | **生成模式**。`"t2i"`：文生图模式；`"i2i"`：图生图模式。决定训练数据格式和推理方式。 | t2i |
| max\_pixels | string | 是 | **训练图片的最大分辨率**。例如 "1k"、"2k"（1K 即 1024×1024，2K 即 2048×2048）。设置训练集中图片分辨率的像素总数（宽×高）上限，系统仅对超过该值的图片进行缩放处理，未超限的图片保持原样。建议三个分辨率参数（max\_pixels、max\_token\_length、val\_img\_size）保持一致。 | 文生图："2k"<br>图生图："1k" |
| val\_img\_size | string | 是 | **验证图生成分辨率**。例如 "1k"、"2k"（1K 即 1024×1024，2K 即 2048×2048）。训练过程中验证评估时生成图片的目标分辨率。 | 文生图："2k"<br>图生图："1k" |
| max\_token\_length | string | 是 | **每步训练的最大 Token 长度**。例如 "1k"、"2k"。与 max\_steps 共同控制训练过程：max\_steps 决定迭代次数，max\_token\_length 决定每步处理的数据量。 | 文生图："2k"<br>图生图："1k" |
| gradient\_clip | float | 是 | **梯度裁剪**。对所有可训练参数做全局梯度范数裁剪的阈值，防止梯度爆炸。设为 -1 表示不裁剪。 | 0.5 |
| weight\_decay | float | 是 | **权重衰减**。AdamW 解耦式权重衰减系数，对所有可训练参数生效，用于正则化防止过拟合。 | 0.02 |
| lora\_rank | int | 是 | **LoRA 低秩矩阵的维数**。该值决定了微调参数量的大小。数值越大，模型拟合能力越强，但训练速度会变慢。取值必须为 2n（如 16、32、64）。 | 32 |
| save\_total\_limit | int | 否 | **Checkpoint 保存数量上限**。限制最多保存的模型数量。系统将始终只保存训练生成的最后 N 个 Checkpoint（N 为该参数值）。 | 10 |
| split | float | 否 | **训练集划分比例**。取值范围为 (0, 1)。仅在未指定 `validation_datasets` 时生效。此参数用于从训练集中自动按比例拆分出验证集。例如，0.9 表示 90% 训练集，10% 验证集。 | 0.9 |

<a id="千问"></a>

<a id="千问-h4"></a>

#### 千问

千问图像生成模型按**训练轮数**（`n_epochs`）控制训练过程，不支持万相的 `max_steps`、`eval_steps` 和 `max_token_length` 参数。`qwen-image-2.1-turbo` 沿用 `qwen-image-2.0` 的数据格式、训练参数和默认值，`qwen-image-2.1-pro` 沿用 `qwen-image-2.0-pro` 的对应设置。使用下方请求示例时，将对应示例的 `model` 换成要微调的 2.1 模型 ID 即可。

| 字段 | 类型 | 必选 | 描述 | 推荐值 | 取值范围 |
| --- | --- | --- | --- | --- | --- |
| n\_epochs | int | 是 | **训练轮数**。模型在训练集上完整迭代的次数。轮数越多模型拟合越充分，但过多可能导致过拟合，且训练 Token 消耗与费用同比增加。 | 10 | \[1, 10000\] |
| eval\_epochs | int | 是 | **验证间隔轮数**。训练期间每隔多少轮进行一次验证评估，用于阶段性评估模型训练效果。同时保存当前轮次的模型文件。 | 10 | \[1, 1000\] |
| batch\_size | int | 否 | **批次大小**。每次参数更新使用的样本数。 | 8 | \[1, 2048\] |
| learning\_rate | float | 是 | **学习率**。控制模型权重更新的幅度。过高可能导致模型变差，过低则变化不明显。推荐使用默认值。 | qwen-image-2.0、qwen-image-2.1-turbo：5e-5<br>qwen-image-2.0-pro、qwen-image-2.1-pro：1e-4 | — |
| generation\_type | string | 是 | **生成模式**。`"t2i"`：文生图模式；`"i2i"`：图生图模式。决定训练数据格式和推理方式。 | i2i | \["t2i", "i2i"\] |
| max\_pixels | string | 是 | **训练图片的最大分辨率**。取值为字符串档位："1k" 即 1024×1024，"2k" 即 2048×2048。设置训练集中图片分辨率的像素总数（宽×高）上限，系统仅对超过该值的图片进行缩放处理，未超限的图片保持原样。该参数直接影响训练 Token 消耗与费用，请合理设置。 | 2k | \["1k", "2k"\] |
| val\_img\_size | string | 是 | **验证图生成分辨率**。训练过程中验证评估时生成图片的目标分辨率。取值同 max\_pixels。 | 2k | \["1k", "2k"\] |
| gradient\_clip | float | 是 | **梯度裁剪**。对所有可训练参数做全局梯度范数裁剪的阈值，防止梯度爆炸。 | 0.5 | \[0, 10.0\] |
| weight\_decay | float | 是 | **权重衰减**。AdamW 解耦式权重衰减系数，对所有可训练参数生效，用于正则化防止过拟合。 | 0.02 | \[0, 1.0\] |
| lora\_rank | int | 是 | **LoRA 低秩矩阵的维数**。该值决定了微调参数量的大小。数值越大，模型拟合能力越强，但训练速度会变慢。 | 32 | \[8, 128\] |
| save\_total\_limit | int | 否 | **Checkpoint 保存数量上限**。限制最多保存的模型数量。系统将始终只保存训练生成的最后 N 个 Checkpoint（N 为该参数值）。 | 20 | \[1, 40\] |
| split | float | 否 | **训练集划分比例**。仅在未指定 `validation_datasets` 时生效。此参数用于从训练集中自动按比例拆分出验证集。例如，0.9 表示 90% 训练集，10% 验证集。 | 0.9 | \[0, 1\] |

<a id="sec-tabs-3"></a>

<a id="万相-wan2-7-image-pro"></a>

<a id="万相-wan2-7-image-pro-h4"></a>

#### 万相（wan2.7-image-pro）

<a id="code-block-3"></a>

```bash
curl --location 'https://dashscope.aliyuncs.com/api/v1/fine-tunes' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model": "wan2.7-image-pro",
    "training_datasets": [
        {
            "data_source_type": "file_id",
            "file_id": "<替换为训练数据集的文件id>"
        }
    ],
    "training_type": "efficient_sft",
    "hyper_parameters": {
        "learning_rate": 3e-5,
        "max_steps": 800,
        "eval_steps": 200,
        "max_token_length": "1k",
        "gradient_clip": 0.5,
        "weight_decay": 0.02,
        "max_pixels": "1k",
        "val_img_size": "1k",
        "generation_type": "t2i",
        "lora_rank": 32,
        "save_total_limit": 10
    }
}'
```

<a id="千问-qwen-image-2-0"></a>

<a id="千问-qwen-image-2-0-h4"></a>

#### 千问（qwen-image-2.0）

<a id="code-block-4"></a>

```bash
curl --location 'https://dashscope.aliyuncs.com/api/v1/fine-tunes' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model": "qwen-image-2.0",
    "training_datasets": [
        {
            "data_source_type": "file_id",
            "file_id": "<替换为训练数据集的文件id>"
        }
    ],
    "training_type": "efficient_sft",
    "hyper_parameters": {
        "learning_rate": 5e-5,
        "n_epochs": 10,
        "eval_epochs": 10,
        "batch_size": 8,
        "gradient_clip": 0.5,
        "weight_decay": 0.02,
        "max_pixels": "2k",
        "val_img_size": "2k",
        "generation_type": "t2i",
        "lora_rank": 32,
        "save_total_limit": 20
    }
}'
```

<a id="千问-qwen-image-2-0-pro"></a>

<a id="千问-qwen-image-2-0-pro-h4"></a>

#### 千问（qwen-image-2.0-pro）

<a id="code-block-5"></a>

```bash
curl --location 'https://dashscope.aliyuncs.com/api/v1/fine-tunes' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model": "qwen-image-2.0-pro",
    "training_datasets": [
        {
            "data_source_type": "file_id",
            "file_id": "<替换为训练数据集的文件id>"
        }
    ],
    "training_type": "efficient_sft",
    "hyper_parameters": {
        "learning_rate": 1e-4,
        "n_epochs": 10,
        "eval_epochs": 10,
        "batch_size": 8,
        "gradient_clip": 0.5,
        "weight_decay": 0.02,
        "max_pixels": "2k",
        "val_img_size": "2k",
        "generation_type": "t2i",
        "lora_rank": 32,
        "save_total_limit": 20
    }
}'
```

除使用步骤 1 获取的文件 ID 外，您还可以通过 OSS 挂载方式加载训练数据集，请求示例如下：

<a id="code-block-6"></a>

```bash
curl --location 'https://dashscope.aliyuncs.com/api/v1/fine-tunes' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model": "wan2.7-image-pro",
    "training_datasets": [
        {
            "data_source_type": "oss_mount",
            "mount_storage": {
                "region": "cn-beijing",
                "bucket": "example_bucket",
                "file_path": "dataset/data.jsonl"
            }
        }
    ],
    "training_type": "efficient_sft",
    "hyper_parameters": {
        "learning_rate": 3e-5,
        "max_steps": 800,
        "eval_steps": 200,
        "max_token_length": "1k",
        "gradient_clip": 0.5,
        "weight_decay": 0.02,
        "max_pixels": "1k",
        "val_img_size": "1k",
        "generation_type": "t2i",
        "lora_rank": 32,
        "save_total_limit": 10
    }
}'
```

> **说明**
>
> 使用 OSS 挂载方式加载数据集时，需将未经压缩的数据集文件夹整体上传到 OSS Bucket（如 dataset 文件夹下包含 data.jsonl 及对应的图片文件），不支持 zip 文件；挂载时指定 data.jsonl 的文件路径即可，无需单独指定图片文件。OSS Bucket 所属地域支持北京（cn-beijing）和新加坡（ap-southeast-1）。

> **说明**
>
> **训练耗时**（万相模型，仅供参考）：
>
> -   文生图（t2i）：2K，300 步，约 77 分钟。
> -   图生图（i2i）：2K，300 步，约 110 分钟。

**响应示例**

关注 `output` 中的三个关键参数：

-   `job_id`：任务ID，用于查询进度。
-   `finetuned_output`：微调后的新模型名称，后续部署和调用时必须使用此名称。
-   `status`：模型训练状态。创建微调任务后，初始状态为PENDING，表示训练待开始。

<a id="code-block-7"></a>

```json
{
    ...
    "output": {
        "job_id": "ft-202511111122-xxxx",
        "status": "PENDING",
        "finetuned_output": "xxxx-ft-202511111122-xxxx",
        ...
    }
}
```

<a id="1fda6fb855jny"></a>

##### 步骤2.2 查询微调任务状态

通过步骤2.1获得的 `job_id` 查询任务进度，轮询以下接口直到 `status` 变为 **SUCCEEDED**。

**请求示例**

请将 URL 中的 `<替换为微调任务job_id>` 完整替换为`job_id`的值。

<a id="code-block-8"></a>

```bash
curl --location 'https://dashscope.aliyuncs.com/api/v1/fine-tunes/<替换为微调任务job_id>' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json'
```

**响应示例**

关注`output` 字段的两个参数：

-   `status`：当它的值变为 **SUCCEEDED** 时，表示模型已训练完毕，可以进行模型部署。
-   `usage`：模型训练消耗的总Token数量，用于模型训练计费。

<a id="code-block-9"></a>

```json
{
    ...
    "output": {
        "job_id": "ft-202511111122-xxxx",
        "status": "SUCCEEDED",
        "usage": 432000,
        ...
    }
}
```

<a id="步骤3-部署微调后的模型"></a>

<a id="0ad4c110b58ui"></a>

### 步骤3：部署微调后的模型

<a id="013e005c1fa3w"></a>

##### 步骤3.1 部署模型为在线服务

当微调任务的状态为 **SUCCEEDED** 后，将模型部署为在线服务。

**请求示例**

请将`<替换为模型名称model_name>` 完整替换为[创建微调任务](wan-image-generation-finetune-guide.md#bc825b6ec11y2)的输出参数`finetuned_output`的值。

<a id="code-block-10"></a>

```bash
curl --location 'https://dashscope.aliyuncs.com/api/v1/deployments' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model_name": "<替换为模型名称model_name>",
    "capacity": 1,
    "plan": "lora"
}'
```

**响应示例**

关注 `output` 中的两个参数：

-   `deployed_model`：部署的模型名称，用于查询部署状态和调用模型。
-   `status`：模型部署状态。部署微调模型后，初始状态为PENDING，表示部署未开始。

<a id="code-block-11"></a>

```json
{
    ...
    "output": {
        "deployed_model": "wan2.7-image-pro-xxxxxxxxxxxx",
        "status": "PENDING",
        ...
    }
}
```

<a id="db3d8c7459lls"></a>

##### 步骤3.2 查询部署状态

查询部署状态，轮询以下接口直到 `status` 变为 **RUNNING**。

> **说明**
>
> 本文示例的微调模型，部署过程预计需要 **5～10分钟**。

**请求示例**

请将`<替换为deployed_model>`完整替换为步骤3.1输出参数`deployed_model`的值。

<a id="code-block-12"></a>

```bash
curl --location 'https://dashscope.aliyuncs.com/api/v1/deployments/<替换为deployed_model>' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json'
```

**响应示例**

关注`output`字段的两个参数：

-   `status`：当状态变为 **RUNNING** 时，表示模型已部署成功，可以开始调用。
-   `deployed_model`：部署的模型名称。

<a id="code-block-13"></a>

```json
{
    ...
    "output": {
        "status": "RUNNING",
        "deployed_model": "wan2.7-image-pro-xxxxxxxxxxxx",
        ...
    }
}
```

<a id="步骤4-调用模型生成图像"></a>

<a id="543cc07530gl2"></a>

### 步骤4：调用模型生成图像

模型部署成功后（即部署状态`status`为 **RUNNING** ），即可发起调用。

> **说明**
>
> -   **万相**：当前部署后的图像模型仅支持**异步调用**，且返回响应的`message.content`中无`type`字段。以下示例以万相模型演示。
> -   **千问图像生成**：请使用模型所在地域的 DashScope 同步接口 `POST /api/v1/services/aigc/multimodal-generation/generation`，并将 `model` 替换为部署返回的 `deployed_model` 值。请求与响应格式请参见[2.0 模型 API 参考](../../../model-api-reference/image-generation/qwen-image-api-reference/legacy-qwen-image-models/qwen-image-api.md)或[2.1 模型 API 参考](../../../model-api-reference/image-generation/qwen-image-api-reference/qwen-image-generation-and-editing-api-reference.md#6740266-sync-title)。

<a id="accordion-步骤4-1-创建图像生成任务-并获取task-id"></a>

步骤4.1：创建图像生成任务，并获取task\_id

**请求示例**

请将`<替换为部署名称deployed_model>`完整替换为上一步输出的`deployed_model`值。

<a id="sec-tabs-4"></a>

<a id="文生图-2"></a>

<a id="文生图-2-h4"></a>

#### 文生图

输入一段包含触发词的文本描述，模型自动生成符合训练风格的图像。

<a id="code-block-14"></a>

```bash
curl --location 'https://dashscope.aliyuncs.com/api/v1/services/aigc/image-generation/generation' \
--header 'Content-Type: application/json' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header "X-DashScope-Async: enable" \
--data '{
    "model": "<替换为部署名称deployed_model>",
    "input": {
        "messages": [
            {
                "role": "user",
                "content": [
                    {"text": "s86b5p, 人物在拥挤的早高峰地铁车厢内，抓着扶手，背景是模糊的乘客和车窗外的隧道灯光，身穿普通的上班族白衬衫和黑色西裤，人物站立面向镜头，半身照，写实抓拍感。"}
                ]
            }
        ]
    },
    "parameters": {
        "size": "2K",
        "n": 1
    }
}'
```

<a id="图生图-2"></a>

<a id="图生图-2-h4"></a>

#### 图生图

输入一张参考图像和编辑指令，模型基于参考图像生成符合训练风格的图像。

<a id="code-block-15"></a>

```bash
curl --location 'https://dashscope.aliyuncs.com/api/v1/services/aigc/image-generation/generation' \
--header 'Content-Type: application/json' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header "X-DashScope-Async: enable" \
--data '{
    "model": "<替换为部署名称deployed_model>",
    "input": {
        "messages": [
            {
                "role": "user",
                "content": [
                    {"image": "<替换为参考图像URL>"},
                    {"text": "s86b5p, Change the background to an elevator with red lighting. Change the character clothing to red tight-fitting mech armor with black stripe decorations."}
                ]
            }
        ]
    },
    "parameters": {
        "size": "2K",
        "n": 1
    }
}'
```

**响应示例**

请复制并保存`task_id`，用于下一步结果查询。

<a id="code-block-16"></a>

```json
{
    "request_id": "4909100c-7b5a-9f92-bfe5-xxxxxx",
    "output": {
        "task_id": "0385dc79-5ff8-4d82-bcb6-xxxxxx",
        "task_status": "PENDING"
    }
}
```

**输入参数说明**

> **说明**
>
> 调用微调后的 LoRA 模型时，输入参数用法与[万相-图像生成与编辑2.7 API](../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)保持一致。
>
> 下表仅列出 LoRA 模型调用时的**关键参数说明**。

<table><thead><tr><th><p><strong>字段</strong></p></th><th><p><strong>类型</strong></p></th><th><p><strong>必选</strong></p></th><th><p><strong>描述</strong></p></th><th><p><strong>示例值</strong></p></th></tr></thead><tbody><tr><td><p>model</p></td><td><p>string</p></td><td><p>是</p></td><td><p>模型名称。必须使用已成功部署且部署状态为RUNNING的微调模型。</p></td><td><p>wan2.7-image-pro-xxxxxxxxxxxx</p></td></tr><tr><td><p>input.messages[].content[].text</p></td><td><p>string</p></td><td><p>是</p></td><td><p>文本提示词。建议包含触发词以激活 LoRA 风格。</p></td><td><p>s86b5p, 人物在午后静谧的私人图书馆...</p></td></tr><tr><td><p>parameters.size</p></td><td><p>string</p></td><td><p>否</p></td><td><p>输出图片分辨率。</p><ul><li><p><strong>方式一：指定输出图片的分辨率（推荐）</strong></p><ul><li><p>支持 1K、2K（默认）、4K 三种规格</p></li><li><p><strong>适用范围</strong>：</p><ul><li><p>文生图：支持1K、2K、4K。</p></li><li><p>图像编辑：支持1K、2K。</p></li></ul></li><li><p><strong>各规格总像素</strong>：1K：1024*1024、2K：2048*2048、4K：4096*4096</p></li></ul></li><li><p><strong>方式二：指定生成图像的宽高像素值</strong></p><ul><li><p>文生图：总像素在 [768*768, 4096*4096] 之间，宽高比范围为 [1:8, 8:1]。</p></li><li><p>图像编辑：总像素在 [768*768, 2048*2048] 之间，宽高比范围为 [1:8, 8:1]。</p></li></ul></li></ul></td><td><p>2K</p></td></tr><tr><td><p>parameters.n</p></td><td><p>integer</p></td><td><p>否</p></td><td><p>生成图像数量，取值范围 1~4，默认为 1。</p></td><td><p>1</p></td></tr></tbody></table>

<a id="accordion-步骤4-2-根据task-id查询结果"></a>

步骤4.2：根据task\_id查询结果

使用`task_id`轮询任务状态，直到 `task_status` 变为 SUCCEEDED，从`output.choices[].message.content[].image`获取图像URL。

**请求示例**

> 请将`86ecf553-d340-4e21-xxxxxxxxx`替换为真实的task\_id。

<a id="code-block-17"></a>

```bash
curl -X GET https://dashscope.aliyuncs.com/api/v1/tasks/86ecf553-d340-4e21-xxxxxxxxx \
--header "Authorization: Bearer $DASHSCOPE_API_KEY"
```

**响应示例**

> 图像URL有效期为24小时，请及时下载图像。

<a id="code-block-18"></a>

```json
{
    "request_id": "3f2ebb4e-3d47-97b5-xxxx-xxxxxx",
    "output": {
        "task_id": "aeea547c-e24e-4acb-xxxx-xxxxxx",
        "task_status": "SUCCEEDED",
        "submit_time": "2026-05-29 17:35:23.826",
        "scheduled_time": "2026-05-29 17:35:23.865",
        "end_time": "2026-05-29 17:36:32.498",
        "finished": true,
        "choices": [
            {
                "finish_reason": "stop",
                "message": {
                    "role": "assistant",
                    "content": [
                        {
                            "image": "https://dashscope-7c2c.oss-accelerate.aliyuncs.com/xxx.png?Expires=xxxxxx"
                        }
                    ]
                }
            }
        ]
    },
    "usage": {
        "size": "2048*2048",
        "total_tokens": 770,
        "image_count": 1,
        "output_tokens": 691,
        "input_tokens": 79
    }
}
```

<a id="构建自定义数据集"></a>

<a id="1ad7cecae9z00"></a>

## 构建自定义数据集

除了使用本文示例数据体验微调流程外，您也可以构建自己的数据集进行微调。本章节的数据集格式与规模限制对万相和千问图像生成模型**通用**。

数据集应包含 **训练集**（必须）和 **验证集**（可选，支持从训练集自动划分）。所有文件请打包为`.zip`格式，文件名建议仅使用英文、数字、下划线或短横线。

<a id="数据集格式"></a>

<a id="0fd68a265ehwu"></a>

### 数据集格式

<a id="训练集-必须提供"></a>

<a id="d2dc0825ca6fv"></a>

#### 训练集：必须提供

<a id="sec-tabs-5"></a>

<a id="文生图-3"></a>

<a id="文生图-3-h4"></a>

#### 文生图

训练集包括**训练目标图像和标注文件（data.jsonl）**。

-   训练集样例：[wan-image-t2i-training-dataset.zip](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260601/iszvtr/wan-image-t2i-training.zip)
-   zip包目录结构：

<a id="code-block-19"></a>

```text
wan-image-t2i-training-dataset.zip
├── data.jsonl      # 必须固定命名为data.jsonl，最大支持 20MB
├── 1_0.png         # 训练目标图像，最大分辨率4096*4096，单张≤20MB，支持PNG/JPG/JPEG/WEBP/BMP
├── 1_1.png         # 文件名仅支持英文字符，平铺结构（禁止子目录）
└── 1_2.png
```

-   标注文件（data.jsonl）：每一行代表一条训练数据，必须为 JSON 对象。

<a id="code-block-20"></a>

```json
{
  "prompt": "s86b5p, 人物在午后静谧的私人图书馆，身后是高耸的深色胡桃木书架，阳光透过百叶窗洒下条纹状的光影，身穿柔软的米色绞花针织毛衣，人物站立面向镜头，半身照，画面具有细腻的胶片颗粒感。",
  "img_path": "./1_0.png"
}
```

<a id="单图生图"></a>

<a id="单图生图-h4"></a>

#### 单图生图

训练集包括**参考图像（输入）、训练目标图像（输出）和标注文件（data.jsonl）**。

-   训练集样例：[wan-image-i2i-training-dataset.zip](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260610/yynsck/wan-image-i2i-training.zip)
-   zip包目录结构：

<a id="code-block-21"></a>

```text
wan-image-i2i-training-dataset.zip
├── data.jsonl      # 必须固定命名为data.jsonl，最大支持 20MB
├── 1_0.jpg         # 训练目标图像（输出）
├── 1_1.jpg         # 参考图像（输入）
├── 6_0.jpg         # 训练目标图像（输出）
└── 6_1.jpg         # 参考图像（输入）
```

-   标注文件（data.jsonl）：每一行代表一条训练数据，必须为 JSON 对象。

<a id="code-block-22"></a>

```json
{
  "prompt": "s86b5p, Change the background to an elevator with red lighting, featuring large floor-to-ceiling windows. Change the character's clothing to red tight-fitting mech armor with black stripe decorations.",
  "input_img": "./1_1.jpg",
  "img_path": "./1_0.jpg"
}
```

<a id="多图生图"></a>

<a id="多图生图-h4"></a>

#### 多图生图

训练集包括**多张参考图像（输入）、训练目标图像（输出）和标注文件（data.jsonl）**。与单图生图不同，多图生图支持同时输入多张参考图像（如人物照片+姿态图），模型基于多张参考图的综合信息生成目标图像。每条训练样本中，万相最多支持 **9 张**参考图，千问最多支持 **3 张**参考图。

> **说明**
>
> -   多图生图使用`input_imgs`（数组），单图生图使用`input_img`（字符串），请注意区分。
> -   `input_imgs`数组中的图像顺序应与训练意图一致（如第一张为人物参考，第二张为姿态参考）。

-   训练集样例：[wan-image-i2i-training-dataset.zip](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260630/iqjtin/wan-image-i2i-training-dataset.zip)
-   zip包目录结构：

<a id="code-block-23"></a>

```text
wan-image-multi-i2i-training-dataset.zip
├── data.jsonl      # 必须固定命名为data.jsonl，最大支持 20MB
├── 1_0.jpg         # 训练目标图像（输出）
├── 1_ref.jpg       # 参考图像1（如人物照片）
├── 1_pose.jpg      # 参考图像2（如姿态图）
├── 2_0.jpg         # 训练目标图像（输出）
├── 2_ref.jpg       # 参考图像1
└── 2_pose.jpg      # 参考图像2
```

-   标注文件（data.jsonl）：每一行代表一条训练数据，必须为 JSON 对象。使用`input_imgs`字段传入多张参考图像路径。

<a id="code-block-24"></a>

```json
{
  "prompt": "s86b5p, Change the background to an elevator with red lighting, featuring large floor-to-ceiling windows. Outside the windows, there is a post-apocalyptic scene with red mist. Change the character's clothing to red tight-fitting mech armor with black stripe decorations. Standing with both arms stretched horizontally to form a T-shape.",
  "input_imgs": ["./1_ref.jpg", "./1_pose.jpg"],
  "img_path": "./1_0.jpg"
}
```

> **说明**
>
> -   data.jsonl 必须为 Line-delimited JSONL 格式（每行一个独立 JSON 对象），**禁止**使用 JSON 数组格式（即文件首字符不能是 `[`）。
> -   zip 包内文件必须平铺放置，**禁止**使用子目录。文件名仅支持英文字符（禁止中文、空格、特殊字符）。

<a id="验证集-可选"></a>

<a id="909f4ab2f7vjf"></a>

#### 验证集：可选

验证集包括**标注文件（data.jsonl）和可选的参考图像（图生图模式需要）**，无需提供目标图像。训练任务会在每个评估节点，自动调用模型服务，使用验证集的 Prompt（和参考图像）生成预览图像。

-   验证集**：**
    
    -   **文生图：**[wan-image-t2i-valid-dataset.zip](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260601/ulrlhp/wan-image-t2i-valid-dataset.zip)
    -   **图生图：**[wan-image-i2i-vaild-dataset.zip](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260630/wndcac/wan-image-i2i-vaild-dataset.zip)
-   zip包目录结构：
    

<a id="code-block-25"></a>

```text
wan-image-i2i-valid-dataset.zip
├── data.jsonl       # 必须固定命名为data.jsonl，最大支持 20MB
├── input_001.png    # 可选，图生图模式的参考图像
└── input_002.png
```

-   标注文件（data.jsonl）：每一行代表一条验证数据，必须为 JSON 对象。
    
    <a id="sec-tabs-6"></a>
    
    <a id="文生图-4"></a>
    
    <a id="文生图-4-h4"></a>
    
    #### 文生图
    
    <a id="code-block-26"></a>
    
    ```json
    {
        "prompt": "s86b5p, 人物在拥挤的早高峰地铁车厢内，抓着扶手，背景是模糊的乘客和车窗外的隧道灯光，身穿普通的上班族白衬衫和黑色西裤，人物站立面向镜头，半身照，写实抓拍感。"
    }
    ```
    
    <a id="图生图-3"></a>
    
    <a id="图生图-3-h4"></a>
    
    #### 图生图
    
    <a id="code-block-27"></a>
    
    ```json
    {
        "prompt": "s86b5p, Change the background to an elevator with red lighting, featuring large floor-to-ceiling windows. Change the character's clothing to red tight-fitting mech armor with black stripe decorations.",
        "input_img": "./input_001.png"
    }
    ```
    
    <a id="多图生图-2"></a>
    
    <a id="多图生图-2-h4"></a>
    
    #### 多图生图
    
    多图生图验证集使用 `input_imgs`（数组）传入多张参考图像路径，数量上限与训练集一致：万相最多 **9 张**，千问最多 **3 张**。
    
    <a id="code-block-28"></a>
    
    ```json
    {
        "prompt": "s86b5p, Change the background to an elevator with red lighting, featuring large floor-to-ceiling windows. Outside the windows, there is a post-apocalyptic scene with red mist. Change the character's clothing to red tight-fitting mech armor with black stripe decorations. Standing with both arms stretched horizontally to form a T-shape.",
        "input_imgs": ["./input_001.png", "./input_002.png"]
    }
    ```
    

<a id="数据规模与限制"></a>

<a id="f74aafe594oj3"></a>

### 数据规模与限制

-   **数据量**：建议至少提供 **25张** 图像（推荐 50 张以上效果更佳）。要求同一角色/风格，多场景多角度，内容描述一致。
    
-   **Zip压缩包**：通过 API 上传时，总包大小 ≤ 1GB。
    
-   **训练图像要求**：
    
    -   图像格式支持BMP、JPEG、PNG、WEBP。
    -   图像分辨率 ≤ 4096×4096。
    -   单个图像文件大小 ≤ 20MB。

<a id="数据收集和清洗"></a>

<a id="ad556b37d2n4c"></a>

### 数据收集和清洗

<a id="7b6f6f54775vy"></a>

###### 1\. 确定微调场景

万相支持**图像生成**的微调场景包括：

-   **IP角色风格化**：让模型学会特定IP角色的绘画风格，如二次元人物、吉祥物形象等。
-   **固定画面风格**：提升模型对特定艺术风格的复现度，如扁平插画、水墨画、像素风等。
-   **特定场景生成**：复刻特定的构图模式或场景模板，如商品展示图、海报版式等。

<a id="1f4a55632e5qh"></a>

###### 2\. 获取原始素材

-   AI 生成筛选：利用"万相"基础模型批量生成图像，再人工挑选出最符合目标效果的优质样本。这是最常用的方法。
-   真实拍摄：如果您的目标是追求高真实感的场景（如产品实拍、人物摄影等），使用实拍素材是最佳选择。
-   三维软件渲染：对于需要控制细节的场景或3D渲染风格，建议使用 3D 软件（如 Blender、C4D）制作素材。

<a id="800aa67974pjf"></a>

###### 3\. 清洗数据

| 维度 | 正面要求 | 负面案例 |
| --- | --- | --- |
| **一致性** | **核心特征必须高度统一**。<br><br>例如：训练"扁平插画风格"，所有图像必须都是相同的线条粗细和配色方案。 | **风格混杂**。<br><br>数据集中既有厚涂风格，又有扁平风格。模型不知道该学哪种风格。 |
| **多样性** | **主体与场景越丰富越好**。<br><br>覆盖不同主体（男女老少、猫狗建筑）和不同构图（远景、近景、特写）。同时，分辨率和长宽比应尽可能多样化。 | **单一场景或主体**。<br><br>所有图像都是"穿红衣的人在白墙前"。模型会误以为"红衣"和"白墙"是风格的一部分，换了场景就不会生成了。 |
| **均衡性** | **各类型数据比例均衡**。<br><br>如果包含多种风格，数量应大致相等。 | **比例严重失调**。<br><br>90%是人像图像，10%是风景图像。模型可能在生成风景图像时效果不佳。 |
| **纯净度** | **画面干净清晰**。<br><br>使用无干扰的原始素材。 | **有干扰元素**。<br><br>图像中带有水印、明显的黑边或噪点。模型可能会把水印当成风格学进去_。_ |
| **分辨率** | **分辨率适中**。<br><br>建议训练图像分辨率不超过 2048×2048，过大的图像会增加训练时间。 | **分辨率差异过大**。<br><br>训练集中既有 256×256 的小图，又有 4096×4096 的大图，会影响训练稳定性。 |

<a id="图像标注-为图像编写prompt"></a>

<a id="102ebee9f3dtq"></a>

### 图像标注：为图像编写Prompt

在数据集的标注文件（data.jsonl）中，每张图像都有对应的一段 Prompt。Prompt 是用来描述**目标图像**的画面内容，Prompt 的质量直接决定模型"学什么"。

<a id="prompt编写公式"></a>

<a id="a516970255f9u"></a>

#### Prompt编写公式

**Prompt = \[主体描述\] + \[背景描述\] + \[触发词\] + \[风格描述\]**

| Prompt描述项 | 说明 | 填写建议 | 示例 |
| --- | --- | --- | --- |
| **主体描述** | 描述画面中原本存在的人或物 | 必填 | 一位年轻女性身着红色中式长衫... |
| **背景描述** | 描述画面中主体所处的环境 | 必填 | 背景是被绿色的藤蔓覆盖的砖墙... |
| **触发词** | 一个无实际意义的稀有词汇 | 推荐填写 | s86b5p 或 m01aa |
| **风格描述** | 详细描述目标图像的艺术风格和画面特征 | 推荐填写 | 采用扁平化插画风格，以简洁流畅的线条、鲜明平涂色彩突出主体立体感与现代设计感。 |

<a id="accordion-关于-触发词"></a>

关于"触发词"

-   **触发词是什么？**
    
    它相当于一个 **"视觉锚点"** 。因为很多复杂的视觉风格（如某种独特的画面质感、特定的色彩搭配）很难用文字精确描述，所以用这个词强制告诉模型：当你看到 s86b5p 时，就必须生成这种特定的视觉风格。
    
-   **为什么要使用它？**
    
    模型微调是建立"文本"与"图像特征"的映射关系。触发词就是那个把"难以言传的风格"绑定到一个独一无二的词上，让模型能够锁定目标。
    
-   **既然有了触发词，为什么还要详细描述风格？**
    
    两者分工不同，配合使用效果更好。
    
    -   风格描述：负责解释 "画面应该是什么样的"。它告诉模型基础的艺术风格和视觉特征，通常多个样本的风格描述是一致的。
    -   触发词：负责解释 "风格具体是什么样"。它代表了那些文字无法精确描述的独特视觉特征。

<a id="使用验证集评估模型"></a>

<a id="2fe080b6e0lh0"></a>

## 使用验证集评估模型

<a id="指定验证集"></a>

<a id="1766f17a3eo2y"></a>

### 指定验证集

微调任务必须包含训练集，验证集则是可选项。您可以选择由系统**自动划分**或**手动上传**验证集，具体指定方式如下：

<a id="2864ed1573wbd"></a>

##### 方式一：未上传验证集（系统自动划分）

在[创建微调任务](https://help.aliyun.com/zh/model-studio/wan-generation-finetune-api-reference)时，如果没有单独上传验证集（即未传入`validation_datasets`参数），系统将根据`split`从训练集划分验证集，默认 0.9。即 90% 用于训练，10% 用作验证。

<a id="6e5dcdeb23tou"></a>

##### 方式二：主动上传验证集（通过 validation\_datasets 指定）

如果您希望使用一套自己准备的数据来评估Checkpoint，而不是依赖系统随机划分，可以上传自定义验证集。

注意：一旦选择主动上传，系统将**完全忽略**上述自动划分规则，仅使用您上传的数据进行验证。

<a id="accordion-操作步骤-主动上传验证集"></a>

操作步骤：主动上传验证集

1.  **准备验证集**：将验证数据打包成一个独立的 `.zip` 文件，请参见[验证集格式](wan-image-generation-finetune-guide.md)。
2.  **上传验证集**：调用[上传数据集](https://help.aliyun.com/zh/model-studio/wan-generation-finetune-api-reference)接口，上传这个验证集 `.zip` 文件，获得一个专属的文件ID。
3.  **创建任务时指定验证集**：在调用[创建微调任务](https://help.aliyun.com/zh/model-studio/wan-generation-finetune-api-reference)接口时，将这个文件ID填入 `validation_datasets` 参数中。

<a id="code-block-29"></a>

```json
{
    "model":"wan2.7-image-pro",
    "training_datasets":[ {"data_source_type":"file_id", "file_id":"<训练集的文件id>"} ],
    "validation_datasets": [ {"data_source_type":"file_id", "file_id":"<自定义验证集的文件id>"} ],
    ...
}
```

<a id="挑选最佳checkpoint进行部署"></a>

<a id="4b520e98d5umn"></a>

### 挑选最佳Checkpoint进行部署

在训练过程中，系统会定期保存模型的"快照"（即 Checkpoint）。默认情况下，系统会输出**最后一个Checkpoint**作为最终的微调模型。但中间过程产出的Checkpoint效果可能优于最终版本，您可以从中挑选出最满意的一个进行部署。

系统将按照[超参数](https://help.aliyun.com/zh/model-studio/wan-generation-finetune-api-reference)`eval_steps`设定的间隔，在**验证集**上运行Checkpoint并生成预览图像。

-   **如何评估**：通过直接观察生成的预览图像来判断效果。
-   **挑选标准**：找到效果最好、且风格最贴合的那个 Checkpoint 。

<a id="操作步骤"></a>

<a id="1d1403ae0f879"></a>

#### 操作步骤

<a id="accordion-步骤1-查看checkpoint生成的预览效果"></a>

步骤1：查看Checkpoint生成的预览效果

<a id="d7d10fb55ehny"></a>

##### 步骤1.1 查询已通过验证的Checkpoint列表

该接口仅返回通过验证集验证、**且成功生成预览图像的 Checkpoint**，验证失败的不会列出。

**请求示例**

-   `<替换为微调任务job_id>`：完整替换为[创建微调任务接口](https://help.aliyun.com/zh/model-studio/wan-generation-finetune-api-reference)的输出参数`job_id`。

<a id="code-block-30"></a>

```bash
curl --location 'https://dashscope.aliyuncs.com/api/v1/fine-tunes/<替换为微调任务job_id>/validation-results' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json'
```

**响应示例**

此接口返回一个仅包含成功通过验证的Checkpoint名称的列表。

<a id="code-block-31"></a>

```json
{
    "request_id": "da1310f5-5a21-4e29-99d4-xxxxxx",
    "output": [
        {
            "checkpoint": "checkpoint-160"
        },
        ...
    ]
}
```

<a id="f08a1ee11cdd9"></a>

##### 步骤1.2 查询Checkpoint对应的验证集结果

从上一步返回的 Checkpoint 列表中选择一个（例如"checkpoint-160"），查看其生成的图像效果。

**请求示例**

-   `<替换为微调任务job_id>`： 完整替换为[创建微调任务](wan-image-generation-finetune-guide.md#bc825b6ec11y2)输出参数`job_id`的值。
-   `<替换为待导出的checkpoint>`：完整替换为checkpoint的值，例如"checkpoint-160"。

<a id="code-block-32"></a>

```bash
curl --location 'https://dashscope.aliyuncs.com/api/v1/fine-tunes/<替换为微调任务job_id>/validation-details/<替换为选择的checkpoint>?page_no=1&page_size=10' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY"
```

**响应示例**

预览图像URL为`img_path`，有效期为24小时，请及时下载图像并查看效果。重复此步骤，比较多个Checkpoint的效果，找出最满意的一个。

<a id="code-block-33"></a>

```json
{
    "request_id": "375b3ad0-d3fa-451f-b629-xxxxxxx",
    "output": {
        "page_no": 1,
        "page_size": 10,
        "total": 5,
        "list": [
            {
                "img_path": "https://finetune-result.oss-cn-wulanchabu.aliyuncs.com/xxx.png?Expires=xxxxxx",
                "prompt": "s86b5p, Change the background to an elevator equipped with a white ceiling lighting, featuring large floor-to-ceiling windows. Change the character's clothing to red tight-fitting mech armor with black stripe decorations.",
                "input_img": "https://finetune-result.oss-cn-wulanchabu.aliyuncs.com/val_dataset/input_001.png?Expires=xxxxxx"
            },
            ...
        ]
    }
}
```

<a id="accordion-步骤2-导出checkpoint-并获取待部署的模型名称"></a>

步骤2：导出Checkpoint，并获取待部署的模型名称

<a id="e73c97b3b9ztk"></a>

##### 步骤2.1 导出模型

假设"checkpoint-160"的效果最佳，接下来是将其导出。

**请求示例**

-   `<替换为微调任务job_id>`： 完整替换为[创建微调任务](wan-image-generation-finetune-guide.md#bc825b6ec11y2)输出参数`job_id`的值。
-   `<替换为待导出的checkpoint>`：完整替换为checkpoint的值，例如"checkpoint-160"。
-   `<替换为控制台展示的导出模型名称>`：完整替换为自定义的模型名称，仅用于控制台展示，例如"wan2.5-checkpoint-160"。该名称必须全局唯一，不支持重复名称多次导出，参数填写请参见[导出Checkpoint](https://help.aliyun.com/zh/model-studio/wan-generation-finetune-api-reference)。

<a id="code-block-34"></a>

```bash
curl --location 'https://dashscope.aliyuncs.com/api/v1/fine-tunes/<替换为微调任务job_id>/export/<替换为待导出的checkpoint>?model_name=<替换为控制台展示的导出模型名称>' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY"
```

**响应示例**

响应参数`output=true`，表示导出请求已成功创建。

<a id="code-block-35"></a>

```json
{
    "request_id": "0817d1ed-b6b6-4383-9650-xxxxx",
    "output": true
}
```

<a id="6f3b59b43b6fs"></a>

##### 步骤2.2 查询部署后的新模型名称

查询所有Checkpoint的状态，确认导出已完成，并获取它专属的、用于部署的新模型名称（`model_name`）。

**请求示例**

-   `<替换为微调任务job_id>` ：完整替换为[创建微调任务](wan-image-generation-finetune-guide.md#bc825b6ec11y2)输出参数`job_id`的值。

<a id="code-block-36"></a>

```bash
curl --location 'https://dashscope.aliyuncs.com/api/v1/fine-tunes/<替换为微调任务job_id>/checkpoints' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY"
```

**响应示例**

在返回列表中定位导出的 Checkpoint（如 checkpoint-160）。当其 `status` 变为 **SUCCEEDED** 时，表示导出成功；此时返回的 `model_name` 字段即为导出后的新模型名称。

<a id="code-block-37"></a>

```json
{
    "request_id": "b0e33c6e-404b-4524-87ac-xxxxxx",
    "output": [
         ...,
        {
            "create_time": "2025-11-11T13:27:29",
            "full_name": "ft-202511111122-496e:checkpoint-160",
            "job_id": "ft-202511111122-496e",
            "checkpoint": "checkpoint-160",
            "model_name": "xxxx-ft-202511111122-xxxx-c160", // 重要字段，将用于模型部署和调用
            "model_display_name": "xxxx-ft-202511111122-xxxx",
            "status": "SUCCEEDED" // 成功导出的checkpoint
        },
        ...

    ]
}
```

<a id="accordion-步骤3-部署并调用模型"></a>

步骤3：部署并调用模型

在成功导出 Checkpoint 并获取 `model_name` 后，请按照以下步骤执行后续操作：

-   [模型部署](wan-image-generation-finetune-guide.md#0ad4c110b58ui)：在输入参数 `model_name`，填入导出后获取到的具体值。
    
-   [模型调用](wan-image-generation-finetune-guide.md#543cc07530gl2)：参照接口说明，调用已部署模型，详情请参见[万相-图像生成与编辑2.7](../../../model-api-reference/image-generation/wan-image-api-reference/wan-image-generation-and-editing-api-reference.md)。
    
    > 当前部署后的图像模型**仅支持异步调用**，且返回响应的`message.content`中无`type`字段。
    

<a id="计费说明"></a>

<a id="47d1479b53faj"></a>

## 计费说明

-   **模型训练：收费。**详情请参见[模型训练计费](../../test-1/model-training-and-deployment-billing.md)。
    
    -   费用 = 训练 Tokens 总量 × 单价。
    -   训练结束后，在[查询微调任务状态](https://help.aliyun.com/zh/model-studio/wan-generation-finetune-api-reference)接口 `usage` 字段查看训练消耗的总 Token 数。
    
    下表列出了wan2.7-image、wan2.7-image-pro不同生成类型训练中常见训练步数及预估费用。该数据仅供参考，实际训练效果请以最终交付为准，费用请以正式账单为准。详细计费公式请参见[模型训练计费](../../test-1/model-training-and-deployment-billing.md)。
    
    <table><thead><tr><th><p><strong>generation_type</strong></p></th><th><p><strong>图片分辨率</strong></p></th><th><p><strong>常见Step步数</strong></p></th><th><p><strong>Token消耗预估</strong></p></th><th><p><strong>费用预估（元）</strong></p></th></tr></thead><tbody><tr><td rowspan="6"><p>t2i（文生图）</p></td><td rowspan="3"><p>1K</p></td><td><p>500</p></td><td><p>6,400,000</p></td><td><p>512</p></td></tr><tr><td><p>1000</p></td><td><p>12,800,000</p></td><td><p>1,024</p></td></tr><tr><td><p>2000</p></td><td><p>25,600,000</p></td><td><p>2,048</p></td></tr><tr><td rowspan="3"><p>2K</p></td><td><p>500</p></td><td><p>11,610,000</p></td><td><p>928.8</p></td></tr><tr><td><p>1000</p></td><td><p>23,220,000</p></td><td><p>1,857.6</p></td></tr><tr><td><p>2000</p></td><td><p>46,440,000</p></td><td><p>3,715.2</p></td></tr><tr><td rowspan="6"><p>i2i（图生图）</p></td><td rowspan="3"><p>1K</p></td><td><p>500</p></td><td><p>11,610,000</p></td><td><p>928.8</p></td></tr><tr><td><p>1000</p></td><td><p>23,220,000</p></td><td><p>1,857.6</p></td></tr><tr><td><p>2000</p></td><td><p>46,440,000</p></td><td><p>3,715.2</p></td></tr><tr><td rowspan="3"><p>2K</p></td><td><p>500</p></td><td><p>16,000,000</p></td><td><p>1,280</p></td></tr><tr><td><p>1000</p></td><td><p>32,000,000</p></td><td><p>2,560</p></td></tr><tr><td><p>2000</p></td><td><p>64,000,000</p></td><td><p>5,120</p></td></tr></tbody></table>
    
    千问图像生成模型的训练 Token 总量按 **n\_epochs × 训练集图片数 × (max\_pixels / 压缩率) × GPU系数** 计算，训练单价为 0.02 元/千 Token。其中压缩率为 VAE 固定压缩比例（1024），GPU系数根据任务调度情况动态调整，`batch_size` 不参与计费、不影响训练 Token 总量。完整公式与计算示例请参见[模型训练计费](../../test-1/model-training-and-deployment-billing.md)。
    
    下表列出了千问图像生成模型在 GPU系数按 8 计算时，**每 1 张训练图片**的 Token 消耗与预估费用。训练集包含 N 张图片时，将表中数值乘以 N 即可。该数据仅供参考，费用请以正式账单为准。
    
    <table><thead><tr><th><p><strong>max_pixels</strong></p></th><th><p><strong>n_epochs</strong></p></th><th><p><strong>Token消耗预估</strong></p></th><th><p><strong>费用预估（元）</strong></p></th></tr></thead><tbody><tr><td rowspan="3"><p>1k</p></td><td><p>800</p></td><td><p>6,553,600</p></td><td><p>131.07</p></td></tr><tr><td><p>1,000</p></td><td><p>8,192,000</p></td><td><p>163.84</p></td></tr><tr><td><p>2,000</p></td><td><p>16,384,000</p></td><td><p>327.68</p></td></tr><tr><td rowspan="3"><p>2k</p></td><td><p>800</p></td><td><p>26,214,400</p></td><td><p>524.29</p></td></tr><tr><td><p>1,000</p></td><td><p>32,768,000</p></td><td><p>655.36</p></td></tr><tr><td><p>2,000</p></td><td><p>65,536,000</p></td><td><p>1,310.72</p></td></tr></tbody></table>
    
-   **模型部署与调用**：部署免费，调用按微调的基础模型的标准调用价格计费。
    
    | 模型名称 | Lora部署调用价格 |
    | --- | --- |
    | wan2.7-image-pro | 0.50元/张 |
    | wan2.7-image | 0.20元/张 |
    
    千问图像生成模型的调用按所在地域的基础模型标准调用价格计费，具体价格请参见[模型价格](../../test-1/model-pricing.md)。
    

<a id="api文档"></a>

<a id="22e4dafd28max"></a>

## API文档

[视频/图像生成模型微调 API 参考](https://help.aliyun.com/zh/model-studio/wan-generation-finetune-api-reference)

<a id="常见问题"></a>

<a id="9fbc6c7f7ayy5"></a>

## 常见问题

<a id="q-如何设计一个好的触发词"></a>

<a id="b6837706ab2tz"></a>

#### Q：如何设计一个好的触发词？

A: 规则如下：

-   推荐使用无实际语义的稀有字符组合，如 s86b5p、m01aa、EVEAven638123。确保在基模词表中无语义含义。
-   **避免**使用常用英语单词（如 beautiful, fire, dance），否则会污染模型原本对这些词的理解。

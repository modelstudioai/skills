# 导入 OSS 上的自训模型

外部训练产物先从 OSS 导入百炼。已有导入任务 ID 或成功回执时，按[导入模型的当前状态](#核对导入模型的当前状态)接续。已有百炼训练产物 ID 时可直接[查可部署模型](overview.md#查精确产物和模板)。OSS 模型目录和训练样本数据集分别管理。[我的模型](https://docs.bailian.console.aliyun.com/zh/model-studio/my-model-center)

## 核对模型与原空间

1. **核对站点和地域。** 当前 CLI 的模型导入、查询和列表使用北京公网模型端点。原空间属于其他地域时，保留原 OSS 来源和地域要求，核对该站点的导入支持后再接续。不要切到北京代办。
2. **核对导入方案。** 在原站点查询动态目录，精确匹配 `items[].model` 与外部训练所用的基模，再核对 `support_train_types` 包含 `efficient_sft`。当前模型导入专篇明确支持 LoRA；仅在 CLI 帮助中见到 `full` 时，全参权重的产品准入仍待核实。[模型导入专篇](https://docs.bailian.console.aliyun.com/zh/model-studio/model-import)

```bash
[[ "$console_region" == cn-beijing ]] || exit 1
bl cmodel base-models --config "$profile" --console-region "$console_region" --console-site "$console_site" \
  --workspace-id "$workspace_id" --console-switch-agent "$switch_agent" --output json > import-catalog.json
jq -e --arg base "$base_model" '[.items[] | select(.model==$base)] | select(length==1)
  | .[0] | select(.support_train_types|index("efficient_sft")!=null)' import-catalog.json
```

3. **核对源文件。** 由用户完成首次授权和 Bucket 标签 `bailian-datahub-access=read`，复用已核对的读取权限。OSS 非根子目录以 `/` 结尾，权重直接位于该目录，包括 `adapter_model.safetensors`、`adapter_config.json`、`config.json`。归档、冷归档、深度冷归档或 SSE-KMS 源不满足导入条件。LoRA 各层使用相同 rank（8、16、32 或 64），保留原基模的词表和对话模板；视觉模型还须冻结视觉编码器。条件不符时先交付具体缺项。

## 预演、提交与交接

将 `base_model`、`bucket`、`object_key` 和 `display_name` 设为已核值。先检查预演中的 `request.model_name`、`weight_type` 和 `storage_info`。预演的 `precheck.performed` 为假，无法证明源文件可读或目录准入。

```bash
[[ "$console_region" == cn-beijing ]] || exit 1
bl cmodel import --config "$profile" --console-site "$console_site" --console-region "$console_region" \
  --workspace-id "$workspace_id" --console-switch-agent "$switch_agent" --base-model "$base_model" \
  --weight-type lora --bucket "$bucket" --object-key "$object_key" --display-name "$display_name" --dry-run --output json
```

仅当上述已核并获准创建导入任务时，移除 `--dry-run` 提交一次。保存任务 `job_id`、原目录与请求 ID。受理不明时按原时段、源目录与展示名在 `bl cmodel list` 中翻页对账；多个候选时保留待核。

## 核对导入模型的当前状态

只问“当时导入的是哪个模型 ID”，已有成功回执时直接核对下方字段。需要回读原导入任务时，用原空间的 API Key 所属 profile 运行：

```bash
[[ "$console_region" == cn-beijing ]] || exit 1
bl cmodel get --config "$profile" --job-id "$job_id" --output json > import-status.json
```

等待中的任务按同一 ID 复查，失败时以原 `error_code` 复核 OSS 权限、模型文件、基模和 rank。成功状态拼写为 `SUCCESSED`。用原目录和任务 ID 匹配回执，取回当时导入的 `model_name`：

```bash
jq -er --arg id "$job_id" --arg bucket "$bucket" --arg key "$object_key" '
  select(.job_id==$id and .status=="SUCCESSED" and .storage_info.bucket_name==$bucket
         and .storage_info.object_key==$key) | .model_name | strings | select(test("\\S"))' import-status.json
```

要判断现在能否部署，核对原空间「我的模型」中同一模型 ID 的当前状态。当前 CLI 的 `bl cmodel get`、`list`、`watch` 查询导入任务；成功回执可确认模型 ID，不能证明后来 OSS 源文件未变或服务已就绪。[模型状态与操作](https://docs.bailian.console.aliyun.com/zh/model-studio/my-model-center)

| 当前证据 | 下一步 |
| --- | --- |
| 创建成功 | 用该模型 ID [核对可部署方案](overview.md#查精确产物和模板)。已上线服务另用 ModelCode 查就绪与试用。 |
| 已失效，即使旧导入回执成功 | 暂停部署。查看状态提示的变更文件名，核对 OSS 目录中预期使用的权重版本。需要恢复时，按已核实的文件重新导入，再用新任务回执核对模型 ID 和当前状态。 |
| 创建中、创建失败或只有旧回执 | 创建中查原任务，失败查原错误；只有旧回执时可返回当时的模型 ID，将当前可部署性列为待核。 |

若用户要求删除旧导入记录，先核对原模型和关联部署。创建中不可删除；已上线的模型须先下线并核实结果，再按授权删除。删除仅移除百炼侧记录，保留 OSS 源文件；恢复记录需要重新导入。[导入模型的管理与删除](https://docs.bailian.console.aliyun.com/zh/model-studio/model-import)

服务创建和计费需另核。OSS 导入的模型不支持平台增量训练；继续迭代时保留外部父模型，在原训练环境得到新权重后重新导入。

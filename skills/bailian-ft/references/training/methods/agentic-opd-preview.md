# 预演官方 Agentic OPD 工具意图示例

用户给的是官方示例包里的 `tool_intent_agentic_opd`，先读原始 ZIP，核对拟用的学生、教师、数据和资源。此步只需 Python 3 标准库。无需登录、读取 CLI 配置或安装包内 wheel。Agentic OPD 使用自定义 Rollout，Reward 按任务需要加入。[官方示例说明](https://help.aliyun.com/zh/model-studio/opd-agentic-development-guide)

```bash
python3 -I -S -B "${skill_dir:?}/scripts/preview_agentic_opd.py" \
  --package "${example_zip:?}" --student "${student_model:?}" \
  --teacher "${teacher_model:?}" --mtu-count "${requested_mtu:?}"
```

读取标准输出的 JSON。学生、教师和 `requested_mtu` 来自本次方案。`resources` 取自包内提交脚本，`datasets` 列出包内两份数据的条数及摘要。核对 wheel 摘要时请使用从官方入口取得的 ZIP。若准备执行的是修改后的脚本，须另核其实际资源、文件和组件。

| 结果 | 接下来做什么 |
| --- | --- |
| 退出 0，`blockers` 为空 | 交付本地清单。向用户列明本次拟上传的两份数据、拟注册或复用的 Rollout/Reward、空间、资源、费用与提交次数。取得相应授权后再操作。 |
| JSON 含 wheel 摘要阻断，退出 2 | 给出包内 README 声明的摘要和实际摘要，缺失的标为未知。向示例发布方核实版本或重新取得可核验的原包，复查通过后才安装。 |
| 退出 2，脚本容量与本次方案不符 | 同时展示两个值，例如用户选 16、脚本实际传 24。按该师生组合核实布局，复核准备执行的脚本和对应容量的报价，再请用户确认。 |
| 退出 1，包损坏或脚本结构无法识别 | 交付无法读取的项目，向用户取原包或按源码人工核查。保留静态核对范围。 |

**询价与授权。** 按原空间、规格、计费方式和容量[查 MTU 价格](../mtu/commands.md#查规格预付实例和报价)。遇到 `INVALID_COMPONENT` 等业务拒绝，记录报价待核。参考小时价可用于注明假设的估算；函数费另列。已有文件或组件只按原空间可验证的回执复用，避免正式提交时重复上传或重复注册。

**需要验证 SDK 最终请求时。** `AgenticRL.run()` 可能在创建训练之前先注册函数和上传数据。仅拦截最后一次创建仍会写云资源。使用无云凭证、禁止外网的隔离环境，将注册、上传及创建全部接到本地替身，检查最终请求的师生方向、资源、数据角色和组件。合成 ID 仅用于此项验证。缺少隔离条件时，以静态清单交付。正式运行才按[组件提交与回读](opd.md)取得真实回执。

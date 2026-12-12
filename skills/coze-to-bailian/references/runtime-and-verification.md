# 节点运行契约与验收

## 使用真实Schema修复

读取目标平台正常节点的 config、inputParams、outputParams 和 nodeParam，作为当前契约。v3 转换器及已验证修复提供实现参考；不能把某个业务工作流的服务、限制或云端运行观察固化成所有版本规则。

- Script：已核实的百炼节点为无参数 `function main()`／`def main():`，params由运行时注入，return对象key与outputParams对应。迁入的 `async main(args)`、`args.params`、`params=params`及不支持的类型／库逐项改写。不能简单删args包装后假定语义仍相同。JavaScript 的本地语法编译检查不执行源代码，也不能证明运行时依赖可用。
- 数组：仅去除整段可识别的JSON代码围栏后解析完整JSON；预期对象包含数组时读取明确配置的字段。遇到“说明文字加JSON”、混合多个JSON或缺字段时返回明确错误。不要截取第一个`[`到最后一个`]`，也不要从对象只抽file_path导致标题、时长等字段丢失。
- Iterator：确认byArray／byCount、block.nodes／edges、开始结束锚点、当前元素、索引和输出聚合。原转换器记录的`${IteratorId.inputKey}`、1-based索引、`${InnerId.[outputKey]}`需在当前运行时核验。嵌套循环、0／1／多项及对象数组都测试。
- Judge／Classifier：按源条件逐个映射，不凭数字operator猜运算符。每分支和default均有样本；边handle与branch id一致。汇聚空值时按业务要求加firstNotNull，不把空失败伪装成功。
- 输出：与源输出逐项对照，明确返回可编辑草稿、MP4、任务ID还是结构化结果。End、文件、来源和错误字段要覆盖所有路径。
- 时间／批量：单位仅按真实字段契约转换；不看字段名猜秒／毫秒。超限选择有依据的分批／拼接或明确报错，不静默截断。可选后端的20分镜上限、音色和字幕差异不作为通用默认。

## 显式本地补丁

audit输出input_sha256。repairs.json必须携带该SHA，所有替换／删除带expected值。示例只表示格式，实际节点索引从源画布定位并核对id：

```json
{
  "source_sha256": "FROM_AUDIT_SHA256",
  "operations": [
    {"op":"test","path":"/nodes/3/id","value":"ACTUAL_NODE_ID"},
    {"op":"replace","path":"/nodes/3/config/nodeParam/serverCode","expected":"OLD_SERVER_CODE","value":"NEW_SERVER_CODE"},
    {"op":"replace","path":"/nodes/3/config/nodeParam/toolName","expected":"OLD_TOOL_NAME","value":"NEW_TOOL_NAME"}
  ]
}
```

这是受限JSON Pointer补丁，不支持move／copy或根对象替换。新增对象字段须不存在；新增数组项用`-`追加。删除数组项会影响后续索引，先test再按倒序删除或显式replace整段nodes／edges，保持子图与引用一致。脚本只输出修改位置，不打印旧值或新值。

预览成功后`--write`才输出新画布，禁止覆盖原画布或已有输出。不引入新增静态error；已有error允许作为局部修复残留，最终audit为无error还需要运行验收。脚本不猜测修复策略，不直接执行远端保存。

## 重新打包DSL

```bash
python3 scripts/workflow_fix.py pack adapted.template.yml --out adapted.zip
```

校验template内workflow.graph，拒绝确定性error后，按源UTF-8字节生成根部template.yml和md5.txt。打包不证明目标导入入口兼容。打包前还应复核未导出依赖、warning和真实运行。已有输出不会被覆盖。

## 业务响应与异步

`response` 检查嵌套对象、JSON 字符串及 MCP content.text 中的 JSON，输出信号位置与分类，不回显敏感内容。HTTP200／退出码0／isError=false 不作为业务成功。Python 字典响应可用 `scripts/tool-runtime.js` 的显式 `allowPythonLiteral` 受限解析；不能 eval。未知 code 或 status 只记 unconfirmed；服务契约定义的特殊成功码需由 Agent 另外解释并记录依据。

failed和pending可同时出现，整体按failed处理；外层success不能覆盖内层failed／pending。success_candidate仅表示出现已识别的成功信号，`artifact_verified`仍为false；任务ID和URL不证明成品有效。脚本不是所有供应商响应的通用证明器。

异步状态记录：operation、输入摘要、提交是否确认、taskId／traceID、查询参数、当前状态、最后检查时间、产物位置。无明确任务查询契约时不杜撰查询接口。提交结果不明，先核查是否创建；确认未创建后再按授权重提。任务处理中只查询，失败不立即自动重提收费任务。

轮询次数和间隔依据服务SLA及当前任务决定，设置明确上限，长任务用续查断点。凭据错误立即停。签名URL到期用服务提供的刷新／下载机制，按授权存入可访问持久存储；不能用过期URL当交付文件。

## 验收层级

| 层级 | 证据 | 不能据此推出 |
|---|---|---|
| 本地静态 | audit、转换validate、补丁SHA和MD5 | 云端节点能运行 |
| 云端草稿 | 保存业务响应、当前版本和回读compare | 控制台列表可见、已发布 |
| 平台可见 | 退出编辑后在正确空间列表检索打开 | 工具授权、真实产物 |
| 单工具 | 合法最小输入及业务终态，真实返回值 | 整个工作流连线和顺序正确 |
| 完整业务 | 主路径／分支／异常路径及真实成品 | 正式入口已切到该版本 |
| 正式入口 | 指定发布版本、实际入口调用和回退配置 | 其他渠道或未经测的场景也通过 |

多媒体验证同时检查素材数、顺序、时长、音色、语速、字幕和最终文件可取／可播放；本地存在或文件扩展名不能证明内容正确。Skill编写和本地测试不包括自动调用付费服务、发布或迁移外部数据。

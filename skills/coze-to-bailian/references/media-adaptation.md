# 工具响应、异步续接与视频合成

仅在工作流触发工具返回格式、异步任务或多媒体能力适配时读取。不改变用户已选的业务输出；可编辑草稿改成 MP4、换音色、字幕打轴或合成方式有业务差异时先准备可比较方案。

## 可直接使用的通用代码

`scripts/runtime.js`：

- `strictJsonArray(value, {type, field})`：完整 JSON/整段 JSON 围栏、显式包装字段、数组元素类型验证，保留对象字段及顺序。
- `arrayParserScript(options)`：生成可填入百炼 Script 的独立代码，不依赖云端 require。
- `classifyResponse(value)`：嵌套 JSON 与工具文本的失败/处理中/未确认/成功候选分类。
- `normalizedCanvas(value, ignoreLayout)`：按节点 ID/连线比较全部配置，保留循环子图、输入输出和全局配置。

`scripts/tool-runtime.js`：

- `unpackToolResponse(raw, {allowPythonLiteral})`：读取对象或一个 MCP text 结果，展开嵌套 data/result/output，并拦截内层错误。默认 JSON，真实服务返回 Python 字典时显式启用受限字面量解析；不支持表达式、调用、原型字段和超精度整数，不使用 eval。
- `taskOutcome(raw, options)`：配置真实状态字段、任务 ID 字段和成品字段，处理中返回任务 ID 且 result=null；成功也只记 success_candidate，仍须下载/内容验收。
- `normalizeAssetUrl(value, {httpsUpgradeHosts})`：仅对已确认支持 HTTPS 的指定主机升级 HTTP，保留路径及所有签名查询参数。不得把任意 HTTP 域名无依据改成 HTTPS。
- `taskResultScript(options)`：生成包含上述函数的独立 Script；main 读取 params.raw，返回 output。根据下游 Schema 配置 outputParams，不把复杂对象误声明为字符串。

示例只演示生成代码，字段路径必须替换为真实工具契约：

```javascript
const { taskResultScript } = require('./scripts/tool-runtime.js');
const code = taskResultScript({
  allowPythonLiteral: true,
  stateField: 'data.status',
  idField: 'data.task_id',
  resultFields: ['data.video_url'],
  urlFields: ['data.video_url'],
  httpsUpgradeHosts: ['dashscope-result-bj.oss-cn-beijing.aliyuncs.com']
});
// 将 code 写入新文件或已核对节点的 scriptContent；这一步不提交任务。
```

同步工具没有任务状态时，仅在其真实合同明确同步成功并已验证成功信号后配置 synchronous=true；助手仍要求业务对象中的 success/ok 或已识别成功码。该选项不能绕过已有未知状态，状态数字也须按实际服务显式配置。未知业务码需专门适配，不能通过改为通用成功绕过。

## 提交、查询和恢复

记录服务/工具/版本、operation、输入摘要、任务 ID、阶段、查询参数、已有素材和最后检查时间。任务 ID 属于其实际服务，不能跨服务查询。

- 提交前保存状态，禁用无依据的自动重试；响应丢失先查是否已创建。
- PROCESSING、PENDING 等只查询已有任务，有明确上限的轮询用服务 SLA 决定。
- 有已有素材时跳过生成；服务支持幂等键时沿用同一业务键。没有幂等合同就不能承诺重复请求不会收费。
- 查询入口与后续合成/字幕分开；保存 stage，避免查询已完成字幕时再次提交字幕。
- 成功终态必须包含实际成品字段；预览 URL、task_id 或 CLI 退出码不能代替成品验收。
- URL 过期按真实服务的刷新或下载机制处理，保留已生成素材，不因客户端解析/地址校验失败再次生成。

## 按需后端：storyboard-renderer

当现有工具只有视频生成和任务查询，而业务还需要拼接、配音混入与字幕时，可使用 [../assets/storyboard-renderer/README.md](../assets/storyboard-renderer/README.md) 和同目录源码。它只消费已有视频/任务及配音，输出 MP4/SRT/WAV，不提交素材生成任务。

这是已实现的可选后端，不作为所有 Coze 工作流的依赖。实际部署、真实 endpoint、服务令牌、视频查询授权、持久卷和 MCP 注册必须可用；不能把本机路径或 HTTP 命令直接当 stdio 工具配置。Docker 构建、目标部署及云端循环仍须在各自环境验收。

该实现的限制（20 段、640×480、25fps、旁白/字幕和总时长边界）由该后端 README 及代码明确，不是平台通用上限。字幕按段配音时长打轴，不声称逐字 ASR；视频长于配音裁尾，短于配音定格，配音不截断。保持帧顺序和字幕文本，经实际内容检查后交付。

---
source_url: https://help.aliyun.com/zh/model-studio/managed-agents-dynamic-workflow
---

# 动态工作流

在 Managed Agents 中创建、运行和复用动态工作流，支持在会话中生成或手动编写 JavaScript。

动态工作流（Dynamic Workflow）使用 JavaScript 编排多个 Agent 的执行顺序、并行任务和结果汇总。脚本负责描述流程，Agent 负责完成分析、生成、检索等具体工作。

适合使用它的任务包括：多个视角并行研究后统一汇总、逐条处理一批资料、先生成再校验，以及复用已保存的工作流。只有一次简单问答时，直接调用 Agent 即可。

<a id="创建方式"></a>

## 创建方式

在动态工作流列表页，点击**创建动态工作流**，选择创建方式：

<a id="在会话中创建"></a>

### 在会话中创建

1.  选择**在会话中创建**，在**智能体选择**区域选择一个智能体，或点击**新建智能体**。
2.  点击**配置会话**。系统会为该智能体开启工作流创建能力，保存为新的智能体版本，并打开会话配置页。
3.  在会话配置页确认智能体和环境，进入会话后描述任务。Agent 在执行过程中生成工作流。
4.  确认工作流后保存，后续可在动态工作流列表中复用。

<a id="手动编写脚本"></a>

### 手动编写脚本

1.  选择**手动编写脚本**，填写工作流名称和描述，点击**创建并编写脚本**。
2.  在编辑页填写 JavaScript 脚本；需要约束输入时，在**字段结构**中添加字段。
3.  点击**保存**，生成已发布版本。

<a id="脚本快速开始"></a>

## 脚本快速开始

下面的脚本读取输入并返回结果，不调用 Agent，适合先验证输入和输出。

<a id="code-block"></a>

```javascript
export const meta = {
  name: 'hello-workflow',
  description: '读取主题并返回结果'
}

const topic = args.topic || 'Dynamic Workflow'
return { message: '你好，' + topic }
```

运行时传入的 `args`：

<a id="code-block-2"></a>

```json
{ "topic": "产品调研" }
```

返回结果：

<a id="code-block-3"></a>

```json
{ "message": "你好，产品调研" }
```

脚本由三部分组成：第一条语句声明 `meta`，正文通过 `args` 读取输入，最后用 `return` 返回 JSON 对象。正文支持顶层 `await` 和 `return`，不需要再包一层函数，也不写 `export default`。

<a id="脚本结构"></a>

## 脚本结构

<a id="声明-meta"></a>

### 声明 meta

<a id="code-block-4"></a>

```javascript
export const meta = {
  name: 'research-and-review',
  description: '并行研究、交叉校验、汇总结论',
  phases: [
    { title: '研究', detail: '从不同角度收集信息' },
    { title: '校验', detail: '检查结论是否有依据' },
    { title: '汇总', detail: '整理最终建议' }
  ]
}

return { ready: true }
```

-   `name` 必填，使用非空字符串。
-   `description` 可选，使用字符串。
-   `phases` 可选，使用对象数组。每项必须有非空 `title`，可以有 `detail`，标题不能重复。
-   `meta` 必须直接写成静态字面量，不能引用变量、调用函数或使用对象展开。正文不能读取或修改 `meta`。
-   注释和空行可以出现在 `meta` 前面，其他语句不能放在前面。

<a id="读取-args-并返回对象"></a>

### 读取 args 并返回对象

`args` 是调用方传入的 JSON 对象，没有名为 `input` 的内置输入变量。`args` 及其嵌套数据只读，需要排序或修改时先复制，例如 `const items = [...args.items]`。

最终返回值必须是 JSON 对象，可以是 `{}`，也可以包含嵌套对象、数组、字符串、数字、布尔值和 `null`。不能直接返回数组、字符串或 `null`；需要返回数组时用 `return { items }` 包装。数据中不能包含 `undefined`、函数、BigInt、NaN、Infinity 或循环引用。

<a id="内置函数"></a>

## 内置函数

| 函数 | 用法与返回值 |
| --- | --- |
| `agent(prompt, options?)` | 执行一个子 Agent，等待后取得文本或结构化结果。 |
| `parallel([fn1, fn2, ...])` | 并行执行函数数组，等待全部分支后按原顺序返回结果数组。 |
| `pipeline(items, stage1, stage2, ...)` | 不同条目并行处理，同一条目的各个步骤依次执行，返回结果数组。 |
| `workflow(ref, childArgs?)` | 调用已绑定的工作流，等待后返回其结果对象。参数默认是 `{}`。 |
| `phase(title)` | 标记当前执行阶段，不等待业务任务完成。 |
| `log(value)` | 记录运行日志，参数为字符串或 JSON 对象。 |

`agent()`、`workflow()`、`parallel()` 和 `pipeline()` 返回 Promise，必须等待其完成，不能发起任务后直接结束脚本。`phase()` 和 `log()` 可以直接调用，也可以加 `await` 等待记录完成。它们不能接收回调函数；`log()` 不接受数组，可写成 `log({ items })`。日志用于运行诊断，不作为页面阶段事件展示。

<a id="调用-agent"></a>

## 调用 Agent

<a id="基本用法"></a>

### 基本用法

<a id="code-block-5"></a>

```javascript
export const meta = { name: 'summarize-topic' }

const summary = await agent(
  '请用中文概括下面的主题，并列出需要核实的信息：' + args.topic,
  { label: '主题概括' }
)
return { summary }
```

不设置 `schema` 时，`summary` 是字符串。子 Agent 使用独立的执行上下文，不会自动获得主会话的完整历史。需要把任务、必要资料和要求写入 `prompt`。子 Agent 不会装配动态工作流工具或提示词。

`options` 支持以下字段，不要自行增加 `timeout`、`tools` 等参数。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `agent_id` | string | 可选，指定本次调用的 Agent ID。显式指定时，Agent 必须是当前调用身份有权访问的资源。省略时使用 Session 默认 Agent；内联脚本需配置 `inline_agents.type=enabled`，复用已发布 Workflow 时不受该开关限制。 |
| `label` | string | 可选，非空调用标签，用于区分调用，不影响任务执行逻辑。 |
| `phase` | string | 可选，非空阶段标题。与当前阶段不同时会切换阶段。 |
| `schema` | object | 可选，子 Agent 结构化返回值的 JSON Schema。 |
| `model` | string | 可选，覆盖本次子 Agent 使用的模型，需使用服务支持的模型名称。 |

需要调用特定 Agent 时，在第二个参数中设置 `agent_id`。请从 Agent 配置或资源列表获取真实标识，不要使用示例占位符。省略 `agent_id` 也不表示创建了一套独立的新 Agent 配置。

<a id="结构化输出"></a>

### 结构化输出

<a id="code-block-6"></a>

```javascript
export const meta = { name: 'structured-research' }

const report = await agent(
  '分析主题，输出结论和需要核实的风险：' + args.topic,
  {
    schema: {
      type: 'object',
      properties: {
        conclusion: { type: 'string', description: '中文结论' },
        risk: { type: 'string', description: '不确定信息和风险' }
      },
      required: ['conclusion', 'risk']
    }
  }
)

return { conclusion: report.conclusion, risk: report.risk }
```

设置 `schema` 后，返回值已经解析并校验：对象 Schema 返回对象，数组 Schema 返回数组。不要对它使用 `JSON.parse(report)`、`report.match()`、`report.replace()` 或 Markdown 清理。需要传给下一个 Agent 时，用 `JSON.stringify(report)` 转成 `prompt` 中的文本。

结构化结果不符合 Schema 时，调用会失败，不会自动退回字符串。工作流最终仍需返回对象，例如数组结果应写成 `return { reports }`。

<a id="并行研究并汇总"></a>

## 并行研究并汇总

适用于市场分析、方案评审等需要多个独立视角的任务。先确保 Session 已绑定可用的默认 Agent，并允许脚本使用它。

运行时的 `args` 示例：

<a id="code-block-7"></a>

```json
{ "topic": "面向中小企业的客服产品", "material": "这里填写调研资料和已知事实" }
```

<a id="code-block-8"></a>

```javascript
export const meta = {
  name: 'parallel-research',
  description: '并行分析需求和风险，校验后汇总',
  phases: [
    { title: '研究', detail: '并行分析需求与风险' },
    { title: '校验', detail: '区分事实与推测' },
    { title: '汇总', detail: '给出可执行建议' }
  ]
}

await phase('研究')
const context = JSON.stringify({ topic: args.topic, material: args.material })
const reports = await parallel([
  () => agent('分析客户需求和产品机会，标明依据：' + context, { label: '需求分析' }),
  () => agent('分析竞争风险和落地难点，标明不确定性：' + context, { label: '风险分析' })
])

if (reports.some(report => report === null)) {
  throw new Error('研究分支失败，请检查运行错误后再执行')
}

await phase('校验')
const verified = await agent(
  '交叉检查以下报告，指出矛盾、缺少证据的结论和需要补充的资料：' + JSON.stringify(reports),
  { label: '交叉校验' }
)

await phase('汇总')
const summary = await agent(
  '结合报告和校验意见，用中文给出结论及行动建议：' + JSON.stringify({ reports, verified }),
  { label: '最终汇总' }
)

await log({ message: '研究与汇总完成', report_count: reports.length })
return { reports, verified, summary }
```

`parallel()` 接收的是函数：`[() => agent('任务A'), () => agent('任务B')]`。不能写成 `[agent('任务A'), agent('任务B')]`，后者是已发起调用的 Promise 数组。结果数组与函数数组顺序对应，不按完成先后排序。

`phase()` 只标记进度，不建立任务依赖。真正的依赖由 `await` 和数据传递表达，例如校验必须在 `await parallel(...)` 之后。

<a id="批量处理"></a>

## 批量处理

当每份资料都需要先提炼、再生成建议时，用 `pipeline` 表达每条资料的处理步骤。不同资料并行执行，同一份资料按步骤顺序执行。

传入的 `args` 示例：

<a id="code-block-9"></a>

```json
{ "items": ["第一份资料正文", "第二份资料正文"] }
```

<a id="code-block-10"></a>

```javascript
export const meta = { name: 'batch-review' }

const results = await pipeline(
  args.items,
  item => agent('提炼以下资料的核心信息：' + item),
  (outline, originalItem) => agent(
    '结合原文和提炼结果，给出三条建议：' + JSON.stringify({ originalItem, outline })
  )
)

const failedCount = results.filter(result => result === null).length
return { results, failed_count: failedCount }
```

每个步骤接收 `(上一阶段结果, 原始条目)`，第一步的上一阶段结果就是原始条目，不提供第三个索引参数。结果保持原条目顺序。不要给 `pipeline` 追加并发配置对象，实际并发由服务端控制。

<a id="复用已保存的工作流"></a>

## 复用已保存的工作流

复用前，需要把工作流的 `id` 与固定 `version` 绑定到 Agent，并开启复用开关。

<a id="code-block-11"></a>

```json
{
  "multiagent": {
    "type": "coordinator",
    "reuse_workflows": {
      "type": "enabled",
      "workflows": [
        { "id": "wf_01M7RMD9PRNVEPY2QKW1MA36TE", "version": 1 }
      ]
    }
  }
}
```

> **说明**
>
> 更新已有 Agent 时，在 `multiagent` 中一并发送需要保留的 `agents` 与 `workflows`；以上片段只展示复用字段。

在脚本中用 `workflow()` 调用已绑定的工作流：

<a id="code-block-12"></a>

```javascript
export const meta = { name: 'reuse-research' }

const research = await workflow('wf_01M7RMD9PRNVEPY2QKW1MA36TE', { topic: args.topic })
const summary = await agent('请概括这份研究的关键结论：' + JSON.stringify(research))
return { research, summary }
```

`workflow()` 的第一个参数是已绑定的工作流 ID，第二个参数必须是 JSON 对象，字段应符合目标工作流的输入约定。返回值是目标工作流最终 `return` 的对象。绑定只使用 `id` 与 `version`，调用时按绑定版本执行。示例中的 ID 不能原样运行，需替换为已绑定资源的真实标识。

复用已发布工作流时，复用的工作流中的 Agent 调用跳过调用方的 Agent 使用限制（默认 Agent、`inline_agents` 与 `predefined_agents`），仍执行工作空间和资源可用性校验。

<a id="配置内联脚本与复用"></a>

### 配置内联脚本与复用

Agent 的 `multiagent` 中还有一组内联脚本配置：

| 字段 | 说明 |
| --- | --- |
| `workflows.type` | `enabled` 允许主 Agent 生成并提交内联脚本；`disabled` 或不传表示关闭。 |
| `workflows.inline_agents.type` | `enabled` 允许内联脚本使用 Session 默认 Agent；缺省为 `disabled`。 |
| `workflows.predefined_agents` | 内联脚本可调用的固定 Agent 版本列表，最多 20 项，同一列表中的 `id` 不能重复。启用内联脚本且禁用默认 Agent 时不能为空。 |

两个开关可以独立开启：

| 内联脚本 | 复用工作流 | 能力 |
| --- | --- | --- |
| 关闭 | 关闭 | 主 Agent 不装配动态工作流工具或提示词。 |
| 开启 | 关闭 | 允许模型生成并提交内联脚本。 |
| 关闭 | 开启 | 允许调用已绑定的工作流固定发布版本。 |
| 开启 | 开启 | 同时支持内联脚本与固定版本复用。 |

仅开启复用不要求配置 `predefined_agents` 或启用 `inline_agents`。关闭开关可以保留已有绑定。修改 Agent 后，新 Session 使用新的 Agent 版本，已有 Session 不自动切换配置。Agent 配置的完整字段见 [创建 Agent](../../../../application-api-reference/managed-agents-api/agent-api/agent-create.md)。

<a id="input-schema-的作用"></a>

### input\_schema 的作用

创建工作流时可以省略 `input_schema`，脚本仍通过 `args` 读取参数。需要明确约束调用方输入时，单独配置标准 JSON Schema：

<a id="code-block-13"></a>

```json
{
  "type": "object",
  "properties": {
    "topic": { "type": "string", "description": "需要研究的主题" }
  },
  "required": ["topic"]
}
```

`input_schema` 约束传入工作流的 `args`，`agent(..., { schema })` 约束某次 Agent 的返回值。二者用途不同，都不是 `prompt`。调用方仍需传入实际数据，例如 `{"topic": "客服产品"}`，不能把 Schema 当作数据传入。服务端按 `args` 原结构提交，不转换参数类型，也不自动填充 `default`。

<a id="运行限制"></a>

## 运行限制

正文可以使用变量、对象、数组、模板字符串、函数、条件分支、循环、`try/catch`、`JSON.parse/stringify` 和常见数组方法。循环应有明确上限，每次 Agent 或工作流调用都应等待结果。

| 不支持的写法或能力 | 应如何处理 |
| --- | --- |
| TypeScript 类型、Markdown 代码围栏作为脚本内容 | 提交纯 JavaScript 源码，复制示例时不要包含围栏。 |
| `import`、`require` 和其他 `export` | 只保留开头的 `export const meta`，使用内置函数。 |
| `console.log` | 使用 `log('信息')` 或 `log({ key: 'value' })`。 |
| `fetch`、浏览器页面接口、Node.js 模块、文件、进程、环境变量、Shell | 把具体业务操作交给已配置相应能力的 Agent，脚本负责流程编排。 |
| `eval`、`Function` 等动态代码执行 | 直接编写确定的流程逻辑。 |
| 定时器、后台任务 | 使用等待子调用的顺序表达依赖，不创建脱离脚本的后台工作。 |
| `Date.now()`、无参 `new Date()`、`Math.random()`、`crypto` | 需要当前时间或随机标识时，由调用方通过 `args` 传入。 |

可以解析明确的日期值，例如 `new Date(args.timestamp)`，前提是调用方已提供有效时间值。不要依赖脚本自己读取当前时间。

服务端控制并发、Agent 启动数量、嵌套深度和执行时长。达到并发额度时调用会排队，超出其他运行限制可能失败。不要通过脚本绕过配额，也不要捕获异常后默认任务已成功。

<a id="失败处理与提交检查"></a>

## 失败处理与提交检查

直接 `await agent(...)` 或 `await workflow(...)` 失败时会抛出异常。`parallel`、`pipeline` 对普通的非致命子任务失败返回对应位置的 `null`，需要检查后决定是否使用剩余结果。取消、超时等致命错误仍会使整个 Run 失败，不能通过 `try/catch` 将其变为成功。

提交前检查：

1.  第一条语句是静态的 `export const meta`，`name` 非空，阶段使用 `{ title, detail? }` 对象。
2.  从 `args` 读取输入，需要的资料已明确写入各次 `agent()` 的 `prompt`。
3.  全部子调用都有 `await`，并行任务使用函数数组。
4.  使用 `schema` 时直接读取对象字段，不对对象调用字符串方法。
5.  检查并行或批处理结果中的 `null`，最终 `return` 一个 JSON 对象。
6.  引用真实且可用的 Agent、已绑定的工作流，先用少量输入测试，再扩大批量。

保存前的语法校验可以发现语法和禁用能力问题，但不能证明业务结果正确。运行成功应以 Run 的最终成功状态及结果为准，不能只根据提交成功判断。

<a id="相关文档"></a>

## 相关文档

-   [Dynamic Workflow API](../../../../application-api-reference/managed-agents-api/dynamic-workflow-api.md)：创建、更新、归档和版本查询。
-   [创建 Agent](../../../../application-api-reference/managed-agents-api/agent-api/agent-create.md)：配置 `multiagent.workflows` 与 `multiagent.reuse_workflows`。
-   [多智能体协作](managed-agents-multiagent.md)：配置 coordinator 编队。

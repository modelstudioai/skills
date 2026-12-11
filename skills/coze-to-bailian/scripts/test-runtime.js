'use strict';
const assert = require('assert/strict');
const vm = require('vm');
const fs = require('fs'), os = require('os'), path = require('path');
const { spawnSync } = require('child_process');
const E = require('./coze2bailian.js');
const R = require('./runtime.js');
const T = require('./tool-runtime.js');
let passed = 0;
function test(name, fn) { fn(); passed++; console.log('PASS ' + name); }
function plain(value) { return JSON.parse(JSON.stringify(value)); }
function run(code, params) { return plain(vm.runInNewContext(code + '\nmain();', { params }, { timeout: 1000 })); }
function base(middle = []) {
  const nodes = [{ id: 's', type: 'start', title: 'Start', parameters: { node_outputs: { query: { type: 'string' } } } }, ...middle,
    { id: 'e', type: 'end', title: 'End', parameters: { content: { value: { content: 'done' } } } }];
  return { nodes, edges: nodes.slice(1).map((n, i) => ({ source_node: nodes[i].id, target_node: n.id })) };
}
function loop(bodyType = 'code') {
  return { id: 'loop', type: 'loop', title: 'Loop', parameters: { loopType: 'array', loopCount: { value: { content: 10 } },
    node_inputs: [{ name: 'items', input: { type: 'list', items: { type: 'object', properties: { title: { type: 'string' }, duration: { type: 'number' } } }, value: { ref_node: 'llm', path: 'output' } } }], node_outputs: {} },
    nodes: [{ id: 'body', type: bodyType, title: 'Body', parameters: { language: 5, code: 'function main(){return {result:params.item};}',
      node_inputs: [{ name: 'item', input: { value: { ref_node: 'loop', path: 'items' } } }], node_outputs: { result: { type: 'object' } } } }],
    edges: [{ source_node: 'loop', target_node: 'body' }, { source_node: 'body', target_node: 'loop' }] };
}
const llm = { id: 'llm', type: 'llm', title: 'LLM', parameters: { llmParam: [], node_outputs: { output: { type: 'string' } } } };

test('对象数组保留全部字段、重复项和顺序', () => {
  const items = [{ title: 'a', duration: 2, file_path: 'one' }, { title: 'a', duration: 2, file_path: 'one' }];
  assert.deepEqual(R.strictJsonArray(JSON.stringify(items), { type: 'Array<Object>' }), items);
});
test('完整 JSON 围栏可解析', () => assert.deepEqual(R.strictJsonArray('```json\n["a"]\n```', { type: 'Array<String>' }), ['a']));
test('0 项及多项数组不被截断', () => {
  assert.deepEqual(R.strictJsonArray('[]', { type: 'Array<String>' }), []);
  assert.equal(R.strictJsonArray(JSON.stringify(Array(30).fill('a')), { type: 'Array<String>' }).length, 30);
});
test('显式包装字段可以解析', () => assert.equal(R.strictJsonArray('{"data":{"items":[{"title":"a"}]}}', { type: 'Array<Object>', field: 'data.items' })[0].title, 'a'));
test('说明文字加 JSON 不被截取后接受', () => assert.throws(() => R.strictJsonArray('说明 ["a"]', { type: 'Array<String>' })));
test('多个 JSON、缺字段、错误类型明确失败', () => {
  for (const value of ['["a"] ["b"]', '{"items":[]}', '[{"title":"a"}]']) assert.throws(() => R.strictJsonArray(value, { type: 'Array<String>' }));
});
test('嵌套数组逐层验证元素类型', () => {
  assert.deepEqual(R.strictJsonArray('[[1,2],[]]', { type: 'Array<Array<Integer>>' }), [[1,2],[]]);
  assert.throws(() => R.strictJsonArray('[[1,"wrong"]]', { type: 'Array<Array<Integer>>' }));
  assert.throws(() => R.strictJsonArray('[]', { type: 'Array<Unsupported>' }));
});
test('生成的数组 Script 可独立执行', () => assert.deepEqual(run(R.arrayParserScript({ type: 'Array<Object>' }), { input: '[{"title":"a","duration":1}]' }).output, [{ title: 'a', duration: 1 }]));
test('转换器保留对象数组 Schema 并能执行解析节点', () => {
  const result = E.convert(base([llm, loop()]));
  const parser = result.out.workflow.graph.nodes.find(n => n.name === '严格解析数组');
  assert.equal(parser.config.outputParams[0].type, 'Array<Object>');
  assert.equal(parser.config.outputParams[0].properties[1].key, 'duration');
  assert.deepEqual(run(parser.config.nodeParam.scriptContent, { input: '[{"title":"a","duration":2}]' }).output, [{ title: 'a', duration: 2 }]);
  assert.deepEqual(E.validate(result.out), []);
});
test('数组包装字段映射进入实际生成 Script', () => {
  const result = E.convert(base([llm, loop()]), { arrayFields: { 'loop.items': 'shots' } });
  const parser = result.out.workflow.graph.nodes.find(n => n.name === '严格解析数组');
  assert.equal(run(parser.config.nodeParam.scriptContent, { input: '{"shots":[{"title":"a"}]}' }).output[0].title, 'a');
});
test('循环内 Unknown 可原位映射并保持引用', () => {
  const result = E.convert(base([llm, loop('plugin')]), { allowUnknown: true });
  const item = result.unknown[0];
  const mapped = E.applyMapping(result.out, item.bailianId, { bailianType: 'Script', config: { inputParams: [], outputParams: [{ key: 'result', type: 'Object' }], nodeParam: { scriptType: 'javascript', scriptContent: 'function main(){return {result:{}};}' } } });
  assert(!JSON.stringify(mapped.out).includes(item.bailianId));
  assert.deepEqual(E.validate(mapped.out), []);
});
test('未知节点 mapping 保留自引用 ID 更新', () => {
  const result = E.convert(base([{ id: 'p', type: 'plugin', title: 'P', parameters: { node_outputs: { result: { type: 'string' } } } }]), { allowUnknown: true });
  const id = result.unknown[0].bailianId;
  const mapped = E.applyMapping(result.out, id, { bailianType: 'Script', config: { inputParams: [], outputParams: [{ key: 'result' }], nodeParam: { scriptType: 'javascript', scriptContent: 'function main(){return {result:"' + id + '"};}' } } });
  assert(!JSON.stringify(mapped.out).includes(id));
});
test('嵌套循环节点保留真实子图', () => {
  const outer = loop();
  const inner = { ...loop(), id: 'inner', title: 'Inner' };
  inner.nodes[0].id = 'innerbody';
  inner.parameters.node_inputs[0].input.value = [];
  inner.nodes[0].parameters.node_inputs = [];
  inner.edges = [{ source_node: 'inner', target_node: 'innerbody' }, { source_node: 'innerbody', target_node: 'inner' }];
  outer.nodes = [inner]; outer.edges = [{ source_node: 'loop', target_node: 'inner' }, { source_node: 'inner', target_node: 'loop' }];
  const result = E.convert(base([llm, outer]));
  const outerTarget = result.out.workflow.graph.nodes.find(n => n.type === 'Iterator');
  const nested = outerTarget.config.nodeParam.block.nodes.find(n => n.type === 'Iterator');
  assert(nested.config.nodeParam.block.nodes.some(n => n.type === 'Script'));
  assert.deepEqual(E.validate(result.out), []);
});
test('跨子图边和重复节点不会通过验证', () => {
  const result = E.convert(base([llm, loop()])).out;
  const graph = result.workflow.graph;
  const iterator = graph.nodes.find(n => n.type === 'Iterator');
  graph.edges.push({ source: graph.nodes[0].id, target: iterator.config.nodeParam.block.nodes[0].id });
  assert(E.validate(result).length);
  graph.edges.pop(); graph.nodes.push(graph.nodes[0]); assert(E.validate(result).length);
});
test('returnVariables 保留实际结束输出', () => {
  const doc = base(); doc.nodes[1].parameters = { terminatePlan: 'returnVariables', node_inputs: [{ name: 'answer', input: { value: { ref_node: 's', path: 'query' } } }] };
  const end = E.convert(doc).out.workflow.graph.nodes.find(n => n.type === 'End');
  assert.equal(end.config.nodeParam.outputType, 'json'); assert.equal(end.config.nodeParam.jsonParams[0].value, '${sys.query}');
});
test('Python dot params 包装不生成自赋值', () => {
  const node = { id: 'c', type: 'code', title: 'Code', parameters: { language: 3, code: 'async def main(args):\n    params = args.params\n    return {"result": params["x"]}', node_outputs: { result: { type: 'string' } } } };
  const code = E.convert(base([node])).out.workflow.graph.nodes.find(n => n.type === 'Script').config.nodeParam.scriptContent;
  assert(!code.includes('params = params')); assert(code.includes('def main():'));
});
test('JS args.params 适配为可运行 main', () => {
  const node = { id: 'c', type: 'code', title: 'Code', parameters: { language: 5, code: 'async function main(args){ const params=args.params; return {result:params.x}; }', node_outputs: { result: { type: 'string' } } } };
  const code = E.convert(base([node])).out.workflow.graph.nodes.find(n => n.type === 'Script').config.nodeParam.scriptContent;
  assert.equal(run(code, { x: 'a' }).result, 'a');
});
test('真实 await 不被伪转换为同步成功', () => {
  const node = { id: 'c', type: 'code', title: 'Code', parameters: { language: 5, code: 'async function main({params}) {return {result:await fetch(params.url)};}', node_outputs: { result: { type: 'string' } } } };
  const result = E.convert(base([node])).out;
  assert(R.blockingConfig(result).some(x => x.kind === 'source_entrypoint_unadapted'));
});
test('Python await 保留合法异步入口并阻止直接保存', () => {
  const node = { id: 'c', type: 'code', title: 'Code', parameters: { language: 3, code: 'async def main(args):\n    params = args.params\n    return {"result": await fetch(params["url"])}', node_outputs: { result: { type: 'string' } } } };
  const result = E.convert(base([node])).out;
  const code = result.workflow.graph.nodes.find(n => n.type === 'Script').config.nodeParam.scriptContent;
  assert(code.includes('async def main():')); assert(!code.includes('args.params'));
  assert(R.blockingConfig(result).some(x => x.kind === 'source_entrypoint_unadapted'));
});
test('外层成功不覆盖 MCP 内层 401', () => assert.equal(R.classifyResponse({ success: true, content: [{ type: 'text', text: '{"code":401,"errorMessage":"APIKEY错误"}' }] }).state, 'failed'));
test('内层 failed、pending 和未知状态独立判断', () => {
  assert.equal(R.classifyResponse({ success: true, data: { failed: true } }).state, 'failed');
  assert.equal(R.classifyResponse({ success: true, data: { status: 'PROCESSING' } }).state, 'pending');
  assert.equal(R.classifyResponse({ success: true, status: 3 }).state, 'unconfirmed');
});
test('合法 Python 字典保留字符串内容', () => assert.equal(T.unpackToolResponse("{'code': 200, 'message': \"don't rewrite\", 'flag': True, 'optional': None}", { allowPythonLiteral: true }).message, "don't rewrite"));
test('Python 字典表达式、重复/原型字段和超精度整数拒绝', () => {
  for (const text of ["{'x': __import__('os').system('anything')}", "{'__proto__': {}}", "{'x': 1, 'x': 2}", "{'id': 9007199254740993}"]) assert.throws(() => T.unpackToolResponse(text, { allowPythonLiteral: true }));
});
test('多条 MCP text 不拼接', () => assert.throws(() => T.unpackToolResponse({ content: [{ type: 'text', text: '{}' }, { type: 'text', text: '{}' }] })));
test('HTTP 升级仅对确认主机且保持签名参数', () => {
  const url = 'http://dashscope-result-bj.oss-cn-beijing.aliyuncs.com/file?signature=a%2Bb&Expires=10';
  assert.equal(T.normalizeAssetUrl(url, { httpsUpgradeHosts: ['dashscope-result-bj.oss-cn-beijing.aliyuncs.com'] }), 'https:' + url.slice(5));
  assert.throws(() => T.normalizeAssetUrl('http://unverified.example.com/file'));
});
test('任务处理中屏蔽预览 URL 并保留任务 ID', () => {
  const result = T.taskOutcome({ status: 'PROCESSING', task_id: 't1', video_url: 'https://example.com/preview' }, { resultFields: ['video_url'] });
  assert.equal(result.state, 'pending'); assert.equal(result.result, null); assert.equal(result.task_id, 't1');
});
test('成功终态缺产物、失败或未确认状态均拒绝', () => {
  for (const value of [{ status: 'SUCCEEDED' }, { status: 'FAILED' }, { status: 3, video_url: 'https://example.com/a' }, { status: 'PROCESSING' }]) assert.throws(() => T.taskOutcome(value, { resultFields: ['video_url'] }));
});
test('同步工具必须没有状态且有业务成功信号', () => {
  const options = { synchronous: true, resultFields: ['video_url'] };
  assert.equal(T.taskOutcome({ success: true, video_url: 'https://example.com/a' }, options).state, 'success_candidate');
  for (const status of [3, 0, '', null, 'UNKNOWN']) assert.throws(() => T.taskOutcome({ success: true, status, video_url: 'https://example.com/a' }, options));
  assert.throws(() => T.taskOutcome({ video_url: 'https://example.com/a' }, options));
});
test('任务结果 Script 可脱离 Node 模块执行', () => {
  const code = T.taskResultScript({ stateField: 'status', idField: 'task_id', resultFields: ['video_url'], urlFields: ['video_url'] });
  const result = run(code, { raw: '{"status":"SUCCEEDED","task_id":"t1","video_url":"https://example.com/a"}' }).output;
  assert.equal(result.state, 'success_candidate'); assert.equal(result.artifact_verified, false);
});
test('完整回读比较发现相同数量下的配置变化', () => {
  const a = E.convert(base()).out; const b = plain(a); b.workflow.graph.nodes.reverse();
  assert.deepEqual(R.normalizedCanvas(a, true), R.normalizedCanvas(b, true));
  b.workflow.graph.nodes[0].config.nodeParam.textTemplate = 'changed';
  assert.notDeepEqual(R.normalizedCanvas(a, true), R.normalizedCanvas(b, true));
});
test('字面凭据和未绑定知识库阻止保存且不回显原值', () => {
  const graph = E.convert(base()).out;
  graph.workflow.graph.nodes[0].config.authorization = 'credential-fixture-do-not-log';
  const findings = R.blockingConfig(graph); assert(findings.length); assert(!JSON.stringify(findings).includes('credential-fixture-do-not-log'));
});
test('JavaScript 语法错误被拦截且检查不执行源代码', () => {
  const graph = E.convert(base()).out;
  graph.workflow.graph.nodes.push({ id: 'Script_syntax', type: 'Script', config: { nodeParam: { scriptType: 'javascript', scriptContent: 'function main( {' } } });
  assert(R.blockingConfig(graph).some(x => x.kind === 'script_syntax_invalid'));
  graph.workflow.graph.nodes.at(-1).config.nodeParam.scriptContent = 'throw new Error("must not run"); function main(){return {output:1};}';
  assert(!R.blockingConfig(graph).some(x => x.kind === 'script_syntax_invalid'));
});
test('ZIP 内容损坏或虚报大小均失败', () => {
  const original = E.zipStore([{ name: 'workflow/main.yaml', data: Buffer.from('name: fixture') }]);
  assert.equal(E.unzip(original).get('workflow/main.yaml').toString(), 'name: fixture');
  const corrupt = Buffer.from(original); corrupt[30 + Buffer.byteLength('workflow/main.yaml')] ^= 1;
  assert.throws(() => E.unzip(corrupt), /CRC/);
  const wrongSize = Buffer.from(original); wrongSize.writeUInt32LE(1, original.indexOf(Buffer.from([0x50,0x4b,0x01,0x02])) + 24);
  assert.throws(() => E.unzip(wrongSize), /大小|CRC/);
});
test('ZIP 重复条目、越界目录和截断包均失败', () => {
  const entries = [{ name: 'same', data: Buffer.from('a') }, { name: 'same', data: Buffer.from('b') }];
  assert.throws(() => E.unzip(E.zipStore(entries)), /重复/);
  const original = E.zipStore([entries[0]]), invalid = Buffer.from(original);
  invalid.writeUInt32LE(0xffffff00, invalid.length - 22 + 16);
  assert.throws(() => E.unzip(invalid), /范围/);
  assert.throws(() => E.unzip(original.subarray(0, original.length - 1)));
});
test('YAML CLI 错误不回显源文本', () => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'coze-invalid-yaml-'));
  const file = path.join(directory, 'invalid.yaml');
  fs.writeFileSync(file, 'private_fixture_marker: [oops\n');
  const result = spawnSync(process.execPath, [path.join(__dirname, 'coze2bailian.js'), file, path.join(directory, 'out.zip')], { encoding: 'utf8' });
  assert.equal(result.status, 1); assert(!result.stderr.includes('private_fixture_marker')); assert(!fs.existsSync(path.join(directory, 'out.zip')));
});
test('显式 overwrite 也不能覆盖源文件的硬链接', () => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'coze-preserve-source-'));
  const source = path.join(directory, 'source.yaml'), alias = path.join(directory, 'alias.zip');
  const original = E.yaml.dump(base()); fs.writeFileSync(source, original); fs.linkSync(source, alias);
  const result = spawnSync(process.execPath, [path.join(__dirname, 'coze2bailian.js'), source, alias, '--overwrite'], { encoding: 'utf8' });
  assert.equal(result.status, 1); assert.equal(fs.readFileSync(source, 'utf8'), original); assert(!fs.existsSync(path.join(directory, 'alias.template.yml')));
});
console.log('\nRuntime regressions passed: ' + passed);

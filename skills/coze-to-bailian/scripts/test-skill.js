'use strict';
/* 纯 skill 流程自检（无需 webapp / API key / LLM）：
 * covered 直转 + validate + 未知节点 allow-unknown→apply→validate→repack（agent 模拟映射）。
 * 运行: node scripts/test-skill.js   （需 js-yaml：npm install 或 NODE_PATH 借用） */
const fs = require('fs'); const path = require('path'); const os = require('os'); const crypto = require('crypto');
const { execFileSync } = require('child_process');
const yaml = require('js-yaml');
const E = require('./coze2bailian.js');
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'coze-skilltest-'));
const cli = path.join(__dirname, 'coze2bailian.js');
const run = (args) => execFileSync(process.execPath, [cli, ...args], { encoding: 'utf8', env: process.env });
const sample = path.join(__dirname, '..', 'examples', 'sample-coze.yaml');
let pass = 0, fail = 0;
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); c ? pass++ : fail++; };

console.log('--- 1) covered 直转 ---');
const covOut = run([sample, path.join(dir, 'cov.zip')]);
ok(/节点=24 边=33 .*未知=0/.test(covOut), 'covered 24/33 未知0');
ok(/校验通过/.test(run(['validate', path.join(dir, 'cov.template.yml')])), 'covered validate 通过');
const covTpl = yaml.load(fs.readFileSync(path.join(dir, 'cov.template.yml'), 'utf8'));
const ret = covTpl.workflow.graph.nodes.find(n => n.type === 'Retrieval');
ok(!!ret, 'covered 含 Retrieval');
const retIn = Object.fromEntries(ret.config.inputParams.map(p => [p.key, p.value]));
ok(retIn.imageList === '${sys.imageList}', 'Retrieval imageList→${sys.imageList}');
ok(retIn.content === '${sys.query}', 'Retrieval content→${sys.query}');
const retScene = ret.config.nodeParam.scene_config;
ok(['image', 'document', 'table'].every(k => retScene[k]) && !retScene.multimedia, 'Retrieval scene 三类无 multimedia');
ok(ret.config.nodeParam.search_mode === 'direct_search', 'Retrieval search_mode=direct_search');

console.log('--- 2) 未知节点 allow-unknown ---');
const doc = yaml.load(fs.readFileSync(sample, 'utf8'));
const k = doc.nodes.find(n => n.type === 'knowledge');
k.type = 'database'; k.parameters = { sql: 'select 1' };
const unk = path.join(dir, 'unk.yaml'); fs.writeFileSync(unk, yaml.dump(doc));
const unkOut = run([unk, path.join(dir, 'unk.zip'), '--allow-unknown']);
ok(/未知=1/.test(unkOut), '识别1个未知');
const uj = JSON.parse(fs.readFileSync(path.join(dir, 'unk.unknown.json'), 'utf8'));
ok(uj.unknown.length === 1 && !!uj.unknown[0].placeholderId, 'unknown.json 含 placeholderId');
ok(!!uj.unknown[0].cozeNode && !!uj.unknown[0].wiring, 'unknown.json 含源定义+连线');
ok(Array.isArray(uj.nodeDirectory) && uj.nodeDirectory.some(d => d.id === 'sys'), 'unknown.json 含节点目录');

console.log('--- 3) apply 填充（agent 模拟未知节点→Script）---');
const pid = uj.unknown[0].placeholderId;
const mapping = [{ placeholderId: pid, bailianType: 'Script', config: { inputParams: [], outputParams: [{ key: 'result', type: 'String', desc: '输出' }], nodeParam: { scriptContent: 'function main() { return {result:"fixture"}; }', scriptType: 'javascript' } } }];
const mf = path.join(dir, 'mapping.json'); fs.writeFileSync(mf, JSON.stringify(mapping));
const applyOut = run(['apply', path.join(dir, 'unk.template.yml'), mf, path.join(dir, 'filled.yml')]);
ok(/已填充/.test(applyOut) && /校验通过/.test(applyOut), 'apply 填充且校验通过');

console.log('--- 4) validate + repack ---');
ok(/校验通过/.test(run(['validate', path.join(dir, 'filled.yml')])), 'filled validate 通过');
const boundFixture = yaml.load(fs.readFileSync(path.join(dir, 'filled.yml'), 'utf8'));
const retIds = boundFixture.workflow.graph.nodes.filter(n => n.type === 'Retrieval').map(n => n.id);
ok(retIds.length > 0, '转换产出待绑定的 Retrieval 节点');
let repackBlocked = false;
try { run(['repack', path.join(dir, 'filled.yml'), path.join(dir, 'blocked.zip')]); }
catch (e) { repackBlocked = /阻塞/.test(String(e.stderr || '') + String(e.stdout || '')); }
ok(repackBlocked && !fs.existsSync(path.join(dir, 'blocked.zip')), '空 knowledgeBaseCodeList 阻塞 repack');
const bindF = path.join(dir, 'kb-bindings.json');
fs.writeFileSync(bindF, JSON.stringify(retIds.map(id => ({ retrievalId: id, indexIds: ['unit-test-index'] }))));
const bindOut = run(['bind', path.join(dir, 'filled.yml'), bindF, path.join(dir, 'bound-fixture.yml')]);
ok(/已绑定/.test(bindOut) && /所有 Retrieval 已绑定/.test(bindOut), 'bind 回填 indexId 且无遗留空绑定');
const badBindF = path.join(dir, 'bad-bindings.json');
fs.writeFileSync(badBindF, JSON.stringify([{ retrievalId: 'Retrieval_不存在', indexIds: ['x'] }]));
let bindRejected = false;
try { run(['bind', path.join(dir, 'filled.yml'), badBindF, path.join(dir, 'bad-bound.yml')]); }
catch (e) { bindRejected = /不在图中/.test(String(e.stderr || '')); }
ok(bindRejected && !fs.existsSync(path.join(dir, 'bad-bound.yml')), 'bind 拒绝不存在的检索节点且不写文件');
const boundPath = path.join(dir, 'bound-fixture.yml');
run(['repack', boundPath, path.join(dir, 'final.zip')]);
const z = E.unzip(fs.readFileSync(path.join(dir, 'final.zip')));
ok(z.has('template.yml') && z.has('md5.txt'), 'zip 含 template.yml+md5.txt');
const tpl = z.get('template.yml').toString('utf8');
const md5 = z.get('md5.txt').toString('utf8');
ok(crypto.createHash('md5').update(Buffer.from(tpl, 'utf8')).digest('hex') === md5, 'md5 一致');
ok(/type: "?Script"?/.test(tpl), '输出含 Script');
ok(!/Unknown_/.test(tpl), '无 Unknown 残留');

console.log('--- 5) GitHub 真实样本沉淀：code/text/variable_merge ---');
const direct = {
  name: 'direct', mode: 'workflow',
  nodes: [
    { id: 's', type: 'start', title: '开始', position: { x: 0, y: 0 }, parameters: {} },
    { id: 'c', type: 'code', title: '代码', position: { x: 1, y: 0 }, parameters: {
      code: 'async function main({ params }: Args): Promise<Output> { return { items: [params.text] }; }',
      node_inputs: [{ name: 'text', input: { value: { ref_node: 's', path: 'USER_INPUT' } } }],
      node_outputs: { items: { type: 'list', items: { type: 'string' } } },
    } },
    { id: 't', type: 'text', title: '文本', position: { x: 2, y: 0 }, parameters: {
      method: 'split', node_inputs: [{ name: 'String', input: { value: { ref_node: 's', path: 'USER_INPUT' } } }],
      node_outputs: { output: { type: 'list', items: { type: 'string' } } },
      splitParams: [{ name: 'delimiters', input: { value: ['\\n', '。'] } }],
    } },
    { id: 'v', type: 'variable_merge', title: '聚合', position: { x: 3, y: 0 }, parameters: {
      mergeGroups: [{ name: 'Group1', variables: [
        { type: 'string', value: { content: { blockID: 'c', name: 'data.items' } } },
        { type: 'string', value: { content: { blockID: 't', name: 'data.output' } } },
      ] }], node_outputs: { Group1: { type: 'string' } },
    } },
    { id: 'e', type: 'end', title: '结束', position: { x: 4, y: 0 }, parameters: {
      content: { value: { content: '{{result}}' } }, node_inputs: [{ name: 'result', input: { value: { ref_node: 'v', path: 'Group1' } } }],
    } },
  ],
  edges: [{ source_node: 's', target_node: 'c' }, { source_node: 'c', target_node: 't' }, { source_node: 't', target_node: 'v' }, { source_node: 'v', target_node: 'e' }],
};
const dr = E.convert(direct);
const dn = dr.out.workflow.graph.nodes;
const dc = dn.find(n => n.name === '代码');
const dt = dn.find(n => n.name === '文本');
const dv = dn.find(n => n.name === '聚合');
ok(dc.type === 'Script' && !dc.config.nodeParam.scriptContent.includes(': Args'), 'code→Script 且去除 TS 入口签名');
ok(dc.config.outputParams[0].type === 'Array<String>' && dc.config.inputParams[0].value === '${sys.query}', '代码输入引用与数组输出类型');
ok(dt.type === 'Script' && dt.config.nodeParam.scriptContent.includes('delimiters'), 'text.split→Script');
const concatDoc = JSON.parse(JSON.stringify(direct));
const concatNode = concatDoc.nodes.find(n => n.id === 't');
concatNode.parameters.method = 'concat';
concatNode.parameters.concatParams = [
  { name: 'concatResult', input: { value: '你好 {{String}}' } },
  { name: 'arrayItemConcatChar', input: { value: '，' } },
];
const concatResult = E.convert(concatDoc);
ok(concatResult.out.workflow.graph.nodes.find(n => n.name === '文本').config.nodeParam.scriptContent.includes('value.join(separator)'), 'text.concat→Script（含数组拼接）');
ok(dv.type === 'VariableHandle' && dv.config.nodeParam.groups[0].variables.length === 2, 'variable_merge→firstNotNull 聚合');
ok(dv.config.nodeParam.groups[0].variables[0].value === `\${${dc.id}.items}`, '聚合引用保留输出路径');
ok(E.validate(dr.out).length === 0, '新增节点结构/引用校验通过');

console.log('--- 6) start 内置变量 query/image 走 sys，不自定义 ---');
const builtinDoc = {
  name: 'builtin', mode: 'workflow',
  nodes: [
    { id: 's', type: 'start', title: '开始', position: { x: 0, y: 0 }, parameters: { node_outputs: {
      query: { type: 'string', required: true },
      user_id: { type: 'string', required: true },
      pic: { type: 'image', required: false },
    } } },
    { id: 'c', type: 'code', title: '代码', position: { x: 1, y: 0 }, parameters: {
      code: 'async function main({ params }) { return { out: params.q }; }',
      node_inputs: [
        { name: 'q', input: { value: { ref_node: 's', path: 'query' } } },
        { name: 'uid', input: { value: { ref_node: 's', path: 'user_id' } } },
        { name: 'img', input: { value: { ref_node: 's', path: 'pic' } } },
      ],
      node_outputs: { out: { type: 'string' } },
    } },
    { id: 'e', type: 'end', title: '结束', position: { x: 2, y: 0 }, parameters: {
      content: { value: { content: '{{result}}' } }, node_inputs: [{ name: 'result', input: { value: { ref_node: 'c', path: 'out' } } }],
    } },
  ],
  edges: [{ source_node: 's', target_node: 'c' }, { source_node: 'c', target_node: 'e' }],
};
const br = E.convert(builtinDoc);
const bn = br.out.workflow.graph.nodes;
const bs = bn.find(n => n.type === 'Start');
const bc = bn.find(n => n.type === 'Script');
const ip = k => bc.config.inputParams.find(p => p.key === k).value;
ok(bs.config.outputParams.length === 1 && bs.config.outputParams[0].key === 'user_id', 'start 仅自定义 user_id，query/image 不建自定义变量');
ok(ip('q') === '${sys.query}', 'query 引用→${sys.query}');
ok(ip('img') === '${sys.imageList}', 'image 引用→${sys.imageList}');
ok(/^\$\{Start_[A-Za-z0-9]+\.user_id\}$/.test(ip('uid')), 'user_id 自定义引用保留');
ok(!/\$\{Start_[A-Za-z0-9]+\.(query|pic)\}/.test(JSON.stringify(br.out)), '无 start 自定义 query/image 残留');
ok(E.validate(br.out).length === 0, '内置变量样例校验通过');

console.log('--- 7) loop→Iterator（byArray，循环体子图）---');
const loopDoc = {
  name: 'loopdemo', mode: 'workflow',
  nodes: [
    { id: 's', type: 'start', title: '开始', position: { x: 0, y: 0 }, parameters: { node_outputs: { query: { type: 'string', required: true } } } },
    { id: 'arr', type: 'code', title: '造数组', position: { x: 1, y: 0 }, parameters: {
      code: 'async function main(){ return { output: ["a","b"] }; }',
      node_inputs: [], node_outputs: { output: { type: 'list', items: { type: 'string' } } },
    } },
    { id: 'lp', type: 'loop', title: '循环', position: { x: 2, y: 0 }, parameters: {
      loopType: 'array', loopCount: { value: { content: 5 } }, variableParameters: [],
      node_inputs: [{ name: 'input', input: { type: 'list', items: { type: 'string' }, value: { path: 'output', ref_node: 'arr' } } }],
      node_outputs: { output: { value: { type: 'list', items: { type: 'string' }, value: { path: 'output', ref_node: 'b2' } } } },
    }, nodes: [
      { id: 'b1', type: 'llm', title: '体1', position: { x: 0, y: 0 }, parameters: {
        llmParam: [{ name: 'prompt', input: { value: '处理 {{input}}' } }],
        node_inputs: [{ name: 'input', input: { value: { ref_node: 'lp', path: 'input' } } }],
        node_outputs: { output: { type: 'string' } },
      } },
      { id: 'b2', type: 'llm', title: '体2', position: { x: 1, y: 0 }, parameters: {
        llmParam: [{ name: 'prompt', input: { value: '续 {{prev}}' } }],
        node_inputs: [{ name: 'prev', input: { value: { ref_node: 'b1', path: 'output' } } }],
        node_outputs: { output: { type: 'string' } },
      } },
    ], edges: [
      { source_node: 'lp', target_node: 'b1' },
      { source_node: 'b1', target_node: 'b2' },
      { source_node: 'b2', target_node: 'lp' },
    ] },
    { id: 'e', type: 'end', title: '结束', position: { x: 3, y: 0 }, parameters: {
      content: { value: { content: '{{result}}' } }, node_inputs: [{ name: 'result', input: { value: { ref_node: 'lp', path: 'output' } } }],
    } },
  ],
  edges: [{ source_node: 's', target_node: 'arr' }, { source_node: 'arr', target_node: 'lp' }, { source_node: 'lp', target_node: 'e' }],
};
const lr = E.convert(loopDoc);
const ln = lr.out.workflow.graph.nodes;
const it = ln.find(n => n.type === 'Iterator');
ok(!!it && lr.unknown.length === 0, 'loop 直转 Iterator，无未知节点');
const np = it && it.config.nodeParam;
ok(np && np.iteratorType === 'byArray' && np.countLimit === 5, 'byArray + countLimit');
const blk = np && np.block;
const ist = blk && blk.nodes.find(n => n.type === 'IteratorStart');
const ien = blk && blk.nodes.find(n => n.type === 'IteratorEnd');
const body = blk ? blk.nodes.filter(n => n.type === 'LLM') : [];
ok(ist && ien && body.length === 2 && body.every(n => n.parentId === it.id), 'block 含 IteratorStart/End + 2 循环体 LLM 带 parentId');
const b1 = body.find(n => n.name === '体1');
ok(b1 && b1.config.nodeParam.promptContent.includes('${' + it.id + '.input}'), '循环体 item 引用 ${IteratorId.input}');
const linp = it.config.inputParams.find(p => p.key === 'input');
ok(linp && linp.type === 'Array<String>' && linp.valueFrom === 'refer', 'inputParams.input Array<String> refer');
const lout = it.config.outputParams[0];
ok(lout && /\$\{[^}]+\.\[result\]\}/.test(lout.value || '') && lout.type === 'Array<String>', '输出聚合方括号 ${体.[result]} Array<String>');
ok(blk.edges.length === 3 && blk.edges.some(e => e.source === ist.id) && blk.edges.some(e => e.target === ien.id), 'block 边 3 条含 Start 出/End 入');
ok(E.validate(lr.out).length === 0, 'loop 样例校验通过');

console.log('--- 8) byArray 循环输入来自 LLM 字符串→自动插入解析 Script ---');
const lpLlmDoc = {
  name: 'loopllm', mode: 'workflow',
  nodes: [
    { id: 's', type: 'start', title: '开始', position: { x: 0, y: 0 }, parameters: { node_outputs: { query: { type: 'string', required: true } } } },
    { id: 'src', type: 'llm', title: '造数组LLM', position: { x: 1, y: 0 }, parameters: {
      llmParam: [{ name: 'prompt', input: { value: '列出文件 JSON 数组' } }], node_inputs: [], node_outputs: { output: { type: 'string' } },
    } },
    { id: 'lp', type: 'loop', title: '循环', position: { x: 2, y: 0 }, parameters: {
      loopType: 'array', loopCount: { value: { content: 3 } }, variableParameters: [],
      node_inputs: [{ name: 'input', input: { type: 'list', items: { type: 'string' }, value: { path: 'output', ref_node: 'src' } } }],
      node_outputs: { output: { value: { type: 'list', items: { type: 'string' }, value: { path: 'output', ref_node: 'b1' } } } },
    }, nodes: [
      { id: 'b1', type: 'llm', title: '体', position: { x: 0, y: 0 }, parameters: {
        llmParam: [{ name: 'prompt', input: { value: '处理 {{input}}' } }],
        node_inputs: [{ name: 'input', input: { value: { ref_node: 'lp', path: 'input' } } }],
        node_outputs: { output: { type: 'string' } },
      } },
    ], edges: [{ source_node: 'lp', target_node: 'b1' }, { source_node: 'b1', target_node: 'lp' }] },
    { id: 'e', type: 'end', title: '结束', position: { x: 3, y: 0 }, parameters: {
      content: { value: { content: '{{result}}' } }, node_inputs: [{ name: 'result', input: { value: { ref_node: 'lp', path: 'output' } } }],
    } },
  ],
  edges: [{ source_node: 's', target_node: 'src' }, { source_node: 'src', target_node: 'lp' }, { source_node: 'lp', target_node: 'e' }],
};
const pr = E.convert(lpLlmDoc);
const pg = pr.out.workflow.graph;
const pIt = pg.nodes.find(n => n.type === 'Iterator');
const pSrc = pg.nodes.find(n => n.type === 'LLM' && n.name === '造数组LLM');
const pSc = pg.nodes.find(n => n.type === 'Script' && n.name === '严格解析数组');
ok(!!pSc, 'LLM 字符串源→插入解析 Script');
ok(pSc && pSc.config.inputParams[0].value === '${' + pSrc.id + '.result}' && pSc.config.outputParams[0].type === 'Array<String>', '解析 Script 输入=${LLM.result} 输出 Array<String>');
ok(pSc && pIt.config.inputParams[0].value === '${' + pSc.id + '.output}', 'Iterator 输入改指 ${Script.output}');
ok(pg.edges.some(e => e.source === pSrc.id && e.target === pSc.id) && pg.edges.some(e => e.source === pSc.id && e.target === pIt.id) && !pg.edges.some(e => e.source === pSrc.id && e.target === pIt.id), '边重连 LLM→Script→Iterator');
ok(pSc && /JSON\.parse/.test(pSc.config.nodeParam.scriptContent) && pSc.config.nodeParam.scriptType === 'javascript', '解析脚本含 JSON.parse 且 javascript');
ok(E.validate(pr.out).length === 0, 'LLM 源 loop 样例校验通过');

// ---- 9. code/text 节点百炼 Script 入口签名（function main()/def main():，params 全局）----
const startS = { id: 's', type: 'start', title: '开始', position: { x: 0, y: 0 }, parameters: { node_outputs: { query: { type: 'string' } } } };
const endE = { id: 'e', type: 'end', title: '结束', position: { x: 2, y: 0 }, parameters: { content: { value: { content: '{{r}}' } }, node_inputs: [{ name: 'r', input: { value: { ref_node: 'c', path: 'key0' } } }] } };
const midDoc = (mid) => ({ nodes: [startS, Object.assign({ id: 'c', position: { x: 1, y: 0 } }, mid), endE], edges: [{ source_node: 's', target_node: 'c' }, { source_node: 'c', target_node: 'e' }] });
const jsCode = midDoc({ type: 'code', title: 'JS代码', parameters: { language: 5, code: 'async function main({ params }: Args): Promise<Output> {\n  const ret = { key0: params.input.length };\n  return ret;\n}', node_inputs: [{ name: 'input', input: { value: { ref_node: 's', path: 'query' } } }], node_outputs: { key0: { type: 'integer' } } } });
const jsOut = E.convert(jsCode).out.workflow.graph.nodes.find(n => n.type === 'Script');
ok(/^function main\(\)/.test(jsOut.config.nodeParam.scriptContent) && !/main\(\{ params \}\)/.test(jsOut.config.nodeParam.scriptContent), 'JS code 入口改 function main() 无参');
ok(jsOut.config.nodeParam.scriptType === 'javascript' && /params\.input/.test(jsOut.config.nodeParam.scriptContent), 'JS code scriptType=javascript 且保留 params 引用');
const pyCode = midDoc({ type: 'code', title: 'PY代码', parameters: { language: 3, code: "import json\nasync def main(args: Dict[str, Any]) -> Dict[str, Any]:\n    params = args['params']\n    x = params['img_list']\n    return {\"key0\": x}", node_inputs: [{ name: 'img_list', input: { value: { ref_node: 's', path: 'query' } } }], node_outputs: { key0: { type: 'string' } } } });
const pyOut = E.convert(pyCode).out.workflow.graph.nodes.find(n => n.type === 'Script');
ok(/def main\(\):/.test(pyOut.config.nodeParam.scriptContent) && !/args\s*\[\s*['"]params['"]\s*\]/.test(pyOut.config.nodeParam.scriptContent), 'PY code 入口改 def main(): 且去 args 包装');
ok(pyOut.config.nodeParam.scriptType === 'python' && /params\['img_list'\]/.test(pyOut.config.nodeParam.scriptContent), 'PY code scriptType=python 且保留 params 引用');
const splitDoc = midDoc({ type: 'text', title: '分割', parameters: { method: 'split', splitParams: [{ name: 'delimiters', input: { value: [','] } }], node_inputs: [{ name: 'String', input: { value: { ref_node: 's', path: 'query' } } }], node_outputs: { output: { type: 'list', items: { type: 'string' } } } } });
const splitOut = E.convert(splitDoc).out.workflow.graph.nodes.find(n => n.type === 'Script');
ok(/^function main\(\)/.test(splitOut.config.nodeParam.scriptContent) && splitOut.config.nodeParam.scriptType === 'javascript', 'text split 入口 function main()');
const concatDoc9 = midDoc({ type: 'text', title: '拼接', parameters: { method: 'concat', concatParams: [{ name: 'concatResult', input: { value: '{{a}}' } }, { name: 'arrayItemConcatChar', input: { value: ',' } }], node_inputs: [{ name: 'a', input: { value: { ref_node: 's', path: 'query' } } }], node_outputs: { output: { type: 'string' } } } });
const concatOut = E.convert(concatDoc9).out.workflow.graph.nodes.find(n => n.type === 'Script');
ok(/^function main\(\)/.test(concatOut.config.nodeParam.scriptContent), 'text concat 入口 function main()');

console.log(`\n==== ${pass}/${pass + fail} 通过 ====`);
process.exit(fail ? 1 : 0);

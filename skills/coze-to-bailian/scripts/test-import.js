'use strict';
// Offline CLI mocks: these tests never connect to Bailian.
const fs = require('fs'), os = require('os'), path = require('path'), assert = require('assert/strict');
const { spawnSync } = require('child_process');
const yaml = require('js-yaml');
const E = require('./coze2bailian.js');
const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'coze-import-v3-test-'));
const log = path.join(directory, 'calls.jsonl');
const current = path.join(directory, 'current.json');
const template = path.join(directory, 'template.yml');
const mock = path.join(directory, 'mock-bl.js');
const source = { nodes: [{ id:'s',type:'start',title:'Start',parameters:{node_outputs:{query:{type:'string'}}} }, {id:'e',type:'end',title:'End',parameters:{content:{value:{content:'done'}}}}], edges:[{source_node:'s',target_node:'e'}] };
const converted = E.convert(source).out;
fs.writeFileSync(template, yaml.dump(converted));
const initial = path.join(directory, 'initial.json');
fs.writeFileSync(initial, JSON.stringify({ ...converted.workflow.graph, globalConfig: converted.workflow.globalConfig, isNewWorkFlow: false }));
const mockSource = [
  "const fs=require('fs'); const args=process.argv.slice(2);",
  "const log=" + JSON.stringify(log) + "; const current=" + JSON.stringify(current) + "; const initial=" + JSON.stringify(initial) + ";",
  "fs.appendFileSync(log,JSON.stringify({args,caller:process.env.BAILIAN_CALLER_TYPE})+'\\n');",
  "const op=args[2]; const scenario=process.env.MOCK_SCENARIO||'';",
  "if(args.includes('--help')){if(args[1]==='create'){process.stderr.write('Usage: bl flow-agent create --name <name>\\n--type <agent|workflow> --name <name> --biz-from <source>')}else{process.stderr.write('Usage: bl flow-agent workflow '+op+' --app-id <id>\\n--output-file <path> --config-file <path> --flow-version <version> --biz-from <source>')}process.exit(0)}",
  "if(args[0]!=='flow-agent')throw Error('Only flow-agent commands are accepted');",
  "if(args[1]==='create'){if(scenario==='create-fail'){console.log(JSON.stringify({success:true,data:{success:false,code:100004}}))}else{console.log(JSON.stringify({app_code:'created-app',version:1}))}process.exit(0)}",
  "if(args[1]!=='workflow')throw Error('Only modern workflow commands are accepted');",
  "if(op==='get'){let value=JSON.parse(fs.readFileSync(fs.existsSync(current)?current:initial));if(scenario==='mismatch'&&fs.existsSync(current))value.nodes.find(n=>n.type==='End').config.nodeParam.textTemplate='remote different';fs.writeFileSync(args[args.indexOf('--output-file')+1],JSON.stringify(value));console.log(JSON.stringify({app_code:'fixture-app',version:1}))}",
  "else if(op==='save'){if(!args.includes('--dry-run'))fs.copyFileSync(args[args.indexOf('--config-file')+1],current);if(scenario==='timeout'&&!args.includes('--dry-run')){console.error('response lost');process.exit(1)}if(scenario==='unknown-code')console.log(JSON.stringify({success:true,data:{code:999}}));else if(scenario==='unknown-status')console.log(JSON.stringify({success:true,data:{status:3}}));else if(scenario==='failed'&&!args.includes('--dry-run'))console.log(JSON.stringify({success:true,data:{success:false,code:100004}}));else if(scenario==='pending'&&!args.includes('--dry-run'))console.log(JSON.stringify({success:true,data:{status:'PROCESSING',task_id:'t1'}}));else console.log(JSON.stringify({app_code:'fixture-app',version:1,result:'1'}))}",
  "else throw Error('Unexpected command');"
].join('\n');
fs.writeFileSync(mock, mockSource);
const cli = path.join(__dirname, 'import-bailian.js');
let passed = 0, counter = 0;
function test(name, fn) { fs.writeFileSync(log, ''); if(fs.existsSync(current))fs.unlinkSync(current); fn(); passed++; console.log('PASS ' + name); }
function invoke(extra = [], scenario = '') {
  return spawnSync(process.execPath, [cli, template, '--bl', mock, ...extra], { encoding:'utf8',env:{...process.env,MOCK_SCENARIO:scenario} });
}
function calls() { return fs.readFileSync(log,'utf8').trim().split('\n').filter(Boolean).map(JSON.parse); }
function options() { const work=path.join(directory,'deploy-'+(++counter)); return {work,args:['--app-id','fixture-app','--workspace-id','fixture-workspace','--config','fixture-profile','--work-dir',work]}; }
test('默认 dry-run 不调用 CLI、不创建目录、不写远端',()=>{const o=options();const r=invoke(o.args);assert.equal(r.status,0,r.stderr);assert.equal(JSON.parse(r.stdout).dryRun,true);assert.equal(calls().length,0);assert(!fs.existsSync(o.work));});
test('缺 app-id/workspace 时执行被阻止，不自动创建应用',()=>{const r=invoke(['--execute']);assert.equal(r.status,1);assert.equal(calls().length,0);});
test('不允许冲突的 execute/dry-run 模式',()=>{const r=invoke(['--execute','--dry-run']);assert.equal(r.status,1);assert.equal(calls().length,0);});
test('现代 get/save 备份、显式版本锁和完整回读',()=>{const o=options();const r=invoke([...o.args,'--execute']);assert.equal(r.status,0,r.stderr);const result=JSON.parse(r.stdout);assert(result.cloudDraftVerified);assert.equal(result.listVisibilityVerified,false);assert.equal(result.businessVerified,false);const all=calls();assert(all.every(x=>x.args[0]==='flow-agent'));assert(!all.some(x=>x.args.includes('create')||x.args.includes('publish')));const save=all.find(x=>x.args[2]==='save'&&!x.args.includes('--dry-run')&&!x.args.includes('--help'));assert.equal(save.args[save.args.indexOf('--flow-version')+1],'1');assert(save.args.includes('fixture-workspace'));assert(save.args.includes('fixture-profile'));const expected=JSON.parse(fs.readFileSync(path.join(o.work,'expected.canvas.json')));assert.equal(expected.isNewWorkFlow,false);assert(expected.globalConfig);assert(fs.existsSync(path.join(o.work,'before.canvas.json')));});
test('实际调用声明 script 归因',()=>{const o=options();const r=invoke([...o.args,'--execute']);assert.equal(r.status,0,r.stderr);assert(calls().every(x=>x.caller==='script'));});
test('当前 CLI 支持时真实调用带 --biz-from coze',()=>{const o=options();const r=invoke([...o.args,'--execute']);assert.equal(r.status,0,r.stderr);const real=calls().filter(x=>!x.args.includes('--help'));assert(real.length>0);assert(real.every(x=>x.args[x.args.indexOf('--biz-from')+1]==='coze'));});
test('版本冲突阻止保存',()=>{const o=options();const r=invoke([...o.args,'--flow-version','2','--execute']);assert.equal(r.status,1);assert(!calls().some(x=>x.args[2]==='save'&&!x.args.includes('--help')));});
test('外层 success 不掩盖内层保存失败',()=>{const o=options();const r=invoke([...o.args,'--execute'],'failed');assert.equal(r.status,1);const state=JSON.parse(fs.readFileSync(path.join(o.work,'state.json')));assert.equal(state.cloudDraftVerified,false);assert.equal(state.lastError.responseState.state,'failed');});
test('处理中不是已保存终态',()=>{const o=options();const r=invoke([...o.args,'--execute'],'pending');assert.equal(r.status,1);assert.equal(JSON.parse(fs.readFileSync(path.join(o.work,'state.json'))).cloudDraftVerified,false);});
test('预览未知业务码阻止真实保存',()=>{const o=options();assert.equal(invoke([...o.args,'--execute'],'unknown-code').status,1);assert(!calls().some(x=>x.args[2]==='save'&&!x.args.includes('--help')&&!x.args.includes('--dry-run')));});
test('预览未知状态阻止真实保存',()=>{const o=options();assert.equal(invoke([...o.args,'--execute'],'unknown-status').status,1);assert(!calls().some(x=>x.args[2]==='save'&&!x.args.includes('--help')&&!x.args.includes('--dry-run')));});
test('节点数相同而配置不同必须失败',()=>{const o=options();const r=invoke([...o.args,'--execute'],'mismatch');assert.equal(r.status,1);assert.equal(JSON.parse(fs.readFileSync(path.join(o.work,'state.json'))).cloudDraftVerified,false);});
test('保存响应丢失可只读恢复，不重复 save',()=>{const o=options();const first=invoke([...o.args,'--execute'],'timeout');assert.equal(first.status,1);const before=calls().filter(x=>x.args[2]==='save'&&!x.args.includes('--help')&&!x.args.includes('--dry-run')).length;const second=invoke([...o.args,'--execute','--resume']);assert.equal(second.status,0,second.stderr);const after=calls().filter(x=>x.args[2]==='save'&&!x.args.includes('--help')&&!x.args.includes('--dry-run')).length;assert.equal(after,before);assert.equal(JSON.parse(second.stdout).mode,'readback-resume');});
test('恢复禁止换来源/目标',()=>{const o=options();assert.equal(invoke([...o.args,'--execute']).status,0);const changed=o.args.map(x=>x==='fixture-workspace'?'different-workspace':x);assert.equal(invoke([...changed,'--execute','--resume']).status,1);});
test('恢复禁止更换鉴权配置或地域',()=>{const o=options();assert.equal(invoke([...o.args,'--execute']).status,0);const count=calls().length;const changed=o.args.map(x=>x==='fixture-profile'?'different-profile':x);assert.equal(invoke([...changed,'--execute','--resume']).status,1);assert.equal(invoke([...o.args,'--console-region','different-region','--execute','--resume']).status,1);assert.equal(calls().length,count);});
test('已有断点默认不重复保存',()=>{const o=options();assert.equal(invoke([...o.args,'--execute']).status,0);const count=calls().length;assert.equal(invoke([...o.args,'--execute']).status,1);assert.equal(calls().length,count);});
function createOptions() { const work=path.join(directory,'create-'+(++counter)); return {work,args:['--create-app','--workspace-id','fixture-workspace','--config','fixture-profile','--work-dir',work]}; }
test('--create-app 显式新建应用并保存',()=>{const o=createOptions();const r=invoke([...o.args,'--execute']);assert.equal(r.status,0,r.stderr);const result=JSON.parse(r.stdout);assert.equal(result.createdApp,true);assert.equal(result.mode,'created-draft-save');assert.equal(result.appId,'created-app');const all=calls();const create=all.find(x=>x.args[1]==='create'&&!x.args.includes('--help'));assert(create);assert(create.args.includes('--type')&&create.args[create.args.indexOf('--type')+1]==='workflow');const save=all.find(x=>x.args[2]==='save'&&!x.args.includes('--dry-run')&&!x.args.includes('--help'));assert(save.args.includes('created-app'));assert(!fs.existsSync(path.join(o.work,'before.canvas.json')),'新建应用不备份（无草稿可备）');assert.equal(save.args[save.args.indexOf('--flow-version')+1],'1','首版版本锁');const saveIdx=all.indexOf(save);assert(!all.some((x,i)=>x.args[2]==='get'&&!x.args.includes('--help')&&i<saveIdx),'保存前不做备份 get');});
test('--create-app 与 --app-id 互斥',()=>{const r=invoke(['--create-app','--app-id','fixture-app','--workspace-id','w','--execute']);assert.equal(r.status,1);assert.equal(calls().length,0);});
test('--create-app 仅用于 execute',()=>{const r=invoke(['--create-app','--workspace-id','w']);assert.equal(r.status,1);assert.equal(calls().length,0);});
test('有 workspace 但缺 app-id 且未加 --create-app 仍不自动创建',()=>{const r=invoke(['--workspace-id','fixture-workspace','--execute']);assert.equal(r.status,1);assert(!calls().some(x=>x.args[1]==='create'));});
test('create 业务失败不继续保存',()=>{const o=createOptions();const r=invoke([...o.args,'--execute'],'create-fail');assert.equal(r.status,1);assert(!calls().some(x=>x.args[2]==='save'&&!x.args.includes('--help')));});
test('新建应用保存响应丢失可只读恢复，不重复 create/save',()=>{const o=createOptions();const first=invoke([...o.args,'--execute'],'timeout');assert.equal(first.status,1);const creates=calls().filter(x=>x.args[1]==='create'&&!x.args.includes('--help')).length;assert.equal(creates,1);const saves=calls().filter(x=>x.args[2]==='save'&&!x.args.includes('--help')&&!x.args.includes('--dry-run')).length;const second=invoke(['--workspace-id','fixture-workspace','--config','fixture-profile','--work-dir',o.work,'--execute','--resume']);assert.equal(second.status,0,second.stderr);assert.equal(JSON.parse(second.stdout).mode,'readback-resume');assert.equal(calls().filter(x=>x.args[1]==='create'&&!x.args.includes('--help')).length,creates);assert.equal(calls().filter(x=>x.args[2]==='save'&&!x.args.includes('--help')&&!x.args.includes('--dry-run')).length,saves);});
console.log('\nImporter mock regressions passed: '+passed);

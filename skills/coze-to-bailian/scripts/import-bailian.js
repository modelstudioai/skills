#!/usr/bin/env node
'use strict';
// Default is an offline plan. Execute saves an existing visible draft; never creates or publishes apps.
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { spawnSync } = require('child_process');
const yaml = require('js-yaml');
const E = require('./coze2bailian.js');
const R = require('./runtime.js');

function parseArgs(argv) {
  const options = { execute: false, bl: process.platform === 'win32' ? 'bl.cmd' : 'bl' };
  const values = ['--zip', '--app-id', '--name', '--workspace-id', '--config', '--console-region', '--console-site', '--flow-version', '--work-dir', '--bl'];
  const seen = new Set();
  let explicitMode;
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === '--execute' || arg === '--dry-run') {
      if (explicitMode && explicitMode !== arg) throw new Error('--execute 与 --dry-run 不能同时使用');
      explicitMode = arg; options.execute = arg === '--execute';
    } else if (arg === '--resume') options.resume = true;
    else if (arg === '--create-app') options.createApp = true;
    else if (values.includes(arg)) {
      const key = arg.slice(2).replace(/-([a-z])/g, (_, c) => c.toUpperCase());
      if (!argv[i + 1] || argv[i + 1].startsWith('--') || seen.has(key)) throw new Error('缺少或重复参数 ' + arg);
      seen.add(key);
      options[key] = argv[++i];
    } else if (!arg.startsWith('-') && !options.template) options.template = arg;
    else throw new Error('未知参数 ' + arg);
  }
  if (!options.template) throw new Error('缺少 template.yml');
  if (options.resume && !options.execute) throw new Error('--resume 仅用于 --execute 的只读回验恢复');
  if (options.createApp && options.appId) throw new Error('--create-app 与 --app-id 互斥：新建应用不能再指定已有 app-id');
  if (options.createApp && !options.execute) throw new Error('--create-app 仅用于 --execute（默认仍是不建应用的离线计划）');
  return options;
}

function runBl(bl, args, options) {
  const env = { ...process.env, BAILIAN_CALLER_TYPE: 'script', BAILIAN_CALLER_NAME: 'codex' };
  delete env.BAILIAN_SKILL_NAME; delete env.BAILIAN_SKILL_VERSION;
  const extra = [];
  for (const [key, flag] of [['workspaceId', '--workspace-id'], ['config', '--config'], ['consoleRegion', '--console-region'], ['consoleSite', '--console-site']]) {
    if (options[key]) extra.push(flag, options[key]);
  }
  // 来源归因：CLI ≥2.11.0 才有该全局参数，由调用方在 help 探测后设置 options.bizFrom。
  if (options.bizFrom) extra.push('--biz-from', options.bizFrom);
  const flags = args.includes('--help') ? args : [...args, ...extra, '--output', 'json'];
  let executable = bl, invocation = flags;
  if (/\.(?:js|mjs|cjs)$/i.test(bl)) { executable = process.execPath; invocation = [bl, ...flags]; }
  else if (process.platform === 'win32' && /(?:^|[\\/])bl(?:\.cmd)?$/i.test(bl)) {
    const found = (process.env.PATH || '').split(path.delimiter).map(dir => path.join(dir, 'node_modules', 'bailian-cli', 'dist', 'bailian.mjs')).find(file => fs.existsSync(file));
    if (!found) throw new Error('Windows 请用 --bl 指定已安装官方 CLI 的 bailian.mjs 路径');
    executable = process.execPath; invocation = [found, ...flags];
  }
  // bl 把 --help 文本写到 stderr（exit 0）；帮助契约校验需合并两流，普通命令只取 stdout 的 JSON。
  const isHelp = args.includes('--help');
  const result = spawnSync(executable, invocation, { env, encoding: 'utf8', timeout: 120000, maxBuffer: 16 * 1024 * 1024, stdio: ['ignore', 'pipe', 'pipe'] });
  if (result.status !== 0) {
    const safe = new Error('百炼 CLI 操作未确认完成；已保留断点，请检查远端后恢复，禁止重复创建或盲目重试');
    safe.cliExitCode = result.status || (result.error && result.error.code) || 'unknown'; throw safe;
  }
  return isHelp ? (result.stdout || '') + (result.stderr || '') : (result.stdout || '');
}

function jsonResponse(text) {
  let value;
  try { value = JSON.parse(text); } catch (_) { throw new Error('CLI 未返回可解析 JSON，内容未回显；先检查已有资源'); }
  const summary = R.classifyResponse(value);
  if (summary.state === 'failed' || summary.state === 'pending' ||
      summary.signals.some(signal => ['unknown_code', 'unknown_status', 'nesting_limit'].includes(signal.kind))) {
    const error = new Error('CLI 响应包含业务失败或尚未完成状态'); error.responseState = summary; throw error;
  }
  return value;
}

function versionOf(value) {
  const candidates = [value.version, value.flowVersion, value.data && value.data.version, value.result && value.result.version];
  const versions = [...new Set(candidates.filter(v => v !== undefined && v !== null).map(String))];
  if (versions.length !== 1 || !versions[0]) throw new Error('无法确定当前草稿版本；不执行覆盖保存');
  return versions[0];
}

function appIdOf(text) {
  let value;
  try { value = JSON.parse(text); } catch (_) { value = null; }
  if (value) {
    const id = value.app_code || value.appId || value.app_id || value.id || (value.data && (value.data.app_code || value.data.appId || value.data.app_id || value.data.id));
    if (id) return String(id);
  }
  const match = String(text).match(/\b([0-9a-f]{32})\b/i);
  if (match) return match[1];
  throw new Error('无法从 flow-agent create 输出解析 app-id；内容未回显，先检查已有资源避免重复创建');
}

function createWorkflowApp(options, name) {
  const help = runBl(options.bl, ['flow-agent', 'create', '--help'], options);
  if (!/Usage:\s+bl flow-agent create\b/.test(help) || !help.includes('--name') || !help.includes('--type')) throw new Error('当前 CLI 不支持 flow-agent create 契约；不猜私有接口建应用');
  if (help.includes('--biz-from')) options.bizFrom = 'coze';
  const response = jsonResponse(runBl(options.bl, ['flow-agent', 'create', '--name', name, '--type', 'workflow'], options));
  return appIdOf(JSON.stringify(response));
}

function validateCanvas(canvas) {
  const errors = E.validate({ workflow: { graph: canvas } });
  const findings = R.blockingConfig(canvas);
  if (errors.length || findings.length) {
    const error = new Error('存在结构、未绑定依赖或代码契约阻塞；先修复再保存');
    error.findings = findings; error.structuralErrorCount = errors.length; throw error;
  }
}

function saveCheckpoint(directory, state) {
  const target = path.join(directory, 'state.json');
  const temporary = target + '.tmp';
  fs.writeFileSync(temporary, JSON.stringify(state, null, 2) + '\n', { mode: 0o600 });
  fs.renameSync(temporary, target);
}

function main() {
  const options = parseArgs(process.argv.slice(2));
  const raw = fs.readFileSync(options.template);
  let template;
  try { template = yaml.load(raw.toString('utf8')); } catch (_) { throw new Error('template.yml 无法解析；源文本未回显'); }
  const canvas = R.canvasOf(template);
  validateCanvas(canvas);
  const inputSha = crypto.createHash('sha256').update(raw).digest('hex');
  const directory = path.resolve(options.workDir || options.template.replace(/\.ya?ml$/i, '') + '.deploy');
  if (!options.execute) {
    console.log(JSON.stringify({ dryRun: true, template: path.resolve(options.template), sourceSha256: inputSha, workDir: directory, appId: options.appId || null, workspaceId: options.workspaceId || null,
      creation: !!options.createApp, publishing: false, readyToSave: !!((options.appId || options.createApp) && options.workspaceId),
      plan: options.createApp ? ['核实 flow-agent create 与 get/save 帮助', '新建工作流应用取得 appId', '新应用无草稿可备份，直接以首版版本锁预览并保存一次', '回读并比较全部节点、子图、配置和连线'] : ['核实当前 flow-agent workflow get/save 帮助', '备份现有草稿并读取当前版本', '保存预览，按版本锁保存一次', '回读并比较全部节点、子图、配置和连线'],
      needs: (options.appId || options.createApp) && options.workspaceId ? [] : (options.createApp ? ['提供 workspace-id（--create-app 自动建应用）'] : ['提供 app-id 和 workspace-id，或加 --create-app 自动新建应用']) }, null, 2)); return;
  }
  if (!options.workspaceId) throw new Error('--execute 必须指定真实 --workspace-id');
  let createdApp = false;
  const checkpoint = path.join(directory, 'state.json');
  let state;
  if (options.resume) {
    if (!fs.existsSync(checkpoint)) throw new Error('没有可恢复断点');
    state = JSON.parse(fs.readFileSync(checkpoint, 'utf8'));
    if (!options.appId) options.appId = state.appId;
    createdApp = !!state.createdApp;
    if (state.sourceSha256 !== inputSha || state.appId !== options.appId || state.workspaceId !== options.workspaceId) throw new Error('断点与当前来源或目标不匹配');
    for (const key of ['config', 'consoleRegion', 'consoleSite']) if ((state.targetContext && state.targetContext[key] || null) !== (options[key] || null)) throw new Error('恢复时鉴权配置或地域不一致；使用保存时的目标上下文');
    if (!fs.existsSync(path.join(directory, 'expected.canvas.json'))) throw new Error('尚未准备保存的画布；检查已备份阶段，不盲目恢复保存');
  } else {
    if (fs.existsSync(directory) && (fs.lstatSync(directory).isSymbolicLink() || fs.readdirSync(directory).length)) throw new Error('工作目录已有产物；选择新目录或 --resume 只读回验');
    fs.mkdirSync(directory, { recursive: true });
    if (!options.appId) {
      if (!options.createApp) throw new Error('--execute 必须指定真实 --app-id；如需新建应用显式加 --create-app（默认不自动创建）');
      const name = options.name || (template.app && template.app.name) || 'Coze 转换工作流';
      options.appId = createWorkflowApp(options, name);
      createdApp = true;
    }
    state = { sourceSha256: inputSha, appId: options.appId, workspaceId: options.workspaceId, createdApp, phase: 'prepared', cliFamily: 'flow-agent', cloudDraftVerified: false, listVisibilityVerified: false, businessVerified: false, published: false };
    state.targetContext = Object.fromEntries(['config', 'consoleRegion', 'consoleSite'].map(key => [key, options[key] || null]));
    saveCheckpoint(directory, state);
  }
  try {
    for (const operation of ['get', 'save']) {
      const help = runBl(options.bl, ['flow-agent', 'workflow', operation, '--help'], options);
      if (!new RegExp('Usage:\\s+bl flow-agent workflow ' + operation + '\\b').test(help) || !help.includes('--app-id') ||
          (operation === 'get' ? !help.includes('--output-file') : !help.includes('--config-file') || !help.includes('--flow-version'))) throw new Error('当前 CLI 不支持所需工作流契约；使用已登录控制台，不调用旧 app workflow 或猜私有接口');
      if (help.includes('--biz-from')) options.bizFrom = 'coze';
    }
    let expected;
    if (!options.resume) {
      let version;
      if (createdApp) {
        // 新建应用还没有草稿画布：get 会报 "no workflow canvas config"，跳过备份，直接用转换画布并以首版版本锁保存。
        state.phase = 'preparing_new_draft'; saveCheckpoint(directory, state);
        version = options.flowVersion !== undefined ? options.flowVersion : '1';
        expected = canvas;
      } else {
        state.phase = 'reading_backup'; saveCheckpoint(directory, state);
        const backup = path.join(directory, 'before.canvas.json');
        const response = jsonResponse(runBl(options.bl, ['flow-agent', 'workflow', 'get', '--app-id', options.appId, '--output-file', backup], options));
        version = versionOf(response);
        if (options.flowVersion !== undefined && options.flowVersion !== version) throw new Error('指定版本与当前草稿不一致；重新读取并合并变化');
        const before = R.canvasOf(JSON.parse(fs.readFileSync(backup, 'utf8')));
        expected = { ...before, ...canvas };
      }
      validateCanvas(expected);
      fs.writeFileSync(path.join(directory, 'expected.canvas.json'), JSON.stringify(expected, null, 2) + '\n', { flag: 'wx', mode: 0o600 });
      if (options.zip) {
        if (fs.existsSync(options.zip) || path.resolve(options.zip) === path.resolve(options.template)) throw new Error('--zip 输出已存在或会覆盖来源');
        fs.mkdirSync(path.dirname(path.resolve(options.zip)), { recursive: true });
        fs.writeFileSync(options.zip, E.packageOutput({ out: template }).zipBuf, { flag: 'wx' });
      }
      const args = ['flow-agent', 'workflow', 'save', '--app-id', options.appId, '--config-file', path.join(directory, 'expected.canvas.json'), '--flow-version', version];
      state.version = version; state.phase = 'previewing'; saveCheckpoint(directory, state);
      const preview = jsonResponse(runBl(options.bl, [...args, '--dry-run'], options));
      state.previewResponse = R.classifyResponse(preview);
      state.phase = 'save_requested'; saveCheckpoint(directory, state);
      const saved = jsonResponse(runBl(options.bl, args, options));
      state.saveResponse = R.classifyResponse(saved);
      state.phase = 'save_response_received'; saveCheckpoint(directory, state);
    } else expected = JSON.parse(fs.readFileSync(path.join(directory, 'expected.canvas.json'), 'utf8'));
    // Resume is read-only; it never repeats the save after a timeout or response uncertainty.
    const readback = path.join(directory, 'readback-' + Date.now() + '.canvas.json');
    jsonResponse(runBl(options.bl, ['flow-agent', 'workflow', 'get', '--app-id', options.appId, '--output-file', readback], options));
    const actual = JSON.parse(fs.readFileSync(readback, 'utf8'));
    if (JSON.stringify(R.normalizedCanvas(expected, true)) !== JSON.stringify(R.normalizedCanvas(actual, true))) throw new Error('草稿回读配置不一致；节点数量相同也不能通过，未重复保存');
    state.phase = 'draft_readback_verified'; state.cloudDraftVerified = true; state.readbackFile = readback;
    saveCheckpoint(directory, state);
    console.log(JSON.stringify({ ok: true, mode: options.resume ? 'readback-resume' : (createdApp ? 'created-draft-save' : 'existing-draft-save'), appId: options.appId, createdApp, workspaceId: options.workspaceId, version: state.version || null, checkpoint, cloudDraftVerified: true, listVisibilityVerified: false, businessVerified: false, published: false }, null, 2));
  } catch (error) {
    state.lastError = { message: error.message, cliExitCode: error.cliExitCode || null, responseState: error.responseState || null };
    saveCheckpoint(directory, state); throw error;
  }
}

module.exports = { parseArgs, versionOf, runBl };
if (require.main === module) {
  try { main(); } catch (error) { console.error(JSON.stringify({ error: error.message, findings: error.findings || [], structuralErrorCount: error.structuralErrorCount || 0 })); process.exit(1); }
}

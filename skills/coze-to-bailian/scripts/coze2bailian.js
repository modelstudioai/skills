#!/usr/bin/env node
'use strict';
/*
 * coze2bailian.js — Coze Chatflow/Workflow DSL  ->  阿里云百炼工作流 DSL 中转适配器
 *
 * 输入: Coze 导出的 .zip（<name>/MANIFEST.yml + <name>/workflow/*.yaml），或直接的 .yaml / 已解压目录
 * 输出: 百炼可导入的 .zip（根部 template.yml + md5.txt），另附 template.yml 与转换报告
 *
 * 用法:
 *   NODE_PATH=<含 js-yaml 的 node_modules> node coze2bailian.js <input.zip|input.yaml|dir> [out.zip]
 *
 * 直转: start/end/llm/output/intent/knowledge/code/text/variable_merge。
 * plugin/loop/batch 等仍需 agent 兜底；不会静默丢弃。
 *
 * 关键映射约定（依据百炼官方文档 + 真实导出 DSL 验证）:
 *   - 存储态变量引用 = ${节点id.输出key}；系统变量 ${sys.query} / ${sys.historyList}
 *   - 图连线 / 分支 targetIds 用节点 id；Classifier 分支 sourceHandle = `${节点id}_${conditionId}`
 *   - 跨平台不可映射项按百炼导入 Dify 的官方先例处理: 模型置空、知识库置空(需手动关联)
 */
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');
const crypto = require('crypto');
const { arrayParserScript, blockingConfig } = require('./runtime.js');

let yaml;
try { yaml = require('js-yaml'); }
catch (e) {
  console.error('缺少 js-yaml。请设置 NODE_PATH 指向含 js-yaml 的 node_modules 后重试。');
  process.exit(1);
}

/* ---------------- 最小 ZIP 读写（仅用 Node 内置，无第三方依赖） ---------------- */
const CRC_TABLE = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
    t[n] = c >>> 0;
  }
  return t;
})();
function crc32(buf) {
  let c = 0xFFFFFFFF;
  for (let i = 0; i < buf.length; i++) c = CRC_TABLE[(c ^ buf[i]) & 0xFF] ^ (c >>> 8);
  return (c ^ 0xFFFFFFFF) >>> 0;
}
function dosDateTime(d) {
  return {
    time: (d.getHours() << 11) | (d.getMinutes() << 5) | (d.getSeconds() >> 1),
    date: ((d.getFullYear() - 1980) << 9) | ((d.getMonth() + 1) << 5) | d.getDate(),
  };
}
// files: [{name, data:Buffer}] -> zip Buffer (STORE)
function zipStore(files) {
  const now = dosDateTime(new Date());
  const locals = [];
  const centrals = [];
  let offset = 0;
  for (const f of files) {
    const nameBuf = Buffer.from(f.name, 'utf8');
    const data = f.data;
    const crc = crc32(data);
    const lh = Buffer.alloc(30);
    lh.writeUInt32LE(0x04034b50, 0);
    lh.writeUInt16LE(20, 4);          // version needed
    lh.writeUInt16LE(0x0800, 6);      // flags: UTF-8 names
    lh.writeUInt16LE(0, 8);           // method: store
    lh.writeUInt16LE(now.time, 10);
    lh.writeUInt16LE(now.date, 12);
    lh.writeUInt32LE(crc, 14);
    lh.writeUInt32LE(data.length, 18);
    lh.writeUInt32LE(data.length, 22);
    lh.writeUInt16LE(nameBuf.length, 26);
    lh.writeUInt16LE(0, 28);
    const local = Buffer.concat([lh, nameBuf, data]);
    locals.push(local);

    const ch = Buffer.alloc(46);
    ch.writeUInt32LE(0x02014b50, 0);
    ch.writeUInt16LE(20, 4);          // version made by
    ch.writeUInt16LE(20, 6);          // version needed
    ch.writeUInt16LE(0x0800, 8);
    ch.writeUInt16LE(0, 10);
    ch.writeUInt16LE(now.time, 12);
    ch.writeUInt16LE(now.date, 14);
    ch.writeUInt32LE(crc, 16);
    ch.writeUInt32LE(data.length, 20);
    ch.writeUInt32LE(data.length, 24);
    ch.writeUInt16LE(nameBuf.length, 28);
    // extra/comment/disk/attrs = 0
    ch.writeUInt32LE(offset, 42);
    centrals.push(Buffer.concat([ch, nameBuf]));
    offset += local.length;
  }
  const centralBuf = Buffer.concat(centrals);
  const eocd = Buffer.alloc(22);
  eocd.writeUInt32LE(0x06054b50, 0);
  eocd.writeUInt16LE(files.length, 8);
  eocd.writeUInt16LE(files.length, 10);
  eocd.writeUInt32LE(centralBuf.length, 12);
  eocd.writeUInt32LE(offset, 16);
  return Buffer.concat([...locals, centralBuf, eocd]);
}
// zip Buffer -> Map(name -> Buffer)
function unzip(buf) {
  let eocd = -1;
  for (let i = buf.length - 22; i >= Math.max(0, buf.length - 65557); i--) {
    if (buf.readUInt32LE(i) === 0x06054b50 && i + 22 + buf.readUInt16LE(i + 20) === buf.length) { eocd = i; break; }
  }
  if (eocd < 0) throw new Error('不是有效的 zip（找不到 EOCD）');
  if (buf.readUInt16LE(eocd + 4) || buf.readUInt16LE(eocd + 6) ||
      buf.readUInt16LE(eocd + 8) !== buf.readUInt16LE(eocd + 10)) throw new Error('不支持分卷 ZIP');
  const count = buf.readUInt16LE(eocd + 10);
  const directorySize = buf.readUInt32LE(eocd + 12), directoryStart = buf.readUInt32LE(eocd + 16);
  if (count === 65535 || directorySize === 0xffffffff || directoryStart === 0xffffffff) throw new Error('不支持 ZIP64');
  if (directoryStart + directorySize !== eocd) throw new Error('zip 中央目录范围损坏');
  let p = directoryStart, totalBytes = 0;
  const maxBytes = 256 * 1024 * 1024; // Local parser limit, not a platform upload limit.
  const out = new Map();
  for (let i = 0; i < count; i++) {
    if (p + 46 > eocd || buf.readUInt32LE(p) !== 0x02014b50) throw new Error('zip 中央目录损坏');
    const flags = buf.readUInt16LE(p + 8);
    if (flags & 0x41 || buf.readUInt16LE(p + 34)) throw new Error('不支持加密或分卷 ZIP');
    const method = buf.readUInt16LE(p + 10);
    const expectedCrc = buf.readUInt32LE(p + 16);
    const compSize = buf.readUInt32LE(p + 20);
    const size = buf.readUInt32LE(p + 24);
    const nameLen = buf.readUInt16LE(p + 28);
    const extraLen = buf.readUInt16LE(p + 30);
    const commentLen = buf.readUInt16LE(p + 32);
    const localOff = buf.readUInt32LE(p + 42);
    if (p + 46 + nameLen + extraLen + commentLen > eocd || localOff + 30 > directoryStart) throw new Error('zip 条目范围损坏');
    if (compSize === 0xffffffff || size === 0xffffffff || localOff === 0xffffffff) throw new Error('不支持 ZIP64 条目');
    totalBytes += size;
    if (totalBytes > maxBytes) throw new Error('ZIP 解压总量超过本地解析器 256 MiB 上限');
    const name = buf.slice(p + 46, p + 46 + nameLen).toString('utf8');
    if (out.has(name)) throw new Error('zip 含重复条目，不能确定唯一内容');
    // local header
    if (buf.readUInt32LE(localOff) !== 0x04034b50 || buf.readUInt16LE(localOff + 8) !== method ||
        buf.readUInt16LE(localOff + 6) !== flags) throw new Error('zip 本地头与中央目录不一致');
    const lNameLen = buf.readUInt16LE(localOff + 26);
    const lExtraLen = buf.readUInt16LE(localOff + 28);
    const dataStart = localOff + 30 + lNameLen + lExtraLen;
    if (dataStart + compSize > directoryStart ||
        !buf.slice(localOff + 30, localOff + 30 + lNameLen).equals(buf.slice(p + 46, p + 46 + nameLen))) throw new Error('zip 数据范围或条目名损坏');
    const raw = buf.slice(dataStart, dataStart + compSize);
    let data;
    if (method === 0) data = raw;
    else if (method === 8) data = zlib.inflateRawSync(raw, { maxOutputLength: Math.max(1, size) });
    else throw new Error(`不支持的 zip 压缩方法 ${method}: ${name}`);
    if (data.length !== size || crc32(data) !== expectedCrc) throw new Error('zip 内容大小或 CRC 校验未通过');
    out.set(name, data);
    p += 46 + nameLen + extraLen + commentLen;
  }
  if (p !== eocd) throw new Error('zip 中央目录条目数不一致');
  return out;
}

/* ---------------- 输入定位 ---------------- */
function loadCozeFromZipBuffer(buf) {
  const entries = unzip(buf);
  // 找 MANIFEST 定位主工作流
  let mainName = null;
  for (const [name, data] of entries) {
    if (/(^|\/)MANIFEST\.ya?ml$/i.test(name)) {
      try { mainName = yaml.load(data.toString('utf8')).main.name; } catch (e) {}
    }
  }
  const wf = [...entries.keys()].filter(n => /(^|\/)workflow\/[^/]+\.ya?ml$/i.test(n));
  if (wf.length === 0) throw new Error('zip 内未找到 workflow/*.yaml');
  let pick = wf.find(n => mainName && n.endsWith('/' + mainName + '.yaml')) || (wf.length === 1 ? wf[0] : null);
  if (!pick) throw new Error('zip 内含多个工作流，无法自动选择: ' + wf.join(', '));
  return { doc: yaml.load(entries.get(pick).toString('utf8')), sourceLabel: pick };
}
// 上传文件（Buffer）入口：.zip / .yaml / 自动嗅探
function loadCozeFromBuffer(buf, filename) {
  const lower = (filename || '').toLowerCase();
  if (lower.endsWith('.zip')) return loadCozeFromZipBuffer(buf);
  if (lower.endsWith('.yaml') || lower.endsWith('.yml')) return { doc: yaml.load(buf.toString('utf8')), sourceLabel: filename };
  if (buf.length >= 4 && buf.readUInt32LE(0) === 0x04034b50) return loadCozeFromZipBuffer(buf);
  return { doc: yaml.load(buf.toString('utf8')), sourceLabel: filename || 'upload' };
}
function loadCoze(inputPath) {
  const st = fs.statSync(inputPath);
  if (st.isFile() && inputPath.toLowerCase().endsWith('.zip')) {
    return loadCozeFromZipBuffer(fs.readFileSync(inputPath));
  }
  if (st.isFile()) return { doc: yaml.load(fs.readFileSync(inputPath, 'utf8')), sourceLabel: inputPath };
  // 目录
  const wfDir = path.join(inputPath, 'workflow');
  const dir = fs.existsSync(wfDir) ? wfDir : inputPath;
  const ymls = fs.readdirSync(dir).filter(f => /\.ya?ml$/i.test(f));
  if (ymls.length === 0) throw new Error('目录内未找到 yaml: ' + dir);
  if (ymls.length !== 1) throw new Error('目录内含多个工作流；请显式传入要转换的 YAML 文件');
  const pick = path.join(dir, ymls[0]);
  return { doc: yaml.load(fs.readFileSync(pick, 'utf8')), sourceLabel: pick };
}

/* ---------------- 转换 ---------------- */
const TYPE_MAP = {
  start: 'Start', end: 'End', llm: 'LLM', output: 'Output', intent: 'Classifier', knowledge: 'Retrieval',
  code: 'Script', text: 'Script', variable_merge: 'VariableHandle', condition: 'Judge', loop: 'Iterator',
};
const ID_CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
function makeIdGen() {
  const used = new Set();
  return function (type) {
    for (;;) {
      let s = '';
      for (let i = 0; i < 4; i++) s += ID_CHARS[Math.floor(Math.random() * ID_CHARS.length)];
      const id = `${type}_${s}`;
      if (!used.has(id)) { used.add(id); return id; }
    }
  };
}
const histParam = () => ({ key: 'historyList', type: 'Array<String>', valueFrom: 'refer', value: '${sys.historyList}' });
const shortMemory = (enabled, round) => ({ enabled, type: 'self', round, param: histParam() });

function convert(doc, opts = {}) {
  const allowUnknown = !!opts.allowUnknown;
  const nodes = doc.nodes || [];
  const edges = doc.edges || [];
  const allEdges = [];
  (function indexEdges(scope) {
    allEdges.push(...(scope.edges || []));
    for (const node of scope.nodes || []) if (node.nodes) indexEdges(node);
  })(doc);
  const byId = {};
  (function index(list) { for (const n of list) {
    if (!n.id || byId[n.id]) throw new Error('源节点 ID 为空或重复');
    byId[n.id] = n; if (n.nodes) index(n.nodes);
  } })(nodes);
  const startNode = nodes.find(n => n.type === 'start');
  if (!startNode) throw new Error('缺少 start 节点');
  const startId = startNode.id;

  // Coze start 内置变量 -> 百炼 sys 变量；其余才是自定义输入（声明为 Start 输出）
  // 用户输入 query/USER_INPUT -> sys.query；图片(image 类型/imageList) -> sys.imageList；CONVERSATION_NAME 无等价物
  const startSys = { USER_INPUT: 'sys.query', query: 'sys.query' }, startCustom = {}, startIgnore = new Set(['CONVERSATION_NAME', 'conversation_id']);
  for (const [name, schema] of Object.entries((startNode.parameters && startNode.parameters.node_outputs) || {})) {
    if (startSys[name] || startIgnore.has(name)) continue;
    if ((schema && schema.type === 'image') || name === 'imageList' || name === 'USER_IMAGE') startSys[name] = 'sys.imageList';
    else startCustom[name] = schema;
  }

  const genId = makeIdGen();
  const bid = {};           // cozeId -> bailianId
  const nodeMap = [];       // 报告用
  const warnings = [];
  const knowledgeAssoc = [];
  const unknown = [];       // allowUnknown 模式下待 LLM 兜底的节点
  const pending = new Set();
  const anchorInfo = {};   // 循环 inline 锚点 cozeId -> Iterator bailianId（item/index/output 统一引用）
  function assignId(n) {
    if (n.type === 'comment' || n.type === 'drawing_board') {
      nodeMap.push({ cozeId: n.id, cozeType: n.type, cozeTitle: n.title, bailianId: '-', bailianType: '(画布辅助，跳过)' });
      return;
    }
    const t = TYPE_MAP[n.type];
    if (!t) {
      if (!allowUnknown) throw new Error(`暂不支持的 Coze 节点类型 "${n.type}" (id=${n.id}, title=${n.title})。请扩展 TYPE_MAP。`);
      bid[n.id] = genId('Unknown');
      pending.add(n.id);
      unknown.push({ cozeId: n.id, bailianId: bid[n.id], cozeNode: n });
      nodeMap.push({ cozeId: n.id, cozeType: n.type, cozeTitle: n.title, bailianId: bid[n.id], bailianType: '(待定)', pending: true });
      return;
    }
    bid[n.id] = genId(t);
    nodeMap.push({ cozeId: n.id, cozeType: n.type, cozeTitle: n.title, bailianId: bid[n.id], bailianType: t });
    if (n.type === 'loop') {
      for (const b of n.nodes || []) assignId(b);
      const bodyIds = new Set((n.nodes || []).map(b => b.id));
      for (const e of n.edges || []) {
        if (!bodyIds.has(e.source_node)) anchorInfo[e.source_node] = bid[n.id];
        if (!bodyIds.has(e.target_node)) anchorInfo[e.target_node] = bid[n.id];
      }
    }
  }
  for (const n of nodes) assignId(n);

  // 变量引用解析: (ref_node, path) -> 百炼 ${...}
  function resolveRef(refNode, refPath) {
    if (anchorInfo[refNode]) return `\${${anchorInfo[refNode]}.${refPath}}`;
    if (refNode === startId) {
      const root = String(refPath || '').split('.')[0];
      if (startSys[root]) return `\${${startSys[root]}}`;
      if (startIgnore.has(root)) { warnings.push(`${root} 无百炼等价物，已忽略 (引用方路径 ${refPath})`); return ''; }
      if (startCustom[root]) return `\${${bid[startId]}.${refPath}}`;
      warnings.push(`start 未知输出 ${refPath}，置空`); return '';
    }
    const src = byId[refNode];
    if (!src) { warnings.push(`引用了不存在的节点 ${refNode}`); return ''; }
    const id = bid[refNode];
    if (src.type === 'knowledge' && refPath === 'outputList') return `\${${id}.result}`;
    if (src.type === 'llm' && refPath === 'output') return `\${${id}.result}`;
    if (src.type === 'llm' && refPath === 'reasoning_content') return `\${${id}.reasoningContent}`;
    if (src.type === 'intent' && refPath === 'classificationId') return `\${${id}.result.subject}`;
    if (src.type === 'intent' && refPath === 'reason') return `\${${id}.result.thought}`;
    const root = String(refPath || '').split('.')[0];
    if (src.parameters && src.parameters.node_outputs && src.parameters.node_outputs[root]) return `\${${id}.${refPath}}`;
    if (pending.has(refNode)) { warnings.push(`引用了待兜底节点 ${refNode}.${refPath}，暂用 .result，需复核`); return `\${${id}.result}`; }
    warnings.push(`未映射的引用 ${refNode}.${refPath} (type=${src.type})，置空`);
    return '';
  }
  // 用 node_inputs 把 {{var}} 替换为百炼引用
  function resolveText(text, nodeInputs) {
    if (typeof text !== 'string' || !text) return text || '';
    const varMap = {};
    for (const ni of nodeInputs || []) {
      const v = ni.input && ni.input.value;
      if (v && typeof v === 'object' && v.ref_node) varMap[ni.name] = resolveRef(v.ref_node, v.path);
    }
    return text.replace(/\{\{\s*([\w.]+)\s*\}\}/g, (m, name) => {
      if (name in varMap) return varMap[name];
      warnings.push(`节点文本中的 {{${name}}} 未在 node_inputs 找到映射，保留原样`);
      return m;
    });
  }
  function valueOf(input) {
    const v = input && input.value;
    if (v && typeof v === 'object' && v.ref_node) {
      const value = resolveRef(v.ref_node, v.path);
      return { valueFrom: 'refer', value };
    }
    return { valueFrom: 'input', value: v == null ? '' : v };
  }
  function bailianType(schema) {
    const t = schema && schema.type;
    if (t === 'list' || t === 'array') return `Array<${bailianType(schema.items || { type: 'string' })}>`;
    return ({ string: 'String', integer: 'Integer', number: 'Number', boolean: 'Boolean', object: 'Object' })[t] || 'String';
  }
  function outputParam(key, schema) {
    const p = { key, type: bailianType(schema), desc: '' };
    const props = schema && ['list', 'array'].includes(schema.type) ? schema.items && schema.items.properties : schema && schema.properties;
    if (props) p.properties = Object.entries(props).map(([k, v]) => outputParam(k, v));
    return p;
  }
  function outputParams(schemas) {
    return Object.entries(schemas || {}).map(([key, schema]) => outputParam(key, schema));
  }
  function inputType(ni) {
    const v = ni.input && ni.input.value;
    const src = v && byId[v.ref_node];
    const root = v && v.path && String(v.path).split('.')[0];
    const schema = src && src.parameters && src.parameters.node_outputs && src.parameters.node_outputs[root];
    return schema ? bailianType(schema) : Array.isArray(v && v.value) ? 'Array<String>' : 'String';
  }
  function scriptConfig(n, content) {
    const P = n.parameters || {};
    const inputParams = (P.node_inputs || []).map(ni => ({ key: ni.name, type: inputType(ni), ...valueOf(ni.input) }));
    return { inputParams, outputParams: outputParams(P.node_outputs), nodeParam: {
      scriptContent: content, scriptType: (P.language === 3 || /^\s*(import |from |async def main|def main)/m.test(String(P.code || ''))) ? 'python' : 'javascript',
      retryConfig: { retryEnabled: false, maxRetries: 3, retryInterval: 500 },
      tryCatchConfig: { strategy: 'noop', defaultValues: [] },
    } };
  }
  function codeContent(code, language) {
    const src = String(code || '');
    const isPy = language === 3 || /^\s*(import |from |async def main|def main)/m.test(src);
    if (isPy) {
      // 百炼 Python 入口 def main():，params 全局注入；去掉 Coze 的 args 包装
      let adapted = src
        .replace(/async\s+def\s+main\s*\([^)]*\)\s*(->[^:]*)?:/, 'def main():')
        .replace(/def\s+main\s*\([^)]*\)\s*(->[^:]*)?:/, 'def main():')
        .replace(/^[ \t]*params\s*=\s*args\s*\[\s*['"]params['"]\s*\][ \t]*\r?\n/gm, '')
        .replace(/^[ \t]*params\s*=\s*args\.params[ \t]*\r?\n/gm, '')
        .replace(/args\s*\[\s*['"]params['"]\s*\]/g, 'params')
        .replace(/args\.params/g, 'params')
        .replace(/^[ \t]*params\s*=\s*params[ \t]*\r?\n/gm, '');
      if (/\bawait\b|\basync\s+(?:for|with)\b/.test(adapted)) adapted = adapted.replace(/^([ \t]*)def main\(\):/m, '$1async def main():');
      return adapted;
    }
    // 百炼 JS 入口 function main()（无参），params 全局注入；去 TS 注解与解构签名
    let adapted = src
      .replace(/async\s+function\s+main\s*\(\s*\{\s*params\s*\}\s*:\s*Args\s*\)\s*:\s*Promise\s*<\s*Output\s*>/, 'function main()')
      .replace(/function\s+main\s*\(\s*\{\s*params\s*\}\s*:\s*Args\s*\)/, 'function main()')
      .replace(/async\s+function\s+main\s*\(\s*\{\s*params\s*\}\s*\)/, 'function main()')
      .replace(/function\s+main\s*\(\s*\{\s*params\s*\}\s*\)/, 'function main()')
      .replace(/(?:async\s+)?function\s+main\s*\(\s*args(?:\s*:\s*Args)?\s*\)(?:\s*:\s*Promise\s*<\s*Output\s*>)?/, 'function main()')
      .replace(/(?:const|let|var)\s+params\s*=\s*args\.params\s*;?/g, '')
      .replace(/(?:const|let|var)\s*\{\s*params\s*\}\s*=\s*args\s*;?/g, '')
      .replace(/args\.params/g, 'params');
    if (!/\bawait\b/.test(adapted)) adapted = adapted.replace(/async\s+function\s+main\s*\(\s*\)/, 'function main()');
    // Actual async work cannot be made synchronous by deleting a keyword.
    if (/\bawait\b/.test(adapted) && /^\s*function main\(\)/m.test(adapted)) {
      adapted = adapted.replace(/function main\(\)/, 'async function main()');
    }
    return adapted;
  }
  const llmParamOf = (n) => {
    const lp = (n.parameters && n.parameters.llmParam) || [];
    if (!Array.isArray(lp)) return lp; // intent 节点的 llmParam 是对象
    const o = {};
    for (const p of lp) o[p.name] = p.input ? p.input.value : undefined;
    return o;
  };
  const round = (v) => Math.round(Number(v) || 0);

  function buildNodeConfig(n) {
    const id = bid[n.id];
    const base = { id, type: TYPE_MAP[n.type], name: n.title, x: round(n.position && n.position.x), y: round(n.position && n.position.y) };
    const P = n.parameters || {};

    if (pending.has(n.id)) return {};

    if (n.type === 'start') {
      // 内置 query/image 走 sys 变量（不声明为自定义输出）；仅真正自定义输入声明为 Start 输出
      return { inputParams: [], outputParams: outputParams(startCustom), nodeParam: {} } ;

    } else if (n.type === 'output') {
      const content = (P.content && P.content.value && P.content.value.content) || '';
      return { inputParams: [], outputParams: [], nodeParam: { output: resolveText(content, P.node_inputs), streamSwitch: !!P.streamingOutput } } ;

    } else if (n.type === 'end') {
      const content = (P.content && P.content.value && P.content.value.content) || '';
      if (P.terminatePlan === 'returnVariables' || (!content && (P.node_inputs || []).length)) {
        const jsonParams = (P.node_inputs || []).map(ni => ({ key: ni.name, type: inputType(ni), ...valueOf(ni.input) }));
        return { inputParams: [], outputParams: [], nodeParam: { jsonParams, outputType: 'json', textTemplate: '' } };
      }
      return { inputParams: [], outputParams: [], nodeParam: { jsonParams: [], outputType: 'text', textTemplate: resolveText(content, P.node_inputs) } } ;

    } else if (n.type === 'knowledge') {
      const dp = {};
      for (const p of P.datasetParam || []) dp[p.name] = p.input ? p.input.value : undefined;
      const datasetIds = dp.datasetList || [];
      const topK = parseInt(dp.topK, 10) || 10;
      const useRewrite = !!dp.useRewrite;
      knowledgeAssoc.push({ bailianId: id, name: n.title, cozeDatasetIds: datasetIds });
      const scene = {};
      for (const k of ['image', 'document', 'table']) {
        scene[k] = { prompt_strategy: { rerank_top_n: 5, prompt_max_token_length: 2000, prompt_strategy_name: 'topk' }, rewrite: { enable_rewrite: useRewrite } };
      }
      return {
        inputParams: [
          { key: 'content', type: 'String', valueFrom: 'refer', value: '${sys.query}' },
          { key: 'imageList', type: 'Array<String>', valueFrom: 'refer', value: '${sys.imageList}' },
          { key: 'searchFilters', type: 'Array<Object>', valueFrom: 'refer', value: '[]' },
        ],
        outputParams: [ { key: 'result', type: 'Object', desc: '输出结果', properties: [
          { key: 'chunkList', type: 'Array<Object>', desc: '召回片段列表', properties: [
            { key: 'content', type: 'String', desc: '内容' },
            { key: 'title', type: 'String', desc: '标题' },
            { key: 'documentName', type: 'String', desc: '文档名称' },
            { key: 'score', type: 'Number', desc: '分数' },
            { key: 'id', type: 'String', desc: '切片id' },
            { key: 'dataId', type: 'String', desc: '文档id' },
            { key: 'docUrl', type: 'String', desc: '源文件下载链接' },
            { key: 'knowledgeBaseId', type: 'String', desc: '知识库id' },
            { key: 'nid', type: 'String', desc: '原文标识' },
            { key: 'images', type: 'Array<String>', desc: '图片列表' },
            { key: 'pageNumber', type: 'Array<Number>', desc: '页码' },
          ] },
          { key: 'rewriteQuery', type: 'String', desc: '改写后内容' },
        ] } ],
        nodeParam: { topK, scene_config: scene, search_mode: 'direct_search', knowledgeBaseCodeList: [] },
      } ;

    } else if (n.type === 'llm') {
      const lp = llmParamOf(n);
      const prompt = typeof lp.prompt === 'string' ? lp.prompt : (lp.prompt && lp.prompt.content) || '';
      const sysPrompt = typeof lp.systemPrompt === 'string' ? lp.systemPrompt : (lp.systemPrompt && lp.systemPrompt.content) || '';
      const thinking = lp.thinkingType === 'enabled';
      const chatRound = parseInt(lp.chatHistoryRound, 10) || 3;
      const enableHist = !!lp.enableChatHistory;
      return {
        outputParams: [
          { key: 'result', type: 'String', desc: '文本输出' },
          { key: 'reasoningContent', type: 'String', desc: '深度思考' },
        ],
        nodeParam: {
          promptContent: resolveText(prompt, P.node_inputs),
          shortMemory: shortMemory(enableHist, chatRound),
          tryCatchConfig: { strategy: 'noop', defaultValues: [ { key: 'result', type: 'String', desc: '文本输出', isSystem: true } ] },
          batchEnable: false,
          modelConfig: { modelId: 'auto', modelName: 'AUTO', params: { temperature: 0.7, top_p: 0.8, enable_thinking: thinking, thinking_budget: 4000 }, referParams: [ { type: 'String', key: 'vlImageUrl', desc: '图片地址', valueFrom: 'refer' }, { type: 'String', key: 'vlVideoUrl', desc: '视频地址', valueFrom: 'refer' } ] },
          retryConfig: { retryEnabled: false, maxRetries: 3, retryInterval: 500 },
          concurrentSize: 5,
          processCanOutput: false,
          contextParam: histParam(),
          sysPromptContent: resolveText(sysPrompt, P.node_inputs),
          batchSize: 50,
          contextSwitch: enableHist,
        },
      } ;

    } else if (n.type === 'code') {
      return scriptConfig(n, codeContent(P.code, P.language)) ;

    } else if (n.type === 'text') {
      let content;
      if (P.method === 'split') {
        const delimiters = ((P.splitParams || []).find(p => p.name === 'delimiters') || {}).input;
        const ds = (delimiters && delimiters.value) || [];
        content = `function main() {\n  const delimiters = ${JSON.stringify(ds)};\n  const escaped = delimiters.map(s => s.replace(/[.*+?^\${}()|[\]\\]/g, '\\$&'));\n  const text = String(params.String ?? '');\n  return { output: escaped.length ? text.split(new RegExp(escaped.join('|'), 'g')) : [text] };\n}`;
      } else if (P.method === 'concat') {
        const params = P.concatParams || [];
        const template = ((params.find(p => p.name === 'concatResult') || {}).input || {}).value || '';
        const separator = ((params.find(p => p.name === 'arrayItemConcatChar') || {}).input || {}).value || '';
        content = `function main() {\n  const template = ${JSON.stringify(template)};\n  const separator = ${JSON.stringify(separator)};\n  const output = template.replace(/\\{\\{\\s*([\\w.]+)\\s*\\}\\}/g, (_, key) => {\n    const value = params[key];\n    return Array.isArray(value) ? value.join(separator) : String(value ?? '');\n  });\n  return { output };\n}`;
      } else {
        throw new Error(`text 节点仅支持 split/concat，收到 ${P.method} (id=${n.id})`);
      }
      return scriptConfig(n, content) ;

    } else if (n.type === 'variable_merge') {
      const groups = (P.mergeGroups || []).map(g => ({
        groupId: g.name, groupName: g.name, outputType: 'String',
        variables: (g.variables || []).map((v, i) => {
          const c = v.value && v.value.content;
          const dot = c && c.name ? c.name.indexOf('.') : -1;
          const refPath = dot < 0 ? (c && c.name) : c.name.slice(dot + 1);
          return { id: `var${i + 1}`, valueFrom: 'refer', type: bailianType(v), value: c ? resolveRef(c.blockID, refPath) : '' };
        }),
        groupStrategy: 'firstNotNull',
      }));
      return { inputParams: [], outputParams: outputParams(P.node_outputs), nodeParam: { groups, groupStrategy: 'firstNotNull', type: 'group' } } ;

    } else if (n.type === 'condition') {
      const outEdges = allEdges.filter(e => e.source_node === n.id);
      const targetOf = port => { const e = outEdges.find(x => x.source_port === port); return e ? [bid[e.target_node]] : []; };
      // Coze operator 数字枚举没有稳定的跨平台对应；保留源条件供导入后复核，不猜成语义。
      const branches = (P.branches || []).map((b, i) => {
        const port = b.id || b.name || ((P.branches || []).length === 1 ? 'true' : 'branch_' + i);
        return { id: port, label: `条件${i + 1}`, targetIds: targetOf(port), cozeCondition: b.condition };
      });
      branches.push({ id: 'default', label: '默认条件', targetIds: targetOf('false') });
      warnings.push(`条件节点 ${n.title} 已保留 Coze 条件原文与 true/false 连线；operator 需导入后按百炼条件配置复核`);
      return { inputParams: [], outputParams: [], nodeParam: { branches } } ;

    } else if (n.type === 'intent') {
      const lp = llmParamOf(n);
      const sysPrompt = (lp.systemPrompt && lp.systemPrompt.value && lp.systemPrompt.value.content) || '';
      const intents = P.intents || [];
      // 由出边构建 conditions：branch_i -> 对应目标；default -> 兜底目标
      const outEdges = allEdges.filter(e => e.source_node === n.id);
      const conditions = [];
      intents.forEach((it, i) => {
        const port = 'branch_' + i;
        const e = outEdges.find(x => x.source_port === port);
        if (!e) { warnings.push(`意图 "${it.name}" 缺少 ${port} 出边`); return; }
        conditions.push({ conditionId: port, subject: it.name, targetIds: [bid[e.target_node]] });
      });
      const def = outEdges.find(x => x.source_port === 'default');
      conditions.push({ conditionId: 'default', subject: '', targetIds: def ? [bid[def.target_node]] : [] });
      const maxTokens = parseInt(lp.maxTokens, 10) || 1024;
      return {
        inputParams: [ { key: 'content', type: 'String', valueFrom: 'refer', value: '${sys.query}' } ],
        outputParams: [ { key: 'result', type: 'Object', desc: '输出结果', properties: [
          { key: 'thought', type: 'String', desc: '思考过程' },
          { key: 'subject', type: 'String', desc: '命中主题' },
        ] } ],
        nodeParam: {
          shortMemory: shortMemory(false, parseInt(lp.chatHistoryRound, 10) || 3),
          multiDecision: false,
          modelConfig: { modelId: 'auto', modelName: 'AUTO', params: { temperature: 0.85, maxTokens, enable_search: false } },
          instruction: resolveText(sysPrompt, P.node_inputs),
          contextParam: histParam(),
          modeSwitch: 'efficient',
          conditions,
          contextSwitch: false,
        },
      };
    }
    return {};
  }

  // 循环 -> Iterator：循环体子图复用 buildNodeConfig；item 引用形如 ${IteratorId.input}
  function buildIteratorNode(n) {
    const id = bid[n.id];
    const P = n.parameters || {};
    const bodyNodes = n.nodes || [];
    const bodyIds = new Set(bodyNodes.map(b => b.id));
    // inline 锚点：出现在子图边里但不是循环体节点（本样例即 loop 自身 id）
    const anchors = new Set();
    for (const e of n.edges || []) {
      if (!bodyIds.has(e.source_node)) anchors.add(e.source_node);
      if (!bodyIds.has(e.target_node)) anchors.add(e.target_node);
    }
    const ist = genId('IteratorStart'), ien = genId('IteratorEnd');
    const blockNodes = [
      { id: ist, type: 'IteratorStart', name: '循环开始', parentId: id, x: 50, y: 150, width: 200, config: { inputParams: [], outputParams: [], nodeParam: {} } },
      { id: ien, type: 'IteratorEnd', name: '迭代结束', parentId: id, x: 900, y: 150, width: 200, config: { inputParams: [], outputParams: [], nodeParam: {} } },
    ];
    for (const b of bodyNodes) {
      if (b.type === 'comment' || b.type === 'drawing_board') continue;
      if (b.type === 'loop') { blockNodes.push({ ...buildIteratorNode(b), parentId: id }); continue; }
      const cfg = buildNodeConfig(b);
      blockNodes.push({ id: bid[b.id], type: TYPE_MAP[b.type] || 'Unknown', name: b.title, parentId: id, x: round(b.position && b.position.x), y: round(b.position && b.position.y), width: 300, config: cfg });
    }
    const blockEdges = [];
    const be = (s, t, port) => {
      const handle = port ? s + '_' + port : s;
      blockEdges.push({ id: s + '-' + handle + '-' + t + '-' + t, source: s, sourceHandle: handle, target: t, targetHandle: t });
    };
    for (const e of n.edges || []) {
      const sAnchor = anchors.has(e.source_node), tAnchor = anchors.has(e.target_node);
      if (sAnchor && !tAnchor) be(ist, bid[e.target_node]);
      else if (tAnchor && !sAnchor && bid[e.source_node]) be(bid[e.source_node], ien, e.source_port);
      else if (!sAnchor && !tAnchor && bid[e.source_node] && bid[e.target_node]) be(bid[e.source_node], bid[e.target_node], e.source_port);
    }
    // 数组输入：node_inputs -> inputParams（key 即循环体 item 引用名）
    const inputParams = (P.node_inputs || []).map(ni => ({ ...outputParam(ni.name, ni.input), ...valueOf(ni.input) }));
    // 输出聚合：node_outputs -> outputParams，循环体输出引用用方括号 ${X.[key]}
    const outputParams = Object.entries(P.node_outputs || {}).map(([key, no]) => {
      const schema = no && no.value;
      const ref = schema && schema.value;
      let value = '';
      if (ref && typeof ref === 'object' && ref.ref_node) {
        const r = resolveRef(ref.ref_node, ref.path);
        value = r.replace(/\$\{([^.}]+)\.([^}]+)\}/, '${$1.[$2]}');
      }
      return { key, type: bailianType(schema), value, valueFrom: 'refer' };
    });
    const loopCount = P.loopCount && P.loopCount.value && P.loopCount.value.content;
    return {
      id, type: 'Iterator', name: n.title, x: round(n.position && n.position.x), y: round(n.position && n.position.y),
      config: {
        inputParams, outputParams,
        nodeParam: {
          iteratorType: P.loopType === 'count' ? 'byCount' : 'byArray',
          countLimit: parseInt(loopCount, 10) || 100,
          variableParameters: [], terminations: [],
          block: { nodes: blockNodes, edges: blockEdges },
        },
      },
    };
  }

  const outNodes = [];
  for (const n of nodes) {
    if (n.type === 'comment' || n.type === 'drawing_board') continue;
    if (n.type === 'loop') { outNodes.push(buildIteratorNode(n)); continue; }
    const base = { id: bid[n.id], type: TYPE_MAP[n.type] || 'Unknown', name: n.title, x: round(n.position && n.position.x), y: round(n.position && n.position.y) };
    outNodes.push({ ...base, config: buildNodeConfig(n) });
  }

  // 边
  const outEdges = [];
  for (const e of edges) {
    const s = bid[e.source_node], t = bid[e.target_node];
    if (!s || !t) { warnings.push(`边引用了未转换节点 ${e.source_node}->${e.target_node}，跳过`); continue; }
    const srcNode = byId[e.source_node];
    let sourceHandle = s;
    if (e.source_port) sourceHandle = `${s}_${e.source_port}`;
    const targetHandle = t;
    outEdges.push({ id: `${s}-${sourceHandle}-${t}-${targetHandle}`, source: s, sourceHandle, target: t, targetHandle });
  }

  // Insert strict parsers in every graph scope; retain the declared item type and full objects.
  function insertArrayParsers(scopeNodes, scopeEdges) {
    for (const it of scopeNodes.filter(n => n.type === 'Iterator')) {
      if (it.config.nodeParam.iteratorType === 'byArray') for (const ip of it.config.inputParams || []) {
        const match = /^\$\{([^.}]+)\.result\}$/.exec(ip.value || '');
        const src = match && scopeNodes.find(n => n.id === match[1]);
        if (!src || src.type !== 'LLM') continue;
        if (!/^Array<.+>$/.test(ip.type)) throw new Error('LLM-fed Iterator must declare its array item type');
        const sid = genId('Script');
        const sourceLoop = nodeMap.find(n => n.bailianId === it.id);
        const field = (opts.arrayFields || {})[(sourceLoop ? sourceLoop.cozeId : it.id) + '.' + ip.key];
        const parserOptions = { type: ip.type };
        if (field) parserOptions.field = field;
        const output = { key: 'output', type: ip.type, desc: '' };
        if (ip.properties) output.properties = ip.properties;
        const parser = { id: sid, type: 'Script', name: '严格解析数组', x: (src.x || 0) + 350, y: src.y || 0, config: {
          inputParams: [{ key: 'input', type: 'String', value: ip.value, valueFrom: 'refer' }],
          outputParams: [output],
          nodeParam: { scriptContent: arrayParserScript(parserOptions), scriptType: 'javascript',
            retryConfig: { retryEnabled: false, maxRetries: 3, retryInterval: 500 },
            tryCatchConfig: { strategy: 'noop', defaultValues: [] } },
        } };
        if (it.parentId) parser.parentId = it.parentId;
        scopeNodes.push(parser);
        ip.value = '${' + sid + '.output}';
        const edge = scopeEdges.find(e => e.source === src.id && e.target === it.id);
        if (edge) { edge.target = sid; edge.targetHandle = sid; edge.id = `${edge.source}-${edge.sourceHandle}-${sid}-${sid}`; }
        else scopeEdges.push({ id: `${src.id}-${src.id}-${sid}-${sid}`, source: src.id, sourceHandle: src.id, target: sid, targetHandle: sid });
        scopeEdges.push({ id: `${sid}-${sid}-${it.id}-${it.id}`, source: sid, sourceHandle: sid, target: it.id, targetHandle: it.id });
        const instruction = field ? `仅输出一个完整 JSON 对象，字段 ${field} 必须是 ${ip.type}。不要添加说明文字。`
          : `仅输出一个完整的 ${ip.type} JSON 数组。不要添加说明文字。`;
        src.config.nodeParam.sysPromptContent = (src.config.nodeParam.sysPromptContent || '') + '\n' + instruction;
        warnings.push(`循环 ${it.name} 已插入严格 JSON 数组解析；保留 ${ip.type} 元素的全部字段，解析失败明确报错`);
      }
      const block = it.config.nodeParam.block;
      if (block) insertArrayParsers(block.nodes, block.edges);
    }
  }
  insertArrayParsers(outNodes, outEdges);
  const out = {
    app: { mode: 'workflow', name: doc.name || '转换工作流', subMode: doc.mode === 'chatflow' ? 'chat' : 'workflow' },
    kind: 'app',
    version: '0.1.0',
    workflow: {
      graph: { edges: outEdges, nodes: outNodes },
      globalConfig: { historyConfig: { historySwitch: true, historyMaxRound: 5 }, historyMaxRound: 5 },
    },
  };
  return { out, nodeMap, warnings, knowledgeAssoc, edgeCount: outEdges.length, unknown };
}

/* ---------------- 打包（CLI 与 web 共用） ---------------- */
function packageOutput(r) {
  const ymlStr = yaml.dump(r.out, { lineWidth: -1, noRefs: true, quotingType: '"' });
  const ymlBuf = Buffer.from(ymlStr, 'utf8');
  const md5 = crypto.createHash('md5').update(ymlBuf).digest('hex');
  const zipBuf = zipStore([
    { name: 'template.yml', data: ymlBuf },
    { name: 'md5.txt', data: Buffer.from(md5, 'utf8') },
  ]);
  return { ymlStr, ymlBuf, md5, zipBuf };
}

/* ---------------- 报告 ---------------- */
function buildReport(r, sourceLabel, outZip) {
  const lines = ['# Coze → 百炼工作流转换报告', '', '- 源：' + sourceLabel, '- 转换包：' + outZip,
    '- 本地转换完成；云端草稿、平台可见性、工具授权和业务运行尚未验收。',
    '- 节点映射数：' + r.nodeMap.length + '；顶层连线：' + r.edgeCount, '',
    '| Coze ID | 源类型 | 百炼 ID | 目标类型 |', '| --- | --- | --- | --- |'];
  for (const mapping of r.nodeMap) lines.push('| ' + [mapping.cozeId, mapping.cozeType, mapping.bailianId, mapping.bailianType].join(' | ') + ' |');
  lines.push('', '## 依赖与验收', '- 按真实工具 Schema 补 MCP/API/业务 Skill；名称相近不证明等价。',
    '- AUTO 模型是转换默认值；实际可用性、结构化输出和业务效果需验证。',
    '- 循环对象数组保留全部字段；严格解析失败会报错。当前项、索引、聚合仍需云端运行验证。',
    '- 条件运算符逐分支核实；不根据源数字枚举猜目标含义。',
    '- 使用 workflow_fix.py audit 检查目标；保存后回读 compare，不能用节点数量或 HTTP200 判成功。');
  if (r.knowledgeAssoc.length) {
    lines.push('', '| 目标 Retrieval | 源 Coze dataset ID | 目标 indexId |', '| --- | --- | --- |');
    for (const knowledge of r.knowledgeAssoc) lines.push('| ' + knowledge.bailianId + ' | ' + knowledge.cozeDatasetIds.join(', ') + ' | 待绑定已就绪资源 |');
  }
  if (r.unknown.length) lines.push('', '- 未知节点：' + r.unknown.length + '；该包属于待补齐材料，不能直接保存为可用工作流。');
  if (r.warnings.length) { lines.push('', '## 待复核项'); for (const warning of r.warnings) lines.push('- ' + warning); }
  return lines.join('\n');
}
/* ---------------- 校验 / 兜底装配（纯函数，供 agent 驱动未知节点映射） ---------------- */
// 结构校验：返回错误字符串数组（空=通过）。
function validate(out) {
  const errs = [];
  const topNodes = (out.workflow && out.workflow.graph && out.workflow.graph.nodes) || [];
  const topEdges = (out.workflow && out.workflow.graph && out.workflow.graph.edges) || [];
  // 展开 Iterator/Parallel 子图节点与边，统一校验
  const nodes = [], edges = [...topEdges];
  const scopes = [{ nodes: topNodes, edges: topEdges }];
  (function walk(list) {
    for (const n of list) {
      nodes.push(n);
      const blk = n.config && n.config.nodeParam && n.config.nodeParam.block;
      if (blk) { scopes.push({ nodes: blk.nodes || [], edges: blk.edges || [] }); if (blk.nodes) walk(blk.nodes); if (blk.edges) edges.push(...blk.edges); }
    }
  })(topNodes);
  const byId = {}; for (const n of nodes) {
    if (!n.id || byId[n.id]) errs.push('节点 ID 为空或重复');
    byId[n.id] = n;
  }
  for (const scope of scopes) {
    const local = new Set(scope.nodes.map(n => n.id));
    for (const edge of scope.edges) if (!local.has(edge.source) || !local.has(edge.target)) errs.push('边端点跨越子图或不存在');
  }
  const outKeys = {};
  for (const n of nodes) {
    const keys = new Set(((n.config && n.config.outputParams) || []).map(p => p.key).filter(Boolean));
    if (n.type === 'Iterator') { for (const p of (n.config.inputParams || [])) if (p.key) keys.add(p.key); keys.add('index'); }
    outKeys[n.id] = keys;
  }
  const sysKeys = new Set(['query', 'historyList', 'imageList']);
  if (!topNodes.some(n => n.type === 'Start')) errs.push('缺少 Start 节点');
  if (!topNodes.some(n => n.type === 'End')) errs.push('缺少 End 节点');
  for (const n of nodes) {
    if (!n.type || n.type === 'Unknown') errs.push(`节点 ${n.id}(${n.name}) 类型未确定（兜底未完成）`);
    if (!n.config || Object.keys(n.config).length === 0) errs.push(`节点 ${n.id}(${n.name}) config 为空`);
  }
  for (const e of edges) {
    if (!byId[e.source]) errs.push(`边 ${e.id} 的 source ${e.source} 不存在`);
    if (!byId[e.target]) errs.push(`边 ${e.id} 的 target ${e.target} 不存在`);
  }
  function scan(obj, where) {
    if (typeof obj === 'string') {
      for (const m of obj.matchAll(/\$\{([^}]+)\}/g)) {
        const expr = m[1];
        const dot = expr.indexOf('.');
        const head = dot < 0 ? expr : expr.slice(0, dot);
        const rest = dot < 0 ? '' : expr.slice(dot + 1);
        const k = rest.split('.')[0].replace(/^\[(.*)\]$/, '$1');
        if (head === 'sys') { if (!sysKeys.has(k)) errs.push(`${where}: 未知系统变量 \${${expr}}`); }
        else if (!byId[head]) errs.push(`${where}: 引用了不存在的节点 \${${expr}}`);
        else if (k && !outKeys[head].has(k)) errs.push(`${where}: 节点 ${head} 无输出 key "${k}" (\${${expr}})`);
      }
    } else if (Array.isArray(obj)) { for (const v of obj) scan(v, where); }
    else if (obj && typeof obj === 'object') { for (const k of Object.keys(obj)) scan(obj[k], where); }
  }
  for (const n of nodes) scan(n.config, `节点 ${n.id}(${n.name})`);
  for (const n of nodes) {
    const np = (n.config && n.config.nodeParam) || {};
    for (const c of (np.conditions || np.branches || [])) {
      for (const t of (c.targetIds || [])) if (!byId[t]) errs.push(`节点 ${n.id} 分支目标 ${t} 不存在`);
    }
  }
  return errs;
}

function nodeDirectory(out) {
  const dir = [{ id: 'sys', type: 'system', name: '系统变量', outputKeys: ['query', 'historyList', 'imageList'] }];
  (function walk(list) {
    for (const n of list) {
      const keys = ((n.config && n.config.outputParams) || []).map(p => p.key).filter(Boolean);
      dir.push({ id: n.id, type: n.type, name: n.name, outputKeys: keys });
      const blk = n.config && n.config.nodeParam && n.config.nodeParam.block;
      if (blk && blk.nodes) walk(blk.nodes);
    }
  })(out.workflow.graph.nodes);
  return dir;
}

function edgesAround(cozeDoc, nodeMap, cozeId) {
  const bid = {}; for (const m of nodeMap) bid[m.cozeId] = m.bailianId;
  const incoming = [], outgoing = [];
  const sourceEdges = [];
  (function collect(scope) { sourceEdges.push(...(scope.edges || [])); for (const n of scope.nodes || []) if (n.nodes) collect(n); })(cozeDoc);
  for (const e of sourceEdges) {
    if (e.target_node === cozeId) incoming.push({ fromCoze: e.source_node, fromBailian: bid[e.source_node], port: e.source_port || null });
    if (e.source_node === cozeId) outgoing.push({ toCoze: e.target_node, toBailian: bid[e.target_node], port: e.source_port || null });
  }
  return { incoming, outgoing };
}

function genIdFor(type, out) {
  const existing = new Set(nodeDirectory(out).map(n => n.id));
  const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
  let id;
  do { id = type + '_' + Array.from({ length: 4 }, () => chars[Math.floor(Math.random() * chars.length)]).join(''); } while (existing.has(id));
  return id;
}

// 把占位 id 全局替换为按类型生成的新 id，并写入 type+config（nodes/edges/引用/handle 一并更新）。
function applyMapping(out, placeholderId, mapping) {
  const catalog = yaml.load(fs.readFileSync(path.join(__dirname, '..', 'references', 'bailian-full-nodes.yml'), 'utf8'));
  const types = new Set(catalog.workflow.graph.nodes.map(n => n.type));
  types.add('MCP'); // Verified native workflow type, absent from the older export catalog.
  if (!types.has(mapping.bailianType)) throw new Error('映射类型不在已知目标 Schema 中；先更新 catalog');
  const newId = genIdFor(mapping.bailianType, out);
  const renamed = JSON.parse(JSON.stringify(out).split(placeholderId).join(newId));
  let node;
  (function find(list) { for (const item of list) {
    if (item.id === newId) node = item;
    const block = item.config && item.config.nodeParam && item.config.nodeParam.block;
    if (block && block.nodes) find(block.nodes);
  } })(renamed.workflow.graph.nodes);
  if (!node) throw new Error(`占位 id ${placeholderId} 不在图中`);
  node.type = mapping.bailianType;
  node.config = JSON.parse(JSON.stringify(mapping.config).split(placeholderId).join(newId));
  return { out: renamed, newId };
}

/* ---------------- CLI ---------------- */
function usage() {
  console.error(`用法:
  node coze2bailian.js <input.zip|.yaml|dir> [out.zip] [--allow-unknown] [--array-field LOOP_ID.INPUT_KEY=JSON_FIELD] [--overwrite]
      转换。覆盖类型直转；--allow-unknown 时未知节点留 Unknown 占位，并导出 <base>.unknown.json 供 agent 兜底。
  node coze2bailian.js validate <template.yml>
      校验结构/引用完整性（有错退出码 1）。
  node coze2bailian.js apply <template.yml> <mapping.json> [out.yml]
      按 mapping([{placeholderId,bailianType,config}]) 填充 Unknown 占位（自动改 id+type+config）。
  node coze2bailian.js bind <template.yml> <kb-bindings.json> [out.yml] [--overwrite]
      用知识库迁移验收得到的真实 indexId 填充 Retrieval 节点 knowledgeBaseCodeList。
      bindings 为 [{retrievalId,indexIds:[...]}]（也接受单个 indexId）。空绑定会继续阻塞 repack。
  node coze2bailian.js repack <template.yml> <out.zip> [--allow-incomplete] [--overwrite]
      把（编辑后的）template.yml 打包成 zip(template.yml+md5.txt)。`);
  process.exit(1);
}

function checkArtifact(file, overwrite, source) {
  if (source && path.resolve(file) === path.resolve(source)) throw new Error('不能覆盖源文件');
  if (fs.existsSync(file)) {
    const target = fs.lstatSync(file);
    if (target.isSymbolicLink()) throw new Error('输出是符号链接；请选择新路径');
    if (source) {
      const original = fs.statSync(source);
      if (target.dev === original.dev && target.ino === original.ino) throw new Error('输出与源文件是同一文件；请选择新路径');
    }
    if (!overwrite) throw new Error('输出已存在；请选择新路径或显式 --overwrite');
  }
}

function writeArtifact(file, data, overwrite, source) {
  checkArtifact(file, overwrite, source);
  fs.mkdirSync(path.dirname(path.resolve(file)), { recursive: true });
  fs.writeFileSync(file, data, { flag: overwrite ? 'w' : 'wx' });
}

function main() {
  const argv = process.argv.slice(2);
  const cmd = argv[0];

  if (cmd === 'validate') {
    const f = argv[1]; if (!f) usage();
    const out = yaml.load(fs.readFileSync(f, 'utf8'));
    const errs = validate(out);
    if (errs.length) { console.error('校验未通过:\n- ' + errs.join('\n- ')); process.exit(1); }
    console.log('校验通过：结构完整、引用全部可解析。');
    return;
  }

  if (cmd === 'repack') {
    const f = argv[1], outZip = argv[2]; if (!f || !outZip) usage();
    const out = yaml.load(fs.readFileSync(f, 'utf8'));
    const errs = validate(out);
    if (errs.length) { console.error('打包前校验未通过，请先修复:\n- ' + errs.join('\n- ')); process.exit(1); }
    const blockers = blockingConfig(out);
    if (blockers.length && !argv.includes('--allow-incomplete')) throw new Error('仍有依赖或运行契约阻塞；先 audit/修复，临时审阅包可显式使用 --allow-incomplete');
    const { md5, zipBuf } = packageOutput({ out });
    writeArtifact(outZip, zipBuf, argv.includes('--overwrite'), f);
    console.log('OK 已打包:', outZip, 'md5:', md5);
    return;
  }

  if (cmd === 'bind') {
    const f = argv[1], bf = argv[2]; if (!f || !bf) usage();
    const outFile = argv[3] && !argv[3].startsWith('--') ? argv[3] : f.replace(/\.ya?ml$/i, '') + '.bound.yml';
    const out = yaml.load(fs.readFileSync(f, 'utf8'));
    const bindings = JSON.parse(fs.readFileSync(bf, 'utf8'));
    const nodes = [];
    (function find(list) { for (const item of list) {
      nodes.push(item);
      const block = item.config && item.config.nodeParam && item.config.nodeParam.block;
      if (block && block.nodes) find(block.nodes);
    } })((out.workflow && out.workflow.graph && out.workflow.graph.nodes) || []);
    for (const b of [].concat(bindings)) {
      const ids = [].concat(b.indexIds !== undefined ? b.indexIds : b.indexId).filter(Boolean);
      if (!b.retrievalId || !ids.length) throw new Error('bindings 每项需 {retrievalId, indexIds|indexId}，且 indexId 不能为空');
      const node = nodes.find(n => n.id === b.retrievalId);
      if (!node) throw new Error(`检索节点 ${b.retrievalId} 不在图中；以转换报告的“目标 Retrieval”列名为准`);
      if (node.type !== 'Retrieval') throw new Error(`${b.retrievalId} 的 type 是 ${node.type}，不是 Retrieval`);
      node.config = node.config || {};
      node.config.nodeParam = node.config.nodeParam || {};
      node.config.nodeParam.knowledgeBaseCodeList = ids;
      console.log(`已绑定 ${b.retrievalId} <- ${ids.join(', ')}`);
    }
    const errs = validate(out);
    if (errs.length) throw new Error('绑定后校验未通过；未写文件:\n- ' + errs.join('\n- '));
    writeArtifact(outFile, yaml.dump(out, { lineWidth: -1, noRefs: true, quotingType: '"' }), argv.includes('--overwrite'), f);
    const unbound = nodes.filter(n => n.type === 'Retrieval' && !(n.config && n.config.nodeParam && (n.config.nodeParam.knowledgeBaseCodeList || []).length)).map(n => n.id);
    console.log(unbound.length ? ('仍有未绑定 Retrieval（repack 会阻塞）: ' + unbound.join(', ')) : '所有 Retrieval 已绑定。');
    console.log('已写出:', outFile);
    return;
  }

  if (cmd === 'apply') {
    const f = argv[1], mf = argv[2]; if (!f || !mf) usage();
    const outFile = argv[3] && !argv[3].startsWith('--') ? argv[3] : f.replace(/\.ya?ml$/i, '') + '.mapped.yml';
    let out = yaml.load(fs.readFileSync(f, 'utf8'));
    const mappings = JSON.parse(fs.readFileSync(mf, 'utf8'));
    const arr = Array.isArray(mappings) ? mappings : [mappings];
    for (const m of arr) {
      if (!m.placeholderId || !m.bailianType || !m.config) throw new Error('mapping 每项需 {placeholderId, bailianType, config}');
      const res = applyMapping(out, m.placeholderId, { bailianType: m.bailianType, config: m.config });
      out = res.out;
      console.log(`已填充 ${m.placeholderId} -> ${res.newId} (${m.bailianType})`);
    }
    const errs = validate(out);
    if (errs.length && !argv.includes('--allow-partial')) throw new Error('映射后校验未通过；未写文件。局部补齐须显式 --allow-partial');
    writeArtifact(outFile, yaml.dump(out, { lineWidth: -1, noRefs: true, quotingType: '"' }), argv.includes('--overwrite'), f);
    console.log(errs.length ? ('仍有校验问题:\n- ' + errs.join('\n- ')) : '校验通过。');
    console.log('已写出:', outFile);
    return;
  }

  // 默认：转换
  const inputPath = cmd;
  if (!inputPath) usage();
  const allowUnknown = argv.includes('--allow-unknown');
  let outArg;
  const arrayFields = {};
  for (let i = 1; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === '--array-field') {
      const entry = argv[++i];
      const separator = entry && entry.indexOf('=');
      if (!(separator > 0) || !entry.slice(separator + 1)) throw new Error('--array-field 需要 LOOP_ID.INPUT_KEY=JSON_FIELD');
      arrayFields[entry.slice(0, separator)] = entry.slice(separator + 1);
    } else if (['--allow-unknown', '--overwrite'].includes(arg)) continue;
    else if (arg.startsWith('--') || outArg) throw new Error('未知或重复转换参数');
    else outArg = arg;
  }
  const { doc, sourceLabel } = loadCoze(inputPath);
  const sourceFile = fs.statSync(inputPath).isDirectory() ? sourceLabel : inputPath;
  const r = convert(doc, { allowUnknown, arrayFields });
  const name = (doc.name || 'workflow').replace(/[\\/:*?"<>|]/g, '_');
  let outZip = outArg || path.join(path.dirname(path.resolve(inputPath)), `${name}-bailian.zip`);
  if (!/\.zip$/i.test(outZip)) outZip += '.zip'; // 防止 zip/yaml/report 三写同名覆盖
  const validationErrors = validate(r.out);
  if (validationErrors.length && !allowUnknown) throw new Error('转换结构校验失败；未生成可用包');
  const targets = [outZip, outZip.replace(/\.zip$/i, '.template.yml'), outZip.replace(/\.zip$/i, '-转换报告.md')];
  if (r.unknown.length) targets.push(outZip.replace(/\.zip$/i, '.unknown.json'));
  for (const target of targets) {
    checkArtifact(target, argv.includes('--overwrite'), sourceFile);
  }
  const { ymlBuf, md5, zipBuf } = packageOutput(r);
  writeArtifact(outZip, zipBuf, argv.includes('--overwrite'), sourceFile);
  const ymlPath = outZip.replace(/\.zip$/i, '.template.yml');
  writeArtifact(ymlPath, ymlBuf, argv.includes('--overwrite'), sourceFile);
  const reportPath = outZip.replace(/\.zip$/i, '-转换报告.md');
  writeArtifact(reportPath, buildReport(r, sourceLabel, outZip), argv.includes('--overwrite'), sourceFile);
  console.log(`OK 节点=${r.nodeMap.length} 边=${r.edgeCount} 告警=${r.warnings.length} 未知=${r.unknown.length}`);
  console.log('zip   :', outZip);
  console.log('yaml  :', ymlPath);
  console.log('report:', reportPath);
  console.log('md5   :', md5);
  if (r.unknown.length) {
    const uPath = outZip.replace(/\.zip$/i, '.unknown.json');
    const payload = {
      note: '这些 Coze 节点引擎不认识。请参照 references/bailian-full-nodes.yml（百炼全节点 catalog）+ SKILL.md 映射规则，为每个节点产出 {placeholderId,bailianType,config}，汇总成 mapping.json，再依次 apply 填充、validate 校验、repack 打包。',
      catalog: 'references/bailian-full-nodes.yml',
      nodeDirectory: nodeDirectory(r.out),
      unknown: r.unknown.map(u => ({
        placeholderId: u.bailianId,
        cozeId: u.cozeId,
        cozeType: u.cozeNode.type,
        cozeTitle: u.cozeNode.title,
        cozeNode: u.cozeNode,
        wiring: edgesAround(doc, r.nodeMap, u.cozeId),
      })),
    };
    writeArtifact(uPath, JSON.stringify(payload, null, 2), argv.includes('--overwrite'), sourceFile);
    console.log('unknown:', uPath, `(${r.unknown.length} 个待兜底)`);
  }
}
module.exports = { convert, loadCoze, loadCozeFromBuffer, loadCozeFromZipBuffer, unzip, zipStore, packageOutput, buildReport, validate, applyMapping, nodeDirectory, edgesAround, TYPE_MAP, yaml };
if (require.main === module) {
  try { main(); } catch (error) {
    // YAMLException.message includes source excerpts, which may contain credentials.
    const message = error.name === 'YAMLException' ? 'YAML 解析失败；源文本未回显，请检查文件语法' : error.message;
    console.error(message); process.exit(1);
  }
}

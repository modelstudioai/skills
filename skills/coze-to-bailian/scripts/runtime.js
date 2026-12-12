'use strict';
// Shared offline contracts. No network calls and no credential values in diagnostics.
function strictJsonArray(value, options = {}) {
  let decoded = value;
  if (typeof decoded === 'string') {
    let text = decoded.trim();
    const fence = /^```(?:json)?[ \t]*\r?\n([\s\S]*?)\r?\n```$/i.exec(text);
    if (fence) text = fence[1];
    try { decoded = JSON.parse(text); }
    catch (_) { throw new Error('Expected one complete JSON document; array parsing failed'); }
  }
  if (options.field) {
    for (const part of String(options.field).split('.')) {
      if (!part || ['__proto__', 'prototype', 'constructor'].includes(part) || decoded === null ||
          typeof decoded !== 'object' || !Object.prototype.hasOwnProperty.call(decoded, part)) {
        throw new Error('Configured JSON array field is missing');
      }
      decoded = decoded[part];
    }
  }
  if (!Array.isArray(decoded)) throw new Error('Expected a JSON array');
  const type = options.type || 'Array<Object>';
  function itemType(kind, depth = 0) {
    if (depth > 24) throw new Error('Iterator type nesting exceeds the supported limit');
    const array = /^Array<(.+)>$/.exec(kind);
    if (array) return { inner: itemType(array[1], depth + 1) };
    if (!['Object', 'String', 'Integer', 'Number', 'Boolean'].includes(kind)) throw new Error('Unsupported Iterator item type');
    return { kind };
  }
  const schema = itemType(type);
  if (!schema.inner) throw new Error('Iterator input must declare an Array type');
  function valid(item, spec) {
    if (spec.inner) return Array.isArray(item) && item.every(value => valid(value, spec.inner));
    return spec.kind === 'Object' ? item !== null && typeof item === 'object' && !Array.isArray(item)
      : spec.kind === 'String' ? typeof item === 'string'
      : spec.kind === 'Integer' ? Number.isInteger(item)
      : spec.kind === 'Number' ? typeof item === 'number' && Number.isFinite(item)
      : spec.kind === 'Boolean' && typeof item === 'boolean';
  }
  if (!valid(decoded, schema)) throw new Error('JSON array item does not match the declared Iterator type');
  // Preserve every object field, order and duplicate; never flatten to file_path or silently return [].
  return decoded;
}

function arrayParserScript(options) {
  return strictJsonArray.toString() + '\nfunction main() {\n  return { output: strictJsonArray(params.input, ' + JSON.stringify(options) + ') };\n}';
}

function classifyResponse(value) {
  const signals = [];
  const groups = { failed: [], pending: [], success: [], unknown: [] };
  function add(group, kind, path) { groups[group].push(kind); signals.push({ kind, path }); }
  function inspect(v, path = '', depth = 0) {
    if (depth > 30) { add('unknown', 'nesting_limit', path); return; }
    if (Array.isArray(v)) { v.forEach((x, i) => inspect(x, path + '/' + i, depth + 1)); return; }
    if (v && typeof v === 'object') {
      for (const [key, item] of Object.entries(v)) {
        const norm = key.toLowerCase().replace(/[^a-z]/g, '');
        const p = path + '/' + key.replace(/~/g, '~0').replace(/\//g, '~1');
        if (['success', 'ok'].includes(norm)) {
          if (item === false || item === 'false') add('failed', 'business_false', p);
          if (item === true || item === 'true') add('success', 'positive_flag', p);
        }
        if (norm === 'iserror' && (item === true || item === 'true')) add('failed', 'tool_error', p);
        if (norm === 'failed' && (item === true || item === 'true')) add('failed', 'business_failed', p);
        if (['error', 'errormessage', 'errmsg'].includes(norm) && item !== null && item !== '' &&
            item !== false && item !== 0 && !(Array.isArray(item) && !item.length) &&
            !(item && typeof item === 'object' && !Object.keys(item).length)) add('failed', 'nonempty_error', p);
        if (['code', 'errorcode', 'statuscode'].includes(norm) && item !== null && typeof item !== 'object') {
          const token = String(item).toUpperCase();
          if (['0', '200', 'OK', 'SUCCESS'].includes(token)) add('success', 'recognized_success_code', p);
          else if (['400', '401', '403', '404', '429', '500', '100004'].includes(token) || /FAIL|ERROR|INVALID|DENIED|UNAUTH/.test(token)) add('failed', 'recognized_failure_code', p);
          else if (item !== '') add('unknown', 'unknown_code', p);
        }
        if (['status', 'state', 'taskstatus'].includes(norm) && item !== null) {
          const token = String(item).toUpperCase();
          if (['PENDING', 'RUNNING', 'PROCESSING', 'QUEUED', 'SUBMITTED', 'IN_PROGRESS'].includes(token)) add('pending', 'task_not_terminal', p);
          else if (['FAILED', 'ERROR', 'CANCELED', 'CANCELLED', 'REJECTED', 'TIMEOUT'].includes(token)) add('failed', 'task_failed', p);
          else if (['SUCCESS', 'SUCCEEDED', 'COMPLETED', 'DONE'].includes(token)) add('success', 'terminal_success_signal', p);
          else add('unknown', 'unknown_status', p);
        }
        if (['taskid', 'traceid'].includes(norm) && item) add('unknown', 'task_id_requires_terminal_check', p);
        inspect(item, p, depth + 1);
      }
    } else if (typeof v === 'string') {
      try {
        const decoded = JSON.parse(v);
        if (decoded && typeof decoded === 'object') inspect(decoded, path + '/@json', depth + 1);
      } catch (_) {
        if (/\b(?:APIKEY|Unauthorized|AUTHENTICATION_FAILED)\b|\b401\b|\bsuccess\s*[:=]\s*false\b/i.test(v)) add('failed', 'error_in_tool_text', path);
      }
    }
  }
  inspect(value);
  const state = groups.failed.length ? 'failed' : groups.pending.length ? 'pending'
    : groups.unknown.length ? 'unconfirmed' : groups.success.length ? 'success_candidate' : 'unconfirmed';
  return { state, signals, artifact_verified: false };
}

function canvasOf(value) {
  if (value && Array.isArray(value.nodes) && Array.isArray(value.edges)) return value;
  if (value && value.workflow && value.workflow.graph) {
    const graph = value.workflow.graph;
    if (Array.isArray(graph.nodes) && Array.isArray(graph.edges)) {
      const result = { ...graph };
      if (value.workflow.globalConfig !== undefined && result.globalConfig === undefined) result.globalConfig = value.workflow.globalConfig;
      return result;
    }
  }
  throw new Error('No target nodes/edges canvas found');
}

function stable(value) {
  if (Array.isArray(value)) return value.map(stable);
  if (value && typeof value === 'object') return Object.fromEntries(Object.keys(value).sort().map(k => [k, stable(value[k])]));
  return value;
}

function normalizedCanvas(value, ignoreLayout = false) {
  const graph = JSON.parse(JSON.stringify(canvasOf(value)));
  function normalize(scope) {
    if (!Array.isArray(scope.nodes) || !Array.isArray(scope.edges)) throw new Error('Invalid graph scope');
    for (const node of scope.nodes) {
      if (ignoreLayout) for (const key of ['x', 'y', 'width', 'height', 'selected', 'position']) delete node[key];
      const block = node.config && node.config.nodeParam && node.config.nodeParam.block;
      if (block) normalize(block);
    }
    if (ignoreLayout) for (const edge of scope.edges) delete edge.selected;
    scope.nodes.sort((a, b) => String(a.id).localeCompare(String(b.id)));
    scope.edges.sort((a, b) => JSON.stringify(stable(a)).localeCompare(JSON.stringify(stable(b))));
  }
  normalize(graph);
  return stable(graph);
}

function blockingConfig(graph) {
  const findings = [];
  function walk(v, path = '') {
    if (typeof v === 'string') {
      if (/https?:\/\/[^\s/]+\.invalid\b|\bUnknown_[A-Za-z0-9_-]+/.test(v)) findings.push({ kind: 'unresolved_placeholder', path });
      if (/\bsk-[A-Za-z0-9_-]{16,}|\bpat_[A-Za-z0-9]{20,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----/.test(v)) findings.push({ kind: 'possible_literal_credential', path });
    } else if (Array.isArray(v)) v.forEach((x, i) => walk(x, path + '/' + i));
    else if (v && typeof v === 'object') {
      if (v.type === 'Retrieval' && !(v.config && v.config.nodeParam && v.config.nodeParam.knowledgeBaseCodeList && v.config.nodeParam.knowledgeBaseCodeList.length)) findings.push({ kind: 'knowledge_binding_empty', path });
      if (v.type === 'MCP' && !(v.config && v.config.nodeParam && v.config.nodeParam.serverCode && v.config.nodeParam.toolName)) findings.push({ kind: 'mcp_target_missing', path });
      if (v.type === 'Script' && v.config && v.config.nodeParam) {
        const param = v.config.nodeParam;
        if (!['javascript', 'python'].includes(param.scriptType) || !param.scriptContent) findings.push({ kind: 'script_contract_missing', path });
        if (/\bparams\s*=\s*params\b|\bargs\.params\b|async\s+(?:def|function)\s+main\s*\(/.test(param.scriptContent || '')) findings.push({ kind: 'source_entrypoint_unadapted', path });
        if (param.scriptType === 'javascript' && typeof param.scriptContent === 'string') {
          try { new (require('vm').Script)(param.scriptContent); }
          catch (_) { findings.push({ kind: 'script_syntax_invalid', path }); }
        }
      }
      for (const [key, item] of Object.entries(v)) {
        const norm = key.toLowerCase().replace(/[^a-z]/g, '');
        const sensitive = ['apikey', 'accesstoken', 'refreshtoken', 'password', 'secretkey', 'clientsecret', 'authorization', 'privatekey'].includes(norm);
        const placeholder = typeof item === 'string' && /^(?:\$\{[^}]+\}|\{\{[^}]+\}\}|<[^>]+>|REDACTED|MASKED|YOUR_[A-Z0-9_]+|API_KEY|ACCESS_TOKEN|SECRET|PASSWORD|TOKEN|\*+)$/.test(item.trim());
        if (sensitive && typeof item === 'string' && item.trim() && !placeholder) findings.push({ kind: 'possible_literal_credential', path: path + '/' + key });
        walk(item, path + '/' + key);
      }
      const header = v.key || v.name;
      if (typeof header === 'string' && /^(?:authorization|api[_-]?key|access[_-]?token)$/i.test(header) &&
          typeof v.value === 'string' && v.value && !/^\$\{|^\{\{|^<|^REDACTED$|^API_KEY$/.test(v.value)) findings.push({ kind: 'possible_header_credential', path });
    }
  }
  walk(graph);
  return findings;
}

module.exports = { strictJsonArray, arrayParserScript, classifyResponse, canvasOf, normalizedCanvas, blockingConfig };

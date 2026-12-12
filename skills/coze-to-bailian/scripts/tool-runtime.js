'use strict';
// Reusable parser extracted from the verified repair; no eval, function calls or expressions.
function parseToolText(text){if(typeof text!=='string')return text;if(text.length>262144)throw new Error('工具文本结果过大');try{return JSON.parse(text);}catch(e){}
  let i=0;function ws(){while(/\s/.test(text[i]||'')&&i<text.length)i++;}function bad(){throw new Error('工具文本须为JSON或受限字典字面量');}
  function string(){const quote=text[i++];let out='';while(i<text.length){const c=text[i++];if(c===quote)return out;if(c==='\\'){const e=text[i++];if(e===quote||e==='"'||e==="'"||e==='\\'||e==='/')out+=e;else if('nrtbf'.includes(e||'')&&e){out+=({n:'\n',r:'\r',t:'\t',b:'\b',f:'\f'})[e];}else if(e==='u'||e==='x'){const size=e==='u'?4:2,hex=text.slice(i,i+size);if(!new RegExp('^[0-9a-fA-F]{'+size+'}$').test(hex))bad();out+=String.fromCharCode(parseInt(hex,16));i+=size;}else bad();}else{if(c==='\n'||c==='\r')bad();out+=c;}}bad();}
  function value(depth){if(depth>24)bad();ws();const c=text[i];if(c==='"'||c==="'")return string();if(c==='{'){i++;const out=Object.create(null);ws();if(text[i]==='}'){i++;return out;}while(i<text.length){ws();if(text[i]!=="'"&&text[i]!=='"')bad();const k=string();if(['__proto__','constructor','prototype'].includes(k)||Object.prototype.hasOwnProperty.call(out,k))bad();ws();if(text[i++]!==':')bad();out[k]=value(depth+1);ws();if(text[i]==='}'){i++;return out;}if(text[i++]!==',')bad();ws();if(text[i]==='}'){i++;return out;}}bad();}
    if(c==='['){i++;const out=[];ws();if(text[i]===']'){i++;return out;}while(i<text.length){out.push(value(depth+1));ws();if(text[i]===']'){i++;return out;}if(text[i++]!==',')bad();ws();if(text[i]===']'){i++;return out;}}bad();}
    for(const pair of [['True',true],['False',false],['None',null]])if(text.slice(i,i+pair[0].length)===pair[0]){i+=pair[0].length;return pair[1];}
    const number=/^-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/.exec(text.slice(i));if(number){i+=number[0].length;const n=Number(number[0]);if(!Number.isFinite(n)||(!/[.eE]/.test(number[0])&&!Number.isSafeInteger(n)))bad();return n;}bad();}
  const result=value(0);ws();if(i!==text.length)bad();return result;
}

const R = require('./runtime.js');
function fieldOf(value, field) {
  for (const key of String(field).split('.')) {
    if (!key || ['__proto__', 'prototype', 'constructor'].includes(key) || !value || typeof value !== 'object' || !Object.prototype.hasOwnProperty.call(value, key)) return undefined;
    value = value[key];
  }
  return value;
}
function unpackToolResponse(raw, options = {}) {
  const decode = v => typeof v === 'string' ? (options.allowPythonLiteral ? parseToolText(v) : JSON.parse(v)) : v;
  let response;
  try { response = decode(raw); } catch (_) { throw new Error('工具返回不是完整的结构化数据'); }
  if (!response || typeof response !== 'object' || Array.isArray(response)) throw new Error('工具返回必须是对象');
  let result = response;
  if (Array.isArray(response.content)) {
    const texts = response.content.filter(x => x && x.type === 'text' && typeof x.text === 'string' && x.text.trim());
    if (texts.length !== 1) throw new Error('MCP 必须返回一个结构化文本结果，不能盲目拼接');
    try { result = decode(texts[0].text); } catch (_) { throw new Error('MCP 文本结果无法按已选契约解析'); }
  }
  function expand(v, depth = 0) {
    if (depth > 24) throw new Error('工具结果嵌套过深');
    if (Array.isArray(v)) return v.map(x => expand(x, depth + 1));
    if (v && typeof v === 'object') {
      const out = {};
      for (const [key, item] of Object.entries(v)) {
        if (['__proto__', 'prototype', 'constructor'].includes(key)) throw new Error('工具结果包含不支持的字段');
        let decoded = item;
        if (['data', 'result', 'output'].includes(key) && typeof item === 'string' && /^[\[{]/.test(item.trim())) {
          try { decoded = decode(item); } catch (_) { throw new Error('工具内层数据不是有效结构化结果'); }
        }
        out[key] = expand(decoded, depth + 1);
      }
      return out;
    }
    return v;
  }
  const outer = expand(response); result = expand(result);
  const signals = R.classifyResponse({ outer, result });
  if (signals.state === 'failed') throw new Error('工具返回业务失败，原始错误内容未回显');
  if (signals.signals.some(x => x.kind === 'unknown_code')) throw new Error('工具业务码未确认；需要按真实服务契约适配');
  if (!result || typeof result !== 'object' || Array.isArray(result)) throw new Error('工具业务结果必须是对象');
  return result;
}

function normalizeAssetUrl(value, options = {}) {
  if (typeof value !== 'string') throw new Error('素材 URL 必须是字符串');
  const match = /^(https?):\/\/([^/?#]+)([^#]*)$/.exec(value);
  if (!match || /[@\\\s]/.test(match[2])) throw new Error('素材 URL 格式不支持');
  if (match[1] === 'https') return value;
  const hosts = options.httpsUpgradeHosts || [];
  if (!hosts.map(x => String(x).toLowerCase()).includes(match[2].toLowerCase())) throw new Error('HTTP 素材主机未确认支持 HTTPS');
  return 'https://' + match[2] + match[3];
}

function taskOutcome(raw, options = {}) {
  const result = unpackToolResponse(raw, options);
  const stateField = options.stateField || 'status';
  const idField = options.idField || 'task_id';
  const rawState = fieldOf(result, stateField);
  const token = rawState === undefined ? '' : String(rawState).toUpperCase();
  const pending = options.pendingStatuses || ['PENDING', 'RUNNING', 'PROCESSING', 'QUEUED', 'SUBMITTED', 'IN_PROGRESS'];
  const successful = options.successStatuses || ['SUCCEEDED', 'SUCCESS', 'COMPLETED', 'DONE'];
  const id = fieldOf(result, idField);
  if (pending.includes(token)) {
    if (typeof id !== 'string' || !id.trim()) throw new Error('任务处理中但没有合法任务 ID');
    return { state: 'pending', task_id: id, result: null, artifact_verified: false };
  }
  const syncSignals = R.classifyResponse(result);
  const synchronousSuccess = options.synchronous === true && rawState === undefined &&
    syncSignals.state === 'success_candidate';
  if (!successful.includes(token) && !synchronousSuccess) throw new Error('任务终态未确认；不能把预览地址当作成品');
  if (!Array.isArray(options.resultFields) || !options.resultFields.length) throw new Error('必须指定真实服务的成品字段');
  const fields = {};
  for (const key of options.resultFields) {
    const value = fieldOf(result, key);
    if (typeof value !== 'string' || !value.trim()) throw new Error('成功响应缺少必需产物字段');
    fields[key] = options.urlFields && options.urlFields.includes(key) ? normalizeAssetUrl(value, options) : value;
  }
  return { state: 'success_candidate', task_id: typeof id === 'string' ? id : null, result: fields, artifact_verified: false };
}

function taskResultScript(options) {
  return [parseToolText.toString(), 'const R = { classifyResponse: ' + R.classifyResponse.toString() + ' };', fieldOf.toString(), unpackToolResponse.toString(), normalizeAssetUrl.toString(), taskOutcome.toString(),
    'function main() { return { output: taskOutcome(params.raw, ' + JSON.stringify(options) + ') }; }'].join('\n');
}
module.exports = { parseToolText, unpackToolResponse, normalizeAssetUrl, taskOutcome, taskResultScript };

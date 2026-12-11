#!/usr/bin/env node
// 下载扣子(Coze)知识库全部文件到本地，产出 manifest.json。
// 用法: COZE_PAT=pat_xxx node coze-kb-download.js <dataset_id> [--out DIR] [--token-file PATH]
// --token-file 指向只含令牌一行的本地文件。Node >= 18。退出码: 0 成功 / 1 致命错误 / 2 部分文件失败。
const fs = require('fs');
const path = require('path');

const API = 'https://api.coze.cn/open_api/knowledge/document/list';

function fail(msg) { console.error('FAIL:', msg); process.exit(1); }

function parseArgs(argv) {
  const a = { out: 'coze-kb-files', datasetId: null, tokenFile: null };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--out') a.out = argv[++i];
    else if (argv[i] === '--token-file') a.tokenFile = argv[++i];
    else if (!a.datasetId) a.datasetId = argv[i];
    else fail(`未知参数: ${argv[i]}`);
  }
  if (!a.datasetId) fail('缺少 dataset_id（知识库 URL 中 knowledge/ 后的数字）');
  return a;
}

async function listPage(token, datasetId, page, size) {
  const res = await fetch(API, {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json', 'Agw-Js-Conv': 'str' },
    body: JSON.stringify({ dataset_id: datasetId, page, size }),
  });
  const j = await res.json();
  if (j.code !== 0) fail(`document/list code=${j.code} msg=${j.msg} logid=${j.detail && j.detail.logid}（4101=令牌缺 listDocument 权限或空间范围不对）`);
  return j;
}

async function listAll(token, datasetId) {
  const docs = [];
  let total = Infinity;
  for (let page = 1; docs.length < total && page <= 200; page++) {
    const j = await listPage(token, datasetId, page, 50);
    total = j.total;
    const batch = j.document_infos || [];
    docs.push(...batch);
    if (batch.length === 0) break;
  }
  if (docs.length !== total) console.warn(`WARN: 取到 ${docs.length} 条 != total ${total}`);
  return { docs, total };
}

function safeName(name, used) {
  let n = String(name).replace(/[\\/:*?"<>|]/g, '_') || 'unnamed';
  if (used.has(n)) {
    const ext = path.extname(n);
    n = `${path.basename(n, ext)}_${used.size}${ext}`;
  }
  used.add(n);
  return n;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const token = process.env.COZE_PAT ||
    (args.tokenFile && fs.readFileSync(args.tokenFile, 'utf8').trim());
  if (!token) fail('缺少令牌：设置 COZE_PAT 环境变量或 --token-file');

  const { docs, total } = await listAll(token, args.datasetId);
  console.log(`dataset_id=${args.datasetId} total=${total}`);
  fs.mkdirSync(args.out, { recursive: true });

  const used = new Set();
  const entries = [];
  let bad = 0;
  for (const d of docs) {
    const entry = {
      document_id: d.document_id, name: d.name, type: d.type, format_type: d.format_type,
      size: d.size, char_count: d.char_count, slice_count: d.slice_count, status: d.status,
      create_time: d.create_time, local_path: null, size_match: false,
    };
    if (d.status !== 1) console.warn(`WARN: ${d.name} status=${d.status}（0=处理中 9=失败），仍尝试下载`);
    if (d.format_type !== 0) console.warn(`WARN: ${d.name} format_type=${d.format_type}（1=表格 2=图片），百炼文档知识库可能不支持`);
    const url = d.web_url || d.preview_tos_url;
    if (!url) { console.error(`SKIP (无下载链接): ${d.name}`); bad++; entries.push(entry); continue; }
    try {
      const r = await fetch(url);
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const buf = Buffer.from(await r.arrayBuffer());
      const dest = path.join(args.out, safeName(d.name, used));
      fs.writeFileSync(dest, buf);
      entry.local_path = dest;
      entry.size_match = buf.length === d.size;
      if (!entry.size_match) bad++;
      console.log(`${d.name}: ${buf.length} bytes (api=${d.size}) ${entry.size_match ? 'MATCH' : 'MISMATCH'} -> ${dest}`);
    } catch (e) {
      bad++;
      console.error(`ERROR: ${d.name} 下载失败: ${e.message}`);
    }
    entries.push(entry);
  }

  const manifest = { dataset_id: args.datasetId, total, fetched_at: new Date().toISOString(), documents: entries };
  const mp = path.join(args.out, 'manifest.json');
  fs.writeFileSync(mp, JSON.stringify(manifest, null, 2));
  console.log(`manifest -> ${mp}`);
  if (bad > 0) { console.error(`${bad} 个文件失败/不一致`); process.exit(2); }
  console.log(`OK: ${entries.length}/${total} 个文件全部下载并校验一致`);
}

main().catch(e => fail(e.message));

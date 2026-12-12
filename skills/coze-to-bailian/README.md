# coze-to-bailian v4.1.0

将 Coze 知识库迁移、工作流转换、依赖补齐、运行契约修复和草稿验收合并为一个 Skill。包含知识库下载/表格结构修复、转换器、严格数组/工具响应助手、SHA 补丁、完整画布比较及按需视频合成后端。完整流程见 [SKILL.md](SKILL.md)。

源工作流含 `knowledge` 节点时，先迁知识库拿真实 `indexId`，再转换工作流并回填检索节点：

```bash
node scripts/coze-kb-download.js 7123456789 --token-file <local-token-file> --out work/files
python3 scripts/repair_xlsx_columns.py --input <source.xlsx> --sheet Sheet1 --header-row 1 --dry-run
node scripts/coze2bailian.js source.zip work/initial.zip --allow-unknown
node scripts/coze2bailian.js apply work/initial.template.yml work/mapping.json work/mapped.yml
node scripts/coze2bailian.js bind work/mapped.yml work/kb-bindings.json work/bound.yml
```

`kb-bindings.json` 为 `[{"retrievalId":"Retrieval_xxxx","indexIds":["<indexId>"]}]`；空绑定会让 `repack` 继续阻塞。

```bash
npm --prefix scripts ci --ignore-scripts
npm --prefix scripts test
python3 scripts/test_workflow_fix.py
python3 tests/test_table_repair.py
node scripts/coze2bailian.js source.zip work/initial.zip --allow-unknown
```

JSON 审计只需 Python 标准库；YAML 需 scripts/requirements.txt 的 PyYAML。先补 Unknown 和真实依赖，再 bind/audit/repack。输出默认保留原件，不自动覆盖；中间转换包不表示可运行。

导入助手保存草稿，默认离线计划，不发布应用。**默认不自动创建**（复用已有草稿需 app-id）；加 `--create-app` 可显式新建应用并保存首版草稿：

```bash
node scripts/import-bailian.js work/final.template.yml --app-id APP_ID --workspace-id WORKSPACE_ID --work-dir work/deploy
node scripts/import-bailian.js work/final.template.yml --app-id APP_ID --workspace-id WORKSPACE_ID --work-dir work/deploy --execute
# 显式新建应用（无需先有 app-id）
node scripts/import-bailian.js work/final.template.yml --create-app --name 我的_workflow --workspace-id WORKSPACE_ID --work-dir work/deploy --execute
```

它使用当前 flow-agent workflow get/save（新建走 flow-agent create），备份、取得版本、预览保存并完整回读；新建应用无草稿可备份，跳过备份以首版版本锁（默认 1）保存。结果不明可 --execute --resume 只读回验，避免重复写入。保存权限、服务授权、列表可见性、业务运行和发布分别验收。

所有 `bl` 命令都带来源标识 `--biz-from coze`（bailian-cli ≥2.11.0 全局参数，用于按调用方统计）；`import-bailian.js` 在当前 CLI 支持该参数时自动追加，更低版本自动省略。

原 ZIP 保留；此版本不打包真实业务数据、账号配置或生成素材。可选后端见 [assets/storyboard-renderer/README.md](assets/storyboard-renderer/README.md)。

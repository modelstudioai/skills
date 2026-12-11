---
name: aihot-push
description: "抓取 AI 信息源、用 Qwen 精选、推送到钉钉群。当任务要求推送 AI 日报/实时速递、跑一次精选推送、补推今日内容时使用。"
---

# AIHOT 精选推送

本 Skill 不自己判断内容，所有抓取/精选/去重/推送都由一个已打包好的 Node 程序完成。
你的唯一职责是**正确地执行命令并汇报结果**，不要自己写摘要、不要自己挑选内容。

## 第 1 步：定位程序（每次都要做）

挂载路径可能带前缀，先找到它：

```bash
find /mnt -name 'aihot-bundle.js' -o -name 'secrets.json' 2>/dev/null
```

## 第 2 步：按模式执行

把上一步找到的两个路径代入（本工程实际挂载点：`/mnt/aihot-bundle.js` 与 `/mnt/secrets.json`；
但会话挂载可能加 `/mnt/session/uploads` 前缀，以第 1 步 find 的结果为准）：

```bash
export AIHOT_SECRETS=/mnt/secrets.json
node /mnt/aihot-bundle.js realtime-push
```

- 实时速递 → 参数 `realtime-push`
- 每日精选 → 参数 `daily-push`

命令会自己把结果推送到钉钉群。**不要**把推送内容再复述一遍发给用户。

## 第 3 步：汇报

只汇报这三件事：
1. 退出码（0 = 成功）
2. 程序最后一行 `[bundle] 结果:` 的 JSON（原样贴出）
3. 若失败：把完整 stderr 贴出，不要自己重试超过 1 次

## 硬性禁止

- 不要打印 secrets.json 的内容或任何密钥值。
- 不要修改 /mnt 下的文件（沙箱内的改动不会保留）。
- 不要用 web_search 自己找新闻来替代这个程序。

<!-- probe -->

## 模式补充：部署巡检（healthcheck）

- 部署巡检 → 参数 `healthcheck`（只查部署健不健康；**正常时不发群**，异常才发钉钉告警）

正常时会输出 `巡检结果: {"ok":true,"bad":0,"sent":"not-needed"}`。
其中 `sent":"not-needed"` 表示**一切正常、无需告警**（程序刻意不发群）——这是预期行为，不是失败，
不要因此重试，也不要自己往群里发消息。异常时程序会自己发钉钉告警（`sent":"sent"`）。

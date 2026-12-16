# ④ TTS 配音与时长回测

命令 flag 细节软 hand-off `bailian-gen`；鉴权/consent/错误上报软 hand-off `bailian-protocol`。本文只写管线用法与坑。

## 选音色（G2 之前）

```sh
env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy -u NODE_USE_ENV_PROXY -u ALL_PROXY -u all_proxy \
  bl speech synthesize --list-voices
```

- **音色与模型绑定**：voices.json 里 voice 与 model 必须同族（如 `*_v3.1` 音色配 qwen-audio-3.1-tts 系模型），跨模型复用音色会报错或音色失效。
- 双角色选两个辨识度高的音色（一活泼一沉稳）；旁白幕单角色即可。把候选列给用户选，写进 `voices.json`：

```json
{ "提问者": { "voice": "<voice-id>", "model": "<model-id>" },
  "讲解者": { "voice": "<voice-id>", "model": "<model-id>" } }
```

## G2 额度确认

调 bl 前报给用户：TTS 行数 × 每行预估秒（字数/(4.8×rate)）、模型与音色、rate；生图/视频素材张数另计。确认后才跑 synth。

## 合成

```sh
zsh <skill>/scripts/synth-dialogue.sh --project <dir> --rate 1.2
# 仓库 dev 场景 bl 不在 PATH：--bl-cmd 'pnpm bl'（在 bailian-cli 仓库根执行时）
```

脚本行为：先解析并校验 voices.json / lines.json（JSON 非法、缺 `scenes` 数组、scene 缺 id、行缺 role 或 text 为空、有效台词 0 条、角色查不到音色）——
**任一不通过立即 `SYNTH_FAILED` 退出码 1，不会打印 `SYNTH_ALL_DONE`，也不会生成 0 音频的"成片"**。
校验通过后逐行： base64 解码写临时文件 → **一律 `--text-file`** → `--format wav --sample-rate 24000` → `public/audio/<sceneId>-<lineIndex>.wav`；
每行 exit code 打印、日志在 `out/tts-logs/`；已有 wav 跳过（断点续跑），`--force` 全重合成；结束打印 `synth summary: OK/TOTAL` 并写 `tts-meta.json`（rate/sampleRate）；
有失败行时 exit 1 且不写 `SYNTH_ALL_DONE`；`bl` 返回 0 但没落出非空 wav 同样判失败（无写入成功也属于这一类）。

坑清单（都已固化进脚本，改脚本时别弄丢）：
- 台词以 `--` 开头（如 `--console-site 怎么填？`）用 `--text` 会被当 flag → **永远 --text-file**。
- 禁 `--model auto`：MCP 路由与 flag 解析不兼容。
- 代理环境变量会劫持 DashScope 请求 → 脚本内 `env -u` 七变量前缀。
- 鉴权缺失：脚本首行失败即停并提示 hand-off protocol；**任何 key 不写进文件**，只靠 `DASHSCOPE_API_KEY` 环境变量或 `bl auth login`。
- rate 范围 0.5–2.0；讲解片常用 1.1–1.2（1.0 偏慢）。

## 时长回测（rate 或台词改动后必跑）

```sh
zsh -lic 'node <skill>/scripts/build-dialogue.mjs --project <dir>'
```

ffprobe 实测每条 wav → 写 `src/dialogue.json`（question/answer/roles/实测秒/answerScale）+ `boundaries.json`（各幕帧偏移与静音窗口，复核基准）。
`answerScale = 实测秒 / 预估秒`（预估公式同 script-and-pacing.md），仅作诊断字段；幕组件节拍用 `start + 比例 × answerSeconds`（见 visual-design.md），不要乘 answerScale。
**改 rate / 改台词 / 单行重合成后都要重跑**，否则动画与配音错位、review 静音区对不上。
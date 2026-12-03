# 准备语音合成微调数据

先核对模型。指定 `qwen-audio-3.0-tts-flash` 时，使用[千问单说话人数据](#千问单说话人数据)。指定 `cosyvoice-v3-flash` 时，使用下面的 CosyVoice 规范。

要让模型用某位发音人的声音朗读新文本时，使用多段同一发音人的录音及逐段转写。官方支持北京地域的 `cosyvoice-v3-flash` 高效 SFT（`efficient_sft`），产物为可独立部署的单音色模型。单条参考音频创建音色 ID 属于声音复刻；从录音得到文字属于语音识别。这两类诉求应保留各自的目标，不套用 TTS 训练包。[CosyVoice 调优指南](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model-by-api) · [语音识别](https://help.aliyun.com/zh/model-studio/asr-model)

## 选录音、切句和转写

1. **按目标声音选素材。** 从同一发音人的清晰录音中选取符合目标语速、情绪和场景的片段。剔除其他人的插话、串音、背景音乐及不需要的长停顿。希望保留自然笑声或呼吸时，有意识地保留与目标风格一致的样本。优先选录音质量好的原件。
2. **按完整语句切分并检查音频。** 文件须为 WAV，采样率至少 16 kHz，单条至少 1 秒。建议每条 2–30 秒，累计 1–10 小时，尽量达到 150 条。条数和总时长是效果建议。逐个读取真实音频头、计算时长，短句可从原录音重新选取，过长录音按自然停顿切开。换后缀不改变编码或录音质量。报告合规条数、累计时长和不合规文件。
3. **逐段听写并校对。** 每段配一条非空纯文本，语言与实际发音一致，覆盖目标语种和音素；混读时按实际读出的语言转写。音频语种须在基础模型支持范围内。复核错读、多音字、数字和停顿，不发音的装饰字符应移除。训练文本中不得加入 SSML、LaTeX、情绪标签或控制指令。服务要求提供 `text`，不会自动用 ASR 补齐。需要留出验证或最终评测时，按原录音场次分组，避免相邻切片分散到不同集合。[音频规格与标注规则](https://help.aliyun.com/zh/model-studio/fine-tune-speech-synthesis-model-by-api)

## 没有录音，只想试通 CosyVoice 数据准备

用户已有本地文件或平台文件 ID 时沿用原材料。手头没有录音、只想验证录音格式及打包流程，且已同意使用合成样例时，可用一段获准用于本机测试的系统音色分别朗读两句无隐私的测试文本。下例在新临时目录中生成语音，macOS 使用已安装的英语音色 Samantha，Linux 可用已安装的 espeak-ng 英语音色。若本机缺少合适音色，停在样例生成，报告所缺工具；改用在线 TTS 需先确认服务、文本和费用。

```bash
smoke_dir=$(mktemp -d "${TMPDIR:-/tmp}/cosyvoice-smoke.XXXXXX") || exit 1
path="$smoke_dir/synthetic-cosyvoice.zip"
python3 - "$path" <<'PYTHON'
import json
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile

package = Path(sys.argv[1])
if sys.platform == "darwin" and shutil.which("say"):
    engine = ["say", "-v", "Samantha", "-r", "145",
              "--file-format=WAVE", "--data-format=LEI16@16000", "-o"]
elif shutil.which("espeak-ng"):
    engine = ["espeak-ng", "-v", "en", "-s", "145", "-w"]
else:
    raise SystemExit("需要本地可用的 say 英语音色或 espeak-ng")
rows = []
for number, text in enumerate(("The next train arrives at the station in six minutes.",
                               "Please take your ticket and wait behind the yellow line."), 1):
    name = f"sample_{number}.wav"
    subprocess.run([*engine, str(package.parent / name), text], check=True)
    rows.append({"wav_fn": f"train/{name}", "text": text})
with ZipFile(package, "x") as archive:
    archive.writestr("data.jsonl", "".join(json.dumps(row) + "\n" for row in rows))
    for row in rows:
        archive.write(package.parent / Path(row["wav_fn"]).name, row["wav_fn"])
print(package)
PYTHON
```

将上一步的 ZIP 作为 `path`，按[打包和校验](#打包和校验)执行全量结构校验和逐条 PCM 解码，并核对两句转写与实际听感。交付中注明这两条是同一合成音色、各自秒数和可用条数，样例仅用于本地试通。客户音色、训练效果、验证集和最终评测仍需另备真实获授权素材。在用户只要求试通数据准备时，到交付本地 ZIP 为止。

## 打包和校验

ZIP 根目录放 `data.jsonl`，WAV 放在 `train/`。下面是两条合成标注，使用时将路径与实际听写过的音频逐一配对。

```text
data.jsonl
train/station_001.wav
train/station_002.wav
```

```jsonl
{"wav_fn":"train/station_001.wav","text":"下一站是海棠路。"}
{"wav_fn":"train/station_002.wav","text":"请从右侧车门下车。"}
```

```bash
bl dataset validate --file "$path" --schema tts --full-validate --output json
```

CLI 会检查清单和字段，媒体引用只抽查。一个低于 16 kHz 或不足 1 秒的 WAV，仍可能通过 CLI 结构校验。对于常见的 PCM WAV，下面的本地命令逐个读取包内实际 PCM 音频帧，输出采样率、秒数和未达标行，再汇总符合这两项的时长。遇到其他 WAV 编码时按该行列出的文件名用支持该编码的工具复核。音色、噪声和转写一致性仍需试听。

```bash
python3 - "$path" <<'PY'
import json, sys, wave, zipfile

count, seconds = 0, 0.0
with zipfile.ZipFile(sys.argv[1]) as archive, archive.open("data.jsonl") as manifest:
    for line, record in enumerate(manifest, 1):
        name = json.loads(record)["wav_fn"]
        try:
            with archive.open(name) as stream, wave.open(stream) as audio:
                rate = audio.getframerate()
                frame_bytes = audio.getnchannels() * audio.getsampwidth()
                pcm_bytes = 0
                while chunk := audio.readframes(8192):
                    pcm_bytes += len(chunk)
                frames, remainder = divmod(pcm_bytes, frame_bytes)
                if remainder:
                    raise wave.Error("末尾 PCM 帧不完整")
                if frames != audio.getnframes():
                    print(line, name, "头部帧数与实读不符", audio.getnframes(), frames)
                duration = frames / rate
        except (KeyError, wave.Error, EOFError, ZeroDivisionError) as error:
            print(line, name, "待核", error)
            continue
        valid = rate >= 16000 and duration >= 1
        print(line, name, rate, round(duration, 3), "达标" if valid else "未达标")
        if valid:
            count += 1
            seconds += duration
print("达到采样率和时长要求的条数、小时数", count, round(seconds / 3600, 3))
PY
```

| 现象 | 修正与复验 |
| --- | --- |
| `WAV_FN_PREFIX`、`INVALID_AUDIO_EXT` 或 `DANGLING_MEDIA_REFS` | 核对 `wav_fn` 的 `train/` 前缀、扩展名和包内文件名大小写。重新导出真实 WAV 或修正相对路径并重跑。 |
| `MISSING_TEXT`、`EMPTY_TEXT` 或试听发现标注错位 | 按报告行号找到音频，从原录音核实切句与文字，同步修正两者后重新听校并跑全量校验。 |
| 录音太短、采样率不足或多说话人混录 | 记录异常文件，从原件重新切分、选取足够采样率的源录音或替换混录片段。重新统计合格条数和时长。 |

官方任务的文件 ID 路线接收一个训练文件。若语音包超出[上传限制](files.md#单文件上限与存储配额)，先用清单及其全部引用重建一个压缩 ZIP，复核条数、音频内容和包大小。仍超限时交付缺口，保留全量样本；调整样本范围需取得用户同意。数据准备结束时交付包路径，或交付该包已有且可核实的文件 ID；仅在已约定上传时按[全量校验并上传](files.md#全量校验并上传)继续。[语音合成调优任务](https://help.aliyun.com/zh/model-studio/voice-synthesis-create-fine-tuning-job-api)

## 千问单说话人数据

`qwen-audio-3.0-tts-flash` 是北京地域邀测的 SFT 模型。每个任务只接收一位说话人，该人的 WAV 录音总时长必须**超过 30 分钟**。逐条核对转写、音频路径与实际时长；16 kHz 及以上、每段 2–30 秒是录制建议。只有参考录音且已有音色复刻能满足目标时可停在复刻效果验证。[千问音色数据规范](https://docs.bailian.console.aliyun.com/zh/model-studio/fine-tune-qwen-audio-tts)

- **默认说话人。** 在 `user_data/data.jsonl` 每行写 `wav_fn` 和实际读出的 `text`，例如 `{"wav_fn":"train/001.wav","text":"订单已送达。"}`。所有行省略 `speaker`，音频放在 `user_data/train/`。
- **显式说话人。** 所有行使用同一个 `speaker`；在 `user_data/speakers.jsonl` 只登记该说话人，与 `speaker/` 下的参考音频对应。不要混用填写和省略两种约定。单条样本可选 `language` 和 `tts_instruction`。
- **交接。** 文件方式打一个含 `user_data/` 的 ZIP，对应一个训练文件 ID。OSS 方式保留解压目录和 `data.jsonl` 对象路径。自助挂载仅支持华北 6（乌兰察布）的 Bucket，其他 Bucket 地域需联系商务经理。只有挂载方式可另给一个 `eval_data/data.jsonl`，每行填写待合成的 `text`、`language`，最多 100 条，超过 500 字符的部分会截断。该模型要求 `training_type=sft`；交接时一并附上模型、原地域、已核实的邀测资格及所选输入方式，按[训练总览](../training/overview.md)核对创建入口。


千问 Files 上传须保留 `user_data/data.jsonl` 和相对引用的 WAV。若通用 `bl dataset upload --schema tts --full-validate` 返回 `DATA_JSONL_NOT_AT_ROOT`，先检查实际模型、清单到录音的逐条对应、单说话人约定和录音时长。对符合千问规范的原 ZIP 核对本站已有文件的大小和 SHA-256，命中则复用。已确认首次请求止于本地校验且本站没有相同文件时，按官方 `POST /api/v1/files` 提交原 ZIP，multipart 字段为 `files`、`purpose=fine-tune` 和 `descriptions`。从 `data.uploaded_files[0].file_id` 取得文件 ID 并回读核对。若收到相同报错的模型是 CosyVoice，则按本页 CosyVoice 规范把清单和录音放到包内相应位置，重新运行全量校验。[千问官方 Files 上传示例](https://help.aliyun.com/zh/model-studio/fine-tune-qwen-audio-tts)

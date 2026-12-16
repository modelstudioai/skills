#!/bin/zsh
# 逐行 TTS：lines.json + voices.json -> public/audio/<sceneId>-<lineIndex>.wav
# 一律 --text-file（根治台词以 -- 开头被当 flag 的坑）。
# 断点续跑按「输入指纹」判定是否可复用：台词/音色/模型/语速/采样率任一变了，
# 旧 wav 就不再算数，必须重合成（只看文件是否存在会把旧配音留在成片里）。
# --force 无视指纹全部重合成。
set -u
PROJECT=""; LINES_PATH=""; VOICES_PATH=""; RATE="1.2"; BL_CMD="bl"; SAMPLE_RATE="24000"; FORCE=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --project) PROJECT=$2; shift 2;;
    --lines) LINES_PATH=$2; shift 2;;
    --voices) VOICES_PATH=$2; shift 2;;
    --rate) RATE=$2; shift 2;;
    --bl-cmd) BL_CMD=$2; shift 2;;
    --sample-rate) SAMPLE_RATE=$2; shift 2;;
    --force) FORCE=1; shift;;
    *) echo "unknown arg: $1"; exit 2;;
  esac
done
[[ -n $PROJECT ]] || {
  echo "usage: synth-dialogue.sh --project <dir> [--lines f] [--voices f] [--rate r] [--bl-cmd 'bl|pnpm bl'] [--sample-rate n] [--force]"
  exit 2
}
LINES_PATH=${LINES_PATH:-$PROJECT/lines.json}
VOICES_PATH=${VOICES_PATH:-$PROJECT/voices.json}
[[ -f $LINES_PATH && -f $VOICES_PATH ]] || { echo "missing lines/voices json: $LINES_PATH / $VOICES_PATH"; exit 2; }
AUDIO_DIR=$PROJECT/public/audio
mkdir -p "$AUDIO_DIR" "$PROJECT/out/tts-logs"

# 解析必须显式判错。此前用 < <(node ...) 直接把解析结果喂给 while：
# node 抛异常时循环体一次都不执行，脚本仍会走到 SYNTH_ALL_DONE 并返回 0，
# 产出「没有音频的成功」。现在先落盘、查退出码、再查条数，任一不满足即非零退出。
LINES_TSV=$(mktemp "${TMPDIR:-/tmp}/synth-lines.XXXXXX")
VOICES_TSV=$(mktemp "${TMPDIR:-/tmp}/synth-voices.XXXXXX")
trap 'rm -f "$LINES_TSV" "$VOICES_TSV"' EXIT

node -e 'const fs=require("fs");let raw;try{raw=JSON.parse(fs.readFileSync(process.argv[1],"utf8"));}catch(e){console.error("voices.json JSON 解析失败: "+e.message);process.exit(1);}if(!raw||typeof raw!=="object"||Array.isArray(raw)){console.error("voices.json 应为 {role:{voice,model}} 结构");process.exit(1);}let n=0;for(const [role,cfg] of Object.entries(raw)){if(!cfg||typeof cfg.voice!=="string"||!cfg.voice){console.error("voices.json 角色 "+role+" 缺少 voice");process.exit(1);}console.log([role,cfg.voice,cfg.model||""].join("\t"));n++;}if(n===0){console.error("voices.json 未定义任何角色音色");process.exit(1);}' "$VOICES_PATH" > "$VOICES_TSV" \
  || { echo "SYNTH_FAILED: voices.json 解析或校验未通过（原因见上方 stderr）"; exit 1; }

node -e 'const fs=require("fs");let raw;try{raw=JSON.parse(fs.readFileSync(process.argv[1],"utf8"));}catch(e){console.error("lines.json JSON 解析失败: "+e.message);process.exit(1);}if(!raw||typeof raw!=="object"||!Array.isArray(raw.scenes)){console.error("lines.json 缺少 scenes 数组");process.exit(1);}let n=0;for(const scene of raw.scenes){if(!scene||typeof scene.id!=="string"||!scene.id){console.error("存在缺少 id 的 scene");process.exit(1);}if(!Array.isArray(scene.lines)){console.error("scene "+scene.id+" 缺少 lines 数组");process.exit(1);}scene.lines.forEach((line,i)=>{if(!line||typeof line.role!=="string"||!line.role){console.error("scene "+scene.id+" 第 "+i+" 行缺少 role");process.exit(1);}if(typeof line.text!=="string"||!line.text.trim()){console.error("scene "+scene.id+" 第 "+i+" 行 text 为空");process.exit(1);}console.log([scene.id,i,line.role,Buffer.from(line.text,"utf8").toString("base64")].join("\t"));n++;});}if(n===0){console.error("lines.json 有效台词 0 条，拒绝生成无音频成片");process.exit(1);}' "$LINES_PATH" > "$LINES_TSV" \
  || { echo "SYNTH_FAILED: lines.json 解析或校验未通过（原因见上方 stderr）"; exit 1; }

TOTAL=$(wc -l < "$LINES_TSV" | tr -d "[:space:]")
[[ $TOTAL =~ ^[0-9]+$ && $TOTAL -gt 0 ]] || { echo "SYNTH_FAILED: 台词解析结果不可用（count=$TOTAL）"; exit 1; }

typeset -A VOICE_OF MODEL_OF
while IFS=$'\t' read -r role voice model; do
  VOICE_OF[$role]=$voice
  MODEL_OF[$role]=$model
done < "$VOICES_TSV"

SEEN=0; OK=0
while IFS=$'\t' read -r sceneId lineIndex role textB64; do
  SEEN=$((SEEN+1))
  wav="$AUDIO_DIR/${sceneId}-${lineIndex}.wav"
  voice=${VOICE_OF[$role]:-}
  model=${MODEL_OF[$role]:-}
  [[ -n $voice ]] || { echo "no voice configured for role: $role (voices.json)"; exit 1; }
  sigfile="$wav.sig"
  sig="${textB64}|${voice}|${model}|${RATE}|${SAMPLE_RATE}"
  if [[ $FORCE -eq 0 && -f $wav && -f $sigfile && $(<"$sigfile") == "$sig" ]]; then
    echo "skip ${sceneId}-${lineIndex} (inputs unchanged)"
    OK=$((OK+1))
    continue
  fi
  [[ $FORCE -eq 0 && -f $wav ]] && echo "resynth ${sceneId}-${lineIndex} (inputs changed since last synth)"
  tmp=$(mktemp "${TMPDIR:-/tmp}/tts-line.XXXXXX")
  printf '%s' "$textB64" | base64 --decode > "$tmp"
  args=(speech synthesize --text-file "$tmp" --voice "$voice" --rate "$RATE" --format wav --sample-rate "$SAMPLE_RATE" --out "$wav")
  [[ -n $model ]] && args+=(--model "$model")
  log="$PROJECT/out/tts-logs/${sceneId}-${lineIndex}.log"
  env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy -u NODE_USE_ENV_PROXY -u ALL_PROXY -u all_proxy \
    ${=BL_CMD} "${args[@]}" > "$log" 2>&1
  exitCode=$?
  rm -f "$tmp"
  echo "${sceneId}-${lineIndex} exit=$exitCode"
  if (( exitCode != 0 )); then
    tail -n 5 "$log"
    echo "TTS_FAILED: full log $log; 鉴权/consent/错误上报 hand-off bailian-protocol"
    exit 1
  fi
  # exit 0 不代表真的出了文件：bl 有时无写入也返回 0，这里必须验到非空 wav 才算成功。
  if [[ ! -s $wav ]]; then
    echo "TTS_FAILED: ${sceneId}-${lineIndex} 退出码 0 但未生成音频文件 $wav（全 0 音频成片已阻断）"
    tail -n 5 "$log"
    exit 1
  fi
  # 只有合成成功才落指纹，失败时不会把无效 wav 标记成"已完成"。
  printf '%s' "$sig" > "$sigfile"
  OK=$((OK+1))
done < "$LINES_TSV"

# 收尾再核一次条数：中途被截断或 read 丢行都不能算成功。
if [[ $SEEN -ne $TOTAL || $OK -ne $TOTAL ]]; then
  echo "SYNTH_FAILED: 计划 $TOTAL 条台词，实际读到 $SEEN 条、完成 $OK 条"
  exit 1
fi
echo "synth summary: $OK/$TOTAL lines under $AUDIO_DIR"

node -e 'const fs=require("fs");fs.writeFileSync(process.argv[1],JSON.stringify({rate:Number(process.argv[2]),sampleRate:Number(process.argv[3]),format:"wav",updatedAt:new Date().toISOString()},null,2)+"\n");' \
  "$PROJECT/tts-meta.json" "$RATE" "$SAMPLE_RATE"
echo "SYNTH_ALL_DONE"

#!/bin/zsh
# 复核三件套（自动化部分）：ffprobe 规格 / silencedetect 对照 boundaries / 按幕中点抽帧。
# 抽帧目验与文案追溯由 agent 人工完成，见 references/render-and-review.md。
# 注意：本文件不要内嵌带反引号的 Node heredoc —— 静态分析器会把它当命令替换而放弃解析，
# Tier1 Security Scan 会因此报 HIGH AE1。比对逻辑放在 scripts/review-check.mjs。
set -u
PROJECT=""; MP4=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --project) PROJECT=$2; shift 2;;
    --mp4) MP4=$2; shift 2;;
    *) echo "unknown arg: $1"; exit 2;;
  esac
done
[[ -n $PROJECT && -n $MP4 ]] || { echo "usage: review.sh --project <dir> --mp4 <relative-mp4>"; exit 2; }
VIDEO=$PROJECT/$MP4
[[ -f $VIDEO ]] || { echo "missing video: $VIDEO"; exit 2; }
[[ -f $PROJECT/boundaries.json ]] || { echo "missing boundaries.json (run build-dialogue.mjs first)"; exit 2; }
SCRIPT_PATH="$0"
SCRIPT_DIR="$(cd "${SCRIPT_PATH%/*}" && pwd)"
[[ -f $SCRIPT_DIR/review-check.mjs ]] || { echo "missing helper: $SCRIPT_DIR/review-check.mjs"; exit 1; }
REVIEW=$PROJECT/out/review
mkdir -p "$REVIEW/frames"

ffprobe -v error -show_entries format=duration:stream=codec_name,codec_type,width,height,r_frame_rate \
  -of json "$VIDEO" > "$REVIEW/specs.json" || exit 1
# 两遍静音检测，d 不同（设计如此，不要合并成一遍）：
#   silence.txt      d=0.35  确认「设计里的静音窗口确实存在」
#   silence-long.txt d=1.20  抓「台词中间掉了一大段」。TTS 在句读处的正常换气只有
#                            0.35-0.75s，用 d=0.35 去查异常静音会把换气全判成缺陷。
ffmpeg -hide_banner -nostats -i "$VIDEO" -af silencedetect=noise=-35dB:d=0.35 -f null - 2> "$REVIEW/silence.txt"
ffmpeg -hide_banner -nostats -i "$VIDEO" -af silencedetect=noise=-35dB:d=1.2 -f null - 2> "$REVIEW/silence-long.txt"

PROJECT_DIR=$PROJECT REVIEW_DIR=$REVIEW node "$SCRIPT_DIR/review-check.mjs"
compareExit=$?

# 抽帧失败也要计入最终退出码，不能只打印就忽略。
frameFails=0
node -e 'const fs=require("fs");const b=JSON.parse(fs.readFileSync(process.argv[1]+"/boundaries.json","utf8"));for(const s of b.scenes)console.log(s.id+" "+((s.startSeconds+s.endSeconds)/2).toFixed(3)+" "+(s.endSeconds-0.6).toFixed(3));' "$PROJECT" |
while read -r sceneId midpoint latepoint; do
  ffmpeg -hide_banner -loglevel error -ss "$midpoint" -i "$VIDEO" -frames:v 1 -y "$REVIEW/frames/$sceneId.png" || exit 1
  ffmpeg -hide_banner -loglevel error -ss "$latepoint" -i "$VIDEO" -frames:v 1 -y "$REVIEW/frames/$sceneId-late.png" || exit 1
done
frameFails=$?
[[ -n "$(ls -A "$REVIEW/frames" 2>/dev/null)" ]] || frameFails=1

echo "frames: $REVIEW/frames （中点帧目验溢出/黑帧，-late 帧目验元素齐全；文案对 notes.md 与确认版 script.md）"
if (( frameFails != 0 )); then
  echo "FAIL frame extraction did not produce frames (exit $frameFails)"
  exit 1
fi
exit $compareExit

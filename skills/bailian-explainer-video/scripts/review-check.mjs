// 复核自动化比对（从 review.sh 的 heredoc 拆出来）。
// 拆出来有两个原因：
//   1) shell 文件里的反引号模板串会让 SkillSpector 的静态分析器放弃解析（HIGH AE1），
//      Tier1 的 Security Scan 直接失败；JS 单独成文件即可完整解析。
//   2) 逻辑可读、可单独跑。
//       $REVIEW_DIR/silence-long.txt
// 输入：$PROJECT_DIR/boundaries.json、$REVIEW_DIR/specs.json、$REVIEW_DIR/silence.txt
// 静音走两遍：silence.txt(d=0.35) 验设计里的静音窗口存在；silence-long.txt(d=1.2) 抓异常大段静音。
import { readFileSync } from "node:fs";
import path from "node:path";

const project = process.env.PROJECT_DIR;
const review = process.env.REVIEW_DIR;
if (!project || !review) {
  console.error("PROJECT_DIR and REVIEW_DIR must both be set");
  process.exit(2);
}

const boundaries = JSON.parse(readFileSync(path.join(project, "boundaries.json"), "utf8"));
const specs = JSON.parse(readFileSync(path.join(review, "specs.json"), "utf8"));
const silenceText = readFileSync(path.join(review, "silence.txt"), "utf8");
const longPath = path.join(review, "silence-long.txt");
let silenceLongText = null;
try {
  silenceLongText = readFileSync(longPath, "utf8");
} catch {
  silenceLongText = null; // 没跑第二遍时退回用短阈值结果，下面按 STRAY_MIN 过滤
}

const passes = [];
const fails = [];
const infos = [];
const check = (ok, label, detail) => (ok ? passes : fails).push(label + (detail ? " | " + detail : ""));

const streams = Array.isArray(specs.streams) ? specs.streams : [];
const videoStream = streams.find((stream) => stream.codec_type === "video");
const audioStream = streams.find((stream) => stream.codec_type === "audio");
const duration = Number(specs.format ? specs.format.duration : NaN);

check(
  Boolean(videoStream) && videoStream.width === 1920 && videoStream.height === 1080,
  "resolution 1920x1080",
  videoStream ? videoStream.width + "x" + videoStream.height : "no video stream",
);
const rateParts = String(videoStream ? videoStream.r_frame_rate : "0/1").split("/").map(Number);
check(
  rateParts[1] > 0 && rateParts[0] / rateParts[1] === 30,
  "fps 30",
  videoStream ? videoStream.r_frame_rate : "-",
);
check(Boolean(videoStream) && videoStream.codec_name === "h264", "video codec h264", videoStream && videoStream.codec_name);
check(Boolean(audioStream) && audioStream.codec_name === "aac", "audio codec aac", audioStream && audioStream.codec_name);
check(
  Number.isFinite(duration) && Math.abs(duration - boundaries.totalSeconds) <= 1,
  "duration within 1s",
  Number.isFinite(duration)
    ? duration.toFixed(2) + "s vs expected " + boundaries.totalSeconds.toFixed(2) + "s"
    : "unreadable duration",
);

const parseSilence = (text) => {
  const windows = [];
  let pending = null;
  for (const line of text.split("\n")) {
    const startMatch = line.match(/silence_start: ([\d.]+)/);
    const endMatch = line.match(/silence_end: ([\d.]+)/);
    if (startMatch) pending = Number(startMatch[1]);
    if (endMatch && pending !== null) {
      windows.push([pending, Number(endMatch[1])]);
      pending = null;
    }
  }
  if (pending !== null) windows.push([pending, duration]);
  return windows;
};

const observed = parseSilence(silenceText);

const expected = [];
for (const scene of boundaries.scenes) {
  for (const window of scene.silenceWindows) expected.push([window.start, window.end]);
}
expected.sort((left, right) => left[0] - right[0]);
const merged = [];
for (const window of expected) {
  const last = merged[merged.length - 1];
  if (last && window[0] <= last[1] + 0.05) last[1] = Math.max(last[1], window[1]);
  else merged.push([window[0], window[1]]);
}

// silencedetect d=0.35：短于 0.35s 的静音（如幕内 0.3s gap）不会上报，跳过不判失败。
const TOL = 0.35;
for (const [start, end] of merged) {
  if (end - start < 0.35) continue;
  const hit = observed.find(
    ([obsStart, obsEnd]) => Math.abs(obsStart - start) <= TOL && Math.abs(obsEnd - end) <= TOL,
  );
  check(
    Boolean(hit),
    "expected silence [" + start.toFixed(2) + ", " + end.toFixed(2) + "]",
    hit ? "observed [" + hit[0].toFixed(2) + ", " + hit[1].toFixed(2) + "]" : "NOT FOUND",
  );
}

// 反向检查：台词中间「掉了一大段」要拦下来，但 TTS 在句读处的正常换气不算缺陷。
// 换气实测 0.35-0.75s（峰值约 -32 ~ -36 dBFS，确实是真空档），结构静音窗口 ≥0.9s，
// 所以异常静音只看 d=1.2 那一遍；短档位数一下作为信息输出，不参与门禁。
// 可用 REVIEW_STRAY_MIN 覆盖：换了音色/语速后换气分布不同时，按实测微调，不要动 d=0.35 那遍。
const STRAY_MIN = Number(process.env.REVIEW_STRAY_MIN || 1.2);
const uncoveredSeconds = (start, end) => {
  let cursor = start;
  let uncovered = 0;
  for (const [expStart, expEnd] of merged) {
    const lo = Math.max(cursor, expStart - TOL);
    const hi = Math.min(end, expEnd + TOL);
    if (hi > lo) {
      uncovered += Math.max(0, lo - cursor);
      cursor = Math.max(cursor, hi);
    }
  }
  return uncovered + Math.max(0, end - cursor);
};
const strayWindows = silenceLongText !== null ? parseSilence(silenceLongText) : observed;
let strayChecked = 0;
for (const [start, end] of strayWindows) {
  const stray = uncoveredSeconds(start, end);
  if (stray < STRAY_MIN) continue; // 与预期窗口重叠，或本身没超过换气量级
  strayChecked += 1;
  check(false, "stray silence [" + start.toFixed(2) + ", " + end.toFixed(2) + "]",
    stray.toFixed(2) + "s outside expected windows (a line may be missing or misaligned)");
}
if (strayChecked === 0) {
  passes.push("no stray silence >= " + STRAY_MIN + "s");
}

// 仅信息：台词里的短换气数量，供判断剧本是否句子过长。
const breaths = observed.filter(([start, end]) => end - start >= 0.35 && uncoveredSeconds(start, end) >= 0.35);
infos.push("clause-boundary breaths (0.35-" + STRAY_MIN.toFixed(2) + "s, not a defect): " + breaths.length +
  (breaths.length > 8
    ? "  <-- 偏多；跑 build-dialogue 看 CHOPPY_LINES，改写压缩小句（拆幕不减少换气）"
    : ""));

console.log(passes.map((line) => "PASS " + line).join("\n"));
if (infos.length) {
  console.log(infos.map((line) => "INFO " + line).join("\n"));
}
if (fails.length) {
  console.log(fails.map((line) => "FAIL " + line).join("\n"));
  process.exit(1);
}
console.log("REVIEW_AUTOMATED_PASS");

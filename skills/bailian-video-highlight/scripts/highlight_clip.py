#!/usr/bin/env python3
"""长视频高光切片 helper（百炼 ASR 版）。

流水线：
    init -> probe -> extract-audio -> asr -> fix-transcript -> index
         -> validate-plan -> cut（烧字幕）-> page

不依赖 ffprobe：没有 ffprobe 时用 `ffmpeg -i` 解析元数据。
ffmpeg 查找顺序：--ffmpeg / $FFMPEG / PATH / imageio-ffmpeg 自带静态版。
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# ---------------------------------------------------------------- utilities


class Fail(Exception):
    pass


def log(msg: str) -> None:
    print(msg, flush=True)


def read_json(path: str | Path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path: str | Path, data) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def write_text(path: str | Path, text: str) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def find_ffmpeg(explicit: str | None = None) -> str:
    for cand in (explicit, os.environ.get("FFMPEG"), shutil.which("ffmpeg")):
        if cand and Path(cand).exists():
            return cand
        if cand and not Path(cand).exists() and shutil.which(cand):
            return shutil.which(cand)  # type: ignore[return-value]
    try:  # imageio-ffmpeg 自带静态版，属于合法的兜底来源
        import imageio_ffmpeg  # type: ignore

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass
    raise Fail("找不到 ffmpeg。装一个再跑：winget install Gyan.FFmpeg / brew install ffmpeg / apt install ffmpeg")


def find_ffprobe(explicit: str | None = None) -> str | None:
    for cand in (explicit, os.environ.get("FFPROBE"), shutil.which("ffprobe")):
        if cand and Path(cand).exists():
            return cand
    return None


def run(args: list[str], cwd: str | Path | None = None, capture: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        args,
        cwd=str(cwd) if cwd else None,
        capture_output=capture,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip().splitlines()
        tail = "\n".join(detail[-12:])
        raise Fail(f"命令失败（exit {proc.returncode}）：{' '.join(args[:4])} ...\n{tail}")
    return proc


def hhmmss(seconds: float) -> str:
    seconds = max(0.0, float(seconds))
    h, rem = divmod(int(seconds), 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def srt_time(seconds: float) -> str:
    seconds = max(0.0, float(seconds))
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def to_seconds(value) -> float:
    """支持 12.5 / '00:01:12.5' / '00:01:12' / '1:12'。"""
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if re.fullmatch(r"-?\d+(\.\d+)?", text):
        return float(text)
    parts = text.replace(",", ".").split(":")
    try:
        parts = [float(p) for p in parts]
    except ValueError:
        raise Fail(f"无法解析时间戳：{value!r}")
    total = 0.0
    for part in parts:
        total = total * 60 + part
    return total


def slugify(text: str, fallback: str = "clip") -> str:
    text = unicodedata.normalize("NFKD", text or "")
    text = re.sub(r"[\u0300-\u036f]", "", text)
    text = re.sub(r"[^A-Za-z0-9\u4e00-\u9fff]+", "-", text).strip("-")
    text = re.sub(r"-{2,}", "-", text)
    return text[:40] or fallback


def ascii_name(text: str, fallback: str) -> str:
    """ffmpeg 滤镜里的文件名保持 ASCII，避免 Windows 编码坑。"""
    text = unicodedata.normalize("NFKD", text or "")
    text = re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-").lower()
    return text[:40] or fallback


# ---------------------------------------------------------------- ffmpeg glue


def ffmpeg_version(ffmpeg: str) -> str:
    proc = run([ffmpeg, "-hide_banner", "-version"])
    return (proc.stdout or "").splitlines()[0] if proc.stdout else "unknown"


def has_filter(ffmpeg: str, name: str) -> bool:
    proc = run([ffmpeg, "-hide_banner", "-filters"])
    for line in (proc.stdout or "").splitlines():
        parts = line.split()
        # 格式：" ... subtitles  V->V  描述"（不同版本 flags 列宽度不同，只认名字 + 方向列）
        if len(parts) >= 3 and parts[1] == name and "->" in parts[2]:
            return True
    return False


def probe_media(video: str, ffmpeg: str, ffprobe: str | None) -> dict:
    if not Path(video).exists():
        raise Fail(f"视频不存在：{video}")
    info: dict = {
        "source": str(Path(video).resolve()),
        "size_bytes": Path(video).stat().st_size,
        "ffmpeg": ffmpeg_version(ffmpeg),
        "probed_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    if ffprobe:
        proc = run([ffprobe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", video])
        data = json.loads(proc.stdout or "{}")
        fmt = data.get("format", {})
        info["duration"] = float(fmt.get("duration") or 0.0)
        info["bit_rate"] = int(fmt.get("bit_rate") or 0)
        info["format_name"] = fmt.get("format_name")
        streams = []
        for st in data.get("streams", []):
            item = {
                "type": st.get("codec_type"),
                "codec": st.get("codec_name"),
                "width": st.get("width"),
                "height": st.get("height"),
                "fps": st.get("r_frame_rate"),
                "sample_rate": st.get("sample_rate"),
                "channels": st.get("channels"),
                "duration": float(st.get("duration") or 0.0) if st.get("duration") else None,
            }
            streams.append(item)
        info["streams"] = streams
        info["probed_with"] = "ffprobe"
    else:
        proc = subprocess.run(
            [ffmpeg, "-hide_banner", "-i", video],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        text = (proc.stderr or "") + (proc.stdout or "")
        m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", text)
        if not m:
            raise Fail("无法从 ffmpeg 输出里解析时长，建议装 ffprobe")
        info["duration"] = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
        info["probed_with"] = "ffmpeg -i"
        streams = []
        for line in text.splitlines():
            line = line.strip()
            if line.startswith("Stream #") and "Video:" in line:
                res = re.search(r"(\d{2,5})x(\d{2,5})", line)
                fps = re.search(r"([\d.]+) fps", line)
                streams.append(
                    {
                        "type": "video",
                        "codec": re.search(r"Video:\s*([a-zA-Z0-9_]+)", line).group(1) if re.search(r"Video:\s*([a-zA-Z0-9_]+)", line) else None,
                        "width": int(res.group(1)) if res else None,
                        "height": int(res.group(2)) if res else None,
                        "fps": fps.group(1) if fps else None,
                    }
                )
            elif line.startswith("Stream #") and "Audio:" in line:
                sr = re.search(r"(\d+) Hz", line)
                ch = re.search(r"(mono|stereo)", line)
                streams.append(
                    {
                        "type": "audio",
                        "codec": re.search(r"Audio:\s*([a-zA-Z0-9_]+)", line).group(1) if re.search(r"Audio:\s*([a-zA-Z0-9_]+)", line) else None,
                        "sample_rate": int(sr.group(1)) if sr else None,
                        "channels": ch.group(1) if ch else None,
                    }
                )
        info["streams"] = streams
    info["has_video"] = any(s.get("type") == "video" for s in info.get("streams", []))
    info["has_audio"] = any(s.get("type") == "audio" for s in info.get("streams", []))
    info["duration_human"] = hhmmss(info.get("duration") or 0)
    return info


def extract_audio(video: str, out: str, ffmpeg: str, fmt: str = "mp3", sample_rate: int = 16000) -> dict:
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    if fmt == "wav":
        codec = ["-c:a", "pcm_s16le"]
    elif fmt == "mp3":
        codec = ["-c:a", "libmp3lame", "-b:a", "64k"]
    else:
        raise Fail("--format 只支持 mp3 / wav")
    run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", video, "-vn", "-ac", "1", "-ar", str(sample_rate), *codec, out])
    return {"audio": str(Path(out).resolve()), "format": fmt, "sample_rate": sample_rate, "size_bytes": Path(out).stat().st_size}


def sample_frames(video: str, out_dir: str, ffmpeg: str, interval: float = 30, width: int = 640, max_frames: int = 400) -> list[str]:
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    for old in Path(out_dir).glob("frame_*.jpg"):
        old.unlink()
    run(
        [
            ffmpeg,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            video,
            "-vf",
            f"fps=1/{max(0.5, float(interval))},scale={width}:-2",
            "-frames:v",
            str(max_frames),
            "-q:v",
            "3",
            str(Path(out_dir) / "frame_%05d.jpg"),
        ]
    )
    frames = sorted(str(p) for p in Path(out_dir).glob("frame_*.jpg"))
    return frames


# ---------------------------------------------------------------- asr


def bl_argv(bl: str, *args: str) -> list[str]:
    """Windows 上 bl 是 npm 的 .cmd 垫片，必须经 cmd.exe 调用。"""
    resolved = shutil.which(bl) or bl
    if os.name == "nt" and resolved.lower().endswith((".cmd", ".bat")):
        return ["cmd.exe", "/c", resolved, *args]
    return [resolved, *args]

BAILIAN_VERSION = "1.1.0"
BL_VISION_PROMPT = (
    "这一帧画面是什么？用一句话说明：画面主体是 PPT/网页/软件界面/视频播放画面/讲师机位中的哪一种；"
    "如果画面里正在播放一段视频，说明它在播什么（人物、场景、字幕）。不要评价，只描述。"
)


def bl_env() -> dict:
    """按 bailian-protocol 给 bl 调用加调用归因。"""
    env = dict(os.environ)
    env.setdefault("BAILIAN_CALLER_TYPE", "agent")
    env.setdefault("BAILIAN_CALLER_NAME", "pi")
    env.setdefault("BAILIAN_SKILL_NAME", "bailian-video-highlight")
    env.setdefault("BAILIAN_SKILL_VERSION", BAILIAN_VERSION)
    return env


def run_bl(bl: str, args: list[str], timeout: int = 1200) -> dict:
    """跑一条 bl 命令，返回解析后的 JSON（失败抛 Fail）。"""
    cmd = bl_argv(bl, *args)
    log(f"[bl] {' '.join(args)}")
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=bl_env(), timeout=timeout)
    if proc.returncode != 0:
        raise Fail(f"bl 调用失败（{args[0]} {args[1] if len(args) > 1 else ''}）：\n"
                   f"{(proc.stderr or proc.stdout or '')[-1200:]}")
    text = (proc.stdout or "").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start >= 0 and end > start:
            try:
                return json.loads(text[start:end + 1])
            except json.JSONDecodeError:
                pass
        return {"text": text}


def bl_text(node) -> str:
    """从 bl 的各种返回结构里把正文抠出来。"""
    if node is None:
        return ""
    if isinstance(node, str):
        return node.strip()
    if isinstance(node, dict):
        for key in ("text", "content", "output_text", "result", "answer"):
            if isinstance(node.get(key), str) and node[key].strip():
                return node[key].strip()
        for key in ("output", "data", "result", "choices", "message"):
            if key in node:
                got = bl_text(node[key])
                if got:
                    return got
        return ""
    if isinstance(node, list):
        for item in node:
            got = bl_text(item)
            if got:
                return got
    return ""


def bl_id(node) -> str:
    """从返回值里抠出 vocabulary id。"""
    if isinstance(node, dict):
        for key in ("vocabulary_id", "vocabularyId", "id", "vid"):
            if isinstance(node.get(key), str) and node[key].strip():
                return node[key].strip()
        for value in node.values():
            got = bl_id(value)
            if got:
                return got
    if isinstance(node, list):
        for item in node:
            got = bl_id(item)
            if got:
                return got
    return ""


def call_bl_asr(audio: str, raw_out: str, model: str | None, language: str | None,
                vocabulary: str | None, context: str | None, vocabulary_id: str | None,
                diarization: bool, speaker_count: int | None, bl: str = "bl") -> str:
    cmd = bl_argv(bl, "speech", "recognize", "--url", audio, "--out", raw_out, "--output", "json")
    if model:
        cmd += ["--model", model]
    if language:
        cmd += ["--language", language]
    if vocabulary:
        cmd += ["--vocabulary", vocabulary]
    if context:
        cmd += ["--context", context]
    if vocabulary_id:
        cmd += ["--vocabulary-id", vocabulary_id]
    if diarization:
        cmd += ["--diarization"]
        if speaker_count:
            cmd += ["--speaker-count", str(speaker_count)]
    log(f"[asr] {' '.join(cmd)}")
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          env=bl_env())
    if proc.returncode != 0:
        raise Fail(f"bl speech recognize 失败：\n{(proc.stderr or proc.stdout or '')[-1500:]}")
    if not Path(raw_out).exists():
        raise Fail("bl 没有落盘 ASR 结果，检查 --out 路径与 bl 版本")
    return proc.stdout or ""


def normalize_asr(raw_path: str, audio: str, duration: float, model: str | None, offset: float = 0.0) -> dict:
    raw = read_json(raw_path)
    sentences: list[dict] = []
    text_all = ""

    def from_transcripts(node):
        nonlocal text_all
        out = []
        for tr in node or []:
            if tr.get("text"):
                text_all += tr["text"]
            for sent in tr.get("sentences") or []:
                begin = sent.get("begin_time", sent.get("start_time", sent.get("start")))
                end = sent.get("end_time", sent.get("end"))
                if begin is None or end is None:
                    continue
                out.append(
                    {
                        "start": float(begin) / 1000.0 if float(begin) > duration * 1.5 else float(begin),
                        "end": float(end) / 1000.0 if float(end) > duration * 1.5 else float(end),
                        "text": (sent.get("text") or "").strip(),
                        "speaker": sent.get("speaker") or sent.get("speaker_id"),
                        "words": sent.get("words") or [],
                    }
                )
        return out

    if isinstance(raw, dict):
        sentences = from_transcripts(raw.get("transcripts"))
        if not sentences and raw.get("sentences"):
            sentences = from_transcripts([{"sentences": raw["sentences"], "text": raw.get("text", "")}])
        if not text_all:
            text_all = raw.get("text") or ""
    if not sentences:
        raise Fail(
            "ASR 结果里没有带时间戳的句子。qwen3-asr-flash 等同步模型不返回时间戳；"
            "长视频请用 fun-asr / *-filetrans / paraformer-* 这类异步模型。"
        )
    sentences.sort(key=lambda s: (s["start"], s["end"]))
    # ASR 偶尔会在音频结束后「幻觉」出半句（时间戳超过总时长），直接丢掉
    if duration and duration > 0:
        before = len(sentences)
        sentences = [x for x in sentences if x["start"] <= duration + 1.0]
        if len(sentences) != before:
            log(f"[asr] 丢弃 {before - len(sentences)} 条超出音频时长的幻觉句"
                f"（start > {hhmmss(duration + 1.0)}）")
    if offset:
        for sent in sentences:
            sent["start"] = round(sent["start"] + offset, 3)
            sent["end"] = round(sent["end"] + offset, 3)
    merged: list[dict] = []
    for sent in sentences:
        if not sent["text"]:
            continue
        if merged and sent["start"] < merged[-1]["end"] - 0.2:
            sent["start"] = merged[-1]["end"]
        if sent["end"] <= sent["start"]:
            sent["end"] = sent["start"] + 0.6
        merged.append(sent)
    for i, sent in enumerate(merged, 1):
        sent["id"] = i
        sent.pop("words", None) if not sent.get("words") else None
        conf = [w.get("confidence") for w in (sent.get("words") or []) if isinstance(w, dict) and w.get("confidence") is not None]
        sent["confidence"] = round(sum(conf) / len(conf), 3) if conf else None
    return {
        "source_audio": str(Path(audio).resolve()),
        "duration": round(duration, 3),
        "model": model or "profile-default",
        "language": "zh",
        "text": text_all.strip(),
        "sentences": merged,
        "sentence_count": len(merged),
    }


# ---------------------------------------------------------------- transcript fix

FILLERS = ["嗯", "呃", "额", "啊", "哦", "诶", "那个", "这个", "就是说", "然后呢", "就是", "那个那个"]
DUP_RE = re.compile(r"([\u4e00-\u9fff]{1,4})\1+")
LATIN_RE = re.compile(r"[A-Za-z][A-Za-z0-9\-]*")
DIGIT_RE = re.compile(r"\d")
REPEAT_RE = re.compile(r"([\u4e00-\u9fff])\1{2,}")


def suspicious_flags(text: str, terms: set[str], confidence: float | None, min_confidence: float) -> list[str]:
    flags: list[str] = []
    unknown = [tok for tok in LATIN_RE.findall(text) if tok.lower() not in terms]
    if unknown:
        flags.append("中英混排，确认是否应为术语：" + "、".join(dict.fromkeys(unknown))[:40])
    if DIGIT_RE.search(text):
        flags.append("含数字，确认读法/单位")
    if REPEAT_RE.search(text):
        flags.append("出现连续重复字，疑似口误")
    if confidence is not None and confidence < min_confidence:
        flags.append(f"ASR 置信度低（{confidence}）")
    return flags


def term_set(replacements: list[tuple[str, str]], extra: str | None) -> set[str]:
    terms = {tok.lower() for _, dst in replacements for tok in LATIN_RE.findall(dst or "")}
    if extra:
        for tok in re.split(r"[,，\s]+", extra):
            if tok.strip():
                terms.add(tok.strip().lower())
    return terms


def load_replacements(path: str | None) -> list[tuple[str, str]]:
    if not path:
        return []
    data = read_json(path)
    pairs: list[tuple[str, str]] = []
    if isinstance(data, dict):
        for key, val in data.items():
            if isinstance(val, str):
                pairs.append((key, val))
            elif isinstance(val, dict) and "from" in val and "to" in val:
                pairs.append((str(val["from"]), str(val["to"])))
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, dict) and "from" in item and "to" in item:
                pairs.append((str(item["from"]), str(item["to"])))
            elif isinstance(item, list) and len(item) == 2:
                pairs.append((str(item[0]), str(item[1])))
    return [(a, b) for a, b in pairs if a]


def load_model_corrections(path: str | None) -> dict[int, dict]:
    if not path:
        return {}
    data = read_json(path)
    out: dict[int, dict] = {}
    items = data.get("corrections") if isinstance(data, dict) else data
    if isinstance(items, dict):
        for key, val in items.items():
            try:
                sid = int(key)
            except ValueError:
                continue
            out[sid] = val if isinstance(val, dict) else {"text": str(val)}
    elif isinstance(items, list):
        for item in items:
            sid = item.get("sentence_id", item.get("id"))
            if sid is None:
                continue
            out[int(sid)] = item
    return out


ACRONYM_SPLIT_RE = re.compile(r"(?<![A-Za-z])(?:[A-Z]\s+){1,5}[A-Z](?![A-Za-z])")


def clean_text(text: str, replacements: list[tuple[str, str]], drop_fillers: bool) -> tuple[str, list[str]]:
    notes: list[str] = []
    original = text
    for src, dst in replacements:
        if src and src in text:
            text = text.replace(src, dst)
            notes.append(f"替换词表：{src} → {dst}")
    # 热词表生效后 ASR 常把缩写念成「M C P」「A P I」，这里合回去
    text, n_acr = ACRONYM_SPLIT_RE.subn(lambda m: m.group(0).replace(" ", ""), text)
    if n_acr:
        notes.append(f"合并被拆开的缩写 ×{n_acr}")
    if drop_fillers:
        for filler in FILLERS:
            pattern = re.compile(rf"(?:{re.escape(filler)})[，,、\s]?")
            if pattern.search(text):
                text = pattern.sub("", text)
                notes.append(f"删除口水词：{filler}")
    new, count = DUP_RE.subn(r"\1", text)
    if count:
        text = new
        notes.append(f"合并重复词 ×{count}")
    text = re.sub(r"[，,]{2,}", "，", text)
    text = re.sub(r"\s{2,}", " ", text).strip(" ，,、")
    if not re.search(r"[。！？!?…]$", text) and text:
        text += "。"
    if text != original and not notes:
        notes.append("标点规整")
    return text, notes


def fix_transcript(asr: dict, replacements: list[tuple[str, str]], drop_fillers: bool,
                   model_fix: dict[int, dict], min_confidence: float,
                   terms: set[str] | None = None) -> tuple[dict, list[dict]]:
    terms = terms or term_set(replacements, None)
    report: list[dict] = []
    out_sentences: list[dict] = []
    for sent in asr["sentences"]:
        sid = sent["id"]
        original = sent["text"]
        text, notes = clean_text(original, replacements, drop_fillers)
        fixed_by = "rules" if notes else None
        reason = "；".join(notes)
        override = model_fix.get(sid)
        if override and isinstance(override.get("text"), str) and override["text"].strip():
            text = override["text"].strip()
            fixed_by = "model"
            reason = override.get("reason") or "模型按上下文修正口误"
            notes.append(f"模型修正：{reason}")
        flags = suspicious_flags(text, terms, sent.get("confidence"), min_confidence)
        if len(text) > 60:
            flags.append("单句过长，考虑重新切句")
        item = {
            "id": sid,
            "start": round(sent["start"], 3),
            "end": round(sent["end"], 3),
            "text": text,
            "original": original,
            "speaker": sent.get("speaker"),
            "confidence": sent.get("confidence"),
            "fixed_by": fixed_by,
            "suspicious": bool(flags),
            "flags": flags,
        }
        out_sentences.append(item)
        if text != original:
            report.append({"id": sid, "start": item["start"], "original": original, "text": text,
                           "fixed_by": fixed_by, "reason": reason})
    stats = {
        "sentences": len(out_sentences),
        "changed": len(report),
        "model_fixed": sum(1 for r in report if r["fixed_by"] == "model"),
        "rule_fixed": sum(1 for r in report if r["fixed_by"] == "rules"),
        "suspicious": sum(1 for s in out_sentences if s["suspicious"]),
    }
    transcript = {
        "duration": asr["duration"],
        "model": asr["model"],
        "source_audio": asr.get("source_audio"),
        "sentences": out_sentences,
        "stats": stats,
    }
    return transcript, report


def render_correction_report(transcript: dict, report: list[dict], out_md: str, workdir: str) -> None:
    lines = ["# 字幕稿修正报告", "", f"- 句子总数：{transcript['stats']['sentences']}",
             f"- 已修改：{transcript['stats']['changed']}（模型 {transcript['stats']['model_fixed']} / 规则 {transcript['stats']['rule_fixed']}）",
             f"- 待确认：{transcript['stats']['suspicious']}", ""]
    if report:
        lines += ["## 已修正", "", "| # | 时间 | 原句 | 修正后 | 来源 | 理由 |", "|---|---|---|---|---|---|"]
        for row in report:
            lines.append(
                "| {id} | {t} | {o} | {n} | {src} | {r} |".format(
                    id=row["id"], t=hhmmss(row["start"]), o=row["original"].replace("|", "\\|"),
                    n=row["text"].replace("|", "\\|"), src=row["fixed_by"], r=(row["reason"] or "").replace("|", "\\|")
                )
            )
        lines.append("")
    else:
        lines += ["## 已修正", "", "（无）", ""]
    suspects = [s for s in transcript["sentences"] if s["suspicious"]]
    if suspects:
        lines += ["## 待人工/模型确认", "", "| # | 时间 | 现文 | 疑点 |", "|---|---|---|---|"]
        for s in suspects:
            lines.append(f"| {s['id']} | {hhmmss(s['start'])} | {s['text'].replace('|', '/')} | {'；'.join(s['flags'])} |")
        lines.append("")
        lines += [
            "处理方式：把判断结果写进 `<workdir>/corrections.model.json`（见 references/asr-and-correction.md），",
            "然后重跑：`python highlight_clip.py fix-transcript --asr ... --apply corrections.model.json`。",
        ]
    write_text(out_md, "\n".join(lines) + "\n")


# ---------------------------------------------------------------- index


def build_index(transcript: dict, out_md: str, group_seconds: int = 120) -> None:
    lines = ["# 内容索引", ""]
    current = None
    for sent in transcript["sentences"]:
        bucket = int(float(sent["start"]) // group_seconds) * group_seconds
        if bucket != current:
            current = bucket
            lines += ["", f"## {hhmmss(bucket)}", ""]
        flag = " ⚠️" if sent.get("suspicious") else ""
        lines.append(f"- `[{hhmmss(sent['start'])}]` {sent['text']}{flag}")
    write_text(out_md, "\n".join(lines) + "\n")


# ---------------------------------------------------------------- validate


def validate_plan(plan_path: str, duration: float | None, min_len: float = 3.0,
                  max_len: float = 300.0) -> dict:
    plan = read_json(plan_path)
    problems: list[str] = []
    warnings: list[str] = []
    if not isinstance(plan, dict):
        raise Fail("clip_plan.json 顶层必须是对象")
    scenario = plan.get("scenario") or "highlight"
    if scenario not in {"highlight", "meeting", "course", "live", "report"}:
        problems.append(f"scenario 非法：{scenario}")
    if not (plan.get("source_title") or "").strip():
        problems.append("source_title 为空")
    highlights = plan.get("highlights")
    if not isinstance(highlights, list) or not highlights:
        problems.append("highlights 为空")
        highlights = []
    normalized = []
    for i, h in enumerate(highlights, 1):
        try:
            windows = plan_windows(h)
        except Fail as exc:
            problems.append(f"#{i} {exc}")
            continue
        spans = h.get("spans")
        if spans:
            for si, (wa, wb) in enumerate(windows, 1):
                if wb <= wa:
                    problems.append(f"#{i} 第 {si} 段 end({wb}) <= start({wa})")
                if wb - wa < MIN_SPAN:
                    warnings.append(f"#{i} 第 {si} 段只有 {wb-wa:.1f}s，碎片太小，考虑并到相邻段")
            for si, (wa, wb) in enumerate(windows, 1):
                for sj, (wa2, wb2) in enumerate(windows, 1):
                    if sj <= si:
                        continue
                    if min(wb, wb2) - max(wa, wa2) > 0.05:
                        problems.append(f"#{i} 第 {si} 段与第 {sj} 段在源片里重叠")
            if [w for w in windows] != sorted(windows):
                warnings.append(f"#{i} spans 不是按源片时间顺序写的 → 按写入顺序拼接（片头 hook 可以这样用）")
        start, end = min(w[0] for w in windows), max(w[1] for w in windows)
        if duration and duration > 0 and end > duration + 0.5:
            problems.append(f"#{i} end 超过视频时长 {hhmmss(duration)}")
        if end <= start:
            problems.append(f"#{i} end({end}) <= start({start})")
        length = sum(b - a for a, b in windows)
        if length < min_len:
            problems.append(f"#{i} 片段只有 {length:.1f}s，短于 {min_len}s")
        if length > max_len:
            warnings.append(f"#{i} 计划总长 {length:.1f}s 超过 {max_len}s"
                            + ("（多段拼接建议 ≤ 300s，超了就拆成两条完整片子）" if spans else ""))
        for field in ("title", "summary", "reason"):
            if not str(h.get(field) or "").strip():
                problems.append(f"#{i} 缺字段 {field}")
        if h.get("score") is None:
            warnings.append(f"#{i} 没有 score")
        normalized.append({"index": i, "start": round(start, 3), "end": round(end, 3),
                           "cuts": h.get("cuts") or [], "drop_sentences": h.get("drop_sentences") or [],
                           "spans": [[round(a, 3), round(b, 3)] for a, b in windows],
                           "title": str(h.get("title") or f"片段{i}")})
    for a, b in zip(normalized, normalized[1:]):
        overlap = None
        for wa, wb in a.get("spans") or []:
            for wa2, wb2 in b.get("spans") or []:
                delta = min(wb, wb2) - max(wa, wa2)
                if delta > 0.05:
                    overlap = max(overlap or 0, delta)
        if overlap:
            warnings.append(f"#{a['index']} 与 #{b['index']} 在源片里重叠 {overlap:.1f}s，若非蒙太奇请调整")
    return {
        "ok": not problems,
        "problems": problems,
        "warnings": warnings,
        "scenario": scenario,
        "clips": normalized,
        "duration": duration,
    }


def validate_completeness(result: dict, plan: dict, transcript: dict,
                          trim_silence: float = 1.5) -> dict:
    """片段能不能「直接发」：首尾整句、有铺垫、不悬空、不引用片外、剔除后还够长。

    spans 多段拼接时：首段管开头、末段管结尾，中间每段只查「是不是切在半句」。
    """
    problems, warnings = result["problems"], result["warnings"]
    for i, h in enumerate(plan.get("highlights") or [], 1):
        prefix = f"#{i}"
        windows = plan_windows(h)
        start, end = windows[0][0], windows[-1][1]
        sentences_per_span = []
        for wa, wb in windows:
            found = sentences_in_window(transcript, wa, wb)
            sentences_per_span.append((wa, wb, found))
            if not found:
                warnings.append(f"{prefix} {hhmmss(wa)}–{hhmmss(wb)} 区间没有口播句子，取不到边界")
        if not any(found for _, _, found in sentences_per_span):
            problems.append(f"{prefix} 所有保留段里都没有字幕句子")
            continue
        first = next(found[0] for _, _, found in sentences_per_span if found)
        last = next(found[-1] for _, _, found in reversed(sentences_per_span) if found)
        if float(first["start"]) < start - 0.35 and float(first["end"]) > start + 0.6:
            warnings.append(f"{prefix} 起点切在这句中间：「{first['text'].strip()[:14]}…」前半截被丢掉了")
        if float(last["end"]) > end + 0.35:
            warnings.append(f"{prefix} 终点切在这句中间：「{last['text'].strip()[-14:]}」后半截被丢掉了")
        if is_weak_head(first["text"]):
            head_text = first["text"].strip()
            why = ("指向观众看不到前文（刚才/刚打开/我们回到…）"
                   if ANAPHORA_RE.search(head_text[:16]) else "像半截话")
            warnings.append(f"{prefix} 开头是「{head_text[:10]}…」，{why}，考虑往前补到画面对应的那一句")
        if dangles(last["text"]):
            warnings.append(f"{prefix} 结尾悬在「{last['text'].strip()[-8:]}」，不像一句说完，考虑往后接一句")
        else:
            after = transcript["sentences"]
            try:
                nxt = after[after.index(last) + 1]
            except (ValueError, IndexError):
                nxt = None
            if nxt is not None and needs_more(last, nxt) and float(nxt["start"]) < end + 7:
                warnings.append(f"{prefix} 结尾像枚举没列完（下一句以「{str(nxt['text']).strip()[:4]}…」开头），"
                                f"考虑往后接一句")
        resolved = {int(x) for x in (h.get("refs_resolved") or [])}
        for ref in external_ref_sentences(transcript, windows, start):
            if ref["id"] in resolved:
                continue
            warnings.append(f"{prefix} 「{ref['text'].strip()[:16]}…」{ref['reason']}，"
                            f"单独看会不知道在说什么：要么把被引用的素材并进 spans，要么把这句剔掉")
            warnings[-1] = warnings[-1]
        for si, (wa, wb, found) in enumerate(sentences_per_span, 1):
            if not found:
                continue
            if len(windows) > 1 and (wb - wa) < MIN_SPAN:
                warnings.append(f"{prefix} 第 {si} 段只有 {wb-wa:.1f}s，太短，凑不成一段素材")
        sents = [x for _, _, found in sentences_per_span for x in found]
        dropped = {int(x) for x in (h.get("drop_sentences") or [])}
        padding = [x["id"] for x in sents if padding_reason(x["text"]) and int(x["id"]) not in dropped]
        if padding:
            warnings.append(f"{prefix} 含 {len(padding)} 句废话/等待（id {padding[:6]}），跑 review-clip --write 剔掉")
        if len(sents) < 3:
            warnings.append(f"{prefix} 只有 {len(sents)} 句，独立成片信息量可能不足")
        segs = build_segments(start, end, transcript, trim_silence, 0.3,
                              h.get("drop_sentences") or [], h.get("cuts") or [], spans=windows)
        kept = sum(b - a for a, b in segs)
        if kept < 15:
            problems.append(f"{prefix} 剔除停顿/废话后只剩 {kept:.1f}s，不够独立发布")
        elif kept > 300:
            warnings.append(f"{prefix} 剔除后仍有 {kept:.1f}s，建议拆成两条")
        elif kept > 150 and len(windows) == 1:
            warnings.append(f"{prefix} 剔除后还有 {kept:.1f}s，超过 150s，建议拆成两条或确认这是「一个案例合辑」")
        if len(windows) > 1 and windows == sorted(windows):
            gaps = [(windows[j + 1][0] - windows[j][1]) for j in range(len(windows) - 1)]
            if any(g < 60 for g in gaps):
                warnings.append(f"{prefix} 相邻保留段间隔不到 60s（{', '.join(f'{g:.0f}s' for g in gaps)}），"
                                f"中间可能不是别的内容，考虑合成一段")
    result["ok"] = not problems
    return result


# ---------------------------------------------------------------- subtitles

MAX_CUE_LINES = 2
SUB_TOKEN_RE = re.compile(
    r"[A-Za-z][A-Za-z0-9%:.+/_\-]*(?:\s+[A-Za-z][A-Za-z0-9%:.+/_\-]*)*|\s+|.", re.S)
SUB_PUNCT = "，。！？；、,.!?;：:）)】》"
SUB_BREAKABLE = "，。！？；、,；:"


def _normalize_sub(text: str) -> str:
    """中英之间补空格、去掉中文标点前的空格（只动展示，不动字）。"""
    text = " ".join(text.split())
    text = re.sub(r"(?<=[\u4e00-\u9fff])(?=[A-Za-z0-9])", " ", text)
    text = re.sub(r"(?<=[A-Za-z0-9])(?=[\u4e00-\u9fff])", " ", text)
    text = re.sub(r"\s+([，。！？；、,.!?;：:）)】》])", r"\1", text)
    return text.strip()


def wrap_text(text: str, max_chars: int, prefer_punct: bool = True) -> list[str]:
    """折行：英文/数字词整词不拆、优先断在标点、行首不留标点。"""
    text = _normalize_sub(text)
    if not text:
        return []
    if max_chars <= 0:
        return [text]
    lines: list[str] = []
    buf = ""

    def close_line() -> None:
        nonlocal buf
        idx = max((buf.rfind(p) for p in SUB_BREAKABLE), default=-1)
        if prefer_punct and idx + 1 >= max(8, max_chars // 2) and idx + 1 < len(buf):
            lines.append(buf[: idx + 1].strip())
            buf = buf[idx + 1:]
        else:
            lines.append(buf.strip())
            buf = ""

    for tok in SUB_TOKEN_RE.findall(text):
        if buf and len((buf + tok).strip()) > max_chars:
            if tok[0] in SUB_PUNCT and len(buf.strip()) < max_chars:
                buf += tok
                lines.append(buf.strip())
                buf = ""
                continue
            close_line()
        buf += tok
    if buf.strip():
        lines.append(buf.strip())
    if len(lines) > 1 and len(lines[-1]) < 3:
        tail = lines.pop()
        lines[-1] = lines[-1] + tail
    for i in range(1, len(lines)):
        while lines[i] and lines[i][0] in SUB_PUNCT:
            lines[i - 1] += lines[i][0]
            lines[i] = lines[i][1:]
    return [l for l in (x.strip() for x in lines) if l]


# ---------------------------------------------------------------- structure

TRANSITION_HEADS = (
    "接下来", "下一个", "下一个呢", "第二个", "第三个", "第四", "最后", "再来看", "我们来看",
    "那我们", "ok，我们", "ok 我们", "回到", "另外", "然后我们", "现在呢", "现在我们来", "第一个",
)
REF_TARGETS = r"(视频|短片|短剧|影片|片子|画面|案例|报告|页面|演示|那张图|这张图|那段|那段视频)"
REF_HEADS = r"(开头|最开始|前面|刚才|刚刚|之前|上次|前面看到|前面说到|前面讲到)"
ASSET_HINT_RE = re.compile(r"(给大家(去)?看|看一下|播放|听一下|我们来看|可以看到|展示|演示|生成出|交付)")
ASSET_TARGET_RE = re.compile(r"(视频|短片|短剧|影片|画面|报告|页面|PPT|大屏)")


def detect_blocks(transcript: dict, block_gap: float = 8.0, min_block: float = 25.0) -> list[dict]:
    """把全片切成候选「内容块」：按 ≥block_gap 停顿 + 话题切换词切，再合并过碎块。"""
    sents = transcript.get("sentences") or []
    if not sents:
        return []
    groups: list[list[dict]] = [[sents[0]]]
    for prev, cur in zip(sents, sents[1:]):
        gap = float(cur["start"]) - float(prev["end"])
        head = str(cur["text"]).strip()
        span_len = float(prev["end"]) - float(groups[-1][0]["start"])
        if gap >= block_gap or (head.startswith(TRANSITION_HEADS) and span_len >= min_block):
            groups.append([cur])
        else:
            groups[-1].append(cur)
    merged: list[list[dict]] = []
    for g in groups:
        length = float(g[-1]["end"]) - float(g[0]["start"])
        if merged and length < min_block:
            merged[-1].extend(g)
        else:
            merged.append(g)
    blocks = []
    for i, g in enumerate(merged, 1):
        text_all = "".join(str(x["text"]) for x in g)
        kinds = [padding_reason(str(x["text"])) for x in g]
        wait_hits = sum(1 for k in kinds if k)
        promos = sum(1 for k in kinds if k in ("促销话术", "社群/答疑话术"))
        assets = [int(x["id"]) for x in g
                  if ASSET_HINT_RE.search(str(x["text"])) and ASSET_TARGET_RE.search(str(x["text"]))]
        refs = [int(x["id"]) for x in g
                if re.search(REF_HEADS, str(x["text"])) and re.search(REF_TARGETS, str(x["text"]))]
        if promos >= 2:
            kind = "社群/促销"
        elif re.search(r"(什么是|概念|区别|原理|为什么)", text_all[:80]):
            kind = "概念讲解"
        elif assets:
            kind = "演示/资产"
        elif re.search(r"(最后|尾声|再见|以上就是)", text_all[-60:]):
            kind = "收尾"
        else:
            kind = "讲解"
        blocks.append({
            "id": i,
            "start": round(float(g[0]["start"]), 2),
            "end": round(float(g[-1]["end"]), 2),
            "sentences": len(g),
            "kind": kind,
            "first": str(g[0]["text"]).strip(),
            "last": str(g[-1]["text"]).strip(),
            "asset_ids": assets,
            "ref_ids": refs,
            "wait_sentences": wait_hits,
            "topic": "",
        })
    return blocks


def render_outline(blocks: list[dict], transcript: dict, out_md: str, out_json: str) -> None:
    total = float(transcript.get("duration") or 0)
    lines = ["# 全片结构分析（outline）", "",
             f"总时长 {hhmmss(total)}，{len(transcript.get('sentences') or [])} 句，"
             f"自动切成 {len(blocks)} 个候选块。", "",
             "> 用法：先在本表上给每块命名（topic）并标注与其他块的依赖关系，再决定哪几块合成一条片子。",
             "> `资产` 列 = 这一块里可能播了视频/展示了页面/生成了报告；"
             "`对外引用` 列 = 这一块在指别处的视频/案例/报告（这些块必须和资产块合进同一条片子）。", "",
             "| # | 时间 | 时长 | 句数 | 类型 | 首句 | 尾句 | 资产句 | 对外引用 |",
             "|---|---|---|---|---|---|---|---|---|"]
    for b in blocks:
        lines.append("| {id} | {t} | {d:.0f}s | {n} | {kind} | {first} | {last} | {assets} | {refs} |".format(
            id=b["id"], t=f"{hhmmss(b['start'])}–{hhmmss(b['end'])}", d=b["end"] - b["start"],
            n=b["sentences"], kind=b["kind"],
            first=b["first"][:26].replace("|", "/"), last=b["last"][:26].replace("|", "/"),
            assets=",".join(str(x) for x in b["asset_ids"][:4]) or "-",
            refs=",".join(str(x) for x in b["ref_ids"][:4]) or "-"))
    shots = [b for b in blocks if b.get("screen")]
    if shots:
        lines += ["", "## 画面记录（bl vision describe）", ""]
        for b in shots:
            lines.append(f"- 块 {b['id']}（{hhmmss(b['start'])}）：{b['screen']}")
    lines += ["", "## 怎么用这份结构", "",
              "1. 看「类型」和首尾句，给每块写 `topic`（一句话说清这块在讲什么）。",
              "2. 找**同一条片子的多个块**：同一案例的需求/过程/结果往往被问答、促销、别的主题隔开。",
              "3. 把「对外引用」串起来：如果 A 块说「开头那段视频」，就把那段资产所在的块并进同一条片子的 `spans`。",
              "4. 一条片子 = 一个完整单元；跨块合并用 `spans`，中间的空等/无关话题整段丢掉。"]
    write_text(out_md, "\n".join(lines) + "\n")
    write_json(out_json, {"duration": total, "blocks": blocks})


# ---------------------------------------------------------------- segments

SEG_PAD = 0.15          # 每句话前后留的余量，避免切掉辅音/换气
MIN_SEG = 0.25          # 短于这个时长的保留段直接丢掉
MIN_SPAN = 6.0          # 单个保留段短于这个就不像一段素材了

# 「废话」句：等待执行、社群/促销话术、收尾寒暄——不该进成品片
PADDING_PATTERNS = [
    (r"稍等|等一下|等它|等待|再等|还在跑|还在执行|还在思考|跑一会|还没跑完|没跑完|需要一点时间|"
     r"给他一点时间|给他一些时间|时间会相对来说|相对来说会有一?点时间|我们等待|就等待|"
     r"会比较久|久一点|时间会稍长|刷新一下|看一下进度|载入", "等待/空等"),
    (r"扫码|进群|钉钉群|学习群|二维码|小助手|评论区|留言|有问题的话|有些问题|答疑|官方学习群", "社群/答疑话术"),
    (r"双十一|优惠|福利|特惠|大促|折扣|价格|套餐|购买|下单|羊毛|性价比|降价|权益", "促销话术"),
    (r"时间过得很快|接近尾声|下一次再见|下次再见|今天的分享|今天的内容就到|我们下次", "收尾寒暄"),
    (r"^我看一下|^看一下有没有|^刷新一下|^稍后|^看一下[^，。]{0,8}(没有|生成|进度|跑到|到哪)", "找画面/切镜头"),
]

CONNECTIVE_HEADS = (
    "然后", "那", "那么", "所以", "但是", "而", "还有", "另外", "接下来", "其实", "呢",
    "对", "这个", "就是", "而是", "因为", "如果", "不过", "并且", "再", "他", "它", "她",
    "以及", "并", "也", "又", "同时", "包括", "像",
)
DANGLING_TAILS = (
    "以及", "然后", "或者", "还有", "也就是", "这个", "所以", "但是", "因为", "如果", "而",
    "并", "跟", "对", "像", "叫", "一个", "的", "和", "是", "在", "把", "给",
)
WEAK_HEAD_HINTS = ("相信大家", "大家应该", "我们来看", "接下来", "那呢", "然后呢",
                   "对吧", "是不是", "有没有", "我们稍等", "再来看")


def padding_reason(text: str) -> str | None:
    for pattern, reason in PADDING_PATTERNS:
        if re.search(pattern, text or ""):
            return reason
    return None


def sentences_in_window(transcript: dict, start: float, end: float) -> list[dict]:
    return [s for s in transcript["sentences"]
            if float(s["end"]) > start and float(s["start"]) < end]


MIN_SPAN = 6.0          # 单个保留段短于这个就不像一段素材了


def plan_windows(h: dict) -> list[tuple[float, float]]:
    """片段在源片里的「保留区间」。

    刚规划时通常只有一段（start/end）；同一案例散落在录播各处、需要拼接时
    用 `spans: [[a,b],[c,d],…]` 写多段，中间的时间直接丢掉。
    """
    spans = h.get("spans")
    wins: list[tuple[float, float]] = []
    if spans:
        for item in spans:
            if isinstance(item, str):
                a = b = to_seconds(item)
            else:
                a, b = to_seconds(item[0]), to_seconds(item[1])
            if b > a:
                wins.append((a, b))
    if not wins:
        wins = [(to_seconds(h.get("start")), to_seconds(h.get("end")))]
    # 保持写入顺序：允许把后文的成品视频当片头 hook（播放顺序 ≠ 源片顺序）
    return wins


def span_bounds(h: dict) -> tuple[float, float]:
    wins = plan_windows(h)
    return wins[0][0], wins[-1][1]


def build_segments(start: float, end: float, transcript: dict, trim_silence: float = 1.5,
                   hold: float = 0.3, drop_ids=(), cuts=(), spans=None) -> list[tuple[float, float]]:
    """把窗口内「有口播的部分」连成若干保留段。

    - spans 给了多段就逐段处理，跨段的空隙一律不留（不合并）
    - 句间停顿 > trim_silence 直接切掉（只留 hold/2 的余量）
    - drop_sentences 里的句子整句剔除（字幕也不会留）
    - plan 里的 cuts（绝对源时间）再从保留段里挖掉
    """
    pad = max(0.05, hold / 2.0)
    windows = spans or [(start, end)]
    kept: list[list[float]] = []
    dropped_ranges: list[list[float]] = []
    drop = {int(x) for x in (drop_ids or [])}
    for w_start, w_end in windows:
        if trim_silence <= 0:
            kept.append([w_start, w_end])
            continue
        segs: list[list[float]] = []
        for sent in sentences_in_window(transcript, w_start, w_end):
            if int(sent["id"]) in drop:
                dropped_ranges.append([float(sent["start"]) - pad, float(sent["end"]) + pad])
                continue
            a = max(float(sent["start"]) - pad, w_start)
            b = min(float(sent["end"]) + pad, w_end)
            if b - a < MIN_SEG:
                continue
            if segs and a - segs[-1][1] <= trim_silence:
                segs[-1][1] = max(segs[-1][1], b)
            else:
                segs.append([a, b])
        if not segs:
            segs = [[w_start, w_end]]
        kept.extend(segs)
    # 整句剔除的句子必须真切走，不能因为空隙小就被合并回来
    for cs, ce in [*dropped_ranges, *([
            (float(c[0]), float(c[1])) for c in (cuts or [])])]:
        nxt: list[list[float]] = []
        for a, b in kept:
            if ce <= a or cs >= b:
                nxt.append([a, b])
                continue
            if cs > a:
                nxt.append([a, min(cs, b)])
            if ce < b:
                nxt.append([max(ce, a), b])
        kept = nxt
    out = [(round(a, 3), round(b, 3)) for a, b in kept if b - a >= MIN_SEG]
    if out:
        return out
    fallback = [(round(a, 3), round(b, 3)) for a, b in (spans or [(start, end)]) if b > a]
    return fallback or [(round(start, 3), round(end, 3))]


def _wrap_groups(text: str, max_chars: int) -> list[list[str]]:
    """把一句话切成「每块最多两行」的字幕块。

    默认按 max_chars 折行（标点优先）。只有当结果行数为奇数、且尾巴短得
    像孤字（如「的能力。」）时，才把整句按字数均摊重排，保证每块两行整齐。
    """
    units = max(1, len(_normalize_sub(text)))
    lines = wrap_text(text, max_chars) or [text]
    if len(lines) > 1 and len(lines) % 2 == 1 and len(lines[-1]) < max_chars * 0.45:
        cues = (len(lines) + 1) // 2
        width = max(8, math.ceil(units / (MAX_CUE_LINES * cues)))
        alt = wrap_text(text, width, prefer_punct=False) or [text]
        if len(alt) <= MAX_CUE_LINES * cues:
            lines = alt
        else:
            # 凑不成偶数行就把它均衡成三行，别留「的能力。」这种瘦尾巴
            w3 = max(8, math.ceil(units / len(lines)))
            alt3 = wrap_text(text, w3, prefer_punct=False) or [text]
            if len(alt3) == len(lines):
                lines = alt3
    groups = [lines[i:i + MAX_CUE_LINES] for i in range(0, len(lines), MAX_CUE_LINES)]
    if len(groups) > 1 and len(groups[-1]) == 1 and len(groups[-1][0]) < max_chars * 0.6:
        tail = groups.pop()
        groups[-1] = groups[-1] + tail
    return groups


def cues_for_segments(transcript: dict, segments: list[tuple[float, float]],
                      max_chars: int = 18, skip_spans=None) -> list[dict]:
    """按保留段生成字幕：每段独立取句、平移到成片时间轴，每条字幕最多两行。"""
    cues: list[dict] = []
    offset = 0.0
    skip_spans = [(float(a), float(b)) for a, b in (skip_spans or [])]
    for seg_start, seg_end in segments:
        for sent in sentences_in_window(transcript, seg_start, seg_end):
            mid = (float(sent["start"]) + float(sent["end"])) / 2.0
            if any(a <= mid <= b for a, b in skip_spans):
                continue  # 这段素材自带字幕（成品视频/成片），不再叠我们的
            s_start, s_end = float(sent["start"]), float(sent["end"])
            a = max(s_start, seg_start) - seg_start
            b = min(s_end, seg_end) - seg_start
            if b - a < 0.3:
                continue
            lines = wrap_text(sent["text"], max_chars) or [sent["text"]]
            groups = _wrap_groups(sent["text"], max_chars)
            weights = [sum(len(x) for x in g) + 1 for g in groups]
            total = sum(weights) or 1
            t = offset + a
            for group, weight in zip(groups, weights):
                dur = (b - a) * weight / total
                cues.append({"start": t, "end": t + dur, "text": "\n".join(group)})
                t += dur
        offset += seg_end - seg_start
    cues.sort(key=lambda c: c["start"])
    cleaned: list[dict] = []
    for cue in cues:
        if cleaned and cue["start"] < cleaned[-1]["end"]:
            cue["start"] = cleaned[-1]["end"]
        if cue["end"] - cue["start"] < 0.8:
            cue["end"] = cue["start"] + 0.8
        if cue["end"] > cue["start"]:
            cleaned.append(cue)
    return cleaned


def srt_for_window(transcript: dict, start: float, end: float, max_chars: int = 18) -> list[dict]:
    """兼容旧接口：整窗一段，不做停顿切除。"""
    return cues_for_segments(transcript, [(start, end)], max_chars)


def render_srt(cues: list[dict]) -> str:
    blocks = []
    for i, cue in enumerate(cues, 1):
        blocks.append(f"{i}\n{srt_time(cue['start'])} --> {srt_time(cue['end'])}\n{cue['text']}\n")
    return "\n".join(blocks)


def style_string(style: dict) -> str:
    parts = [f"{k}={v}" for k, v in style.items() if v not in (None, "")]
    return ",".join(parts)


WEAK_HEAD_HINTS = ("相信大家", "大家应该", "我们来看", "接下来", "那呢", "然后呢",
                   "对吧", "是不是", "有没有", "我们稍等", "再来看")


# 指代前文/前一个画面的说法：单独当片段开头，观众不知道你在说哪个东西
# 注：「我们回到…」「这一张图…」不算——它们是画面切换/指着屏幕，开头出现也讲得通
ANAPHORA_RE = re.compile(
    r"刚才|刚刚|刚在|刚打开|刚选|刚给|刚看|前面我|前面说|前面提到|前面看|上面说|上面提到|"
    r"这个 ?Agent ?中心里"
)


def external_ref_sentences(transcript: dict, windows: list[tuple[float, float]],
                           clip_start: float) -> list[dict]:
    """片段内出现的「对片外内容的引用」，观众单独看会不知道在说什么。

    返回 [{id, start, text, reason}]；被引用的资产是否在片段内，交给模型判断
    （脚本只能判断「这句话引用了别处的东西」）。
    """
    inside = []
    for wa, wb in windows:
        inside.extend(sentences_in_window(transcript, wa, wb))
    out = []
    for sent in inside:
        text = str(sent["text"]).strip()
        if re.search(REF_HEADS, text) and re.search(REF_TARGETS, text):
            out.append({"id": int(sent["id"]), "start": float(sent["start"]), "text": text,
                        "reason": "引用了片段外的视频/案例/报告/画面"})
    return out


def is_weak_head(text: str) -> bool:
    """这句话单独当片段开头会不会像半截话 / 指向观众看不到的前文。"""
    t = (text or "").strip()
    if not t:
        return True
    if t.startswith(CONNECTIVE_HEADS) or t[:1] in "那所以但而还另接其呢对就这":
        return True
    if any(hint in t[:14] for hint in WEAK_HEAD_HINTS):
        return True
    return bool(ANAPHORA_RE.search(t[:16]))


CONTINUATION_HEADS = ("或者", "或者说", "或者是", "还有", "以及", "另外", "再", "同时",
                      "包括", "比如", "例如", "像")


def dangles(text: str) -> bool:
    raw = (text or "").strip()
    if not raw.endswith(("。", "！", "？", "…")):
        return True
    return raw.rstrip("。！？…").endswith(DANGLING_TAILS)


def needs_more(last: dict, nxt: dict | None, gap_limit: float = 6.0) -> bool:
    """这句话收尾了吗？没说完，或者下一句是「或者/还有…」的枚举续接，都算没完。"""
    if dangles(last.get("text") or ""):
        return True
    if not nxt:
        return False
    head = str(nxt.get("text") or "").strip()
    if not head.startswith(CONTINUATION_HEADS):
        return False
    return float(nxt["start"]) - float(last["end"]) <= gap_limit


def _suggest_start(start: float, end: float, sents_all: list[dict], floor: float,
                   steps: int = 3) -> tuple[float | None, str]:
    """把起点往前挪到「不小半截」的地方：切进句子就回句首，头部太弱就再补一句。"""
    cur, notes = start, []
    for _ in range(steps):
        sents = [s for s in sents_all if float(s["end"]) > cur and float(s["start"]) < end]
        if not sents:
            break
        first = sents[0]
        if float(first["start"]) < cur - 0.2:      # 切进了句子中间
            cur = max(float(first["start"]) - SEG_PAD, 0.0)
            notes.append("起点原本切在句子中间，已回到句首")
            continue
        if not is_weak_head(first["text"]):
            break
        idx = sents_all.index(first)
        if idx == 0:
            break
        prev = sents_all[idx - 1]
        if float(prev["start"]) - SEG_PAD < floor:  # 不许跨到上一片段里
            break
        if float(first["start"]) - float(prev["start"]) > 25:
            break
        if start - float(prev["start"]) > 20:      # 回退总幅度不超过 20 秒
            break
        cur = max(float(prev["start"]) - SEG_PAD, 0.0)
        notes.append(f"往前补一句：「{prev['text'].strip()[:12]}…」")
    if abs(cur - start) < 0.2:
        return None, ""
    return round(cur, 2), "；".join(notes)


def _suggest_end(start: float, end: float, sents_all: list[dict],
                 ceil: float, steps: int = 2) -> tuple[float | None, str]:
    """把终点往后挪到「话说完了」的地方。"""
    cur, notes = end, []
    for _ in range(steps):
        sents = [s for s in sents_all if float(s["end"]) > start and float(s["start"]) < cur]
        if not sents:
            break
        last = sents[-1]
        idx = sents_all.index(last)
        nxt = sents_all[idx + 1] if idx + 1 < len(sents_all) else None
        if not needs_more(last, nxt):
            break
        if nxt is None:
            break
        if float(nxt["end"]) + SEG_PAD > ceil:
            break
        if float(nxt["start"]) - float(last["end"]) > 20:
            break
        cur = min(float(nxt["end"]) + SEG_PAD, ceil)
        notes.append(f"往后接一句：「{nxt['text'].strip()[:12]}…」")
    if abs(cur - end) < 0.2:
        return None, ""
    return round(cur, 2), "；".join(notes)


def review_clip(plan: dict, transcript: dict, trim_silence: float = 1.5,
                hold: float = 0.3) -> list[dict]:
    """逐片段体检：边界完整性、停顿、废话句。

    支持 `spans` 多保留段：首段管开头、末段管结尾；每段内部各自查停顿/废话，
    段与段之间的空隙本来就是要丢掉的内容，不做处理。
    """
    sents_all = transcript["sentences"]
    reports = []
    for i, h in enumerate(plan.get("highlights") or [], 1):
        windows = plan_windows(h)
        start, end = windows[0][0], windows[-1][1]
        notes: list[str] = []
        floor = to_seconds(plan["highlights"][i - 2]["end"]) if i > 1 else 0.0
        ceil = to_seconds(plan["highlights"][i]["start"]) if i < len(plan["highlights"]) else 1e9
        start_val, start_note = _suggest_start(start, windows[0][1], sents_all, floor)
        end_val, end_note = _suggest_end(windows[-1][0], end, sents_all, ceil)
        start_fix = (start_val, start_note) if start_val is not None else None
        end_fix = (end_val, end_note) if end_val is not None else None

        eff_windows = list(windows)
        if start_fix:
            eff_windows[0] = (start_fix[0], windows[0][1])
        if end_fix:
            eff_windows[-1] = (windows[-1][0], end_fix[0])

        head_sents = sentences_in_window(transcript, eff_windows[0][0], eff_windows[0][1])
        if head_sents and is_weak_head(head_sents[0]["text"]):
            if start_fix is None:
                notes.append("开头偏弱（半截话/口头衔接/指代前文），往前找又会被切断，建议人工确认")
            else:
                notes.append(f"补到「{head_sents[0]['text'].strip()[:10]}…」仍然偏弱，建议人工再往前挪")

        cuts: list[list[float]] = []
        drops: list[int] = []
        span_notes: list[str] = []
        sentence_count = 0
        for si, (wa, wb) in enumerate(eff_windows, 1):
            win = sentences_in_window(transcript, wa, wb)
            if not win:
                span_notes.append(f"第 {si} 段（{hhmmss(wa)}–{hhmmss(wb)}）没有口播，建议删掉")
                continue
            sentence_count += len(win)
            if len(windows) > 1 and (wb - wa) < MIN_SPAN:
                span_notes.append(f"第 {si} 段只有 {wb - wa:.1f}s，太短，并到相邻段或删掉")
            if float(win[0]["start"]) < wa - 0.35 and float(win[0]["end"]) > wa + 0.6:
                span_notes.append(f"第 {si} 段起点切在句子中间：「{win[0]['text'].strip()[:10]}…」")
            if float(win[-1]["end"]) > wb + 0.35:
                span_notes.append(f"第 {si} 段终点切在句子中间：「{win[-1]['text'].strip()[-10:]}」")
            for a, b in zip(win, win[1:]):
                gap = float(b["start"]) - float(a["end"])
                if gap >= max(1.0, trim_silence):
                    cuts.append([round(float(a["end"]) + hold / 2, 2),
                                 round(float(b["start"]) - hold / 2, 2), f"停顿 {gap:.1f}s"])
            for sen in win:
                why = padding_reason(sen["text"])
                if why:
                    cuts.append([round(max(float(sen["start"]) - 0.05, wa), 2),
                                 round(min(float(sen["end"]) + 0.05, wb), 2),
                                 f"废话句（{why}）：{sen['text'][:18]}"])
                    drops.append(int(sen["id"]))

        for a, b in zip(windows, windows[1:]):
            if b[0] - a[1] < 60 and windows == sorted(windows):
                span_notes.append(f"「{hhmmss(a[1])}」到「{hhmmss(b[0])}」只隔 {b[0]-a[1]:.0f}s，"
                                  f"中间不像有别的内容，建议合成一段")

        merges: list[list[float]] = []
        for a, b in [(c[0], c[1]) for c in cuts]:
            if merges and a - merges[-1][1] <= 0.8:
                merges[-1][1] = max(merges[-1][1], b)
            else:
                merges.append([a, b])
        resolved = {int(x) for x in (h.get("refs_resolved") or [])}
        refs = [r for r in external_ref_sentences(transcript, eff_windows, eff_windows[0][0])
                if r["id"] not in resolved]
        kept = build_segments(eff_windows[0][0], eff_windows[-1][1], transcript, trim_silence,
                              hold, drops, merges, spans=eff_windows)
        kept_sec = sum(b - a for a, b in kept)
        span_total = sum(b - a for a, b in eff_windows)
        reports.append({
            "index": i,
            "title": h.get("title") or f"片段{i}",
            "start": start,
            "end": end,
            "spans": [[round(a, 3), round(b, 3)] for a, b in windows],
            "start_fix": start_fix[0] if start_fix else None,
            "end_fix": end_fix[0] if end_fix else None,
            "start_note": start_fix[1] if start_fix else "",
            "end_note": end_fix[1] if end_fix else "",
            "cuts": merges,
            "cut_notes": [c[2] for c in cuts],
            "drop_sentences": drops,
            "sentences": sentence_count,
            "kept_sec": round(kept_sec, 1),
            "removed_sec": round(span_total - kept_sec, 1),
            "span_notes": span_notes,
            "external_refs": refs,
            "notes": notes,
        })
    return reports


def render_review(reports: list[dict], out_md: str, trim_silence: float) -> None:
    lines = ["# 片段体检（review-clip）", "",
             f"停顿阈值 {trim_silence:.1f}s。`cuts` 是建议从源片剔除的区间（绝对秒），"
             "`start/end 建议` 是边界修正，`drop_sentences` 是整句剔除的废话句 id。", ""]
    for r in reports:
        lines += [f"## #{r['index']} {r['title']}", ""]
        plan_len = r["end"] - r["start"]
        spans = r.get("spans") or [[r["start"], r["end"]]]
        lines.append(
            f"- 计划区间：{hhmmss(r['start'])}–{hhmmss(r['end'])}（跨度 {plan_len:.1f}s，"
            f"{len(spans)} 段拼接），体检后预计 {r['kept_sec']:.1f}s，剔除 {r['removed_sec']:.1f}s"
        )
        if len(spans) > 1:
            lines.append("- 保留段：" + " / ".join(f"{hhmmss(a)}–{hhmmss(b)}" for a, b in spans))
        lines.append(f"- 覆盖句子：{r['sentences']} 句")
        if r["start_fix"] is not None:
            lines.append(f"- ⚠️ 开头不独立：建议 start → {hhmmss(r['start_fix'])}（{r['start_note']}）")
        if r["end_fix"] is not None:
            lines.append(f"- ⚠️ 结尾悬空：建议 end → {hhmmss(r['end_fix'])}（{r['end_note']}）")
        if r["cut_notes"]:
            lines.append("- 建议剔除：")
            for (a, b), note in zip(r["cuts"], r["cut_notes"]):
                lines.append(f"  - {hhmmss(a)}–{hhmmss(b)}  {note}")
        if r["drop_sentences"]:
            lines.append(f"- 整句剔除：{', '.join(str(x) for x in r['drop_sentences'])}")
        for note in r.get("span_notes") or []:
            lines.append(f"- 分段提醒：{note}")
        if r.get("frames"):
            lines.append("- 画面记录（bl vision describe）：")
            for item in r["frames"]:
                lines.append(f"  - {hhmmss(item['time'])} {item['label']}：{item['description']}")
        if r.get("external_refs"):
            lines.append("- ⚠️ 单独看会困惑（引用了片段里没有的东西）：")
            for ref in r["external_refs"]:
                lines.append(f"  - {hhmmss(ref['start'])} 「{ref['text'][:26]}」→ {ref['reason']}；"
                             f"把被引用的素材并进 spans，或把这句写进 drop_sentences")
        if r["kept_sec"] < 15:
            lines.append("- ✗ 剔除后不足 15 秒，不能独立成片，请扩大区间或降低 trim")
        if plan_len > 120:
            lines.append("- ✗ 超过 120 秒，建议拆成两个片段")
        lines.append("")
    lines += [
        "下一步：",
        "1. 认可的条目用 `review-clip --write` 回填到 clip_plan.json（会覆盖同片段的 cuts/drop_sentences）；",
        "2. 人工/模型再补几条真正无意义的片段（跑题、重复、纯等待画面）；",
        "3. `validate-plan --transcript` → `cut`。",
    ]
    write_text(out_md, "\n".join(lines) + "\n")


def apply_review(plan: dict, reports: list[dict]) -> dict:
    for h, r in zip(plan.get("highlights") or [], reports):
        spans = h.get("spans")
        if spans:
            if r["start_fix"] is not None:
                spans[0][0] = r["start_fix"]
            if r["end_fix"] is not None:
                spans[-1][1] = r["end_fix"]
            h["start"], h["end"] = spans[0][0], spans[-1][1]
        else:
            if r["start_fix"] is not None:
                h["start"] = r["start_fix"]
            if r["end_fix"] is not None:
                h["end"] = r["end_fix"]
        if r["cuts"]:
            h["cuts"] = [[a, b] for a, b in r["cuts"]]
        if r["drop_sentences"]:
            h["drop_sentences"] = sorted(set(r["drop_sentences"]))
    return plan


# ---------------------------------------------------------------- cut


def _filter_path(workdir: Path | None, name: str) -> str:
    """subtitles 滤镜里只用文件名。

    ffmpeg 以 cwd=输出目录运行，相对名最安全：绝对路径里的盘符、反斜杠、
    以及用户名里可能出现的单引号（如 xu'jing）都会被 filtergraph 解析器吃掉。
    """
    return name


def _cut_single(video: str, start: float, end: float, out_dir: Path, ffmpeg: str, mode: str,
                srt_name: str, clip_name: str, style: dict, crf: int, preset: str) -> list[str]:
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
           "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", str(Path(video).resolve())]
    if mode == "burn":
        vf = f"subtitles={_filter_path(out_dir, srt_name)}"
        if style:
            vf += ":force_style='" + style_string(style) + "'"
        cmd += ["-vf", vf, "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p"]
    elif mode == "soft":
        cmd += ["-i", srt_name, "-map", "0:v", "-map", "0:a", "-map", "1:s",
                "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p",
                "-c:s", "mov_text", "-metadata:s:s:0", "language=chi"]
    else:
        cmd += ["-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p"]
    if mode != "soft":
        cmd += ["-c:a", "aac", "-b:a", "128k"]
    return cmd + ["-movflags", "+faststart", clip_name]


def _cut_multi(video: str, segments: list[tuple[float, float]], out_dir: Path, ffmpeg: str,
               mode: str, srt_name: str, clip_name: str, style: dict, crf: int, preset: str,
               has_audio: bool) -> list[str]:
    """多段拼接：每个保留段一个 `-ss/-t` 输入，只解码要留的部分。

    同一案例散落在录播各处时，源片中间可能隔着十几分钟，切忌用一个
    `-ss 起点 -to 终点` 的大窗口 + trim 去剪——那样会把整段都解码一遍。
    """
    src = str(Path(video).resolve())
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error"]
    for a, b in segments:
        cmd += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", src]
    if mode == "soft":
        cmd += ["-i", srt_name]
    parts: list[str] = []
    labels = ""
    for i in range(len(segments)):
        parts.append(f"[{i}:v]setpts=PTS-STARTPTS[v{i}]")
        labels += f"[v{i}]"
        if has_audio:
            parts.append(f"[{i}:a]asetpts=PTS-STARTPTS[a{i}]")
            labels += f"[a{i}]"
    parts.append(f"{labels}concat=n={len(segments)}:v=1:a={1 if has_audio else 0}[vc]" + ("[ac]" if has_audio else ""))
    vout = "[vc]"
    if mode == "burn":
        vf = f"subtitles={_filter_path(out_dir, srt_name)}"
        if style:
            vf += ":force_style='" + style_string(style) + "'"
        parts.append(f"[vc]{vf}[vsub]")
        vout = "[vsub]"
    cmd += ["-filter_complex", ";".join(parts), "-map", vout]
    if has_audio:
        cmd += ["-map", "[ac]"]
    if mode == "soft":
        cmd += ["-map", f"{len(segments)}:s", "-c:s", "mov_text", "-metadata:s:s:0", "language=chi"]
    cmd += ["-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p"]
    if has_audio:
        cmd += ["-c:a", "aac", "-b:a", "128k"]
    return cmd + ["-movflags", "+faststart", clip_name]


SUB_CHECK_PROMPT = (
    "只回答两行：第一行写「有」或「没有」，表示画面底部是否已经烧录了字幕文字；"
    "第二行原样抄出那行字幕（没有就写空）。不要解释。"
)


def detect_source_captions(video: str, ts: float, workdir: Path, ffmpeg: str, bl: str,
                           model: str | None = None) -> tuple[bool, str]:
    """看一帧，判断源片底部是否已经自带字幕。"""
    image = grab_frame(video, ts, Path(workdir) / f"subcheck_{ts:.0f}s.jpg", ffmpeg)
    try:
        answer = describe_frame(image, bl, model, SUB_CHECK_PROMPT)
    except Fail as exc:
        log(f"[auto-sub] 视觉检测失败，按默认 burn 处理：{exc}")
        return False, ""
    first = (answer or "").strip().splitlines()[0] if (answer or "").strip() else ""
    has = first.startswith("有")
    return has, answer.strip()


def cut_clips(video: str, plan_path: str, transcript_path: str, out_dir: str, ffmpeg: str,
              mode: str = "burn", max_chars: int = 18, crf: int = 20, preset: str = "medium",
              style: dict | None = None, dry_run: bool = False,
              trim_silence: float = 1.5, hold: float = 0.3, has_audio: bool = True,
              auto_sub_mode: bool = False, bl: str = "bl",
              vision_model: str | None = None) -> dict:
    plan = read_json(plan_path)
    transcript = read_json(transcript_path)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    style = style or {}
    manifest = {"source": str(Path(video).resolve()), "mode": mode,
                "trim_silence": trim_silence, "clips": []}
    burn_ok = has_filter(ffmpeg, "subtitles")
    highlights = plan.get("highlights") or []
    if auto_sub_mode and mode == "burn" and highlights:
        first = plan_windows(highlights[0])[0][0] + 2.0
        has, answer = detect_source_captions(str(video), first, out, ffmpeg, bl, vision_model)
        log(f"[auto-sub] 源片 {hhmmss(first)} 画面：{'已自带字幕' if has else '没有字幕'}"
            f"（{answer.splitlines()[-1][:40] if answer else ''}）")
        if has:
            mode = "none"
            log("[auto-sub] 为避免两层字幕重叠，本次改走 --sub-mode none（沿用源片自带字幕）")
    if mode == "burn" and not burn_ok:
        raise Fail("当前 ffmpeg 没有 subtitles 滤镜（libass），改用 --sub-mode soft 或装完整版 ffmpeg")
    for i, h in enumerate(plan.get("highlights", []), 1):
        windows = plan_windows(h)
        start, end = windows[0][0], windows[-1][1]
        base = f"{i:02d}"
        clip_name = f"{base}.mp4"
        srt_name = f"{base}.srt"
        segments = build_segments(start, end, transcript, trim_silence, hold,
                                  h.get("drop_sentences") or [], h.get("cuts") or [], spans=windows)
        cues = cues_for_segments(transcript, segments, max_chars,
                                 skip_spans=h.get("sub_exclude_spans") or [])
        if not dry_run:
            write_text(out / srt_name, render_srt(cues))
        duration = round(sum(b - a for a, b in segments), 3)
        entry = {
            "index": i,
            "title": h.get("title") or f"片段{i}",
            "summary": h.get("summary") or "",
            "reason": h.get("reason") or "",
            "score": h.get("score"),
            "quote": h.get("quote") or "",
            "tags": h.get("tags") or [],
            "start": round(start, 3),
            "end": round(end, 3),
            "duration": duration,
            "removed_sec": round(sum(b - a for a, b in windows) - duration, 3),
            "spans": [[round(a, 3), round(b, 3)] for a, b in windows],
            "spans_count": len(windows),
            "segments": [[round(a, 3), round(b, 3)] for a, b in segments],
            "file": clip_name,
            "srt": srt_name,
            "cues": len(cues),
        }
        if dry_run:
            entry["status"] = "dry-run"
            manifest["clips"].append(entry)
            log(f"[plan] {clip_name}  {hhmmss(start)}-{hhmmss(end)} → {duration:.1f}s"
                f"（保留 {len(windows)} 段 / 拼接 {len(segments)} 段，剔除 {entry['removed_sec']:.1f}s，"
                f"{len(cues)} 条字幕）")
            continue
        if (len(segments) == 1 and len(windows) == 1
                and abs(segments[0][0] - start) < 1e-3 and abs(segments[0][1] - end) < 1e-3):
            cmd = _cut_single(video, start, end, out, ffmpeg, mode, srt_name, clip_name,
                              style, crf, preset)
        else:
            cmd = _cut_multi(video, segments, out, ffmpeg, mode, srt_name, clip_name,
                             style, crf, preset, has_audio)
        started = time.time()
        run(cmd, cwd=out)
        entry["status"] = "ok"
        entry["elapsed_sec"] = round(time.time() - started, 1)
        entry["size_bytes"] = (out / clip_name).stat().st_size
        manifest["clips"].append(entry)
        log(f"[cut] {clip_name}  {hhmmss(start)}-{hhmmss(end)} → {duration:.1f}s"
            f"（保留 {len(windows)} 段 / 拼接 {len(segments)} 段，剔除 {entry['removed_sec']:.1f}s）  "
            f"{entry['cues']} 条字幕  {entry.get('size_bytes', 0)/1_000_000:.1f}MB  {entry.get('elapsed_sec')}s")
    write_json(out / "clips_manifest.json", manifest)
    ok = [c for c in manifest["clips"] if c.get("status") == "ok"]
    empty = [c for c in ok if not c.get("size_bytes")]
    if empty:
        raise Fail(f"以下切片为空文件：{[c['file'] for c in empty]}")
    return manifest


# ---------------------------------------------------------------- page


PAGE_TEMPLATE = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · 高光片段</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#fff;color:#111;font:15px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif}}
header{{padding:28px 32px 10px;border-bottom:1px solid #eee}}h1{{margin:0 0 6px;font-size:22px}}
.meta{{color:#666;font-size:13px}}.wrap{{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(280px,.9fr);gap:24px;padding:24px 32px 48px}}
video{{width:100%;background:#000;border-radius:8px;display:block}}
.card{{border:1px solid #e8e8e8;border-radius:8px;padding:14px 16px;margin-bottom:12px}}
.card h2{{margin:0 0 6px;font-size:17px}}.card p{{margin:6px 0;color:#333}}
.badge{{display:inline-block;font-size:12px;color:#666;border:1px solid #ddd;border-radius:999px;padding:1px 8px;margin-right:6px}}
.list{{max-height:70vh;overflow:auto}}button.item{{display:block;width:100%;text-align:left;background:#fff;border:1px solid #e8e8e8;border-radius:8px;padding:10px 12px;margin-bottom:8px;cursor:pointer;font:inherit}}
button.item:hover{{border-color:#111}}button.item.active{{border-color:#111;box-shadow:0 0 0 1px #111 inset}}
.item b{{display:block;font-size:14px}}.item span{{color:#777;font-size:12px}}
footer{{padding:20px 32px;border-top:1px solid #eee;color:#888;font-size:12px}}
@media(max-width:900px){{.wrap{{grid-template-columns:1fr}}}}
</style></head><body>
<header><h1>{title}</h1><div class="meta">{summary}</div></header>
<div class="wrap">
  <div>
    <video id="player" controls preload="metadata" src="{first_src}"></video>
    <div class="card" id="detail"></div>
  </div>
  <div class="list">{buttons}</div>
</div>
<footer>由 bailian-video-highlight 生成 · 源视频：{source} · 共 {count} 个片段</footer>
<script>
const clips = {data};
const player = document.getElementById('player');
const detail = document.getElementById('detail');
function show(i){{
  const c = clips[i];
  player.src = c.src; player.play().catch(()=>{{}});
  detail.innerHTML = '<h2>'+escapeHtml(c.title)+'</h2>'+
    '<p>'+escapeHtml(c.summary||'')+'</p>'+
    '<p class="meta">'+(c.reason?('为什么值得看：'+escapeHtml(c.reason)):'')+'</p>'+
    c.quote?('<p>「'+escapeHtml(c.quote)+'」</p>'):'')+
    '<p>'+c.tags.map(t=>'<span class="badge">'+escapeHtml(t)+'</span>').join('')+
    '<span class="badge">'+c.range+'</span>'+(c.score!=null?'<span class="badge">score '+c.score+'</span>':'')+'</p>';
  document.querySelectorAll('button.item').forEach((b,bi)=>b.classList.toggle('active',bi===i));
}}
function escapeHtml(s){{return String(s||'').replace(/[&<>"']/g,m=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}})[m]);}}
show(0);
</script></body></html>
"""


def build_page(plan_path: str, clips_dir: str, out_html: str, source_video: str | None = None) -> str:
    plan = read_json(plan_path)
    manifest_path = Path(clips_dir) / "clips_manifest.json"
    clips = read_json(manifest_path)["clips"] if manifest_path.exists() else []
    out_path = Path(out_html)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rel = Path(os.path.relpath(Path(clips_dir), out_path.parent)).as_posix()
    data = []
    for c in clips:
        data.append(
            {
                "title": c["title"],
                "summary": c.get("summary", ""),
                "reason": c.get("reason", ""),
                "quote": c.get("quote", ""),
                "tags": c.get("tags") or [],
                "score": c.get("score"),
                "range": f"{hhmmss(c['start'])}–{hhmmss(c['end'])}",
                "src": f"{rel}/{c['file']}",
            }
        )
    buttons = "\n".join(
        f'<button class="item" onclick="show({i})"><b>{i+1}. {c["title"]}</b>'
        f'<span>{c["range"]} · {c.get("summary","")[:40]}</span></button>'
        for i, c in enumerate(data)
    )
    html = PAGE_TEMPLATE.format(
        title=plan.get("source_title") or "长视频高光",
        summary=plan.get("summary") or "",
        source=Path(source_video).name if source_video else "（未提供源视频）",
        count=len(data),
        buttons=buttons or "<p>没有片段</p>",
        first_src=data[0]["src"] if data else "",
        data=json.dumps(data, ensure_ascii=False),
    )
    write_text(out_path, html)
    return str(out_path)


# ---------------------------------------------------------------- init / doctor


PLAN_SKELETON = {
    "scenario": "highlight",
    "source_title": "",
    "summary": "",
    "segments": [],
    "highlights": [
        {
            "start": "00:00:00",
            "end": "00:00:30",
            "title": "",
            "summary": "",
            "reason": "",
            "score": 0,
            "tags": [],
            "quote": "",
            "takeaways": [],
            "cuts": [],
            "drop_sentences": [],
        }
    ],
}

PROMPT_TEMPLATE = """你要为一段 {duration_hint} 的视频挑选高光片段。

输入：
1. 完整字幕稿（含句子 id、开始/结束秒、文本）：{transcript}
2. 时间戳内容索引（粗读用）：{index}
3. 视频元数据：{metadata}
{extra}

任务：选出 {target} 个高光片段，写进 clip_plan.json。

硬约束：
- 每个片段 {min_len}-{max_len} 秒，首尾各留 1-3 秒上下文，让人听得到完整一句话。
- start/end 必须取字幕句子的边界（避免切在字中间），用秒或 HH:MM:SS。
- 片段之间不要重叠（除非用户明确要蒙太奇）。
- title 要能独立成标题党不过分、信息明确；reason 说明为什么值得看。
- 只输出严格 JSON，不要 markdown 代码块。

“能直接拿去发”的标准（比时长更重要）：
- 首句能独立起头：不要选以「然后/那/所以/其实/呢/对…」开头的句子作 start，往前补一句铺垫。
- 尾句能收住：不要停在「以及/然后/或者/的/给…」上，往后接一句收口。
- 一个片段 = 一个完整的小闭环：提出问题→展开→给出结论/demo 结果，至少 3 句。
- 等待、空跑、看进度、扫码进群、双十一促销这类句子不进片段；确实需要保留前后文时，把它们写进 `drop_sentences`，长停顿写进 `cuts`。
- 宁可少选几段，也不要交一堆“半段话 + 一堆空等”的废片。

先分「单元」再定时间轴（最重要）：
- 一个 highlight = 一条能独立发布的片子（一个完整案例 / 一个完整论点 / 一次完整演示）。
- 同一案例在录播里散落几处（先讲需求、几十分钟后看结果）时，用 spans 把它们拼成一条：
  {{"title": "…", "spans": [[起1,止1],[起2,止2]], "start": 起1, "end": 止2}}
- 一个案例只出一条 highlight。拆成多条 = 观众点开任一条都缺前因或缺结果，这是错的。
- 源片跨度可以很长，成片建议 ≤ 5 分钟；超过就拆成两条各自完整的片子。

选片标准（scenario=highlight）：
- 90-100：完整 demo、结论性判断、强反差点、金句、现场反应
- 75-89：清晰的解释、具体例子、可复用的方法
- 60-74：给邻近片段做铺垫的上下文（一般不进 highlights，放 segments）
- <60：跳过

输出格式见 references/clip-plan-schema.md。
"""


def cmd_init(args) -> None:
    out = Path(args.output)
    for sub in ("", "frames", "clips", "prompts"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    plan = json.loads(json.dumps(PLAN_SKELETON))
    plan["scenario"] = args.scenario
    write_json(out / "clip_plan.json", plan)
    write_text(
        out / "prompts" / "select-highlights.md",
        PROMPT_TEMPLATE.format(
            duration_hint="{duration_hint}",
            transcript="transcript.json",
            index="content_index.md",
            metadata="metadata.json",
            extra="",
            target="{target}",
            min_len=20,
            max_len=120,
        ),
    )
    write_text(
        out / "replacements.json",
        json.dumps({"放ASR": "Fun-ASR", "阿 sir": "ASR"}, ensure_ascii=False, indent=2) + "\n",
    )
    write_json(out / "corrections.model.json", {"corrections": []})
    write_text(
        out / "README.md",
        "# 工作目录\n\n"
        "| 文件 | 作用 |\n|---|---|\n"
        "| `metadata.json` | probe 输出（时长/分辨率/音轨） |\n"
        "| `audio.mp3` | 抽出的 16kHz 单声道音频 |\n"
        "| `asr.raw.json` | 百炼 ASR 原始结果 |\n"
        "| `transcript.json` | 修正后的字幕稿（切片就靠它） |\n"
        "| `corrections.md` | 修正报告 + 待确认清单 |\n"
        "| `corrections.model.json` | 模型/人工修正结果（回填用） |\n"
        "| `replacements.json` | 错词替换词表 |\n"
        "| `content_index.md` | 带时间戳的内容索引（选片时读这个） |\n"
        "| `clip_plan.json` | 选片计划（唯一事实源，含 spans / cuts / drop_sentences） |\n"
        "| `clip_review.md` | 片段体检报告（review-clip 生成） |\n"
        "| `clips/` | 成品切片 + srt + clips_manifest.json |\n"
        "| `site/index.html` | 回顾页 |\n",
    )
    log(f"已初始化工作目录：{out.resolve()}")


def cmd_doctor(args) -> None:
    ok = True
    try:
        ffmpeg = find_ffmpeg(args.ffmpeg)
        log(f"[ok] ffmpeg  {ffmpeg}")
        log(f"     {ffmpeg_version(ffmpeg)}")
        for flt in ("subtitles", "drawtext", "ass"):
            log(f"     [{ 'ok' if has_filter(ffmpeg, flt) else '--'}] filter: {flt}")
    except Fail as exc:
        ok = False
        log(f"[!!] {exc}")
    ffprobe = find_ffprobe(args.ffprobe)
    log(f"[{'ok' if ffprobe else '--'}] ffprobe {ffprobe or '（缺失，probe 会退回 ffmpeg -i 解析）'}")
    bl = args.bl
    if shutil.which(bl):
        proc = subprocess.run(bl_argv(bl, "--version"), capture_output=True, text=True, encoding="utf-8", errors="replace")
        log(f"[ok] bl {proc.stdout.strip() or proc.stderr.strip()}")
        proc = subprocess.run(bl_argv(bl, "auth", "status"), capture_output=True, text=True, encoding="utf-8", errors="replace")
        text = (proc.stdout or "") + (proc.stderr or "")
        log("[ok] bl auth status:\n" + "\n".join("     " + ln for ln in text.strip().splitlines()[:8]))
        if "not configured" in text and "API key" in text:
            pass
    else:
        ok = False
        log(f"[!!] 找不到 {bl}。请检查 CLI 路径。若未安装，请按 https://bailian.aliyun.com/cli/install.md 安装百炼 CLI，再运行 `bl --version` 验证。")
    log("依赖检查完成" if ok else "依赖不完整，先补齐再跑流水线")


# ---------------------------------------------------------------- commands


def cmd_probe(args) -> None:
    ffmpeg = find_ffmpeg(args.ffmpeg)
    ffprobe = find_ffprobe(args.ffprobe)
    info = probe_media(args.video, ffmpeg, ffprobe)
    write_json(args.output, info)
    log(f"时长 {info['duration_human']}（{info['duration']:.1f}s） via {info['probed_with']}")
    for st in info.get("streams", []):
        if st["type"] == "video":
            log(f"  视频 {st.get('width')}x{st.get('height')} {st.get('codec')} {st.get('fps') or ''}")
        else:
            log(f"  音频 {st.get('codec')} {st.get('sample_rate') or ''}Hz {st.get('channels') or ''}")
    if not info["has_audio"]:
        log("  ⚠️ 没有音轨，ASR 无从下手")
    log(f"→ {args.output}")


def cmd_extract_audio(args) -> None:
    ffmpeg = find_ffmpeg(args.ffmpeg)
    info = extract_audio(args.video, args.output, ffmpeg, args.format, args.sample_rate)
    log(f"→ {info['audio']}  {info['size_bytes']/1_000_000:.1f}MB  {info['sample_rate']}Hz {info['format']}")


def cmd_frames(args) -> None:
    ffmpeg = find_ffmpeg(args.ffmpeg)
    frames = sample_frames(args.video, args.output_dir, ffmpeg, args.interval, args.width, args.max_frames)
    log(f"→ {len(frames)} 帧 @ {args.output_dir}（每 {args.interval}s 一帧）")


def resolve_vocabulary_id(args) -> str | None:
    vid = getattr(args, "vocabulary_id", None)
    if getattr(args, "vocab_file", None) and Path(args.vocab_file).exists():
        data = read_json(args.vocab_file)
        got = data.get("vocabulary_id") if isinstance(data, dict) else None
        if got:
            logged = data.get("model")
            if logged and args.model and logged != args.model:
                raise Fail(f"热词表 model={logged} 与 --model={args.model} 不一致，"
                           f"bl 会静默忽略这张表，重跑 vocabulary 或改 --model")
            vid = got
    return vid


def warn_context_limits(args) -> None:
    model = (getattr(args, "model", None) or "").lower()
    if getattr(args, "context", None) and model == "fun-asr":
        log("[!] --context 只对 Qwen-Audio-3.0-ASR-Flash / Fun-ASR-Flash 生效；"
            "fun-asr 要用热词表：`vocabulary` 命令建表 + --vocab-file/--vocabulary-id")


def cmd_asr(args) -> None:
    audio = args.audio
    if not Path(audio).exists():
        raise Fail(f"音频不存在：{audio}")
    raw_out = args.raw or str(Path(args.out).with_name("asr.raw.json"))
    warn_context_limits(args)
    vocabulary_id = resolve_vocabulary_id(args)
    call_bl_asr(audio, raw_out, args.model, args.language, args.vocabulary, args.context,
                vocabulary_id, args.diarization, args.speaker_count, args.bl)
    duration = args.duration
    if duration is None:
        ffmpeg = find_ffmpeg(args.ffmpeg)
        duration = probe_media(audio, ffmpeg, None)["duration"]
    asr = normalize_asr(raw_out, audio, float(duration), args.model)
    write_json(args.out, asr)
    log(f"→ {args.out}  句子 {asr['sentence_count']} 条，覆盖 {hhmmss(asr['sentences'][0]['start'])}–{hhmmss(asr['sentences'][-1]['end'])}")
    log(f"原始结果留档：{raw_out}")


def cmd_fix(args) -> None:
    asr = read_json(args.asr)
    replacements = load_replacements(args.replacements)
    model_fix = load_model_corrections(args.apply)
    transcript, report = fix_transcript(asr, replacements, args.drop_fillers, model_fix, args.min_confidence,
                                       term_set(replacements, args.terms))
    write_json(args.out, transcript)
    render_correction_report(transcript, report, args.report, str(Path(args.out).parent))
    log(f"→ {args.out}  修改 {transcript['stats']['changed']} 句（模型 {transcript['stats']['model_fixed']}），待确认 {transcript['stats']['suspicious']} 句")
    log(f"→ {args.report}")
    if transcript["stats"]["suspicious"]:
        log("下一步：看 corrections.md 的「待人工/模型确认」，把结论写进 corrections.model.json 再跑一次 --apply")


def cmd_split_audio(args) -> None:
    """把长音频切成固定长度的段，便于分批 ASR。"""
    ffmpeg = find_ffmpeg(args.ffmpeg)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob(f"part-*.{args.format}"):
        old.unlink()
    run(
        [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", args.audio,
            "-f", "segment", "-segment_time", str(args.segment_seconds), "-c", "copy",
            str(out / f"part-%03d.{args.format}"),
        ]
    )
    parts = sorted(out.glob(f"part-*.{args.format}"))
    manifest, cursor = [], 0.0
    for part in parts:
        dur = probe_media(str(part), ffmpeg, None)["duration"]
        manifest.append({"file": part.name, "offset": round(cursor, 3), "duration": round(dur, 3)})
        cursor += dur
    write_json(out / "parts.json", {"segments": manifest, "total_duration": round(cursor, 3)})
    log(f"→ {len(parts)} 段（每段 ≤{args.segment_seconds}s），清单 {out/'parts.json'}")


def cmd_asr_batch(args) -> None:
    """分段转写，按累计偏移拼回完整时间轴。长视频（>1h）建议走这个。"""
    ffmpeg = find_ffmpeg(args.ffmpeg)
    audio_dir = Path(args.audio_dir)
    parts_path = audio_dir / "parts.json"
    if parts_path.exists():
        parts = read_json(parts_path)["segments"]
    else:
        files = sorted(audio_dir.glob(f"part-*.{args.format}"))
        if not files:
            raise Fail(f"{audio_dir} 下没有 part-*.{args.format}，先跑 split-audio")
        parts, cursor = [], 0.0
        for part in files:
            dur = probe_media(str(part), ffmpeg, None)["duration"]
            parts.append({"file": part.name, "offset": round(cursor, 3), "duration": round(dur, 3)})
            cursor += dur
        write_json(parts_path, {"segments": parts, "total_duration": round(cursor, 3)})
    merged: list[dict] = []
    total = 0.0
    for i, part in enumerate(parts, 1):
        audio = audio_dir / part["file"]
        raw = audio_dir / f"asr.part{i:03d}.json"
        log(f"[{i}/{len(parts)}] {part['file']}  offset {hhmmss(part['offset'])}")
        call_bl_asr(str(audio), str(raw), args.model, args.language, args.vocabulary, args.context,
                    args.vocabulary_id, args.diarization, args.speaker_count, args.bl)
        piece = normalize_asr(str(raw), str(audio), part["duration"], args.model, offset=part["offset"])
        for sent in piece["sentences"]:
            sent["id"] = len(merged) + 1
            merged.append(sent)
        total = max(total, part["offset"] + part["duration"])
    # 段边界被硬切开的一句话，拼回去（前句没有句末标点且后句紧接）
    joined: list[dict] = []
    for sent in merged:
        if joined:
            prev = joined[-1]
            broken = not re.search(r"[。！？!?…”\"]$", prev["text"].strip())
            if broken and sent["start"] - prev["end"] < 1.0:
                prev["text"] = prev["text"].rstrip() + sent["text"].lstrip()
                prev["end"] = sent["end"]
                continue
        joined.append(sent)
    for i, sent in enumerate(joined, 1):
        sent["id"] = i
    merged = joined
    out = {"source_audio": str(audio_dir.resolve()), "duration": round(total, 3),
           "model": args.model or "profile-default", "language": args.language,
           "text": "".join(s["text"] for s in merged), "sentences": merged, "sentence_count": len(merged)}
    write_json(args.out, out)
    log(f"→ {args.out}  句子 {len(merged)} 条，总时长 {hhmmss(total)}")


def cmd_index(args) -> None:
    transcript = read_json(args.transcript)
    build_index(transcript, args.output, args.group)
    log(f"→ {args.output}")


def cmd_validate(args) -> None:
    duration = args.duration
    if duration is None and args.metadata and Path(args.metadata).exists():
        duration = read_json(args.metadata).get("duration")
    result = validate_plan(args.plan, duration, args.min_len, args.max_len)
    transcript = read_json(args.transcript) if getattr(args, "transcript", None) else None
    if transcript:
        result = validate_completeness(result, read_json(args.plan), transcript, args.trim_silence)
    for problem in result["problems"]:
        log(f"[✗] {problem}")
    for warning in result["warnings"]:
        log(f"[!] {warning}")
    if result["clips"]:
        log("片段：")
        for clip in result["clips"]:
            extra = ""
            if transcript:
                wins = [tuple(x) for x in (clip.get("spans") or [[clip["start"], clip["end"]]])]
                segs = build_segments(clip["start"], clip["end"], transcript, args.trim_silence,
                                      args.hold, clip.get("drop_sentences") or [], clip.get("cuts") or [],
                                      spans=wins)
                kept = sum(b - a for a, b in segs)
                extra = f" → 剔除停顿/废话后 {kept:.1f}s（{len(segs)} 段）"
            span_note = f" [跨度 {hhmmss(clip['start'])}–{hhmmss(clip['end'])}]" if len(clip.get("spans") or []) > 1 else ""
            log(f"  #{clip['index']} {hhmmss(clip['start'])}–{hhmmss(clip['end'])}"
                f" ({clip['end']-clip['start']:.1f}s){span_note}{extra} {clip['title']}")
    log("校验通过" if result["ok"] else f"校验失败：{len(result['problems'])} 个问题")
    if not result["ok"]:
        raise SystemExit(1)


def cmd_outline(args) -> None:
    transcript = read_json(args.transcript)
    blocks = detect_blocks(transcript, args.block_gap, args.min_block)
    out_md = args.output or str(Path(args.transcript).with_name("outline.md"))
    out_json = args.structure or str(Path(args.transcript).with_name("structure.json"))
    if getattr(args, "vision", False):
        if not args.video:
            raise Fail("--vision 需要 --video（源片路径）")
        ffmpeg = find_ffmpeg(args.ffmpeg)
        points = outline_asset_points(blocks, transcript)
        if not points:
            log("[vision] 没有带资产的块，跳过")
        else:
            frames = describe_points(args.video, points, Path(out_json).parent / "vision_outline",
                                     ffmpeg, args.bl, args.vision_model)
            for item in frames:
                m = re.match(r"b(\d+)-", item["label"])
                if m:
                    for b in blocks:
                        if int(b["id"]) == int(m.group(1)):
                            b["screen"] = item["description"]
    render_outline(blocks, transcript, out_md, out_json)
    for b in blocks:
        log(f"#{b['id']:02d} {hhmmss(b['start'])}–{hhmmss(b['end'])} ({b['end']-b['start']:.0f}s) "
            f"[{b['kind']}] 资产{len(b['asset_ids'])} 引用{len(b['ref_ids'])} | {b['first'][:34]}")
    log(f"→ {out_md}")
    log(f"→ {out_json}")
    log("下一步：给每块写 topic、标注依赖关系，再按「一个案例一条片子」合并 spans")


VOCAB_NAME_HINT = "热词表（高光剪辑流水线用）"


def extract_terms(text: str, min_freq: int = 1) -> list[str]:
    """从一段文本里粗提专有名词候选：英文词/缩写 + 中文 2-6 字的重复片段。"""
    found: list[str] = []
    for m in re.finditer(r"[A-Za-z][A-Za-z0-9%:.+\-_]{1,24}", text or ""):
        tok = m.group(0)
        if len(tok) >= 2:
            found.append(tok)
    for run in re.findall(r"[\u4e00-\u9fff]{2,}", text or ""):
        for n in (4, 3, 2):
            for i in range(len(run) - n + 1):
                found.append(run[i:i + n])
    counter: dict[str, int] = {}
    for tok in found:
        counter[tok] = counter.get(tok, 0) + 1
    keep = [w for w, c in counter.items() if c >= min_freq and not re.fullmatch(r"[的了是在我们你们他们和跟与及或就都也还很更最]", w)]
    return sorted(set(keep), key=lambda w: (-counter[w], -len(w)))


def build_vocab_words(args) -> dict[str, int]:
    words: dict[str, int] = {}
    terms: list[str] = []
    if args.terms:
        terms += [t.strip() for t in re.split(r"[,，\n]", args.terms) if t.strip()]
    if args.terms_file and Path(args.terms_file).exists():
        raw = Path(args.terms_file).read_text(encoding="utf-8")
        terms += [t.strip() for t in re.split(r"[,，\n]", raw) if t.strip()]
    if args.replacements and Path(args.replacements).exists():
        data = read_json(args.replacements)
        if isinstance(data, dict):
            terms += [str(v) for v in data.values()]
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, dict) and item.get("to"):
                    terms.append(str(item["to"]))
                elif isinstance(item, (list, tuple)) and len(item) == 2:
                    terms.append(str(item[1]))
    if args.from_transcript and Path(args.from_transcript).exists():
        tr = read_json(args.from_transcript)
        text = "".join(str(x.get("text") or "") for x in tr.get("sentences") or [])
        terms += extract_terms(text, args.min_freq)[: args.max_terms]
    weight = int(args.weight)
    for term in terms:
        term = term.strip()
        if not term or len(term) > 30:
            continue
        words[term] = max(1, min(5, weight))
    return words


def cmd_vocabulary(args) -> None:
    if args.list:
        data = run_bl(args.bl, ["speech", "vocabulary", "list", "--output", "json"])
        log(json.dumps(data, ensure_ascii=False, indent=2)[:4000])
        return
    model = args.model
    prefix = (args.prefix or "hl" + time.strftime("%m%d%H%M"))[:10].lower()
    prefix = re.sub(r"[^0-9a-z]", "", prefix) or "hlvocab"
    words = build_vocab_words(args)
    if not words:
        raise Fail("没有热词：给 --terms / --terms-file / --replacements / --from-transcript 之一")
    out_json = args.output or (str(Path(args.from_transcript).with_name("vocabulary.json"))
                               if args.from_transcript else "vocabulary.json")
    words_file = Path(out_json).with_name("vocabulary.words.json")
    write_json(words_file, words)
    log(f"[vocab] {len(words)} 个热词 → {words_file}")
    data = run_bl(args.bl, ["speech", "vocabulary", "create",
                            "--model", model, "--prefix", prefix,
                            "--words-file", str(words_file),
                            "--lang", args.lang, "--output", "json"])
    vid = bl_id(data)
    payload = {"model": model, "prefix": prefix, "vocabulary_id": vid,
               "words": words, "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
               "raw": data if not vid else None}
    write_json(out_json, payload)
    if not vid:
        log(json.dumps(data, ensure_ascii=False, indent=2)[:2000])
        raise Fail(f"没从返回里解析出 vocabulary_id，原始返回见 {out_json}")
    log(f"[vocab] vocabulary_id = {vid}（model={model}）")
    log(f"→ {out_json}")
    log(f"下一步：asr 时加 --vocabulary-id {vid}（model 必须一模一样，否则静默失效）")


# ================================================================ 3) 画面理解
def grab_frame(video: str, ts: float, out_path: Path, ffmpeg: str, width: int = 1280) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{max(0.0, ts):.3f}",
         "-i", str(Path(video).resolve()), "-frames:v", "1",
         "-vf", f"scale={width}:-2", str(out_path)])
    if not out_path.exists():
        raise Fail(f"抽帧失败：{out_path}")
    return out_path


def describe_frame(image: Path, bl: str, model: str | None, prompt: str) -> str:
    args = ["vision", "describe", "--image", str(image), "--prompt", prompt, "--output", "json"]
    if model:
        args += ["--model", model]
    return bl_text(run_bl(bl, args, timeout=180))


def describe_points(video: str, points: list[tuple[str, float]], out_dir: Path, ffmpeg: str,
                    bl: str, model: str | None = None, prompt: str | None = None) -> list[dict]:
    """points: [(label, 源片秒)]，逐点抽帧 + bl vision describe。"""
    prompt = prompt or BL_VISION_PROMPT
    results = []
    for label, ts in points:
        safe = re.sub(r"[^0-9A-Za-z_.-]", "_", label)[:40] or "frame"
        image = grab_frame(video, ts, out_dir / f"{safe}_{ts:.1f}s.jpg", ffmpeg)
        try:
            text = describe_frame(image, bl, model, prompt)
        except Fail as exc:
            text = f"(视觉调用失败) {exc}"
        log(f"[vision] {hhmmss(ts)} {label} → {text[:60]}")
        results.append({"label": label, "time": round(ts, 2), "image": str(image), "description": text})
    return results


def clip_probe_points(plan: dict, transcript: dict, trim_silence: float = 1.5) -> list[tuple[str, float]]:
    """给每个片段挑几个「最该看一眼」的时间点：片头、片尾、每个保留段的接头。"""
    points: list[tuple[str, float]] = []
    for i, h in enumerate(plan.get("highlights") or [], 1):
        wins = plan_windows(h)
        segs = build_segments(min(w[0] for w in wins), max(w[1] for w in wins), transcript,
                              trim_silence, 0.3, h.get("drop_sentences") or [], h.get("cuts") or [],
                              spans=wins)
        if not segs:
            continue
        title = str(h.get("title") or f"clip{i}")[:12]
        points.append((f"c{i}-head-{title}", segs[0][0] + 0.3))
        for j, (a, _b) in enumerate(segs[1:], 2):
            points.append((f"c{i}-seam{j}-{title}", a + 0.3))
        points.append((f"c{i}-tail-{title}", max(segs[-1][0], segs[-1][1] - 0.5)))
    return points


def outline_asset_points(blocks: list[dict], transcript: dict) -> list[tuple[str, float]]:
    """给 outline 里每个「有资产」的块挑一帧（块内第一句资产句的时间）。"""
    by_id = {int(x["id"]): x for x in transcript.get("sentences") or []}
    points: list[tuple[str, float]] = []
    for b in blocks:
        if not b.get("asset_ids"):
            continue
        sent = by_id.get(int(b["asset_ids"][0]))
        ts = float(sent["start"]) + 0.5 if sent else float(b["start"]) + 1.0
        points.append((f"b{b['id']:02d}-{b['kind']}", ts))
    return points


def cmd_vision(args) -> None:
    ffmpeg = find_ffmpeg(args.ffmpeg)
    out_dir = Path(args.output_dir or Path(args.video).with_name("vision_frames"))
    if args.times:
        points = [(f"t{t}", float(t)) for t in args.times.split(",") if t.strip()]
    elif args.plan:
        plan = read_json(args.plan)
        transcript = read_json(args.transcript) if args.transcript else None
        if not transcript:
            raise Fail("--plan 模式需要 --transcript（用来算片头/片尾/接头）")
        points = clip_probe_points(plan, transcript, args.trim_silence)
    else:
        raise Fail("给 --times 12.3,45 或 --plan clip_plan.json --transcript transcript.json")
    results = describe_points(args.video, points, out_dir, ffmpeg, args.bl, args.model, args.prompt)
    out_json = Path(args.output or out_dir.with_suffix(".json"))
    write_json(out_json, {"prompt": args.prompt or BL_VISION_PROMPT, "frames": results})
    lines = [f"# 画面记录（{len(results)} 帧）", ""]
    for item in results:
        lines.append(f"- **{hhmmss(item['time'])}** {item['label']}：{item['description']}")
    write_text(out_dir.with_suffix(".md"), "\n".join(lines) + "\n")
    log(f"→ {out_json}")
    log(f"→ {out_dir.with_suffix('.md')}")


def cmd_review(args) -> None:
    plan = read_json(args.plan)
    transcript = read_json(args.transcript)
    reports = review_clip(plan, transcript, args.trim_silence, args.hold)
    if getattr(args, "vision", False):
        if not args.video:
            raise Fail("--vision 需要 --video（源片路径）")
        ffmpeg = find_ffmpeg(args.ffmpeg)
        points = clip_probe_points(plan, transcript, args.trim_silence)
        frames = describe_points(args.video, points, Path(args.output).parent / "vision_clips",
                                 ffmpeg, args.bl, args.vision_model)
        for item in frames:
            m = re.match(r"c(\d+)-", item["label"])
            if not m:
                continue
            idx = int(m.group(1))
            for r in reports:
                if r["index"] == idx:
                    r.setdefault("frames", []).append(item)
    render_review(reports, args.output, args.trim_silence)
    for r in reports:
        spans = r.get("spans") or []
        extra = f"  [{len(spans)} 段拼接]" if len(spans) > 1 else ""
        log(f"[#{r['index']}] {r['title']}{extra}")
        if r["start_fix"] is not None:
            log(f"      start → {hhmmss(r['start_fix'])}  {r['start_note']}")
        if r["end_fix"] is not None:
            log(f"      end   → {hhmmss(r['end_fix'])}  {r['end_note']}")
        if r["cuts"]:
            log(f"      cuts  {len(r['cuts'])} 处  剔除 {r['removed_sec']:.1f}s  剩 {r['kept_sec']:.1f}s")
            for (a, b), note in zip(r["cuts"], r["cut_notes"]):
                log(f"        {hhmmss(a)}–{hhmmss(b)}  {note}")
        if r["drop_sentences"]:
            log(f"      drop_sentences: {r['drop_sentences']}")
        for note in r.get("span_notes") or []:
            log(f"      · {note}")
        for ref in r.get("external_refs") or []:
            log(f"      [!] 引用片段外内容 {hhmmss(ref['start'])}：「{ref['text'][:22]}」")
        if r["kept_sec"] < 15:
            log("      [!] 剔除后不足 15 秒，不能独立成片")
    log(f"→ {args.output}")
    if args.write:
        apply_review(plan, reports)
        write_json(args.plan, plan)
        log("已回填 clip_plan.json（start/end/cuts/drop_sentences）")
    else:
        log("未写入 plan；确认后加 --write 回填")


def cmd_cut(args) -> None:
    ffmpeg = find_ffmpeg(args.ffmpeg)
    style = {
        "FontName": args.font,
        "FontSize": args.font_size,
        "PrimaryColour": "&H00FFFFFF",
        "OutlineColour": "&H00000000",
        "BackColour": "&H80000000",
        "BorderStyle": 1,
        "Outline": 1.4,
        "Shadow": 0,
        "Alignment": 2,
        "MarginV": args.margin_v,
    }
    if args.no_style:
        style = {}
    manifest = cut_clips(args.video, args.plan, args.transcript, args.output_dir, ffmpeg,
                         args.sub_mode, args.max_chars, args.crf, args.preset, style, args.dry_run,
                         args.trim_silence, args.hold, not args.no_audio,
                         auto_sub_mode=getattr(args, "auto_sub_mode", False), bl=args.bl,
                         vision_model=getattr(args, "vision_model", None))
    ok = [c for c in manifest["clips"] if c.get("status") == "ok"]
    total = sum(c.get("size_bytes", 0) for c in ok)
    log(f"→ {len(ok)} 个切片，共 {total/1_000_000:.1f}MB，清单：{Path(args.output_dir)/'clips_manifest.json'}")


def cmd_page(args) -> None:
    path = build_page(args.plan, args.clips_dir, args.output, args.source_video)
    log(f"→ {path}")


def cmd_all(args) -> None:
    """一条龙：probe → audio → asr → fix → index（不选片，选片需要模型参与）。"""
    out = Path(args.workdir)
    out.mkdir(parents=True, exist_ok=True)
    ffmpeg = find_ffmpeg(args.ffmpeg)
    info = probe_media(args.video, ffmpeg, find_ffprobe(args.ffprobe))
    write_json(out / "metadata.json", info)
    log(f"[1/4] probe {info['duration_human']} via {info['probed_with']}")
    if not info["has_audio"]:
        raise Fail("没有音轨，无法 ASR")
    extract_audio(args.video, str(out / f"audio.{args.audio_format}"), ffmpeg, args.audio_format)
    log(f"[2/4] 抽音频 audio.{args.audio_format}")
    warn_context_limits(args)
    call_bl_asr(str(out / f"audio.{args.audio_format}"), str(out / "asr.raw.json"), args.model, args.language,
                args.vocabulary, args.context, resolve_vocabulary_id(args), False, None, args.bl)
    asr = normalize_asr(str(out / "asr.raw.json"), str(out / f"audio.{args.audio_format}"), info["duration"], args.model)
    write_json(out / "asr.json", asr)
    log(f"[3/4] ASR {asr['sentence_count']} 句")
    replacements = load_replacements(args.replacements if args.replacements else str(out / "replacements.json"))
    transcript, report = fix_transcript(asr, replacements, args.drop_fillers, {}, args.min_confidence,
                                       term_set(replacements, args.terms))
    write_json(out / "transcript.json", transcript)
    render_correction_report(transcript, report, str(out / "corrections.md"), str(out))
    build_index(transcript, str(out / "content_index.md"))
    log(f"[4/4] 修正 {transcript['stats']['changed']} 句，待确认 {transcript['stats']['suspicious']} 句")
    log("")
    log("接下来（需要模型判断，见 SKILL.md 第 4-6 步）：")
    log("  1) 读 content_index.md + transcript.json，写 corrections.model.json 并 fix-transcript --apply")
    log("  2) 按 prompts/select-highlights.md 选片，写 clip_plan.json（要能独立成片）")
    log("  3) review-clip --write 剔除停顶/废话句 → validate-plan --transcript → cut → page")


# ---------------------------------------------------------------- cli


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="highlight_clip.py", description="长视频高光切片（百炼 ASR + ffmpeg 烧字幕）")
    p.add_argument("--ffmpeg", default=None, help="ffmpeg 可执行文件路径")
    p.add_argument("--ffprobe", default=None, help="ffprobe 可执行文件路径（可选）")
    p.add_argument("--bl", default="bl", help="百炼 CLI 命令名，默认 bl")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("doctor", help="检查 ffmpeg / ffprobe / bl / 鉴权")
    sp.set_defaults(func=cmd_doctor)

    sp = sub.add_parser("init", help="初始化工作目录")
    sp.add_argument("--output", required=True)
    sp.add_argument("--scenario", default="highlight", choices=["highlight", "meeting", "course", "live", "report"])
    sp.set_defaults(func=cmd_init)

    sp = sub.add_parser("probe", help="读取视频元数据（不需要 ffprobe）")
    sp.add_argument("video")
    sp.add_argument("--output", required=True)
    sp.set_defaults(func=cmd_probe)

    sp = sub.add_parser("extract-audio", help="抽 16kHz 单声道音频给 ASR")
    sp.add_argument("video")
    sp.add_argument("--output", required=True)
    sp.add_argument("--format", default="mp3", choices=["mp3", "wav"])
    sp.add_argument("--sample-rate", type=int, default=16000)
    sp.set_defaults(func=cmd_extract_audio)

    sp = sub.add_parser("frames", help="周期性抽帧，供视觉粗看")
    sp.add_argument("video")
    sp.add_argument("--output-dir", required=True)
    sp.add_argument("--interval", type=float, default=30)
    sp.add_argument("--width", type=int, default=640)
    sp.add_argument("--max-frames", type=int, default=400)
    sp.set_defaults(func=cmd_frames)

    sp = sub.add_parser("asr", help="调 bl speech recognize 转写并规整成 transcript")
    sp.add_argument("--audio", required=True)
    sp.add_argument("--out", required=True)
    sp.add_argument("--raw", default=None)
    sp.add_argument("--duration", type=float, default=None, help="音频/视频总时长（秒），用于毫秒/秒判定")
    sp.add_argument("--model", default="fun-asr")
    sp.add_argument("--language", default="zh")
    sp.add_argument("--vocabulary", default=None, help='即时热词 JSON，如 {"百炼":4}（Qwen-Audio-ASR-Flash 系列）')
    sp.add_argument("--context", default=None, help="上下文热词串（Fun-ASR-Flash / Qwen-Audio-ASR-Flash）")
    sp.add_argument("--vocabulary-id", default=None)
    sp.add_argument("--vocab-file", default=None,
                    help="vocabulary 命令产出的 vocabulary.json（自动取 vocabulary_id）")
    sp.add_argument("--diarization", action="store_true")
    sp.add_argument("--speaker-count", type=int, default=None)
    sp.set_defaults(func=cmd_asr)

    sp = sub.add_parser("fix-transcript", help="口误/错词修正 + 生成修正报告")
    sp.add_argument("--asr", required=True)
    sp.add_argument("--out", required=True)
    sp.add_argument("--report", default=None)
    sp.add_argument("--replacements", default=None, help="错词→正确词 JSON")
    sp.add_argument("--apply", default=None, help="模型修正结果 JSON（sentence_id→text）")
    sp.add_argument("--drop-fillers", action="store_true", help="删除 嗯/那个/就是说 等口水词")
    sp.add_argument("--min-confidence", type=float, default=0.6)
    sp.add_argument("--terms", default=None, help="认可的专有名词（逗号分隔），避免误报中英混排")
    sp.set_defaults(func=cmd_fix)

    sp = sub.add_parser("index", help="生成带时间戳的内容索引")
    sp.add_argument("--transcript", required=True)
    sp.add_argument("--output", required=True)
    sp.add_argument("--group", type=int, default=120)
    sp.set_defaults(func=cmd_index)

    sp = sub.add_parser("split-audio", help="长音频切段（便于分批 ASR）")
    sp.add_argument("--audio", required=True)
    sp.add_argument("--output-dir", required=True)
    sp.add_argument("--segment-seconds", type=int, default=1800)
    sp.add_argument("--format", default="mp3", choices=["mp3", "wav"])
    sp.set_defaults(func=cmd_split_audio)

    sp = sub.add_parser("asr-batch", help="分段转写并按偏移拼回完整时间轴")
    sp.add_argument("--audio-dir", required=True)
    sp.add_argument("--out", required=True)
    sp.add_argument("--format", default="mp3", choices=["mp3", "wav"])
    sp.add_argument("--model", default="fun-asr")
    sp.add_argument("--language", default="zh")
    sp.add_argument("--vocabulary", default=None)
    sp.add_argument("--context", default=None)
    sp.add_argument("--vocabulary-id", default=None)
    sp.add_argument("--diarization", action="store_true")
    sp.add_argument("--speaker-count", type=int, default=None)
    sp.set_defaults(func=cmd_asr_batch)

    sp = sub.add_parser("validate-plan", help="校验 clip_plan.json（+ 片段自洽体检）")
    sp.add_argument("plan")
    sp.add_argument("--duration", type=float, default=None)
    sp.add_argument("--metadata", default=None)
    sp.add_argument("--transcript", default=None, help="给了就额外查：首尾整句、废话句、剔除后时长")
    sp.add_argument("--trim-silence", type=float, default=1.5, help="句间停顿超过这个秒数就切掉")
    sp.add_argument("--hold", type=float, default=0.3, help="切口保留的余量（秒）")
    sp.add_argument("--min-len", type=float, default=3.0)
    sp.add_argument("--max-len", type=float, default=300.0)
    sp.set_defaults(func=cmd_validate)

    sp = sub.add_parser("outline", help="全片结构分析：自动切块 + 资产/对外引用，输出 outline.md")
    sp.add_argument("--transcript", required=True)
    sp.add_argument("--output", default=None, help="默认与 transcript 同目录的 outline.md")
    sp.add_argument("--structure", default=None, help="默认与 transcript 同目录的 structure.json")
    sp.add_argument("--block-gap", type=float, default=8.0, help="停顿超过这个秒数就切块")
    sp.add_argument("--min-block", type=float, default=25.0, help="块小于这个时长会并到上一块")
    sp.add_argument("--vision", action="store_true", help="对带资产的块抽帧，用 bl vision describe 记下画面")
    sp.add_argument("--video", default=None, help="--vision 时的源片路径")
    sp.add_argument("--vision-model", default=None, help="视觉模型（默认 qwen3-vl-plus）")
    sp.set_defaults(func=cmd_outline)

    sp = sub.add_parser("vocabulary", help="建 Fun-ASR 热词表（bl speech vocabulary create），或 --list 查看")
    sp.add_argument("--model", default="fun-asr", help="必须与 asr 时的 --model 完全一致")
    sp.add_argument("--prefix", default=None, help="热词表前缀（小写字母+数字，≤10）")
    sp.add_argument("--terms", default=None, help="逗号分隔的专有名词")
    sp.add_argument("--terms-file", default=None, help="一行一个/逗号分隔的术语文件")
    sp.add_argument("--replacements", default=None, help="从 replacements.json 的『正确词』里提取")
    sp.add_argument("--from-transcript", default=None, help="从已有 transcript 里粗提专名候选")
    sp.add_argument("--min-freq", type=int, default=1)
    sp.add_argument("--max-terms", type=int, default=120)
    sp.add_argument("--weight", type=int, default=4, help="热词权重 1-5（4 推荐）")
    sp.add_argument("--lang", default="zh")
    sp.add_argument("--output", default=None, help="默认 vocabulary.json（与 --from-transcript 同目录）")
    sp.add_argument("--list", action="store_true", help="列出账号下已有的热词表")
    sp.set_defaults(func=cmd_vocabulary)

    sp = sub.add_parser("vision", help="抽帧 + bl vision describe：记录画面内容（PPT/网页/视频/机位）")
    sp.add_argument("--video", required=True)
    sp.add_argument("--times", default=None, help="逗号分隔的源片秒，如 12.3,45,88")
    sp.add_argument("--plan", default=None, help="按 clip_plan.json 自动取每段片头/片尾/接头")
    sp.add_argument("--transcript", default=None, help="--plan 模式必需")
    sp.add_argument("--output-dir", default=None, help="帧与 md 的输出目录")
    sp.add_argument("--output", default=None, help="JSON 输出路径")
    sp.add_argument("--prompt", default=None, help="自定义提问")
    sp.add_argument("--model", default=None, help="视觉模型（默认 qwen3-vl-plus）")
    sp.add_argument("--trim-silence", type=float, default=1.5)
    sp.set_defaults(func=cmd_vision)

    sp = sub.add_parser("review-clip", help="逐片段体检：边界是否独立、停顿与废话句，可回填 plan")
    sp.add_argument("--plan", required=True)
    sp.add_argument("--transcript", required=True)
    sp.add_argument("--output", default=None)
    sp.add_argument("--trim-silence", type=float, default=1.5)
    sp.add_argument("--hold", type=float, default=0.3)
    sp.add_argument("--write", action="store_true", help="把建议回填进 clip_plan.json")
    sp.add_argument("--vision", action="store_true", help="给每段片头/片尾/接头抽帧并 describe")
    sp.add_argument("--video", default=None, help="--vision 时的源片路径")
    sp.add_argument("--vision-model", default=None)
    sp.set_defaults(func=cmd_review)

    sp = sub.add_parser("cut", help="切片并烧字幕")
    sp.add_argument("video")
    sp.add_argument("--plan", required=True)
    sp.add_argument("--transcript", required=True)
    sp.add_argument("--output-dir", required=True)
    sp.add_argument("--sub-mode", default="burn", choices=["burn", "soft", "none"], help="burn=硬字幕 soft=字幕轨 none=不带字幕")
    sp.add_argument("--max-chars", type=int, default=18, help="每行最多字数")
    sp.add_argument("--crf", type=int, default=20)
    sp.add_argument("--preset", default="medium")
    sp.add_argument("--font", default="Microsoft YaHei")
    sp.add_argument("--font-size", type=int, default=20)
    sp.add_argument("--margin-v", type=int, default=28)
    sp.add_argument("--no-style", action="store_true")
    sp.add_argument("--dry-run", action="store_true")
    sp.add_argument("--trim-silence", type=float, default=1.5,
                    help="句间停顿超过这个秒数就切掉（0=不切，只看窗口）")
    sp.add_argument("--hold", type=float, default=0.3, help="切口保留的余量（秒）")
    sp.add_argument("--no-audio", action="store_true", help="源片无音轨时只处理视频")
    sp.add_argument("--auto-sub-mode", action="store_true",
                    help="先用 bl vision 看源片底部有没有自带字幕，有就自动不烧")
    sp.add_argument("--vision-model", default=None)
    sp.set_defaults(func=cmd_cut)

    sp = sub.add_parser("page", help="生成回顾页")
    sp.add_argument("--plan", required=True)
    sp.add_argument("--clips-dir", required=True)
    sp.add_argument("--output", required=True)
    sp.add_argument("--source-video", default=None)
    sp.set_defaults(func=cmd_page)

    sp = sub.add_parser("auto", help="一条龙：probe→audio→asr→fix→index")
    sp.add_argument("video")
    sp.add_argument("--workdir", required=True)
    sp.add_argument("--model", default="fun-asr")
    sp.add_argument("--language", default="zh")
    sp.add_argument("--vocabulary", default=None)
    sp.add_argument("--context", default=None)
    sp.add_argument("--vocabulary-id", default=None)
    sp.add_argument("--vocab-file", default=None)
    sp.add_argument("--audio-format", default="mp3", choices=["mp3", "wav"])
    sp.add_argument("--replacements", default=None)
    sp.add_argument("--drop-fillers", action="store_true")
    sp.add_argument("--min-confidence", type=float, default=0.6)
    sp.add_argument("--terms", default=None)
    sp.set_defaults(func=cmd_all)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
    except Fail as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
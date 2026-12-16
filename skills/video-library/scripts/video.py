"""Offline editing for ordinary local SDR footage. All timeline ranges are half-open."""
import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

FORMATS = {".mp4": "mov", ".mov": "mov", ".m4v": "mov", ".mkv": "matroska",
           ".webm": "matroska", ".avi": "avi", ".wav": "wav", ".mp3": "mp3", ".m4a": "mov"}
FF = ["ffmpeg", "-nostdin", "-hide_banner", "-n"]


def need(condition, message):
    if not condition:
        raise ValueError(message)


def run(command, timeout=1800):
    proc = subprocess.run([str(s) for s in command], stdin=subprocess.DEVNULL,
                          capture_output=True, timeout=timeout, text=True, errors="replace")
    if proc.returncode:
        raise ValueError(f"{command[0]} failed ({proc.returncode})\n{proc.stderr[-1800:]}")
    return proc


def local(path):
    p = Path(path).resolve(strict=True)
    need(p.is_file() and p.suffix.lower() in FORMATS, f"Expected a local media file at {p}")
    # Force the demuxer for ordinary files. Never open a playlist or URL from a plan.
    return ["-protocol_whitelist", "file", "-f", FORMATS[p.suffix.lower()], "-i", p]


def stream(info, kind):
    return [s for s in info["streams"] if s["codec_type"] == kind and
            not s.get("disposition", {}).get("attached_pic")]


def probe(path, count=False):
    keys = ("stream=index,codec_name,codec_type,width,height,pix_fmt,sample_aspect_ratio,"
            "color_transfer,color_space,avg_frame_rate,r_frame_rate,duration,start_time,time_base,"
            "sample_rate,channels,nb_read_frames:stream_disposition=attached_pic:"
            "stream_side_data=rotation:format=duration,start_time,size,format_name")
    args = ["ffprobe", "-v", "error", "-of", "json", "-show_entries", keys]
    if count:
        args += ["-count_frames"]
    return json.loads(run(args + local(path), 3600 if count else 60).stdout)


def doctor():
    data = {"ffmpeg": shutil.which("ffmpeg"), "ffprobe": shutil.which("ffprobe")}
    if data["ffmpeg"]:
        data["version"] = run(FF + ["-version"]).stdout.splitlines()[0]
        names = set(re.findall(r"^\s*\S+\s+(\w+)\s", run(FF + ["-filters"]).stdout, re.M))
        data["filters"] = {k: k in names for k in
                           "scale fps crop overlay subtitles drawtext loudnorm silencedetect blackdetect".split()}
        data["reset_sar"] = "reset_sar" in run(FF + ["-h", "filter=scale"]).stdout
        encoders = run(FF + ["-encoders"]).stdout
        data["encoders"] = {k: bool(re.search(rf"\s{k}\s", encoders))
                            for k in ("libx264", "aac", "mov_text")}
    try:
        import PIL
        data["pillow"] = PIL.__version__
    except ImportError:
        data["pillow"] = None
    return data


def analyse(path):
    info = probe(path)
    args = FF + local(path)
    if stream(info, "video"):
        args += ["-map", "0:V:0", "-vf", "blackdetect=d=0.25:pix_th=0.08"]
    if stream(info, "audio"):
        args += ["-map", "0:a:0", "-af", "silencedetect=noise=-38dB:d=0.45,volumedetect"]
    log = run(args + ["-nostats", "-f", "null", "-"]).stderr
    evidence = [line.split("] ", 1)[-1] for line in log.splitlines()
                if re.search(r"\] (silence_(start|end)|black_start|mean_volume|max_volume):", line)]
    return {"observations": evidence, "thresholds": {"silence_dB": -38, "minimum_s": 0.45,
            "black_minimum_s": 0.25}, "note": "Review in context before changing timing."}


def unique(pairs):
    obj = dict(pairs)
    need(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def fields(obj, required, optional=""):
    need(isinstance(obj, dict), "Expected a JSON object")
    need(set(required.split()) <= obj.keys() <= set((required + " " + optional).split()),
         f"Check fields {list(obj)}. Required {required}. Optional {optional}")


def integer(n, lo, hi):
    need(type(n) is int and lo <= n <= hi, f"Expected an integer between {lo} and {hi}")
    return n


def number(n, lo, hi):
    need(type(n) in (int, float) and math.isfinite(n) and lo <= n <= hi,
         f"Expected a number between {lo} and {hi}")
    return n


def read_plan(path):
    base = path.resolve(strict=True).parent
    plan = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    fields(plan, "width height fps clips", "captions caption_mode audio")
    for key in ("width", "height"):
        need(integer(plan[key], 64, 4096) % 2 == 0, "Dimensions must be even")
    raw = plan["fps"]
    need(type(raw) is int or (type(raw) is str and re.fullmatch(r"\d{1,6}/[1-9]\d{0,4}", raw)),
         "fps must be an integer or a rational such as 30000/1001")
    rate = Fraction(raw)
    need(1 <= rate <= 120, "Frame rate outside 1–120")
    clips = plan["clips"]
    need(type(clips) is list and 1 <= len(clips) <= 64, "Supply 1–64 clips")
    total, inputs, metadata = 0, [], {}
    for c in clips:
        fields(c, "source start frames", "fit x y gain_db")
        source = c["source"]
        need(type(source) is str and source and not Path(source).is_absolute(), "Use relative media paths")
        p = (base / source).resolve()
        need(p.is_relative_to(base), "Keep sources in the plan directory or a subdirectory")
        start = number(c["start"], 0, 86400)
        frames = integer(c["frames"], 1, 1000000)
        number(c.get("gain_db", 0), -60, 18)
        need(c.get("fit", "contain") in ("cover", "contain"), "fit must be cover or contain")
        for key in ("x", "y"):
            if key in c:
                need(c.get("fit") == "cover", "x and y control crop in cover mode")
                number(c[key], 0, 1)
        if p not in metadata:
            metadata[p] = probe(p)
        meta = metadata[p]
        video, audio = stream(meta, "video"), stream(meta, "audio")
        need(len(video) == 1 and (len(audio) <= 1 or plan.get("audio") == "mute"),
             f"Select a single picture and soundtrack first for {source}")
        v = video[0]
        need(v.get("color_transfer") not in ("smpte2084", "arib-std-b67") and
             v.get("color_space") not in ("bt2020nc", "bt2020c"), "Use a colour-managed workflow for HDR")
        duration = float(v.get("duration") or meta["format"].get("duration") or 0)
        need(start < duration and start + float(frames / rate) <= duration + .001,
             f"Requested range outside {source} ({duration:g}s)")
        inputs.append((p, bool(audio)))
        total += frames
    need(plan.get("audio", "keep") in ("keep", "mute"), "audio must be keep or mute")
    keep = plan.get("audio", "keep") == "keep" and any(flag for _, flag in inputs)
    cues = plan.get("captions", [])
    need(isinstance(cues, list), "captions must be an array")
    mode = plan.get("caption_mode", "sidecar")
    need(mode in ("sidecar", "soft", "burn"), "Use sidecar, soft or burn")
    need(mode == "sidecar" or cues, "No captions supplied")
    need(mode != "burn" or len(cues) <= 60, "Use a dedicated caption renderer for over 60 burned cues")
    last = 0
    for cue in cues:
        fields(cue, "from to text")
        first = integer(cue["from"], last, total - 1)
        last = integer(cue["to"], first + 1, total)
        txt = cue["text"]
        need(type(txt) is str and 0 < len(txt) <= 280 and len(txt.split("\n")) <= 2
             and all(line.strip() and line.isprintable() for line in txt.split("\n"))
             and not any(k in txt for k in ("-->", "<", ">", "{", "}", "\\")),
             "Use one or two plain caption lines without markup or control sequences")
    return plan, rate, inputs, {"frames": total, "seconds": float(total / rate), "fps": str(rate),
        "width": plan["width"], "height": plan["height"], "audio": keep,
        "captions": len(cues), "caption_mode": mode if cues else "none"}


def stamp(frame, rate):
    h, rest = divmod(round(1000 * frame / rate), 3600000)
    m, rest = divmod(rest, 60000)
    s, ms = divmod(rest, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def tile(text, w, h, fontpath, target):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError as exc:
        raise ValueError("Burn mode needs Pillow. Sidecar and soft modes do not.") from exc
    size = max(14, round(min(w, h) * .070))
    font = ImageFont.truetype(str(fontpath), size)
    pad = max(4, size // 3)
    draw = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    kw = dict(font=font, align="center", spacing=pad)
    x0, y0, x1, y1 = draw.multiline_textbbox((0, 0), text, **kw)
    width, height = math.ceil(x1-x0+pad*2), math.ceil(y1-y0+pad*2)
    need(width <= .89*w and height <= .32*h, f"Rebreak caption to fit the frame: {text}")
    im = Image.new("RGBA", (width, height), (5, 5, 9, 218))
    ImageDraw.Draw(im).multiline_text((pad-x0, pad-y0), text, fill="white", **kw)
    im.save(target)


def subtitles(cues, rate):
    return "".join(f"{i+1}\n{stamp(c['from'], rate)} --> {stamp(c['to'], rate)}\n{c['text']}\n\n"
                   for i, c in enumerate(cues))


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def check_cadence(path, rate, time_base, frames):
    # Bound memory even when a recording has hundreds of thousands of frames.
    args = ["ffprobe", "-v", "error", "-select_streams", "V:0", "-show_entries",
            "frame=pts", "-of", "csv=p=0"] + local(path)
    step = 1 / (rate * Fraction(time_base))
    count = 0
    with tempfile.TemporaryFile(mode="w+t") as log:
        proc = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.PIPE,
                              timeout=3600, text=True, errors="replace")
        need(proc.returncode == 0, f"Could not inspect frame timestamps: {proc.stderr[-500:]}")
        log.seek(0)
        for line in log:
            pts = line.split(",", 1)[0].strip()
            if not pts:
                continue
            error = abs(int(pts) * step.denominator - count * step.numerator)
            need(error <= step.denominator, f"Unexpected timestamp at frame {count}")
            count += 1
    need(count == frames, "Unexpected timestamp count")


def verify(path, plan_path=None, *, rendering=False):
    plan_hash = digest(plan_path) if plan_path else None
    info = probe(path, count=True)
    videos, audios = stream(info, "video"), stream(info, "audio")
    need(videos, "Missing video stream")
    run(FF + ["-xerror", "-v", "error"] + local(path) +
        ["-map", "0:V", "-map", "0:a?", "-f", "null", "-"], 7200)
    bound = False
    if plan_path:
        plan, rate, _, expected = read_plan(plan_path)
        saved = path.with_name("report.json")
        if not rendering and saved.is_file() and path.name == "edit.mp4":
            report = json.loads(saved.read_text(encoding="utf-8"), object_pairs_hook=unique)
            need(report.get("plan_sha256") == plan_hash, "Plan differs from the recorded edit")
            need(report.get("movie_sha256") == digest(path), "Movie differs from the recorded edit")
            bound = True
        v = videos[0]
        need(len(videos) == 1 and v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p",
             f"Unexpected video encoding {videos!r}")
        need((v["width"], v["height"]) == (expected["width"], expected["height"]),
             "Unexpected output dimensions")
        need(v.get("sample_aspect_ratio", "1:1") == "1:1", "Unexpected pixel aspect ratio")
        need(Fraction(v["avg_frame_rate"]) == rate, "Unexpected frame rate")
        need(int(v.get("nb_read_frames", -1)) == expected["frames"], "Unexpected frame count")
        need(abs(float(v["duration"]) - expected["seconds"]) <= .5 / float(rate), "Video timing drift")
        check_cadence(path, rate, v["time_base"], expected["frames"])
        need(len(audios) == int(expected["audio"]), "Unexpected audio track count")
        if audios:
            a = audios[0]
            need(a["codec_name"] == "aac" and a["sample_rate"] == "48000" and a["channels"] == 2,
                 "Unexpected audio encoding")
            start, length = float(a["start_time"]), float(a["duration"])
            need(abs(start) <= .025 and abs(length - expected["seconds"]) <= .025
                 and abs(start + length - expected["seconds"]) <= .025, "Audio timing drift")
        subs = stream(info, "subtitle")
        need(len(subs) == int(expected["caption_mode"] == "soft"), "Unexpected subtitle track count")
        srt = subtitles(plan.get("captions", []), rate)
        if srt:
            sidecar = path.with_suffix(".srt")
            need(sidecar.read_text(encoding="utf-8") == srt, "Sidecar differs from planned cues")
        if subs:
            decoded = run(FF + ["-v", "error"] + local(path) +
                          ["-map", "0:s:0", "-f", "srt", "-"]).stdout
            need(decoded.rstrip("\n") == srt.rstrip("\n"), "Subtitle text or timing mismatch")
    return {"decoded": True, "technical_checks": bool(plan_path), "plan_sha256": plan_hash,
            "recorded_hashes_checked": bound, "media": info,
            "manual_review": "Check framing, joins, captions, intelligibility and sync in playback."}


def render(path, destination, font):
    plan_hash = digest(path)
    plan, rate, inputs, summary = read_plan(path)
    need(not destination.exists() and not destination.is_symlink(), "Choose a new output directory")
    w, h = plan["width"], plan["height"]
    audio, cues = summary["audio"], plan.get("captions", [])
    mode = summary["caption_mode"]
    if mode == "burn":
        need(font and font.is_file(), "Pass --font /path/to/a/local/font.ttf for burned captions")
    caps = doctor()
    need(caps.get("reset_sar"), "This helper needs FFmpeg scale with reset_sar support")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".video-") as work:
        scratch = Path(work)
        folder = scratch / "result"
        folder.mkdir()
        movie = folder / "edit.mp4"
        cmd = FF + ["-v", "error", "-xerror", "-filter_complex_threads", "2"]
        filters, pairs, cuts = [], [], []
        cursor = 0
        for i, (clip, (source, has_audio)) in enumerate(zip(plan["clips"], inputs)):
            frames = clip["frames"]
            duration = frames / rate
            # Read one extra frame for cadence conversion. The trim sets the final length.
            cmd += ["-ss", f"{clip['start']:.9f}", "-t", f"{float(duration + 1/rate):.9f}"] + local(source)
            cover = clip.get("fit") == "cover"
            scale = (f"scale={w}:{h}:force_original_aspect_ratio={'increase' if cover else 'decrease'}"
                     ":force_divisible_by=2:reset_sar=1:out_range=tv")
            if cover:
                scale += f",crop={w}:{h}:(iw-ow)*{clip.get('x', .5):.8f}:(ih-oh)*{clip.get('y', .5):.8f}"
            else:
                scale += f",pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black"
            filters.append(f"[{i}:V:0]fps={rate}:start_time=0,tpad=stop_mode=clone:stop=1,"
                           f"trim=end_frame={frames},setpts=PTS-STARTPTS,{scale},setsar=1,format=yuv420p[v{i}]")
            pairs.append(f"[v{i}]")
            if audio:
                # Round cumulative positions, not each clip length. This also handles 30000/1001.
                samples = round((cursor + frames) * 48000 / rate) - round(cursor * 48000 / rate)
                track = (f"[{i}:a:0]aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo"
                         if has_audio else "anullsrc=r=48000:cl=stereo")
                filters.append(f"{track},volume={clip.get('gain_db', 0):.6f}dB,apad,"
                               f"atrim=end_sample={samples},asetpts=N/SR/TB[a{i}]")
                pairs.append(f"[a{i}]")
            cuts.append(cursor)
            cursor += frames
        filters.append("".join(pairs) + f"concat=n={len(inputs)}:v=1:a={int(audio)}[v]" + ("[a]" if audio else ""))
        filters.append(f"[v]settb={rate.denominator}/{rate.numerator},setpts=N[base]")
        out = "base"
        if cues:
            srt = folder / "edit.srt"
            srt.write_text(subtitles(cues, rate), encoding="utf-8")
            if mode == "soft":
                cmd += ["-f", "srt", "-i", srt]
            if mode == "burn":
                for j, cue in enumerate(cues):
                    plate = scratch / f"cue-{j}.png"
                    tile(cue["text"], w, h, font, plate)
                    cmd += ["-i", plate]
                    new = f"cc{j}"
                    filters.append(f"[{out}][{len(inputs)+j}:v]overlay=x=(W-w)/2:y=H*.86-h:"
                                   f"enable='between(n,{cue['from']},{cue['to']-1})':eof_action=repeat[{new}]")
                    out = new
        cmd += ["-filter_complex", ";".join(filters), "-map", f"[{out}]"]
        if audio:
            cmd += ["-map", "[a]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
        if mode == "soft":
            cmd += ["-map", f"{len(inputs)}:s:0", "-c:s", "mov_text"]
        cmd += ["-map_metadata", "-1", "-map_chapters", "-1", "-r", str(rate), "-fps_mode", "cfr",
                "-color_range", "tv", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
                "-movflags", "+faststart", movie]
        run(cmd, 7200)
        report = verify(movie, path, rendering=True)
        need(report["plan_sha256"] == plan_hash, "Plan changed during render")
        report["timeline"] = summary
        report["cuts"] = cuts
        report["movie_sha256"] = digest(movie)
        # Inspect both sides of each cut and the first frame of each caption.
        marks = {0, cursor // 2, cursor - 1}
        for at in cuts[1:]:
            marks.update((at-1, at))
        marks.update(cue["from"] for cue in cues[:60])
        marks = sorted(marks)
        proof = folder / "frames"
        proof.mkdir()
        # Keep the FFmpeg expression parser below its nesting limit on dense edits.
        terms = [f"eq(n\\,{n})" for n in marks]
        select = "+".join("(" + "+".join(terms[i:i+16]) + ")" for i in range(0, len(terms), 16))
        run(FF + ["-v", "error"] + local(movie) + ["-vf", f"select={select},scale='min(iw,960)':-2",
            "-fps_mode", "vfr", "-q:v", "2", proof / "proof-%04d.jpg"], 7200)
        for index, mark in enumerate(marks, 1):
            (proof / f"proof-{index:04d}.jpg").rename(proof / f"frame-{mark:07d}.jpg")
        report["proof_frames"] = marks
        (folder / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        # Reserve a fresh directory only after the complete render and decode succeeded.
        destination.mkdir()
        for item in folder.iterdir():
            item.rename(destination / item.name)
    return {"output": str(destination / "edit.mp4"), **summary, "decoded": True, "proof_frames": marks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="task", required=True)
    commands.add_parser("doctor", help="Check installed binaries, encoders, filters and Pillow")
    for name in ["probe", "analyse", "verify"]:
        sub = commands.add_parser(name)
        sub.add_argument("media", type=Path)
        if name == "verify":
            sub.add_argument("--plan", type=Path, help="Also assert expected delivery properties")
    commands.add_parser("plan").add_argument("json", type=Path)
    sub = commands.add_parser("render")
    sub.add_argument("json", type=Path)
    sub.add_argument("destination", type=Path)
    sub.add_argument("--font", type=Path)
    args = parser.parse_args()
    if args.task == "plan":
        result = read_plan(args.json)[-1]
    elif args.task == "render":
        result = render(args.json, args.destination, args.font)
    elif args.task == "verify":
        result = verify(args.media, args.plan)
    elif args.task == "doctor":
        result = doctor()
    else:
        result = {"probe": probe, "analyse": analyse}[args.task](args.media)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.TimeoutExpired, KeyError, TypeError, OverflowError) as error:
        sys.exit(f"video-library: {error}")

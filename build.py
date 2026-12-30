"""
考研数学动画视频通用一键合成流水线 V3（全章节复用，无需改代码）
用法：
  # 极速预览版（480p，输出 output/<lesson_id>_preview.mp4）：
  python build.py --json storyboards\\gs09_02_cartesian_swap_revised.json --preview

  # 正式高清版（1080p 60fps，输出 output/<lesson_id>_final.mp4）：
  python build.py --json storyboards\\gs09_02_cartesian_swap_revised.json

  # 可选：手动指定 Manim 脚本路径
  python build.py --json storyboards\\xxx.json --scene-file scenes\\scene_xxx.py
"""

import argparse
import asyncio
import json
import os
import subprocess
from pathlib import Path

import edge_tts

DEFAULT_VOICE = "zh-CN-YunxiNeural"
DEFAULT_RATE = "-4%"
DEFAULT_BGM = Path("assets/bgm.mp3")
DEFAULT_BGM_VOLUME = 0.09


def run_cmd(cmd: list[str], cwd: Path | None = None):
    print("▶ 执行:", " ".join(str(c) for c in cmd))
    res = subprocess.run(cmd, cwd=cwd)
    if res.returncode != 0:
        raise RuntimeError(f"命令执行失败 (exit {res.returncode}): {' '.join(str(c) for c in cmd)}")


def get_duration(file_path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(file_path),
        ],
        text=True,
    ).strip()
    return float(out)


async def synth_tts_and_srt(text: str, mp3_path: Path, srt_path: Path, voice: str, rate: str):
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    submaker = edge_tts.SubMaker()
    with open(mp3_path, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                submaker.feed(chunk)
    srt_path.write_text(submaker.get_srt(), encoding="utf-8")


def resolve_scene_file(lesson_id: str, explicit: str | None) -> Path:
    if explicit:
        p = Path(explicit)
        if p.exists():
            return p
        raise FileNotFoundError(f"指定的 Manim 文件不存在：{p}")

    candidates = [
        Path("scenes") / f"scene_{lesson_id}.py",
        Path(f"scene_{lesson_id}.py"),
        Path("scenes") / f"{lesson_id}.py",
        Path(f"{lesson_id}.py"),
    ]
    for p in candidates:
        if p.exists():
            return p

    tried = "\n  - ".join(str(c) for c in candidates)
    raise FileNotFoundError(
        f"未自动找到 lesson_id='{lesson_id}' 对应的 Manim 代码文件。\n"
        f"已尝试路径：\n  - {tried}\n"
        f"请将 .py 文件放到 scenes/ 下，或用 --scene-file 手动指定路径。"
    )


def find_manim_video(media_dir: Path, scene_stem: str, scene_class: str) -> Path:
    # 优先匹配对应脚本文件名下的输出，避免多集之间同名 Scene 串片
    candidates = sorted(
        media_dir.glob(f"videos/{scene_stem}/**/{scene_class}.mp4"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not candidates:
        candidates = sorted(
            media_dir.glob(f"videos/**/{scene_class}.mp4"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
    if not candidates:
        raise FileNotFoundError(f"未找到渲染视频：{scene_class}.mp4")
    return candidates[0]


def align_and_mux(video_in: Path, audio_in: Path, srt_in: Path, out_mp4: Path):
    """以音定画 + 浅色背景专属半透明深色胶囊底字幕"""
    a_dur = get_duration(audio_in)
    v_dur = get_duration(video_in)
    pad = max(0.0, a_dur - v_dur)
    print(f"  ⏱ 音频={a_dur:.2f}s | 视频={v_dur:.2f}s | 定格补齐={pad:.2f}s")

    rel_srt = srt_in.name
    vf = (
        f"tpad=stop_mode=clone:stop_duration={pad + 0.15:.2f},"
        f"subtitles={rel_srt}:force_style='FontName=Microsoft YaHei,FontSize=15,"
        f"PrimaryColour=&H00FFFFFF,BackColour=&H990F172A,OutlineColour=&H990F172A,"
        f"BorderStyle=3,Outline=5,Shadow=0,MarginV=14,MarginL=28,MarginR=28,Alignment=2'"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", str(video_in.resolve()),
        "-i", str(audio_in.resolve()),
        "-vf", vf,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-t", f"{a_dur + 0.1:.2f}",
        str(out_mp4.resolve()),
    ]
    run_cmd(cmd, cwd=srt_in.parent)


def mix_bgm_if_present(concat_mp4: Path, final_mp4: Path, bgm_path: Path, bgm_vol: float):
    if not bgm_path.exists():
        print(f"  ℹ️ 未检测到轻音乐文件 {bgm_path}，跳过 BGM 混音")
        concat_mp4.replace(final_mp4)
        return

    dur = get_duration(concat_mp4)
    fade_out_start = max(0.0, dur - 2.2)
    print(f"  🎵 混入轻音乐 {bgm_path}（音量={bgm_vol}, 时长={dur:.1f}s）...")

    af = (
        f"[1:a]volume={bgm_vol},afade=t=in:st=0:d=1.5,afade=t=out:st={fade_out_start:.2f}:d=2.0[bgm];"
        f"[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]"
    )
    run_cmd([
        "ffmpeg", "-y",
        "-i", str(concat_mp4),
        "-stream_loop", "-1", "-i", str(bgm_path),
        "-filter_complex", af,
        "-map", "0:v:0",
        "-map", "[aout]",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(final_mp4),
    ])


def main():
    parser = argparse.ArgumentParser(description="考研数学动画视频通用合成器 V3")
    parser.add_argument("--json", required=True, help="分镜 JSON 文件路径（如 storyboards/gs09_02_cartesian_swap_revised.json）")
    parser.add_argument("--scene-file", default=None, help="可选：手动指定 Manim .py 脚本路径")
    parser.add_argument("--preview", action="store_true", help="使用 480p15 极速预览画质")
    parser.add_argument("--voice", default=None, help="覆盖 JSON 中的 edge-tts 音色")
    parser.add_argument("--rate", default=None, help="覆盖 JSON 中的语速（如 -4%%、+4%%）")
    parser.add_argument("--bgm-vol", type=float, default=DEFAULT_BGM_VOLUME, help="轻音乐音量比例（默认 0.09）")
    args = parser.parse_args()

    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        os.environ.pop(k, None)

    json_path = Path(args.json)
    if not json_path.exists():
        raise FileNotFoundError(f"找不到分镜 JSON：{json_path}")

    data = json.loads(json_path.read_text(encoding="utf-8"))
    lesson_id = data["lesson_id"]
    voice = args.voice or data.get("voice", DEFAULT_VOICE)
    voice_rate = args.rate or data.get("voice_rate", DEFAULT_RATE)
    bgm_file = Path(data.get("bgm_file", str(DEFAULT_BGM)))
    scenes = data["scenes"]

    scene_file = resolve_scene_file(lesson_id, args.scene_file)
    print(f"📘 课程：{data.get('title', lesson_id)}")
    print(f"📂 分镜：{json_path}")
    print(f"🎬 代码：{scene_file}")
    print(f"🎙 音色：{voice} (语速 {voice_rate})")

    work_dir = Path("build_tmp") / lesson_id
    out_dir = Path("output")
    work_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    quality_flag = "-ql" if args.preview else "-qh"
    suffix = "preview" if args.preview else "final"
    muxed_files: list[Path] = []

    for idx, sc in enumerate(scenes, start=1):
        cls_name = sc["scene_class"]
        print(f"\n================ [{idx}/{len(scenes)}] {cls_name} ================")

        mp3_path = work_dir / f"{idx:02d}_{cls_name}.mp3"
        srt_path = work_dir / f"{idx:02d}_{cls_name}.srt"
        seg_out = work_dir / f"{idx:02d}_{cls_name}_{suffix}_muxed.mp4"

        print("  🎙 生成 TTS 配音与 SRT 字幕...")
        asyncio.run(synth_tts_and_srt(sc["text"], mp3_path, srt_path, voice, voice_rate))

        print(f"  🎬 Manim 渲染 ({'480p 预览' if args.preview else '1080p 高清'})...")
        run_cmd(["manim", quality_flag, str(scene_file), cls_name])
        raw_video = find_manim_video(Path("media"), scene_file.stem, cls_name)

        print("  ✂️ 对齐音频时长并压制防重叠字幕...")
        align_and_mux(raw_video, mp3_path, srt_path, seg_out)
        muxed_files.append(seg_out)

    concat_txt = work_dir / f"concat_{suffix}.txt"
    concat_txt.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in muxed_files),
        encoding="utf-8",
    )
    raw_concat = work_dir / f"merged_{suffix}_no_bgm.mp4"
    final_mp4 = out_dir / f"{lesson_id}_{suffix}.mp4"

    print(f"\n🔗 拼接完整视频...")
    run_cmd([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_txt),
        "-c", "copy",
        str(raw_concat),
    ])

    mix_bgm_if_present(raw_concat, final_mp4, bgm_file, args.bgm_vol)
    print(f"\n✅ 全部完成！成片路径：{final_mp4.resolve()}")


if __name__ == "__main__":
    main()
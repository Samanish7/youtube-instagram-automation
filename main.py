"""
Multi-mode YouTube + Instagram automation platform.
Modes:
  generate  - stickman / kinetic / roblox generative (original)
  clip      - download + clip from YouTube URL (inspired by hookforge)
  puzzle    - simple narrated puzzle Shorts (inspired by yt-auto)
"""

import argparse
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from config import VIDEOS_PER_DAY, STYLES


def run_generate(count: int, styles: list, generate_only: bool, use_llm: bool, private_review: bool):
    from generators.video_factory import create_video
    from uploaders.youtube_uploader import upload_short
    from uploaders.instagram_uploader import upload_reel
    import time

    print(f"\n=== GENERATE MODE | {count} videos | styles: {styles} ===")
    results = []
    for i in range(count):
        style = styles[i % len(styles)]
        print(f"\n>>> Video {i+1}/{count} [{style}]")
        try:
            meta = create_video(style=style, use_llm=use_llm)
        except Exception as e:
            print(f"Generation failed: {e}")
            continue

        uploads = {"youtube": None, "instagram": None}
        if not generate_only:
            privacy = "private" if private_review else "public"
            try:
                yt = upload_short(
                    video_path=meta["video_path"],
                    title=meta["title"],
                    description=meta.get("script", "")[:200],
                    privacy=privacy,
                )
                uploads["youtube"] = yt
            except Exception as e:
                print(f"YouTube error: {e}")

            if not private_review:
                try:
                    ig = upload_reel(
                        video_path=meta["video_path"],
                        title=meta["title"],
                        caption=meta.get("script", "")[:300],
                    )
                    uploads["instagram"] = ig
                except Exception as e:
                    print(f"Instagram error: {e}")
            else:
                print("Private review mode: skipping Instagram (public) upload")

            time.sleep(10)

        results.append({**meta, "uploads": uploads})
    return results


def run_clip(url: str, num_clips: int = 3, generate_only: bool = False, private_review: bool = True):
    """Simplified clip mode: download + basic segment extract (requires yt-dlp + ffmpeg)."""
    import subprocess
    from config import OUTPUT_DIR

    print(f"\n=== CLIP MODE | {url} | {num_clips} clips ===")
    if not url:
        print("Error: --url required for clip mode")
        return []

    out_dir = OUTPUT_DIR / "clips"
    out_dir.mkdir(exist_ok=True)

    dl_path = out_dir / "source.mp4"
    cmd = ["yt-dlp", "-f", "best[height<=1080]", "-o", str(dl_path), url]
    print("Downloading...")
    try:
        subprocess.run(cmd, check=True, capture_output=True)
    except Exception as e:
        print(f"Download failed (is yt-dlp installed?): {e}")
        return []

    duration = 60
    try:
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(dl_path)],
            capture_output=True, text=True, check=True,
        )
        duration = float(probe.stdout.strip())
    except Exception:
        pass

    clip_len = min(30, duration / max(num_clips, 1))
    results = []
    for i in range(num_clips):
        start = i * clip_len
        if start + 5 > duration:
            break
        out_file = out_dir / f"clip_{i+1:02d}.mp4"
        ff = [
            "ffmpeg", "-y", "-ss", str(start), "-i", str(dl_path),
            "-t", str(clip_len), "-c", "copy", str(out_file)
        ]
        subprocess.run(ff, capture_output=True)
        print(f"Created {out_file.name}")
        results.append({"video_path": str(out_file), "title": f"Clip {i+1}", "style": "clip"})

    print(f"Clip mode done. {len(results)} clips in {out_dir}")
    if not generate_only:
        print("Upload skipped in this simplified clip mode (add rights review first).")
    return results


def run_puzzle(count: int = 1, generate_only: bool = False, private_review: bool = True):
    """Simple puzzle Shorts placeholder (inspired by yt-auto)."""
    from config import OUTPUT_DIR
    print(f"\n=== PUZZLE MODE | {count} videos ===")
    print("Puzzle mode is a stub. Full dot-puzzle generation from yt-auto can be ported next.")
    print("For now it creates a placeholder marker file.")
    out = OUTPUT_DIR / "puzzles"
    out.mkdir(exist_ok=True)
    results = []
    for i in range(count):
        marker = out / f"puzzle_{i+1}.txt"
        marker.write_text(f"Puzzle Short placeholder {i+1}\nPrivate review recommended.")
        results.append({"video_path": str(marker), "title": f"Puzzle {i+1}", "style": "puzzle"})
    return results


def main():
    parser = argparse.ArgumentParser(description="Unified YouTube + Instagram Automation")
    parser.add_argument("--mode", choices=["generate", "clip", "puzzle"], default="generate")
    parser.add_argument("--count", type=int, default=VIDEOS_PER_DAY)
    parser.add_argument("--style", type=str, choices=STYLES + ["all"], default="all")
    parser.add_argument("--generate-only", action="store_true")
    parser.add_argument("--llm", action="store_true")
    parser.add_argument("--private-review", action="store_true", help="Upload as private / skip public IG")
    parser.add_argument("--url", type=str, help="YouTube URL for clip mode")
    args = parser.parse_args()

    styles = STYLES if args.style == "all" else [args.style]
    private = args.private_review

    if args.mode == "generate":
        results = run_generate(args.count, styles, args.generate_only, args.llm, private)
    elif args.mode == "clip":
        results = run_clip(args.url or "", args.count, args.generate_only, private)
    elif args.mode == "puzzle":
        results = run_puzzle(args.count, args.generate_only, private)
    else:
        results = []

    print("\n" + "=" * 50)
    print(f"MODE {args.mode.upper()} COMPLETE — {len(results)} items")
    for r in results:
        print(f"• {r.get('title')} [{r.get('style')}] -> {r.get('video_path')}")
    print("=" * 50)


if __name__ == "__main__":
    main()

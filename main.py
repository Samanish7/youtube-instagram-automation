#!/usr/bin/env python3
"""
YouTube + Instagram Full Automation Pipeline
Zero-budget | Code-based video generation | 5 videos/day target

Usage:
  python main.py                  # Generate + upload 5 videos (mixed styles)
  python main.py --generate-only  # Only create videos, skip upload
  python main.py --style stickman # Force one style
  python main.py --count 3        # Custom number of videos
"""

import argparse
import time
from pathlib import Path
from datetime import datetime
import sys

sys.path.append(str(Path(__file__).parent))

from config import VIDEOS_PER_DAY, STYLES, OUTPUT_DIR
from generators.video_factory import create_video, create_batch
from uploaders.youtube_uploader import upload_short
from uploaders.instagram_uploader import upload_reel


def run_pipeline(count: int = VIDEOS_PER_DAY, styles: list = None,
                 generate_only: bool = False, use_llm: bool = False):
    if styles is None:
        styles = STYLES

    print("=" * 60)
    print(f"  ZERO-BUDGET AUTOMATION PIPELINE")
    print(f"  Target: {count} videos | Styles: {', '.join(styles)}")
    print(f"  Time: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 60)

    results = []
    for i in range(count):
        style = styles[i % len(styles)]
        print(f"\n>>> Video {i+1}/{count}  [{style}]")

        try:
            video_meta = create_video(style=style, use_llm=use_llm)
        except Exception as e:
            print(f"Generation failed: {e}")
            continue

        upload_info = {"youtube": None, "instagram": None}

        if not generate_only:
            try:
                yt = upload_short(
                    video_path=video_meta["video_path"],
                    title=video_meta["title"],
                    description=video_meta["script"][:200]
                )
                upload_info["youtube"] = yt
            except Exception as e:
                print(f"YouTube upload error: {e}")

            try:
                ig = upload_reel(
                    video_path=video_meta["video_path"],
                    title=video_meta["title"],
                    caption=video_meta["script"][:300]
                )
                upload_info["instagram"] = ig
            except Exception as e:
                print(f"Instagram upload error: {e}")

            time.sleep(15)

        results.append({
            **video_meta,
            "uploads": upload_info
        })

    print("\n" + "=" * 60)
    print("  PIPELINE COMPLETE")
    print("=" * 60)
    for r in results:
        print(f"• {r['title']} [{r['style']}]")
        print(f"  Video: {r['video_path']}")
        if r["uploads"]["youtube"]:
            print(f"  YT: {r['uploads']['youtube'].get('url')}")
        if r["uploads"]["instagram"]:
            print(f"  IG: uploaded")
    print(f"\nTotal videos created: {len(results)}")
    return results


def main():
    parser = argparse.ArgumentParser(description="YouTube + Instagram Automation")
    parser.add_argument("--count", type=int, default=VIDEOS_PER_DAY, help="Number of videos")
    parser.add_argument("--style", type=str, choices=STYLES + ["all"], default="all")
    parser.add_argument("--generate-only", action="store_true", help="Skip uploading")
    parser.add_argument("--llm", action="store_true", help="Use LLM for scripts (needs API key)")
    args = parser.parse_args()

    styles = STYLES if args.style == "all" else [args.style]
    run_pipeline(
        count=args.count,
        styles=styles,
        generate_only=args.generate_only,
        use_llm=args.llm
    )


if __name__ == "__main__":
    main()

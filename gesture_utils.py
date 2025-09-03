#!/usr/bin/env python3
"""
gesture_utils.py

Small CLI utility to organize/rename image files in a folder with a prefix and
zero-padded index. Supports dry-run mode to preview changes.

Features:
- Choose folder, prefix, start index, padding
- Filter by extensions
- Recursive or non-recursive
- Move (default) or copy files to a new filename
- --dry-run to preview without changing files
- --overwrite to allow replacing existing target files
"""

from pathlib import Path
import argparse
import shutil
import sys
import logging
from typing import List, Tuple

IMG_DEFAULT_EXTS = ["jpg", "jpeg", "png", "bmp", "gif", "webp", "tiff"]

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("gesture_utils")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Organize images by renaming them with a prefix and sequential index."
    )
    p.add_argument(
        "--folder",
        "-f",
        required=True,
        type=Path,
        help="Folder containing images to organize.",
    )
    p.add_argument(
        "--prefix",
        "-p",
        default="img",
        help="Prefix for renamed files (default: 'img'). Result will be prefix_001.jpg",
    )
    p.add_argument(
        "--start",
        "-s",
        type=int,
        default=1,
        help="Start index number (default: 1).",
    )
    p.add_argument(
        "--pad",
        "-z",
        type=int,
        default=3,
        help="Zero padding for index, e.g. 3 -> 001 (default: 3).",
    )
    p.add_argument(
        "--ext",
        "-e",
        nargs="+",
        default=IMG_DEFAULT_EXTS,
        help=f"Allowed extensions (space-separated). Default: {', '.join(IMG_DEFAULT_EXTS)}",
    )
    p.add_argument(
        "--recursive",
        "-r",
        action="store_true",
        help="Search recursively in subfolders.",
    )
    p.add_argument(
        "--copy",
        action="store_true",
        help="Copy files instead of moving (keep originals). Moving is default.",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview actions without changing files.",
    )
    p.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite target files if they already exist (use carefully!).",
    )
    p.add_argument(
        "--dry-folder",
        type=Path,
        default=None,
        help="When using --copy or --dry-run, you can set a separate output folder.",
    )
    p.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Verbose output (more logs).",
    )
    return p.parse_args()


def gather_images(folder: Path, exts: List[str], recursive: bool) -> List[Path]:
    exts_lower = [e.lower().lstrip(".") for e in exts]
    if recursive:
        files = list(folder.rglob("*"))
    else:
        files = list(folder.iterdir())
    images = [
        p
        for p in files
        if p.is_file() and p.suffix.lower().lstrip(".") in exts_lower
    ]
    images.sort()  # deterministic order
    return images


def make_target_name(prefix: str, index: int, pad: int, ext: str) -> str:
    return f"{prefix}_{index:0{pad}d}{ext.lower() if ext.startswith('.') else '.'+ext.lower()}"


def ensure_unique_target(target: Path, overwrite: bool) -> Path:
    if overwrite or not target.exists():
        return target
    # if exists and not overwrite, append suffix _dup1, _dup2...
    base = target.stem
    ext = target.suffix
    parent = target.parent
    i = 1
    while True:
        candidate = parent / f"{base}_dup{i}{ext}"
        if not candidate.exists():
            return candidate
        i += 1


def perform_actions(
    pairs: List[Tuple[Path, Path]], copy_mode: bool, dry_run: bool, overwrite: bool
) -> None:
    for src, tgt in pairs:
        if dry_run:
            logger.info(f"[DRY-RUN] {src} -> {tgt}")
            continue

        # ensure parent exists
        tgt.parent.mkdir(parents=True, exist_ok=True)

        final_target = ensure_unique_target(tgt, overwrite=overwrite)
        if final_target != tgt:
            logger.warning(
                f"Target {tgt.name} exists. Using alternative name {final_target.name}"
            )

        if copy_mode:
            shutil.copy2(src, final_target)
            logger.info(f"[COPIED] {src.name} -> {final_target.name}")
        else:
            try:
                src.rename(final_target)
                logger.info(f"[MOVED] {src.name} -> {final_target.name}")
            except Exception as exc:
                logger.error(f"Failed to move {src} -> {final_target}: {exc}")


def main() -> int:
    args = parse_args()
    if args.verbose:
        logger.setLevel(logging.DEBUG)

    folder: Path = args.folder
    if not folder.exists():
        logger.error(f"Folder not found: {folder}")
        return 2
    if not folder.is_dir():
        logger.error(f"Not a directory: {folder}")
        return 2

    # If user supplied a dry-folder, use it as the output parent for copy or dry-run
    output_parent = args.dry_folder if args.dry_folder else folder

    images = gather_images(folder, args.ext, args.recursive)
    if not images:
        logger.info("No image files found with given extensions.")
        return 0

    logger.info(f"Found {len(images)} image(s).")
    pairs = []
    idx = args.start
    for src in images:
        ext = src.suffix or ""
        target_name = make_target_name(args.prefix, idx, args.pad, ext)
        tgt = output_parent / target_name
        # If recursive and src in subfolder and output_parent == folder, preserve subfolder structure
        if args.recursive and args.dry_folder is None and args.copy is False:
            # put renamed files in same relative dir
            rel = src.parent.relative_to(folder)
            tgt = folder / rel / target_name

        pairs.append((src, tgt))
        idx += 1

    # Preview summary
    logger.info("Preview of actions:")
    for src, tgt in pairs[:20]:
        logger.info(f"  {src.name} -> {tgt.name}")
    if len(pairs) > 20:
        logger.info(f"  ... and {len(pairs)-20} more")

    if args.dry_run:
        logger.info("Dry-run enabled. No files will be changed.")
        perform_actions(pairs, copy_mode=args.copy, dry_run=True, overwrite=args.overwrite)
        return 0

    # final confirmation if not dry-run and not verbose? (we will just run)
    perform_actions(pairs, copy_mode=args.copy, dry_run=False, overwrite=args.overwrite)
    logger.info("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

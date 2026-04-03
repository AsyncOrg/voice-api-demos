#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass(frozen=True)
class AudioVariant:
    key: str
    label: str
    path: str


@dataclass(frozen=True)
class ExampleRow:
    id: str
    transcript: str
    variants: list[AudioVariant]


# (key, label, canonical_filename, optional alternate filenames on disk)
DEFAULT_VARIANTS: list[tuple[str, str, str, tuple[str, ...]]] = [
    ("async_norm_on", "AsyncAI (norm on)", "async_websocket_norm_on.wav", ("async_websocket_norm_on.wav.wav",)),
    ("async_norm_off", "AsyncAI (norm off)", "async_websocket_norm_off.wav", ()),
    ("elevenlabs", "ElevenLabs", "elevenlabs_websocket.wav", ()),
    ("google_tts", "Google TTS", "google_tts_websocket.wav", ()),
]


def _resolve_source_file(example_dir: Path, canonical: str, alternates: tuple[str, ...]) -> Path | None:
    for name in (canonical,) + alternates:
        p = example_dir / name
        if p.exists():
            return p
    return None


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace").strip()


def build_manifest(site_results_dir: Path) -> list[ExampleRow]:
    """List examples from the published folder (docs/results), not only the Desktop copy source."""
    rows: list[ExampleRow] = []

    for example_dir in sorted([p for p in site_results_dir.iterdir() if p.is_dir()]):
        transcript_path = example_dir / "transcript.txt"
        if not transcript_path.exists():
            continue

        transcript = _read_text(transcript_path)
        variants: list[AudioVariant] = []
        for key, label, canonical, alternates in DEFAULT_VARIANTS:
            src = _resolve_source_file(example_dir, canonical, alternates)
            if src is None:
                continue
            rel = Path(site_results_dir.name) / example_dir.name / canonical
            variants.append(AudioVariant(key=key, label=label, path=str(rel).replace("\\", "/")))

        rows.append(
            ExampleRow(
                id=example_dir.name,
                transcript=transcript,
                variants=variants,
            )
        )

    return rows


def copy_results(results_dir: Path, out_results_dir: Path, *, clean: bool) -> None:
    if results_dir.resolve() == out_results_dir.resolve():
        return

    if clean and out_results_dir.exists():
        shutil.rmtree(out_results_dir)

    out_results_dir.mkdir(parents=True, exist_ok=True)

    for example_dir in sorted([p for p in results_dir.iterdir() if p.is_dir()]):
        out_example = out_results_dir / example_dir.name
        out_example.mkdir(parents=True, exist_ok=True)

        transcript = example_dir / "transcript.txt"
        if transcript.exists():
            shutil.copy2(transcript, out_example / "transcript.txt")

        for _key, _label, canonical, alternates in DEFAULT_VARIANTS:
            src = _resolve_source_file(example_dir, canonical, alternates)
            if src is not None:
                shutil.copy2(src, out_example / canonical)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build GitHub Pages site for normalization comparisons."
    )
    parser.add_argument(
        "--results",
        default=str(Path.home() / "Desktop" / "normalization_results"),
        help="Path to your normalization_results folder (merged into docs/results unless --clean-results)",
    )
    parser.add_argument(
        "--docs",
        default="docs",
        help="Docs output directory (GitHub Pages: /docs)",
    )
    parser.add_argument(
        "--clean-results",
        action="store_true",
        help=(
            "Delete docs/results entirely, then copy only what exists under --results. "
            "Without this flag, new files from Desktop are merged in and extra examples already "
            "in docs/results are kept."
        ),
    )
    args = parser.parse_args()

    results_dir = Path(args.results).expanduser().resolve()
    docs_dir = Path(args.docs).resolve()

    if not results_dir.exists():
        raise SystemExit(f"Results folder not found: {results_dir}")

    site_results_dir = docs_dir / "results"
    copy_results(results_dir, site_results_dir, clean=args.clean_results)

    manifest_rows = build_manifest(site_results_dir)
    docs_dir.mkdir(parents=True, exist_ok=True)
    (docs_dir / "manifest.json").write_text(
        json.dumps([asdict(r) for r in manifest_rows], ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Wrote: {docs_dir / 'manifest.json'}")
    if results_dir.resolve() != site_results_dir.resolve():
        mode = "replaced" if args.clean_results else "merged into"
        print(f"Copied from {results_dir} ({mode}): {site_results_dir}")
    else:
        print(f"Manifest built from: {site_results_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

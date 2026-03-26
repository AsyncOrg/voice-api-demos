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


DEFAULT_VARIANTS: list[tuple[str, str, str]] = [
    ("async_norm_on", "AsyncAI (norm on)", "async_websocket_norm_on.wav"),
    ("async_norm_off", "AsyncAI (norm off)", "async_websocket_norm_off.wav"),
    ("elevenlabs", "ElevenLabs", "elevenlabs_websocket.wav"),
]


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace").strip()


def build_manifest(results_dir: Path, site_results_dir: Path) -> list[ExampleRow]:
    rows: list[ExampleRow] = []

    for example_dir in sorted([p for p in results_dir.iterdir() if p.is_dir()]):
        transcript_path = example_dir / "transcript.txt"
        if not transcript_path.exists():
            continue

        transcript = _read_text(transcript_path)
        variants: list[AudioVariant] = []
        for key, label, filename in DEFAULT_VARIANTS:
            src = example_dir / filename
            if not src.exists():
                continue
            rel = Path(site_results_dir.name) / example_dir.name / filename
            variants.append(AudioVariant(key=key, label=label, path=str(rel).replace("\\", "/")))

        rows.append(
            ExampleRow(
                id=example_dir.name,
                transcript=transcript,
                variants=variants,
            )
        )

    return rows


def copy_results(results_dir: Path, out_results_dir: Path) -> None:
    if out_results_dir.exists():
        shutil.rmtree(out_results_dir)
    out_results_dir.mkdir(parents=True, exist_ok=True)

    for example_dir in sorted([p for p in results_dir.iterdir() if p.is_dir()]):
        out_example = out_results_dir / example_dir.name
        out_example.mkdir(parents=True, exist_ok=True)

        for filename in ["transcript.txt"] + [v[2] for v in DEFAULT_VARIANTS]:
            src = example_dir / filename
            if src.exists():
                shutil.copy2(src, out_example / filename)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build GitHub Pages site for normalization comparisons."
    )
    parser.add_argument(
        "--results",
        default=str(Path.home() / "Desktop" / "normalization_results"),
        help="Path to your normalization_results folder",
    )
    parser.add_argument(
        "--docs",
        default="docs",
        help="Docs output directory (GitHub Pages: /docs)",
    )
    args = parser.parse_args()

    results_dir = Path(args.results).expanduser().resolve()
    docs_dir = Path(args.docs).resolve()

    if not results_dir.exists():
        raise SystemExit(f"Results folder not found: {results_dir}")

    site_results_dir = docs_dir / "results"
    copy_results(results_dir, site_results_dir)

    manifest_rows = build_manifest(results_dir=results_dir, site_results_dir=site_results_dir)
    docs_dir.mkdir(parents=True, exist_ok=True)
    (docs_dir / "manifest.json").write_text(
        json.dumps([asdict(r) for r in manifest_rows], ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Wrote: {docs_dir / 'manifest.json'}")
    print(f"Copied results to: {site_results_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


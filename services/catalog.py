"""Load the synthetic plant and the versioned manuals."""

from __future__ import annotations

import os
from pathlib import Path

import yaml

from services.models import Chunk, Plant


def repo_root() -> Path:
    override = os.environ.get("INDUSTRIAL_REF_ROOT", "").strip()
    if override:
        return Path(override)
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "pyproject.toml").exists() and (parent / "fixtures").exists():
            return parent
    raise FileNotFoundError("repository root not found")


def load_plant(root: Path | None = None) -> Plant:
    base = root or repo_root()
    raw = yaml.safe_load((base / "fixtures" / "plant.yaml").read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("fixtures/plant.yaml must be a mapping")
    return Plant.model_validate(raw)


def load_chunks(root: Path | None = None) -> list[Chunk]:
    base = root or repo_root()
    chunks: list[Chunk] = []
    for path in sorted((base / "fixtures" / "manuals").glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        if not raw.startswith("---"):
            raise ValueError(f"{path.name} is missing frontmatter")
        _marker, front, body = raw.split("---", 2)
        meta = yaml.safe_load(front)
        if not isinstance(meta, dict):
            raise ValueError(f"{path.name} frontmatter must be a mapping")
        chunks.append(Chunk.model_validate({**meta, "text": body.strip()}))
    if not chunks:
        raise ValueError("no manuals found")
    return chunks

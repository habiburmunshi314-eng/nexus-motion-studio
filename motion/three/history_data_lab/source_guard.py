"""Fail-closed source verification and bounded output publication for dormant lab."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE_MANIFEST_SHA256 = "af4d394bf5927ad4fe1bb7b5130fc96c141ad7cbc60a63a3ea1d0bf81d167d20"
MATERIAL_MANIFEST_SHA256 = "b671b23b571fd0443aaaca756e469ba663b04711a6e3f4e3d3f066d85a92452a"

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def checked_json(path: Path, digest: str) -> dict:
    if path.is_symlink() or not path.is_file() or sha(path) != digest:
        raise ValueError("Unverified manifest: " + path.name)
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Invalid manifest schema")
    return data

def verify_sources(root: Path = ROOT) -> dict:
    root = root.resolve()
    meta = checked_json(root / "source_manifest.json", SOURCE_MANIFEST_SHA256)
    files = meta.get("files")
    if meta.get("version") != 1 or not isinstance(files, dict) or len(files) != 6:
        raise ValueError("Invalid source manifest version or file count")
    for name, digest in files.items():
        rel = Path(name)
        path = root / rel
        if rel.is_absolute() or ".." in rel.parts or path.is_symlink() or any(q.is_symlink() for q in path.parents if q != root and q.is_relative_to(root)) or not path.is_file() or sha(path) != digest:
            raise ValueError("Changed pinned source or notice: " + name)
    return meta

def expected_materials(root: Path = ROOT) -> dict:
    meta = checked_json(root / "material_expected_manifest.json", MATERIAL_MANIFEST_SHA256)
    names = meta.get("output")
    if not isinstance(names, dict) or len(names) != 45 or any(Path(n).name != n or not n.endswith(".png") for n in names):
        raise ValueError("Invalid material inventory")
    return meta

def new_output_directory(raw: Path) -> Path:
    """Only a new, explicit directory inside cwd; do not touch any existing path."""
    p = Path(raw)
    if not p.name or p.name in (".", "..") or ".." in p.parts or p.is_symlink():
        raise ValueError("Unsafe output directory")
    root = Path.cwd().resolve()
    destination = (root / p).resolve() if not p.is_absolute() else p.resolve()
    if destination == root or not destination.is_relative_to(root) or destination.exists() or not destination.parent.is_dir():
        raise ValueError("Output must be a new directory under current work directory with an existing parent")
    if any(x.is_symlink() for x in p.absolute().parents if x.resolve().is_relative_to(root)):
        raise ValueError("Symlinked output parent")
    return destination

def publish_stage(stage: Path, dest: Path) -> None:
    """Publish only explicitly staged files into exclusively created directory."""
    import shutil
    dest.mkdir(exist_ok=False)
    written = []
    try:
        for src in sorted(stage.iterdir()):
            if not src.is_file() or src.is_symlink() or Path(src.name).name != src.name:
                raise ValueError("Unexpected staged output")
            target = dest / src.name
            with target.open("xb") as to:
                written.append(target)
                with src.open("rb") as fr:
                    shutil.copyfileobj(fr, to)
    except BaseException:
        for x in written:
            x.unlink(missing_ok=True)
        try:
            dest.rmdir()
        except OSError:
            pass
        raise

"""Data-only generator of pinned CC0 maps. No scene/render integration."""
from __future__ import annotations
import argparse
import ast
import hashlib
import json
import math
from pathlib import Path
import shutil
import tempfile

import numpy as np
from PIL import Image
from source_guard import ROOT, verify_sources, expected_materials, new_output_directory, publish_stage, sha

FUNCTIONS=("gen_stone","gen_plaster","gen_wood","gen_roofs","gen_thatch","gen_soil","gen_planks")

def generate(output: Path) -> dict:
    # Verify embedded source manifest AND exact source byte hashes before AST loading.
    pins=verify_sources()
    expected=expected_materials()
    dest=new_output_directory(output)
    stage=Path(tempfile.mkdtemp(prefix=".history-material-",dir=dest.parent))
    try:
        emitted={}
        allowed=expected["output"]
        env={"np":np,"math":math,"f32":np.float32,"PBR_SETS":{}}
        def write_map(name,arr,data=False):
            file=name+".png"
            if file not in allowed or file in emitted:
                raise ValueError("Unknown or duplicate generated material name: "+file)
            arr=np.asarray(arr)
            if not np.isfinite(arr).all() or arr.shape not in ((512,512),(512,512,3)):
                raise ValueError("Invalid generated material pixels: "+file)
            arr=np.clip(arr,0,1)
            if not data: arr=np.where(arr<=.0031308,12.92*arr,1.055*arr**(1/2.4)-.055)
            Image.fromarray(np.rint(arr*255).astype(np.uint8)).save(stage/file,optimize=True)
            emitted[file]=sha(stage/file)
            if emitted[file]!=allowed[file]:
                raise ValueError("Material digest differs from independently verified result: "+file)
            return arr
        env["write_map"]=write_map
        source_hashes={}
        for name in ("vk_tex.py","vk_texgen.py"):
            rel="upstream/medieval_textures/"+name
            raw=(ROOT/rel).read_bytes()
            digest=hashlib.sha256(raw).hexdigest()
            if digest!=pins["files"][rel]:
                raise ValueError("Source changed before AST loading")
            source_hashes[name]=digest
            parsed=ast.parse(raw,filename=name)
            funcs=ast.Module(body=[n for n in parsed.body if isinstance(n,ast.FunctionDef) and n.name!="write_map"],type_ignores=[])
            # Source definitions are the verified, pinned CC0 upstream only. No top-level
            # upstream import, file operations, Blender initialization or arbitrary source.
            exec(compile(funcs,name,"exec"),env)
        for name in FUNCTIONS: env[name](S=512)
        if emitted!=allowed or source_hashes!=expected["sourceHashes"] or env["PBR_SETS"]!=expected["sets"]:
            raise ValueError("Generated inventory, source or material metadata differs")
        result={"license":"CC0-1.0","sourceRepo":pins["sources"]["medieval"]["repository"],
                "sourceCommit":pins["sources"]["medieval"]["commit"],"sourceHashes":source_hashes,
                "output":emitted,"sets":env["PBR_SETS"]}
        if result!=expected:
            raise ValueError("Material metadata differs from reference")
        (stage/"meta.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
        publish_stage(stage,dest)
        return result
    finally:
        if stage.exists():shutil.rmtree(stage)

def main(argv=None):
    p=argparse.ArgumentParser(description="Generate 45 pinned CC0 procedural maps to a new directory under cwd")
    p.add_argument("--out",required=True,type=Path)
    args=p.parse_args(argv)
    generate(args.out)
    return 0

if __name__=="__main__":
    raise SystemExit(main())

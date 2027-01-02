"""Pinned Night Street candidate. Creates an original procedural city visual only.
No source score, audio, external asset URL or runtime network request is enabled.
"""
from pathlib import Path
import re, subprocess
from prepare_humans import checkout,ROOT
CITY=ROOT/'vendor'/'night-street'
def provision():
    checkout(CITY,'https://github.com/StarKnightt/night-street.git','15685fe5011d4645e27b68e68547912ae7f0f327',['src'])
    if 'MIT License' not in (CITY/'LICENSE').read_text():raise ValueError('Missing source license')
    marker=CITY/'.nexus_city_patch'
    if not marker.exists():
        (CITY/'src/audio/CityAudio.tsx').write_text("export function CityAudio(){return null;}\nexport function footstep(_foot:number){}\n")
        (CITY/'src/app/Gate.tsx').write_text("'use client';\nimport dynamic from 'next/dynamic';\nconst NightStreet=dynamic(()=>import('@/scene/NightStreet'),{ssr:false});\nexport function Gate(){return <NightStreet/>;}\n")
        p=CITY/'src/scene/NightStreet.tsx';s=p.read_text()
        if s.count('dpr={[1, 1.5]}')!=1 or s.count('<Hud />')!=1:raise ValueError('Unexpected city layout')
        p.write_text(s.replace('dpr={[1, 1.5]}','dpr={1}').replace('<Hud />',''))
        p=CITY/'src/world/block.ts';s=p.read_text()
        insert="""\nfunction nexusSeed(base:number):number {\n const value=typeof window==='undefined'?0:Number(new URLSearchParams(window.location.search).get('seed')||0);\n return Number.isInteger(value)&&value>=0&&value<=0xffffffff ? (base ^ value)>>>0 : base;\n}\n"""
        s=s.replace('export function layoutBlock(',insert+'\nexport function layoutBlock(')
        s,n=re.subn(r'seed: (91117|66071|40639|7723|8831|9137|13309|24799|55291|30977)\b',r'seed: nexusSeed(\1)',s)
        if n!=10:raise ValueError('City building seed patch mismatch')
        p.write_text(s)
        p=CITY/'src/world/placement.ts';s=p.read_text()
        old='const rng = makeRng(517339);'
        new='const ns=typeof window==="undefined"?0:Number(new URLSearchParams(window.location.search).get("seed")||0);\n  const rng = makeRng((517339 ^ (Number.isInteger(ns)&&ns>=0&&ns<=0xffffffff?ns:0))>>>0);'
        if s.count(old)!=1:raise ValueError('City prop seed patch mismatch')
        p.write_text(s.replace(old,new))
        p=CITY/'src/scene/Rig.tsx';s=p.read_text()
        if s.count('export type DebugScene = {')!=1 or s.count('const api: DebugScene = {')!=1:raise ValueError('City debug API mismatch')
        s=s.replace('export type DebugScene = {','export type DebugScene = {\n  readonly nexusSeed: number;')
        s=s.replace('const api: DebugScene = {','const api: DebugScene = {\n      nexusSeed: Number(new URLSearchParams(window.location.search).get("seed")||0)>>>0,')
        p.write_text(s)
        marker.write_text('nexus-city-v1\n')
    subprocess.run(['npm','--cache',str(ROOT/'vendor'/'.npm-cache'),'ci','--no-audit','--no-fund'],cwd=CITY,check=True)
if __name__=='__main__':provision()

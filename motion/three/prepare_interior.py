"""World-only pinned MIT seaside rooms, no gameplay, input or audio."""
from pathlib import Path
from prepare_humans import checkout
ROOT=Path(__file__).resolve().parent
DEST=ROOT/'vendor'/'glass-house'
PIN='ba4203e87b83cb0a580ac9c407326e3f9c70ed04'
def provision():
    checkout(DEST,'https://github.com/StarKnightt/glass-house.git',PIN,['src/core','src/world','src/light','src/glass'])
    text=(DEST/'LICENSE').read_text()
    if 'MIT License' not in text or 'Prasenjit (StarKnightt)' not in text:raise ValueError('Unexpected source license')
    assert (DEST/'src/world/rooms.js').exists()
    print('Verified exact source world; no source audio or game imported.')
if __name__=='__main__':provision()

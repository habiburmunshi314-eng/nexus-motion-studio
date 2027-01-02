"""Provision only audited geometry/flight code from MIT Fjord Flight; no audio or art."""
from pathlib import Path
import subprocess
from prepare_humans import checkout
ROOT=Path(__file__).resolve().parent
DEST=ROOT/'vendor'/'fjord-flight'
PIN='25123a9493eaac2ad1c52c00621a700e7b6ce634'
def provision():
    checkout(DEST,'https://github.com/StarKnightt/fjord-flight.git',PIN,['src/plane','src/fjord','src/lib'])
    # The flight module is a root-level src child included by cone sparse checkout.
    assert (DEST/'src/flight.js').is_file()
    text=(DEST/'LICENSE').read_text()
    assert 'MIT License' in text and 'Prasenjit (StarKnightt)' in text
    print('Verified pinned MIT seaplane components; only geometry/flight imported.')
if __name__=='__main__':provision()

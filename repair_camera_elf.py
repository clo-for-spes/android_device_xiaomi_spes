#!/usr/bin/env python3
"""Align relocated ELF64 LOAD data without changing runtime addresses."""
import struct
from pathlib import Path

def repair(path):
    p=Path(path); b=bytearray(p.read_bytes())
    assert b[:6]==b'\x7fELF\x02\x01'
    phoff,shoff=struct.unpack_from('<QQ',b,32)
    phsize,phnum,shsize,shnum=struct.unpack_from('<HHHH',b,54)
    loads=[]
    for i in range(phnum):
        o=phoff+i*phsize;typ=struct.unpack_from('<I',b,o)[0]
        off,addr=struct.unpack_from('<QQ',b,o+8)
        if typ==1 and (off-addr)%4096:loads.append((off,addr))
    if not loads:return
    assert len(loads)==1,loads
    start,addr=loads[0]; delta=(addr-start)%4096
    # All earlier segments must finish before the data being moved.
    for i in range(phnum):
        o=phoff+i*phsize;typ=struct.unpack_from('<I',b,o)[0]
        off=struct.unpack_from('<Q',b,o+8)[0];size=struct.unpack_from('<Q',b,o+32)[0]
        assert typ!=1 or off>=start or off+size<=start
    b[start:start]=bytes(delta)
    newph=phoff+(delta if phoff>=start else 0)
    newsh=shoff+(delta if shoff>=start else 0)
    struct.pack_into('<QQ',b,32,newph,newsh)
    for i in range(phnum):
        o=newph+i*phsize;off=struct.unpack_from('<Q',b,o+8)[0]
        if off>=start:struct.pack_into('<Q',b,o+8,off+delta)
    for i in range(shnum):
        o=newsh+i*shsize;off=struct.unpack_from('<Q',b,o+24)[0]
        if off>=start:struct.pack_into('<Q',b,o+24,off+delta)
    p.write_bytes(b)

if __name__=='__main__':
    import sys
    repair(sys.argv[1])

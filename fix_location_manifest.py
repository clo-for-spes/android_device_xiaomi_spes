#!/usr/bin/env python3
"""Remove the obsolete izat.xt.srv uses-library declaration; preserve all DEX."""
import hashlib
import struct
import sys
import zipfile
from pathlib import Path


def fix(path):
    path = Path(path)
    with zipfile.ZipFile(path) as z:
        entries = [(i, z.read(i)) for i in z.infolist()]
    xml = dict((i.filename, b) for i, b in entries)['AndroidManifest.xml']
    assert struct.unpack_from('<HH', xml) == (3, 8)
    strings = []
    chunks = []
    pos = 8
    removed = depth = 0
    while pos < len(xml):
        kind, header, size = struct.unpack_from('<HHI', xml, pos)
        assert size >= header and pos + size <= len(xml)
        chunk = xml[pos:pos + size]
        if kind == 1:
            count, _, flags, start, _ = struct.unpack_from('<IIIII', chunk, 8)
            def length(offset, wide=False):
                v = struct.unpack_from('<H' if wide else '<B', chunk, offset)[0]
                width, mask = (2, 0x8000) if wide else (1, 0x80)
                if v & mask:
                    other = struct.unpack_from('<H' if wide else '<B', chunk, offset + width)[0]
                    return ((v & (mask - 1)) << (16 if wide else 8)) | other, offset + 2 * width
                return v, offset + width
            for n in range(count):
                off = start + struct.unpack_from('<I', chunk, header + n * 4)[0]
                if flags & 0x100:
                    _, off = length(off)
                    nbytes, off = length(off)
                    strings.append(chunk[off:off+nbytes].decode('utf-8'))
                else:
                    nchars, off = length(off, True)
                    strings.append(chunk[off:off+2*nchars].decode('utf-16le'))
        if depth:
            if kind == 0x102: depth += 1
            if kind == 0x103: depth -= 1
        elif kind == 0x102 and strings[struct.unpack_from('<I', chunk, 20)[0]] == 'uses-library':
            attr_start, attr_size, attr_count = struct.unpack_from('<HHH', chunk, 24)
            drop = False
            for n in range(attr_count):
                a = 16 + attr_start + n * attr_size
                _, name, raw = struct.unpack_from('<III', chunk, a)
                dtype, value = struct.unpack_from('<BI', chunk, a + 15)
                if strings[name] == 'name':
                    text = strings[raw] if raw != 0xffffffff else strings[value] if dtype == 3 else ''
                    drop = text == 'izat.xt.srv'
            if drop:
                depth = 1
                removed += 1
            else:
                chunks.append(chunk)
        else:
            chunks.append(chunk)
        pos += size
    assert depth == 0 and removed <= 1
    if not removed: return
    manifest = bytearray(xml[:8] + b''.join(chunks))
    struct.pack_into('<I', manifest, 4, len(manifest))
    tmp = path.with_suffix('.fixed.apk')
    with zipfile.ZipFile(tmp, 'w') as z:
        for info, data in entries:
            if info.filename.startswith('META-INF/'): continue
            z.writestr(info, manifest if info.filename == 'AndroidManifest.xml' else data)
    with zipfile.ZipFile(tmp) as z:
        for info, data in entries:
            if info.filename.endswith('.dex'):
                assert hashlib.sha256(data).digest() == hashlib.sha256(z.read(info.filename)).digest()
    tmp.replace(path)

if __name__ == '__main__': fix(sys.argv[1])

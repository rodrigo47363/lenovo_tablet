#!/usr/bin/env python3
"""Patch minSdkVersion inside AndroidManifest.xml of an APK (binary XML)."""
import struct, sys, zipfile, shutil

ATTR_MIN = 0x0101020C
NEW_MIN = 30


def parse_string_pool(buf, off, hsize):
    count, _sc, flags, strings_start, _st = struct.unpack_from("<IIIII", buf, off + 8)
    utf8 = bool(flags & 0x100)
    offsets = struct.unpack_from("<%dI" % count, buf, off + hsize)
    base = off + strings_start
    out = []
    for o in offsets:
        p = base + o
        if utf8:
            p += 2 if buf[p] & 0x80 else 1
            ln = buf[p]
            if ln & 0x80:
                ln = ((ln & 0x7f) << 8) | buf[p + 1]
                p += 1
            p += 1
            out.append(buf[p:p + ln].decode("utf-8", "replace"))
        else:
            ln = struct.unpack_from("<H", buf, p)[0]
            p += 2
            if ln & 0x8000:
                ln = ((ln & 0x7fff) << 16) | struct.unpack_from("<H", buf, p)[0]
                p += 2
            out.append(buf[p:p + ln * 2].decode("utf-16-le", "replace"))
    return out


def parse_resmap(buf, off, hsize):
    n = (struct.unpack_from("<I", buf, off + 4)[0] - hsize) // 4
    return list(struct.unpack_from("<%dI" % n, buf, off + hsize))


def patch(buf):
    typ, hsize, size = struct.unpack_from("<HHI", buf, 0)
    assert typ == 3, "not android binary xml"
    off = hsize
    strings, resmap = [], []
    patched = None
    while off < size:
        ctyp, chsize, csize = struct.unpack_from("<HHI", buf, off)
        assert csize > 0, "bad chunk size"
        if ctyp == 0x0001:
            strings = parse_string_pool(buf, off, chsize)
        elif ctyp == 0x0180:
            resmap = parse_resmap(buf, off, chsize)
        elif ctyp == 0x0102:
            name_idx = struct.unpack_from("<I", buf, off + 20)[0]
            name = strings[name_idx] if name_idx < len(strings) else "?"
            if name == "uses-sdk":
                attr_start, attr_size, attr_count = struct.unpack_from("<HHH", buf, off + 24)
                base = off + 16 + attr_start
                for i in range(attr_count):
                    a = base + i * attr_size
                    _ns, aname, _raw, vsize, _res0, dtype, data = struct.unpack_from("<IIIHBBI", buf, a)
                    rid = resmap[aname] if aname < len(resmap) else 0
                    if rid == ATTR_MIN:
                        print(f"  uses-sdk minSdkVersion: {data} -> {NEW_MIN} (type {dtype:#x})")
                        struct.pack_into("<I", buf, a + 16, NEW_MIN)
                        patched = data
        off += csize
    if patched is None:
        raise SystemExit("minSdkVersion attribute not found!")
    return buf


def main(src, dst):
    with zipfile.ZipFile(src) as zin:
        manifest = bytearray(zin.read("AndroidManifest.xml"))

    patch(manifest)

    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w") as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "AndroidManifest.xml":
                data = bytes(manifest)
            if item.filename.upper().startswith("META-INF/") and item.filename.upper().endswith(
                    (".SF", ".RSA", ".DSA", ".EC", ".MF")):
                continue  # old signatures are invalid anyway
            zi = zipfile.ZipInfo(item.filename, date_time=item.date_time)
            zi.compress_type = item.compress_type
            zi.external_attr = item.external_attr
            zi.internal_attr = item.internal_attr
            zi.create_system = item.create_system
            zout.writestr(zi, data)
    print(f"OK -> {dst}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

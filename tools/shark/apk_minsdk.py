#!/usr/bin/env python3
"""Read AndroidManifest.xml minSdk/targetSdk from a remote APK using HTTP Range."""
import io, struct, sys, zipfile, urllib.request

ATTR_MIN = 0x0101020C
ATTR_TARGET = 0x01010270


class HttpRangeFile(io.RawIOBase):
    def __init__(self, url):
        self.url = url
        self.pos = 0
        self.req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "curl/8"})
        with urllib.request.urlopen(self.req) as r:
            self.size = int(r.headers["Content-Length"])
        self._cache = {}

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=io.SEEK_SET):
        if whence == io.SEEK_SET:
            self.pos = off
        elif whence == io.SEEK_CUR:
            self.pos += off
        elif whence == io.SEEK_END:
            self.pos = self.size + off
        return self.pos

    def _fetch(self, start, end):
        key = (start // 65536, end // 65536)
        if key in self._cache:
            data = self._cache[key]
        else:
            req = urllib.request.Request(self.url, headers={
                "User-Agent": "curl/8", "Range": f"bytes={start}-{end}"})
            with urllib.request.urlopen(req) as r:
                data = r.read()
            self._cache[key] = data
            self._cache_start = start if not hasattr(self, "_cache_start") else self._cache_start
        return data

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        if n == 0 or self.pos >= self.size:
            return b""
        start = self.pos
        end = min(self.size, start + n) - 1
        # simple: fetch exactly the needed range, with small alignment cache
        base = (start // 65536) * 65536
        bend = min(self.size, end + 1)
        req = urllib.request.Request(self.url, headers={
            "User-Agent": "curl/8", "Range": f"bytes={base}-{bend-1}"})
        with urllib.request.urlopen(req) as r:
            data = r.read()
        chunk = data[start - base: start - base + (bend - start)]
        self.pos = start + len(chunk)
        return chunk


def parse_string_pool(buf, off, hsize):
    count, style_count, flags, strings_start, _styles_start = struct.unpack_from("<IIIII", buf, off + 8)
    utf8 = bool(flags & 0x100)
    offsets = struct.unpack_from("<%dI" % count, buf, off + hsize)
    base = off + strings_start
    out = []
    for o in offsets:
        p = base + o
        if utf8:
            p += 2 if buf[p] & 0x80 else 1   # skip utf16 length (approx)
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


def parse_axml(buf):
    typ, hsize, size = struct.unpack_from("<HHI", buf, 0)
    assert typ == 3, "not axml"
    off = hsize
    strings, resmap, result = [], [], {}
    while off < size:
        ctyp, chsize, csize = struct.unpack_from("<HHI", buf, off)
        if ctyp == 0x0001:
            strings = parse_string_pool(buf, off, chsize)
        elif ctyp == 0x0180:
            resmap = parse_resmap(buf, off, chsize)
        elif ctyp == 0x0102:  # START_ELEMENT
            name_idx = struct.unpack_from("<I", buf, off + 20)[0]
            attr_start, attr_size, attr_count = struct.unpack_from("<HHH", buf, off + 24)
            name = strings[name_idx] if name_idx < len(strings) else "?"
            if name == "uses-sdk":
                base = off + 16 + attr_start
                for i in range(attr_count):
                    a = base + i * attr_size
                    _ns, aname, _raw, vsize, _res0, dtype, data = struct.unpack_from("<IIIHBBI", buf, a)
                    rid = resmap[aname] if aname < len(resmap) else 0
                    if rid == ATTR_MIN:
                        result["minSdk"] = data
                    elif rid == ATTR_TARGET:
                        result["targetSdk"] = data
        off += csize
    return result


def inspect(url):
    f = HttpRangeFile(url)
    z = zipfile.ZipFile(f)
    data = z.read("AndroidManifest.xml")
    return parse_axml(data)


if __name__ == "__main__":
    for url in sys.argv[1:]:
        try:
            print(url.split("/")[-1], inspect(url), flush=True)
        except Exception as e:
            print(url.split("/")[-1], "ERROR", type(e).__name__, e, flush=True)

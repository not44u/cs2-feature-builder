"""Read local CS2 overview metadata and single-level radar textures, in memory only."""

import base64
import math
import os
import re
import struct
import zlib
from functools import lru_cache
from pathlib import Path

from .recipe import check

BAD = "Unsupported local overview / 无法读取本机雷达图"
MAX = 24 * 1024 * 1024


def installations():
    """Use the standard game location, never a path supplied by a web request."""
    explicit = os.environ.get("CS2FB_CSGO")
    if explicit:
        yield Path(explicit)
        return
    if os.name == "nt":
        import winreg

        try:
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam"
            ) as key:
                steam = Path(winreg.QueryValueEx(key, "SteamPath")[0])
        except OSError:
            return
    else:
        steam = Path.home() / ".local/share/Steam"
    libs = [steam]
    try:
        vdf = steam / "steamapps/libraryfolders.vdf"
        if vdf.stat().st_size < 1024 * 1024:
            text = vdf.read_text(encoding="utf-8", errors="replace")
            libs.extend(
                Path(p.replace("\\\\", "\\"))
                for p in re.findall(r'"path"\s*"([^"]+)"', text)
            )
    except OSError:
        pass
    for root in dict.fromkeys(libs):
        if root.is_absolute() and not str(root).startswith(("\\\\", "//")):
            yield root / "steamapps/common/Counter-Strike Global Offensive/game/csgo"


@lru_cache(maxsize=2)
def directory(path, stamp):
    with path.open("rb") as fh:
        signature, version, size = struct.unpack("<III", fh.read(12))
        check(signature == 0x55AA1234 and version == 2 and 0 < size <= MAX, BAD)
        fh.seek(28)
        tree = fh.read(size)
    check(len(tree) == size, BAD)
    pos = 0

    def word():
        nonlocal pos
        end = tree.index(0, pos)
        value = tree[pos:end]
        pos = end + 1
        return value

    entries = {}
    while ext := word():
        while folder := word():
            wanted = (ext, folder) in (
                (b"txt", b"resource/overviews"),
                (b"vtex_c", b"panorama/images/overheadmaps"),
            )
            while name := word():
                crc, n, index, offset, length, term = struct.unpack_from(
                    "<IHHIIH", tree, pos
                )
                pos += 18
                check(term == 65535 and pos + n <= size, BAD)
                if (
                    wanted
                    and index < 32767
                    and length <= MAX
                    and name.startswith(b"de_")
                ):
                    entries[name + b"." + ext] = (
                        crc,
                        tree[pos : pos + n],
                        index,
                        offset,
                        length,
                    )
                pos += n
    return entries


def read_entry(root, item):
    crc, prefix, index, offset, size = item
    with (root / f"pak01_{index:03}.vpk").open("rb") as fh:
        fh.seek(offset)
        buf = prefix + fh.read(size)
    check(len(buf) == len(prefix) + size and zlib.crc32(buf) == crc, BAD)
    return buf


def unpack_block(block, expected):
    """Bounded raw LZ4 block. Overlapping matches repeat their source pattern."""
    check(0 < expected <= MAX and 0 < len(block) <= MAX, BAD)
    pos = 0
    out = bytearray()

    def length(size):
        nonlocal pos
        if size == 15:
            while True:
                check(pos < len(block), BAD)
                part = block[pos]
                pos += 1
                size += part
                if part != 255:
                    break
        return size

    while pos < len(block):
        token = block[pos]
        pos += 1
        n = length(token >> 4)
        check(pos + n <= len(block) and len(out) + n <= expected, BAD)
        out += block[pos : pos + n]
        pos += n
        if pos == len(block):
            break
        check(pos + 2 <= len(block), BAD)
        gap = block[pos] + 256 * block[pos + 1]
        pos += 2
        n = 4 + length(token & 15)
        check(0 < gap <= len(out) and len(out) + n <= expected, BAD)
        start = len(out) - gap
        if n <= gap:
            out += out[start : start + n]
        else:
            out += (out[start:] * ((n + gap - 1) // gap))[:n]
    check(len(out) == expected, BAD)
    return out


def png(pixels, w):
    """Convert a square BGRA raster into a transparent PNG using the standard library."""

    def chunk(code, data):
        return (
            struct.pack(">I", len(data))
            + code
            + data
            + struct.pack(">I", zlib.crc32(code + data))
        )

    pixels[0::4], pixels[2::4] = pixels[2::4], pixels[0::4]
    raster = b"".join(
        b"\0" + pixels[j : j + 4 * w] for j in range(0, len(pixels), 4 * w)
    )
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w, w, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raster, 2))
        + chunk(b"IEND", b"")
    )


def texture(buf):
    start, version, _, offset, count = struct.unpack_from("<IHHII", buf)
    check(version == 12 and count <= 32 and 16 <= start < len(buf), BAD)
    for i in range(count):
        pos = 8 + offset + 12 * i
        kind, rel, size = struct.unpack_from("<4sII", buf, pos)
        if kind != b"DATA":
            continue
        begin = pos + 4 + rel
        check(size >= 40 and begin + size <= start, BAD)
        w, h, depth, fmt, mips = struct.unpack_from("<HHHBB", buf, begin + 20)
        check(
            w == h and w in (256, 512, 1024, 2048) and depth == mips == 1 and fmt == 28,
            BAD,
        )
        expected = w * h * 4
        body = buf[start:]
        if len(body) == expected:
            pixels = bytearray(body)
        else:
            check(
                size >= 56
                and struct.unpack_from("<4I", buf, begin + size - 16)
                == (1, 8, 1, len(body)),
                BAD,
            )
            pixels = unpack_block(body, expected)
        return base64.b64encode(png(pixels, w)).decode("ascii")
    raise ValueError(BAD)


def metadata(buf):
    text = re.sub(r"//[^\r\n]*", "", buf.decode("utf-8-sig"))

    def num(name, source=text):
        match = re.search(r'"' + name + r'"\s*"([-+.0-9]+)"', source, re.IGNORECASE)
        check(match, BAD)
        value = float(match[1])
        check(math.isfinite(value) and abs(value) <= 65536, BAD)
        return value

    result = {"x": num("pos_x"), "y": num("pos_y"), "scale": num("scale"), "sites": []}
    check(0.01 <= result["scale"] <= 256, BAD)
    for site in "AB":
        if '"bomb' + site + '_x"' in text and '"bomb' + site + '_y"' in text:
            a, b = num("bomb" + site + "_x"), num("bomb" + site + "_y")
            if 0 <= a <= 1 and 0 <= b <= 1:
                result["sites"].append([site, a, b])
    lower = re.search(r'"lower"\s*\{([^}]+)\}', text, re.IGNORECASE)
    upper = re.search(r'"default"\s*\{([^}]+)\}', text, re.IGNORECASE)
    if lower and upper:
        split = num("AltitudeMax", lower[1])
        if split == num("AltitudeMin", upper[1]):
            result["split"] = split
    return result


@lru_cache(maxsize=4)
def read_radar(root, name, stamp):
    entries = directory(root / "pak01_dir.vpk", stamp)
    key = name.encode("ascii")
    result = metadata(read_entry(root, entries[key + b".txt"]))
    for level, suffix in (("main", b""), ("lower", b"_lower")):
        if level == "lower" and "split" not in result:
            continue
        result[level] = texture(
            read_entry(root, entries[key + suffix + b"_radar_psd.vtex_c"])
        )
    return result


def local_radar(name):
    check(isinstance(name, str) and re.fullmatch(r"de_[a-z0-9_]{1,48}", name), BAD)
    reason = "missing"
    for root in installations():
        try:
            path = root / "pak01_dir.vpk"
            if not path.is_file():
                continue
            stat = path.stat()
            return read_radar(root, name, (stat.st_mtime_ns, stat.st_size))
        except (OSError, ValueError, KeyError, struct.error):
            reason = "unsupported"
    return {"reason": reason}

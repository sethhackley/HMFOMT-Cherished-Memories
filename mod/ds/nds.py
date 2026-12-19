"""Reads roms/HMDS.nds (Harvest Moon DS, the European release; it carries the US script too): its files by name."""
import pathlib, struct

ROOT = pathlib.Path(__file__).resolve().parents[2]
ROM = ROOT / "roms/HMDS.nds"
_files = None


def files():
    """{'chara/character.bin': bytes, ...} for all 70 files"""
    global _files
    if _files is None:
        d = ROM.read_bytes()
        fnt, _, fat, _ = struct.unpack_from("<4I", d, 0x40)

        def walk(i, prefix):
            off, first, _ = struct.unpack_from("<IHH", d, fnt + 8 * i)
            p, fid, out = fnt + off, first, {}
            while d[p]:
                n = d[p] & 0x7F; name = d[p + 1:p + 1 + n].decode("latin-1"); p += 1 + n
                if d[p - 1 - n] & 0x80:
                    out |= walk(struct.unpack_from("<H", d, p)[0] & 0xFFF, prefix + name + "/"); p += 2
                else:
                    s, e = struct.unpack_from("<II", d, fat + 8 * fid); out[prefix + name] = d[s:e]; fid += 1
            return out
        _files = walk(0, "")
    return _files


def scripts(name="script/ScriptUS.bin"):
    """The script pack: a list of each script's RIFF bytes (the GBA games' format)"""
    b = files()[name]; n = struct.unpack_from("<I", b, 0)[0]
    offs = [struct.unpack_from("<I", b, 4 + 4 * i)[0] for i in range(n)] + [len(b)]
    return [b[offs[i]:offs[i + 1]] for i in range(n)]


def arm9():
    """The ARM9 program (not compressed in this game), loaded at 0x02000000"""
    d = ROM.read_bytes(); at, _, _, size = struct.unpack_from("<4I", d, 0x20)
    return d[at:at + size]

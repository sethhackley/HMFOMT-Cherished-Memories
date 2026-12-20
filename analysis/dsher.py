"""Test helpers for the DS build (build/fomt-plus-ds.gba): her.py's, on the DS ROM."""
import sys; sys.path.insert(0, '/var/home/Seth/Projects/fomt-plus/analysis')
from sb1 import *
import her, struct


def dsrom(name, patch):
    """her.rom on the DS build"""
    d = bytearray(open(R + 'build/fomt-plus-ds.gba', 'rb').read()); at = len(d) - 0x80000   # free: the DS build's data ends before it (32 MB)
    assert d[at:at + 0x10000] == b'\xff' * 0x10000, 'test scratch space is in use'
    t = struct.unpack_from('<I', d, 0x3F89C)[0] - 0x08000000
    for sid, x in patch.items():
        b = romance.compile_text(x if '#include' in x else her.HEAD % sid + x + '}\n')
        d[at:at + len(b)] = b; struct.pack_into('<I', d, t + 4 * sid, 0x08000000 + at); at = (at + len(b) + 3) & ~3
    p = R + f'build/tmp-{name}.gba'; open(p, 'wb').write(d); return p


def grid(tags, out, w=240, h=160, cols=4):
    from PIL import Image
    import glob
    files = [f for t in tags for f in sorted(glob.glob(R + f'analysis/shots/{t}_*.png'))]
    im = Image.new('RGB', (w * cols, h * ((len(files) + cols - 1) // cols)))
    for i, f in enumerate(files): im.paste(Image.open(f).convert('RGB'), (i % cols * w, i // cols * h))
    im.save(out); return len(files)

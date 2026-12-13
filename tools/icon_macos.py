"""Pack the PNGs produced by --export-logo into a macOS icon."""
from pathlib import Path
import struct

root = Path(__file__).resolve().parents[1]
icons = root / 'assets/icon'
sizes = {'icp4':16, 'icp5':32, 'icp6':64, 'ic07':128, 'ic08':256,
         'ic09':512, 'ic10':1024, 'ic11':32, 'ic12':64, 'ic13':256, 'ic14':512}


def chunk(name, data):
    return struct.pack('>4sI', name.encode(), 8 + len(data)) + data


data = b''.join(chunk(tag, (icons / f'icon_{size}.png').read_bytes())
                for tag, size in sizes.items())
(root / 'platform/apple/AppIcon.icns').write_bytes(chunk('icns', data))

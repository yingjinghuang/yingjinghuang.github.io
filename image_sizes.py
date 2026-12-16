"""Read local image dimensions for the static build, without a runtime dependency."""
from functools import lru_cache
from pathlib import Path
from struct import unpack
from xml.etree import ElementTree


@lru_cache(maxsize=None)
def dimensions(path: Path):
    """Return the artwork's aspect ratio as a pair of source dimensions."""
    if path.suffix == '.svg':
        svg = ElementTree.parse(path).getroot()
        return tuple(map(float, svg.attrib['viewBox'].replace(',', ' ').split()[2:]))
    with path.open('rb') as f:
        header = f.read(30)
        if header.startswith(b'\x89PNG\r\n\x1a\n'):
            return unpack('>II', header[16:24])
        if header[8:12] == b'WEBP':
            kind = header[12:16]
            if kind == b'VP8 ':
                return tuple(v & 0x3fff for v in unpack('<HH', header[26:30]))
            if kind == b'VP8L':
                bits = int.from_bytes(header[21:25], 'little')
                return (bits & 0x3fff) + 1, ((bits >> 14) & 0x3fff) + 1
            if kind == b'VP8X':
                return tuple(int.from_bytes(header[i:i+3], 'little') + 1 for i in (24, 27))
        if header.startswith(b'\xff\xd8'):
            # Skip variable-length JPEG metadata until the start-of-frame marker.
            f.seek(2)
            while f.read(1) == b'\xff':
                marker = f.read(1)
                while marker == b'\xff':
                    marker = f.read(1)
                if marker in (b'\xda', b'\xd9'):
                    break
                size = int.from_bytes(f.read(2), 'big')
                if size < 2:
                    break
                if marker in (b'\xc0', b'\xc1', b'\xc2', b'\xc3'):
                    height, width = unpack('>xHH', f.read(5))
                    return width, height
                f.seek(size - 2, 1)
    raise ValueError(f'Cannot determine image dimensions for {path}')


def image_attrs(path, max_width, max_height):
    """Cap the fallback size even if the stylesheet is unavailable or outdated."""
    width, height = dimensions(path)
    scale = min(max_width / width, max_height / height)
    return f'width="{round(width * scale)}" height="{round(height * scale)}"'

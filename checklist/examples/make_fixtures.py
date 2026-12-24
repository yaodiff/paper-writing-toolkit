#!/usr/bin/env python3
"""生成示例论文所需的最小 PNG 夹具（仅标准库）。

用法：python3 examples/make_fixtures.py
会重建 examples/sample_paper/figures 与 examples/broken_paper/figures 下的图片。
这些图片是自造的简单色块图，不引用任何真实论文图片。
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    raw = chunk_type + data
    crc = zlib.crc32(raw) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + raw + struct.pack(">I", crc)


def make_png(path: Path, width: int, height: int, color=(70, 130, 180)) -> None:
    """生成纯色 PNG（含 IHDR/IDAT/IEND），用于分辨率检查。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    sig = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)  # 8-bit RGB
    row = bytes([0]) + bytes(color) * width
    raw = row * height
    idat = zlib.compress(raw, 9)
    blob = sig + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", idat) + _png_chunk(b"IEND", b"")
    path.write_bytes(blob)


def main() -> None:
    # 正常示例：按 7in 正文宽约 300 dpi 生成 2100x1500。
    make_png(HERE / "sample_paper" / "figures" / "result.png", 2100, 1500, (60, 120, 170))
    # 问题示例：低分辨率 300x200（按单栏 3.5in 仅约 86 dpi）。
    make_png(HERE / "broken_paper" / "figures" / "small.png", 300, 200, (180, 90, 90))
    print("fixtures written")


if __name__ == "__main__":
    main()

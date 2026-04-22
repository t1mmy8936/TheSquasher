#!/usr/bin/env python3
"""
compress.py — Compress files using LZMA (stronger than ZIP).

Usage:
  compress c <inputFile> <outputFile.lz>   compress a file
  compress d <inputFile.lz> <outputFile>   decompress a file
"""

import sys
import os
import lzma
import time
import struct

MAGIC = b"CMPR"   # 4-byte magic header so we know it's our format
VERSION = 1


def compress(input_path: str, output_path: str) -> None:
    in_size = os.path.getsize(input_path)

    with open(input_path, "rb") as f_in, open(output_path, "wb") as f_out:
        # Write header: magic (4) + version (1) + original size (8)
        f_out.write(MAGIC)
        f_out.write(struct.pack("B", VERSION))
        f_out.write(struct.pack("<Q", in_size))  # little-endian uint64

        # LZMA with preset=9 (maximum compression, equivalent to xz -9 / 7-zip Ultra)
        lzma_filters = [
            {
                "id": lzma.FILTER_LZMA2,
                "preset": lzma.PRESET_EXTREME | 9,
            }
        ]
        data = f_in.read()
        compressed = lzma.compress(data, format=lzma.FORMAT_RAW, filters=lzma_filters)
        f_out.write(compressed)

    out_size = os.path.getsize(output_path)
    return in_size, out_size


def decompress(input_path: str, output_path: str) -> tuple:
    with open(input_path, "rb") as f_in:
        magic = f_in.read(4)
        if magic != MAGIC:
            raise ValueError("Not a valid compressed file (bad magic bytes).")

        (version,) = struct.unpack("B", f_in.read(1))
        if version != VERSION:
            raise ValueError(f"Unsupported file version: {version}.")

        (original_size,) = struct.unpack("<Q", f_in.read(8))

        compressed_data = f_in.read()

    lzma_filters = [
        {
            "id": lzma.FILTER_LZMA2,
            "preset": lzma.PRESET_EXTREME | 9,
        }
    ]
    data = lzma.decompress(compressed_data, format=lzma.FORMAT_RAW, filters=lzma_filters)

    with open(output_path, "wb") as f_out:
        f_out.write(data)

    in_size = os.path.getsize(input_path)
    out_size = os.path.getsize(output_path)
    return in_size, out_size


def human_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)

    mode = sys.argv[1].lower()
    input_path = sys.argv[2]
    output_path = sys.argv[3]

    if not os.path.isfile(input_path):
        print(f"Error: File not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    if os.path.abspath(input_path) == os.path.abspath(output_path):
        print("Error: Input and output paths must be different.", file=sys.stderr)
        sys.exit(1)

    try:
        start = time.perf_counter()

        if mode == "c":
            in_size, out_size = compress(input_path, output_path)
            elapsed_ms = (time.perf_counter() - start) * 1000
            ratio = (out_size / in_size * 100) if in_size > 0 else 0
            print(
                f"Compressed:   {human_size(in_size):>10}  ->  {human_size(out_size):>10}"
                f"  ({ratio:.1f}%)  in {elapsed_ms:.0f} ms"
            )
            if out_size >= in_size:
                print(
                    "Note: Output is not smaller than the input — "
                    "the file may already be compressed (e.g. JPEG, MP4, ZIP)."
                )

        elif mode == "d":
            in_size, out_size = decompress(input_path, output_path)
            elapsed_ms = (time.perf_counter() - start) * 1000
            print(
                f"Decompressed: {human_size(in_size):>10}  ->  {human_size(out_size):>10}"
                f"  in {elapsed_ms:.0f} ms"
            )

        else:
            print("Error: Mode must be 'c' (compress) or 'd' (decompress).", file=sys.stderr)
            # Clean up any partial output
            if os.path.exists(output_path):
                os.remove(output_path)
            sys.exit(1)

    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        if os.path.exists(output_path):
            os.remove(output_path)
        sys.exit(1)


if __name__ == "__main__":
    main()

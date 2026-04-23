# compress-tool

A collection of file compression utilities available as a CLI or a desktop GUI.

---

## Tools

### The Squasher (GUI)

A Ghostbusters-themed desktop app for compressing and decompressing files. Built with Python and Tkinter.

- Dark Ghostbusters-style UI
- Compresses to standard `.xz` format (decompressible by any OS or 7-Zip on Windows)
- Uses LZMA2 at maximum compression (`preset=9 | EXTREME`)
- Drag-and-drop style file picker with auto-filled output paths
- Progress bar and status feedback

**Run from source:**
```bash
python3 squasher.py
```

**Build a standalone executable (macOS/Linux):**
```bash
bash build.sh
# Output: dist/TheSquasher
```

---

### compress.py (Python CLI)

Command-line file compressor/decompressor using LZMA. Outputs a custom `.lz` format with a `CMPR` magic header and version byte, so files written by this tool can be validated on read.

**Usage:**
```bash
python3 compress.py c <inputFile> <outputFile.lz>   # compress
python3 compress.py d <inputFile.lz> <outputFile>   # decompress
```

**Example output:**
```
Compressed:     10.0 MB  ->   3.2 MB  (32.0%)  in 1842 ms
```

---

### compress (C# / .NET CLI)

A .NET 8 command-line tool that compresses and decompresses files using Brotli at maximum compression. Outputs `.br` files.

**Build:**
```bash
dotnet build
# or
dotnet publish -c Release
```

**Usage:**
```bash
compress c <inputFile> <outputFile.br>   # compress
compress d <inputFile.br> <outputFile>   # decompress
```

**Example output:**
```
Compressed:      10,000,000 bytes  ->       3,200,000 bytes  (32.0%)  in 1842 ms
```

> Note: If the output file is not smaller than the input, a warning is shown — this is expected for files that are already compressed (e.g. JPEG, MP4, ZIP).

---

## Requirements

| Tool | Requirement |
|---|---|
| `squasher.py` | Python 3.x (stdlib only — `tkinter`, `lzma`) |
| `compress.py` | Python 3.x (stdlib only — `lzma`) |
| `compress` (.NET) | .NET 8 SDK |
| Build script | PyInstaller (`pip install pyinstaller`) |

#!/usr/bin/env python3
"""THE SQUASHER — Ghostbusters-themed maximum-compression file squasher.
Outputs standard .xz files decompressible by any OS or 7-zip on Windows.
"""

import tkinter as tk
from tkinter import ttk, filedialog
import lzma
import os
import threading
import time

# ── Ghostbusters palette ──────────────────────────────────────────────────────
BG       = "#0D0D0D"   # near-black
CARD     = "#1A1A1A"
PANEL    = "#252525"
RED      = "#E8000D"   # Ghostbusters red
RED_LIT  = "#FF2020"
SLIME    = "#76EE00"   # proton-pack slime green
WHITE    = "#F5F5F5"
LGRAY    = "#999999"
GRAY     = "#555555"
ORANGE   = "#FF8C00"

FONT_TITLE  = ("Impact", 40, "bold")
FONT_HERO   = ("Impact", 14)
FONT_MODE   = ("Impact", 14)
FONT_LABEL  = ("Impact", 11)
FONT_BODY   = ("Helvetica Neue", 11)
FONT_MONO   = ("Courier New", 10)
FONT_SMALL  = ("Helvetica Neue", 9)
FONT_BTN    = ("Impact", 18)


class SquasherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("THE SQUASHER")
        self.configure(bg=BG)
        self.resizable(False, False)

        self.input_path  = tk.StringVar()
        self.output_path = tk.StringVar()
        self.mode        = tk.StringVar(value="compress")
        self.status_text = tk.StringVar(value="Ready to squash.")
        self.progress    = tk.DoubleVar(value=0)

        self._build_ui()
        self._center_window()

    def _center_window(self):
        self.update_idletasks()
        w, h = 560, 700
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")

    # ── UI construction ────────────────────────────────────────────────────────

    def _build_ui(self):
        # Header
        hdr = tk.Frame(self, bg=BG)
        hdr.pack(fill="x", pady=(28, 0))

        tk.Label(hdr, text="👻", font=("Helvetica", 52),
                 bg=BG, fg=WHITE).pack()
        tk.Label(hdr, text="THE SQUASHER",
                 font=FONT_TITLE, bg=BG, fg=RED).pack()
        tk.Label(hdr, text="WHO YA GONNA CALL FOR SMALLER FILES?",
                 font=FONT_HERO, bg=BG, fg=LGRAY).pack(pady=(2, 0))

        # Red divider
        tk.Frame(self, bg=RED, height=2).pack(fill="x", padx=30, pady=(14, 0))

        # Mode toggle buttons
        mode_row = tk.Frame(self, bg=BG)
        mode_row.pack(pady=(16, 0))
        self._squash_btn   = self._make_mode_btn(mode_row, "⚡ SQUASH",   "compress",   0)
        self._unsquash_btn = self._make_mode_btn(mode_row, "👻 UNSQUASH", "decompress", 1)
        self._refresh_mode_buttons()

        # Input / Output file rows
        self._file_row("INPUT FILE",  self.input_path,  self._browse_input,  top=20)
        self._file_row("OUTPUT FILE", self.output_path, self._browse_output, top=14)

        # Action button
        self.action_btn = tk.Button(
            self, text="⚡  SQUASH IT",
            font=FONT_BTN,
            bg=RED, fg=WHITE,
            activebackground=RED_LIT, activeforeground=WHITE,
            relief="flat", bd=0, cursor="hand2",
            padx=30, pady=14,
            command=self._run,
        )
        self.action_btn.pack(pady=(24, 0))
        self.action_btn.bind("<Enter>", lambda _: self.action_btn.configure(bg=RED_LIT))
        self.action_btn.bind("<Leave>", lambda _: self.action_btn.configure(bg=RED))

        # Progress bar
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Ghost.Horizontal.TProgressbar",
            troughcolor=PANEL, background=SLIME,
            bordercolor=BG, lightcolor=SLIME, darkcolor=SLIME,
            thickness=14,
        )
        prog_wrap = tk.Frame(self, bg=BG)
        prog_wrap.pack(fill="x", padx=40, pady=(22, 0))
        ttk.Progressbar(
            prog_wrap, variable=self.progress,
            style="Ghost.Horizontal.TProgressbar",
            maximum=100, length=480, mode="determinate",
        ).pack()

        # Status
        self.status_lbl = tk.Label(
            self, textvariable=self.status_text,
            font=FONT_BODY, bg=BG, fg=LGRAY,
            wraplength=480, justify="center",
        )
        self.status_lbl.pack(pady=(10, 0))

        # Footer
        tk.Frame(self, bg=RED, height=2).pack(fill="x", padx=30, pady=(22, 0))
        tk.Label(
            self, text="LZMA · Maximum Compression · Standard .xz Format",
            font=FONT_SMALL, bg=BG, fg=LGRAY,
        ).pack(pady=(6, 14))

    def _make_mode_btn(self, parent, label, value, col):
        btn = tk.Button(
            parent, text=label, font=FONT_MODE,
            width=13, pady=8, relief="flat", bd=0, cursor="hand2",
            command=lambda v=value: self._set_mode(v),
        )
        btn.grid(row=0, column=col, padx=6)
        return btn

    def _refresh_mode_buttons(self):
        m = self.mode.get()
        self._squash_btn.configure(
            bg=RED   if m == "compress"   else GRAY,
            fg=WHITE,
        )
        self._unsquash_btn.configure(
            bg=RED   if m == "decompress" else GRAY,
            fg=WHITE,
        )

    def _set_mode(self, value):
        self.mode.set(value)
        self._refresh_mode_buttons()
        if hasattr(self, "action_btn"):
            self.action_btn.configure(
                text="⚡  SQUASH IT" if value == "compress" else "👻  UNSQUASH IT"
            )
        # Auto-update output extension if input is already set
        inp = self.input_path.get()
        if inp:
            self._auto_fill_output(inp)

    def _file_row(self, title, var, cmd, top=12):
        outer = tk.Frame(self, bg=BG)
        outer.pack(fill="x", padx=40, pady=(top, 0))
        tk.Label(outer, text=title, font=FONT_LABEL, bg=BG, fg=LGRAY).pack(anchor="w")
        row = tk.Frame(outer, bg=PANEL, padx=10, pady=8)
        row.pack(fill="x")
        tk.Entry(
            row, textvariable=var, font=FONT_MONO,
            bg=PANEL, fg=WHITE, insertbackground=WHITE,
            relief="flat", bd=0,
        ).pack(side="left", fill="x", expand=True)
        tk.Button(
            row, text="Browse", font=FONT_SMALL,
            bg="#444444", fg=WHITE, activebackground="#666666",
            relief="flat", bd=0, padx=8, pady=4, cursor="hand2",
            command=cmd,
        ).pack(side="right", padx=(6, 0))

    # ── File browsing ──────────────────────────────────────────────────────────

    def _browse_input(self):
        path = filedialog.askopenfilename(title="Select file to process")
        if path:
            self.input_path.set(path)
            self._auto_fill_output(path)

    def _auto_fill_output(self, inp):
        if self.mode.get() == "compress":
            self.output_path.set(inp + ".xz")
        else:
            self.output_path.set(inp[:-3] if inp.endswith(".xz") else inp + ".out")

    def _browse_output(self):
        if self.mode.get() == "compress":
            path = filedialog.asksaveasfilename(
                title="Save compressed file as",
                defaultextension=".xz",
                filetypes=[("XZ compressed", "*.xz"), ("All files", "*.*")],
            )
        else:
            path = filedialog.asksaveasfilename(title="Save decompressed file as")
        if path:
            self.output_path.set(path)

    # ── Run ────────────────────────────────────────────────────────────────────

    def _run(self):
        inp = self.input_path.get().strip()
        out = self.output_path.get().strip()

        if not inp:
            return self._set_status("⚠  Please select an input file.", ORANGE)
        if not out:
            return self._set_status("⚠  Please set an output path.", ORANGE)
        if not os.path.isfile(inp):
            return self._set_status(f"⚠  File not found: {inp}", ORANGE)
        if os.path.abspath(inp) == os.path.abspath(out):
            return self._set_status("⚠  Input and output must be different paths.", ORANGE)

        self.action_btn.configure(state="disabled")
        self.progress.set(0)
        self._set_status("⚙  Working...", LGRAY)
        threading.Thread(target=self._worker, args=(inp, out), daemon=True).start()

    def _worker(self, inp, out):
        mode = self.mode.get()
        try:
            start = time.perf_counter()
            if mode == "compress":
                self._compress(inp, out)
            else:
                self._decompress(inp, out)
            elapsed_ms = (time.perf_counter() - start) * 1000
            in_sz  = os.path.getsize(inp)
            out_sz = os.path.getsize(out)

            if mode == "compress":
                pct = (1 - out_sz / in_sz) * 100 if in_sz > 0 else 0
                msg = (f"✓  Squashed: {self._human(in_sz)} → {self._human(out_sz)}"
                       f"  ({pct:.1f}% smaller)  in {elapsed_ms:.0f} ms")
                if out_sz >= in_sz:
                    msg += "\n⚠  File couldn't be made smaller (likely already compressed)."
            else:
                msg = (f"✓  Unsquashed: {self._human(in_sz)} → {self._human(out_sz)}"
                       f"  in {elapsed_ms:.0f} ms")

            self.after(0, lambda m=msg: self._done(m, SLIME))
        except Exception as exc:
            if os.path.exists(out):
                try: os.remove(out)
                except: pass
            self.after(0, lambda e=str(exc): self._done(f"✗  Error: {e}", RED_LIT))

    def _compress(self, inp, out):
        filters = [{"id": lzma.FILTER_LZMA2, "preset": lzma.PRESET_EXTREME | 9}]
        with open(inp, "rb") as f:
            data = f.read()
        self.after(0, lambda: self.progress.set(40))
        compressed = lzma.compress(data, format=lzma.FORMAT_XZ, filters=filters)
        self.after(0, lambda: self.progress.set(90))
        with open(out, "wb") as f:
            f.write(compressed)
        self.after(0, lambda: self.progress.set(100))

    def _decompress(self, inp, out):
        with open(inp, "rb") as f:
            data = f.read()
        self.after(0, lambda: self.progress.set(40))
        decompressed = lzma.decompress(data, format=lzma.FORMAT_AUTO)
        self.after(0, lambda: self.progress.set(90))
        with open(out, "wb") as f:
            f.write(decompressed)
        self.after(0, lambda: self.progress.set(100))

    def _done(self, message, color):
        self._set_status(message, color)
        self.action_btn.configure(state="normal")

    def _set_status(self, text, color=LGRAY):
        self.status_lbl.configure(fg=color)
        self.status_text.set(text)

    @staticmethod
    def _human(n):
        for unit in ("B", "KB", "MB", "GB"):
            if n < 1024:
                return f"{n:.1f} {unit}"
            n /= 1024
        return f"{n:.1f} TB"


if __name__ == "__main__":
    app = SquasherApp()
    app.mainloop()

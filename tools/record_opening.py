"""New Avalon opening booth. Run with Windows Python 3 and Tk, or --list anywhere."""

import argparse
import ctypes as ct
import io
import json
import os
import re
import sys
import tempfile
import time
import wave
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT / "scripts/story"
OUT = ROOT / "data/story/opening"
RATE = 48000
SAMPLE_BYTES = 2


@dataclass(frozen=True)
class Cue:
    name: str
    role: str
    start: int  # All times in milliseconds
    length: int
    lines: tuple

    def summary(self):
        return (f"{self.role}    {self.start / 1000:.1f}–{(self.start + self.length) / 1000:.1f} s"
                f"    ({self.length / 1000:.1f} s)    {self.name}.wav")


def read_cues(folder=STORY):
    """Read the game's two data literals without executing any game code."""
    def constant(file, name):
        text = (folder / file).read_text(encoding="utf-8")
        match = re.search(r"^const\s+" + name + r"\s*=\s*(.+?^[\]}])", text, re.M | re.S)
        if not match:
            raise ValueError(f"Missing {name} in {file}")
        data = re.sub(r'("who"\s*:\s*)RADIO\b', r'\1"Radio host"', match[1])
        return json.loads(data)

    cuts = constant("avalon_opening.gd", "CUTS")
    takes = constant("opening_audio.gd", "TAKES")
    cues, lines = [], []
    position = end = 0
    for cut in cuts:
        if cut["id"] in takes:
            if lines:
                raise ValueError(f"Overlapping voice cues at {cut['id']}")
            key, seconds = takes[cut["id"]]
            if not re.fullmatch("[a-z0-9_-]+", key):
                raise ValueError(f"Invalid take name {key!r}")
            start, end = position, position + round(1000 * seconds)
            actor = cut["who"]
        if "line" in cut:
            if position >= end or cut["who"] != actor:
                raise ValueError(f"Check the voice assignment for {cut['id']}")
            lines.append((position - start, cut["line"]))
        position += round(1000 * cut["seconds"])
        if lines and position >= end:
            if position != end:
                raise ValueError(f"Duration for {key} does not match the edit")
            role = "Player" if actor == "{you}" else actor
            cues.append(Cue(key, role, start, end - start, tuple(lines)))
            lines = []
    if lines or not cues or len({c.name for c in cues}) != len(takes):
        raise ValueError("Check the cue names and durations in opening_audio.gd")
    return cues


def make_wav(pcm):
    if len(pcm) < 2 or len(pcm) % SAMPLE_BYTES:
        raise ValueError("No complete samples. Check the input device and try again.")
    if not any(pcm):
        raise ValueError("The input was silent. Check the microphone mute switch and try again.")
    output = io.BytesIO()
    with wave.open(output, "wb") as writer:
        writer.setparams((1, SAMPLE_BYTES, RATE, 0, "NONE", ""))
        writer.writeframes(pcm)
    return output.getvalue()


def save_take(path, data, replace=False):
    """Stage beside the destination. Archive an existing take only after confirmation."""
    path.parent.mkdir(parents=True, exist_ok=True)
    backup = None
    tmp = tempfile.NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False)
    pending = Path(tmp.name)
    try:
        with tmp:
            tmp.write(data)
        if path.exists():
            if not replace:
                raise FileExistsError(f"{path.name} already exists. Review it before replacing.")
            archive = path.parent / ".previous"
            archive.mkdir(exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            backup = archive / f"{path.stem}-{stamp}.wav"
            with backup.open("xb") as old:
                old.write(path.read_bytes())
            pending.replace(path)
        elif os.name == "nt":
            pending.rename(path)  # Windows rename fails if another instance saved first.
        else:
            os.link(pending, path)
    finally:
        pending.unlink(missing_ok=True)
    return backup


# WinMM uses DWORD for byte counts and DWORD_PTR for opaque pointer-sized fields.
class WaveFormat(ct.Structure):
    _pack_ = 1
    _fields_ = [("tag", ct.c_uint16), ("channels", ct.c_uint16), ("rate", ct.c_uint32),
                ("bytes_per_second", ct.c_uint32), ("align", ct.c_uint16),
                ("bits", ct.c_uint16), ("extra", ct.c_uint16)]


class WaveHeader(ct.Structure):
    _fields_ = [("data", ct.c_void_p), ("capacity", ct.c_uint32), ("used", ct.c_uint32),
                ("user", ct.c_size_t), ("flags", ct.c_uint32), ("loops", ct.c_uint32),
                ("next", ct.c_void_p), ("reserved", ct.c_size_t)]


class Audio:
    """One bounded input buffer per take, polled from Tk. No background listener."""
    def __init__(self):
        self.mm = ct.WinDLL("winmm")
        ptr, uint, word = ct.c_void_p, ct.c_uint, ct.c_size_t
        self.mm.waveInOpen.argtypes = [ct.POINTER(ptr), uint, ct.POINTER(WaveFormat), word, word, uint]
        for name in ("waveInPrepareHeader", "waveInAddBuffer", "waveInUnprepareHeader"):
            getattr(self.mm, name).argtypes = [ptr, ct.POINTER(WaveHeader), uint]
        for name in ("waveInStart", "waveInStop", "waveInReset", "waveInClose"):
            getattr(self.mm, name).argtypes = [ptr]
        self.mm.waveInGetErrorTextW.argtypes = [uint, ct.c_wchar_p, uint]
        self.mm.PlaySoundW.argtypes = [ptr, ptr, uint]
        self.handle = ptr()
        self.prepared = False
        self.playback = None

    def check(self, result):
        if result:
            text = ct.create_unicode_buffer(256)
            self.mm.waveInGetErrorTextW(result, text, len(text))
            raise OSError(text.value or f"WinMM input error {result}")

    def start(self, length):
        self.close()
        fmt = WaveFormat(1, 1, RATE, RATE * SAMPLE_BYTES, SAMPLE_BYTES, 16, 0)
        self.buffer = ct.create_string_buffer(round(RATE * length / 1000) * SAMPLE_BYTES)
        self.header = WaveHeader(ct.addressof(self.buffer), len(self.buffer))
        self.check(self.mm.waveInOpen(ct.byref(self.handle), 0xFFFFFFFF, ct.byref(fmt), 0, 0, 0))
        try:
            params = self.handle, ct.byref(self.header), ct.sizeof(self.header)
            self.check(self.mm.waveInPrepareHeader(*params))
            self.prepared = True
            self.check(self.mm.waveInAddBuffer(*params))
            self.check(self.mm.waveInStart(self.handle))
        except Exception:
            self.close()
            raise

    def finish(self):
        try:
            self.check(self.mm.waveInStop(self.handle))
        finally:
            self.close()
        return make_wav(self.buffer.raw[:self.header.used])

    def close(self):
        if self.playback is not None:
            self.mm.PlaySoundW(None, None, 0)
            self.playback = None
        if self.handle:
            reset = self.mm.waveInReset(self.handle)
            unprepare = 0
            if self.prepared:
                unprepare = self.mm.waveInUnprepareHeader(
                    self.handle, ct.byref(self.header), ct.sizeof(self.header))
                self.prepared = bool(unprepare)
            self.check(self.mm.waveInClose(self.handle))
            self.handle = ct.c_void_p()
            self.prepared = False
            self.check(reset or unprepare)

    def play(self, data):
        with wave.open(io.BytesIO(data), "rb") as clip:
            ms = round(1000 * clip.getnframes() / clip.getframerate())
        # SND_MEMORY | SND_NODEFAULT | SND_ASYNC. Keep the bytes alive until Stop.
        self.playback = ct.create_string_buffer(data)
        if not self.mm.PlaySoundW(self.playback, None, 0x0004 | 0x0002 | 0x0001):
            self.playback = None
            raise OSError("Windows could not play this WAV.")
        return ms


class Booth:
    def __init__(self, root, cues, audio):
        from tkinter import ttk
        self.root, self.cues, self.audio = root, cues, audio
        self.drafts = {}
        self.mode = ""
        self.timer = None
        root.title("New Avalon   /   Opening voices")
        root.protocol("WM_DELETE_WINDOW", self.quit)
        root.bind("<Escape>", lambda event: self.stop())
        frame = ttk.Frame(root, padding=22)
        frame.pack(fill="both", expand=True)
        self.heading = ttk.Label(frame, font=("Segoe UI", 16, "bold"))
        self.heading.pack(anchor="w", pady=(0, 10))
        self.menu = ttk.Combobox(frame, state="readonly", width=65, font=("Segoe UI", 12))
        self.menu.pack(fill="x")
        self.menu.bind("<<ComboboxSelected>>", lambda event: self.refresh())
        self.lines = []
        for i in range(max(len(cue.lines) for cue in cues)):
            line = ttk.Label(frame, font=("Segoe UI", 16), wraplength=580, padding=(10, 6))
            line.pack(anchor="w", fill="x", pady=(8, 0))
            self.lines.append(line)
        self.bar = ttk.Progressbar(frame)
        self.bar.pack(fill="x", pady=(14, 6))
        self.status = ttk.Label(frame, font=("Segoe UI", 11, "bold"), wraplength=600)
        self.status.pack(anchor="w")
        row = ttk.Frame(frame)
        row.pack(fill="x", pady=(14, 12))
        self.buttons = []
        for i, (name, callback) in enumerate([
            ("Record", self.record), ("Stop", self.stop),
            ("Play take", lambda: self.play(False)), ("Play saved", lambda: self.play(True)),
            ("Save take", self.save),
        ]):
            row.columnconfigure(i, weight=1)
            button = ttk.Button(row, text=name, command=callback, padding=7)
            button.grid(row=0, column=i, sticky="ew", padx=3)
            self.buttons.append(button)
        ttk.Label(frame, text="Record starts a two-second countdown. Read each highlighted line.\n"
                  "The mic stops at the end of the cue or when you press Stop or Esc.\n"
                  "Drafts stay in memory until saved. WAV • 48 kHz • 16-bit mono").pack(anchor="w")
        self.refresh()

    @property
    def cue(self):
        return self.cues[max(0, self.menu.current())]

    @property
    def path(self):
        return OUT / (self.cue.name + ".wav")

    def refresh(self, message=""):
        index = max(0, self.menu.current())
        entries, saved = [], 0
        for cue in self.cues:
            exists = (OUT / (cue.name + ".wav")).is_file()
            saved += int(exists)
            tag = "Draft" if cue.name in self.drafts else "Saved" if exists else "Open"
            entries.append(f"{tag}    /    {cue.summary()}")
        self.heading.configure(text=f"Opening voices     {saved} of {len(entries)} saved")
        self.menu.configure(values=entries, state="disabled" if self.mode else "readonly")
        self.menu.current(index)
        for i, label in enumerate(self.lines):
            if i < len(self.cue.lines):
                at, text = self.cue.lines[i]
                label.configure(text=f"+{at / 1000:.1f}s    {text}", background="#e7edf3", foreground="#13283a")
            else:
                label.configure(text="", background="#e7edf3")
        draft = self.cue.name in self.drafts
        self.buttons[0].configure(text="Retake" if draft or self.path.is_file() else "Record")
        allowed = (False, True, False, False, False) if self.mode else (True, False, draft, self.path.is_file(), draft)
        for button, enabled in zip(self.buttons, allowed):
            button.configure(state="normal" if enabled else "disabled")
        self.bar.configure(value=0, maximum=self.cue.length)
        self.status.configure(text=message or ("Unsaved take. Play it back or save it." if draft else "Ready. Microphone off."))

    def record(self):
        from tkinter import messagebox
        if self.cue.name in self.drafts and not messagebox.askyesno(
                "Retake", "Replace the unsaved take after a successful recording?", default="no"):
            return
        self.mode = "count"
        self.refresh()
        self.started = time.monotonic()
        self.tick()

    def play(self, saved):
        try:
            data = self.path.read_bytes() if saved else self.drafts[self.cue.name]
            self.play_ms = self.audio.play(data)
        except (OSError, wave.Error, EOFError, ValueError) as exc:
            self.refresh(f"Cannot play this take. {exc}")
            return
        self.mode = "play"
        self.refresh()
        self.started = time.monotonic()
        self.tick()

    def tick(self):
        self.timer = None
        elapsed = int(1000 * (time.monotonic() - self.started))
        if self.mode == "count" and elapsed >= 2000:
            try:
                self.audio.start(self.cue.length)
            except OSError as exc:
                self.mode = ""
                self.refresh(f"Check the Windows default input and microphone permissions. {exc}")
                return
            self.mode = "record"
            self.started, elapsed = time.monotonic(), 0
        if self.mode == "count":
            self.status.configure(text=f"Get ready… {2 - elapsed // 1000}     Microphone off.")
        else:
            recording = self.mode == "record"
            duration = self.cue.length if recording else self.play_ms
            if elapsed >= duration or (recording and self.audio.header.flags & 1):  # WHDR_DONE
                self.stop()
                return
            active = max(i for i, (at, _) in enumerate(self.cue.lines) if at <= elapsed)
            for i, label in enumerate(self.lines):
                label.configure(background="#ffe1a0" if i == active else "#e7edf3")
            self.bar.configure(value=elapsed)
            action = "RECORDING" if recording else "Playing"
            self.status.configure(text=f"{action}     {(duration - elapsed) / 1000:.1f} s left")
        self.timer = self.root.after(25, self.tick)

    def stop(self):
        if not self.mode:
            return
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        message = ""
        try:
            if self.mode == "record":
                self.drafts[self.cue.name] = self.audio.finish()
            else:
                self.audio.close()
        except (OSError, ValueError) as exc:
            message = str(exc)
        self.mode = ""
        self.refresh(message)

    def save(self):
        from tkinter import messagebox
        replace = self.path.exists()
        if replace and not messagebox.askyesno(
            "Keep a backup and replace?", f"Replace {self.path.name}?\n"
            "The previous WAV will be kept in data/story/opening/.previous/.", default="no"
        ):
            return
        try:
            backup = save_take(self.path, self.drafts[self.cue.name], replace)
        except OSError as exc:
            self.refresh(f"Save failed. The draft is still here. {exc}")
            return
        del self.drafts[self.cue.name]
        note = f"Saved data/story/opening/{self.path.name}"
        self.refresh(note + (f"   •   Backup in .previous/{backup.name}" if backup else ""))

    def quit(self):
        from tkinter import messagebox
        self.stop()
        if self.drafts and not messagebox.askyesno(
            "Unsaved recordings", "Close and discard these drafts?\n" + ", ".join(self.drafts), default="no"
        ):
            return
        self.root.destroy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="Print all timed lines without opening the booth.")
    args = parser.parse_args()
    if not args.list and sys.platform != "win32":
        print("Recording needs Windows 11 and Python 3 with Tk. Use --list here to review the lines.", file=sys.stderr)
        return 1
    try:
        cues = read_cues()
    except (OSError, ValueError, KeyError) as exc:
        print(f"Cannot read opening cues. Check the project files. {exc}", file=sys.stderr)
        return 1
    if args.list:
        for cue in cues:
            print(cue.summary())
            for at, text in cue.lines:
                print(f"    +{at / 1000:.1f}s    {text}")
        return 0
    try:
        import tkinter as tk
    except ImportError:
        print("Install the Tcl/Tk option in the Windows Python installer to use the booth.", file=sys.stderr)
        return 1
    audio = Audio()
    try:
        root = tk.Tk()
        Booth(root, cues, audio)
        root.mainloop()
    finally:
        audio.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())

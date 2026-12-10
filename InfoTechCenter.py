from datetime import datetime
import io
import math
import os
import platform
import random
import shutil
import struct
import subprocess
import tempfile
import threading
import time
import tkinter as tk
import wave

VERSION = "v1.2"

try:
    import winsound  # type: ignore

    HAS_WINSOUND = True
except ImportError:
    winsound = None
    HAS_WINSOUND = False

# 1999 Toyota 4Runner TRD dark theme
BG_MAIN = "#0E0F12"
BG_CARD = "#17191F"
BG_CARD_ALT = "#1D2028"
BORDER_SUBTLE = "#2A2E39"
TOYOTA_RED = "#EB0A1E"
TOYOTA_RED_DARK = "#B50717"
TEXT_PRIMARY = "#F8FAFC"
TEXT_MUTED = "#94A3B8"
ACCENT_BLUE = "#38BDF8"
GREEN_OK = "#22C55E"
AMBER_WARN = "#F59E0B"

SAMPLE_RATE = 22050

NOTE_SEMITONES = {
    "C": -9,
    "C#": -8,
    "Db": -8,
    "D": -7,
    "D#": -6,
    "Eb": -6,
    "E": -5,
    "F": -4,
    "F#": -3,
    "Gb": -3,
    "G": -2,
    "G#": -1,
    "Ab": -1,
    "A": 0,
    "A#": 1,
    "Bb": 1,
    "B": 2,
}


def note_to_freq(note: str | None) -> float:
    if not note or note == "-":
        return 0.0
    pitch = note[:-1]
    octave = int(note[-1])
    semitone_from_a4 = NOTE_SEMITONES[pitch] + (octave - 4) * 12
    return 440.0 * (2.0 ** (semitone_from_a4 / 12.0))


BUILT_IN_SONGS = [
    {
        "name": "Trailhead Groove",
        "bpm": 118,
        "bars": 3,
        "lead": [
            "A4", "C5", "E5", "G5", "E5", "C5", "D5", "E5",
            "G5", "A5", "G5", "E5", "D5", "C5", "D5", "-",
        ],
        "bass": [
            "A2", "A2", "A3", "A2", "F2", "F2", "F3", "F2",
            "C3", "C3", "C4", "C3", "G2", "G2", "G3", "G2",
        ],
        "drums": [
            "KH", "H", "SH", "H", "KH", "H", "SH", "KH",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KH",
        ],
    },
    {
        "name": "Midnight Highway",
        "bpm": 124,
        "bars": 3,
        "lead": [
            "E4", "G4", "B4", "D5", "B4", "G4", "A4", "B4",
            "D5", "E5", "D5", "B4", "A4", "G4", "F#4", "G4",
        ],
        "bass": [
            "E2", "E2", "E3", "E2", "C2", "C2", "C3", "C2",
            "G2", "G2", "G3", "G2", "D2", "D2", "D3", "D2",
        ],
        "drums": [
            "KH", "H", "SH", "KH", "KH", "H", "SH", "H",
            "KH", "H", "SH", "KH", "KH", "H", "SH", "H",
        ],
    },
    {
        "name": "4WD Backroad Run",
        "bpm": 128,
        "bars": 3,
        "lead": [
            "D4", "F4", "A4", "C5", "A4", "F4", "G4", "A4",
            "C5", "D5", "C5", "A4", "G4", "F4", "E4", "F4",
        ],
        "bass": [
            "D2", "D3", "D2", "D3", "Bb1", "Bb2", "Bb1", "Bb2",
            "F2", "F3", "F2", "F3", "C2", "C3", "C2", "C3",
        ],
        "drums": [
            "KH", "KH", "SH", "H", "KH", "H", "SH", "KH",
            "KH", "KH", "SH", "H", "KH", "H", "SH", "KH",
        ],
    },
    {
        "name": "Desert Sunset Arp",
        "bpm": 112,
        "bars": 3,
        "lead": [
            "F4", "A4", "C5", "E5", "C5", "A4", "G4", "C5",
            "E5", "G5", "E5", "C5", "A4", "G4", "F4", "-",
        ],
        "bass": [
            "F2", "F2", "C3", "F2", "D2", "D2", "A2", "D2",
            "Bb1", "Bb1", "F2", "Bb1", "C2", "C2", "G2", "C2",
        ],
        "drums": [
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
        ],
    },
    {
        "name": "Mud Bog Bounce",
        "bpm": 115,
        "bars": 3,
        "lead": [
            "G4", "-", "Bb4", "D5", "F5", "D5", "Bb4", "G4",
            "A4", "Bb4", "D5", "C5", "Bb4", "G4", "F4", "-",
        ],
        "bass": [
            "G2", "G2", "G3", "G2", "Eb2", "Eb2", "Eb3", "Eb2",
            "F2", "F2", "F3", "F2", "D2", "D2", "D3", "D2",
        ],
        "drums": [
            "KH", "H", "SH", "KH", "H", "KH", "SH", "H",
            "KH", "H", "SH", "KH", "H", "KH", "SH", "KH",
        ],
    },
    {
        "name": "Pine Ridge Pulse",
        "bpm": 122,
        "bars": 3,
        "lead": [
            "C5", "B4", "G4", "E4", "G4", "A4", "B4", "D5",
            "E5", "D5", "B4", "G4", "A4", "B4", "C5", "-",
        ],
        "bass": [
            "C2", "C3", "C2", "C3", "G1", "G2", "G1", "G2",
            "A1", "A2", "A1", "A2", "F1", "F2", "F1", "F2",
        ],
        "drums": [
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KH",
        ],
    },
    {
        "name": "Overland Drive",
        "bpm": 126,
        "bars": 3,
        "lead": [
            "A4", "E5", "D5", "C5", "A4", "G4", "A4", "C5",
            "E5", "G5", "E5", "D5", "C5", "A4", "G4", "A4",
        ],
        "bass": [
            "A2", "E2", "A2", "A3", "F2", "C2", "F2", "F3",
            "C2", "G1", "C2", "C3", "G1", "D2", "G1", "G2",
        ],
        "drums": [
            "KH", "KH", "SH", "H", "KH", "KH", "SH", "H",
            "KH", "KH", "SH", "H", "KH", "KH", "SH", "KH",
        ],
    },
    {
        "name": "Campfire Synth",
        "bpm": 106,
        "bars": 3,
        "lead": [
            "E4", "G#4", "B4", "E5", "D#5", "B4", "G#4", "E4",
            "F#4", "A4", "C#5", "E5", "D#5", "B4", "G#4", "-",
        ],
        "bass": [
            "E2", "E2", "B2", "E2", "C#2", "C#2", "G#2", "C#2",
            "A1", "A1", "E2", "A1", "B1", "B1", "F#2", "B1",
        ],
        "drums": [
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
        ],
    },
]


def _lead_sample(freq: float, step_pos: float, step_dur: float) -> float:
    if freq <= 0.0:
        return 0.0
    t = step_pos
    saw = 2.0 * ((t * freq) - math.floor(0.5 + t * freq))
    tri = (2.0 / math.pi) * math.asin(math.sin(2.0 * math.pi * freq * t))
    env = math.exp(-3.2 * (step_pos / step_dur)) * min(1.0, step_pos / 0.008)
    return 0.22 * env * (0.55 * saw + 0.45 * tri)


def _bass_sample(freq: float, step_pos: float, step_dur: float) -> float:
    if freq <= 0.0:
        return 0.0
    env = math.exp(-4.0 * (step_pos / step_dur)) * min(1.0, step_pos / 0.006)
    s1 = math.sin(2.0 * math.pi * freq * step_pos)
    s2 = 0.25 * math.sin(2.0 * math.pi * (freq * 2.0) * step_pos)
    return 0.34 * env * (s1 + s2)


def _drum_sample(pattern_token: str, step_pos: float, rng: random.Random) -> float:
    val = 0.0
    if "K" in pattern_token and step_pos < 0.14:
        pitch = 135.0 * math.exp(-26.0 * step_pos) + 42.0
        amp = 0.45 * math.exp(-18.0 * step_pos)
        val += amp * math.sin(2.0 * math.pi * pitch * step_pos)
    if "S" in pattern_token and step_pos < 0.12:
        amp = 0.25 * math.exp(-24.0 * step_pos)
        noise = rng.uniform(-1.0, 1.0)
        tone = math.sin(2.0 * math.pi * 190.0 * step_pos)
        val += amp * (0.75 * noise + 0.25 * tone)
    if "H" in pattern_token and step_pos < 0.045:
        amp = 0.10 * math.exp(-55.0 * step_pos)
        val += amp * rng.uniform(-1.0, 1.0)
    return val


def build_song_wav_bytes(song: dict, volume_pct: int = 65) -> tuple[bytes, float]:
    """Synthesize a multi-layer groove WAV and return (wav_bytes, duration_sec)."""
    master_gain = max(0.0, min(1.0, volume_pct / 100.0))
    bpm = max(60, int(song.get("bpm", 120)))
    bars = max(1, int(song.get("bars", 3)))
    step_dur = 30.0 / bpm
    steps_per_bar = len(song["lead"])
    total_steps = steps_per_bar * bars
    duration_sec = step_dur * total_steps

    rng = random.Random(42)
    buf = io.BytesIO()

    with wave.open(buf, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)

        samples_per_step = max(1, int(SAMPLE_RATE * step_dur))
        frames = bytearray()

        for step_idx in range(total_steps):
            pat_idx = step_idx % steps_per_bar
            lead_freq = note_to_freq(song["lead"][pat_idx])
            bass_freq = note_to_freq(song["bass"][pat_idx])
            drum_tok = song["drums"][pat_idx]

            for i in range(samples_per_step):
                step_pos = i / SAMPLE_RATE
                mix = (
                    _lead_sample(lead_freq, step_pos, step_dur)
                    + _bass_sample(bass_freq, step_pos, step_dur)
                    + _drum_sample(drum_tok, step_pos, rng)
                ) * master_gain

                sat = math.tanh(mix * 1.35)
                frames.extend(struct.pack("<h", int(max(-1.0, min(1.0, sat)) * 32767)))

        wav_file.writeframes(bytes(frames))

    return buf.getvalue(), duration_sec


class SimpleSoundPlayer:
    """Plays generated WAV songs using built-in tools without extra packages."""

    def __init__(self):
        self._proc = None
        self._temp_path = None
        self._linux_cmd = None
        if not HAS_WINSOUND and platform.system() == "Linux":
            for cmd in ("paplay", "aplay"):
                if shutil.which(cmd):
                    self._linux_cmd = cmd
                    break

    def can_play(self) -> bool:
        if HAS_WINSOUND:
            return True
        if platform.system() == "Darwin" and shutil.which("afplay"):
            return True
        if self._linux_cmd:
            return True
        return False

    def stop(self):
        if HAS_WINSOUND and winsound is not None:
            try:
                winsound.PlaySound(None, winsound.SND_PURGE)
            except Exception:
                pass
        if self._proc is not None and self._proc.poll() is None:
            try:
                self._proc.terminate()
            except Exception:
                pass
        self._proc = None
        temp_path = self._temp_path
        self._temp_path = None
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except Exception:
                pass

    def play_wav_bytes(self, wav_bytes: bytes, loop: bool = False):
        self.stop()

        fd, path = tempfile.mkstemp(suffix=".wav")
        with os.fdopen(fd, "wb") as f:
            f.write(wav_bytes)
        self._temp_path = path

        if HAS_WINSOUND and winsound is not None:
            flags = winsound.SND_FILENAME | winsound.SND_ASYNC
            if loop:
                flags |= winsound.SND_LOOP
            winsound.PlaySound(path, flags)
            return

        def _run_subprocess():
            sys_name = platform.system()
            while True:
                if sys_name == "Darwin" and shutil.which("afplay"):
                    cmd = ["afplay", path]
                elif self._linux_cmd:
                    cmd = [self._linux_cmd, path]
                else:
                    break
                self._proc = subprocess.Popen(
                    cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                )
                self._proc.wait()
                if not loop or self._temp_path != path:
                    break

        threading.Thread(target=_run_subprocess, daemon=True).start()


class SimpleAudioApp:
    """800x480 multi-layer synth song player that advances to the next beat/song."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(f"1999 Toyota 4Runner - Cabin Audio ({VERSION})")
        self.root.geometry("800x480")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_MAIN)

        self.player = SimpleSoundPlayer()
        self.song_idx = 0
        self.volume = 65
        self.muted = False
        self.loop_song = False  # False = advance to next song when finished
        self.is_playing = False
        self._song_end_time = 0.0

        self._clock_job = None
        self._advance_job = None

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self._build_ui()
        self._update_clock()
        self._poll_next_song()

    def _build_ui(self):
        tk.Frame(self.root, bg=TOYOTA_RED, height=6).pack(fill="x", side="top")
        tk.Frame(self.root, bg=TOYOTA_RED, height=4).pack(fill="x", side="bottom")

        container = tk.Frame(self.root, bg=BG_MAIN)
        container.pack(fill="both", expand=True, padx=24, pady=10)

        # Header
        hdr = tk.Frame(container, bg=BG_MAIN)
        hdr.pack(fill="x", pady=(0, 8))

        left = tk.Frame(hdr, bg=BG_MAIN)
        left.pack(side="left", anchor="w")

        tk.Label(
            left,
            text=f"1999 TOYOTA 4RUNNER  •  CABIN SYNTH AUDIO {VERSION.upper()}",
            font=("Helvetica", 10, "bold"),
            fg=TOYOTA_RED,
            bg=BG_MAIN,
        ).pack(anchor="w")

        tk.Label(
            left,
            text="CABIN GROOVE PLAYER",
            font=("Helvetica", 19, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_MAIN,
        ).pack(anchor="w")

        badge_txt = "SYNTH READY" if self.player.can_play() else "VISUAL ONLY"
        badge_fg = GREEN_OK if self.player.can_play() else AMBER_WARN
        tk.Label(
            hdr,
            text=badge_txt,
            font=("Helvetica", 9, "bold"),
            fg=badge_fg,
            bg=BG_CARD,
            padx=12,
            pady=6,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
        ).pack(side="right")

        # Main grid
        grid = tk.Frame(container, bg=BG_MAIN)
        grid.pack(fill="both", expand=True, pady=(0, 6))
        grid.columnconfigure(0, weight=2, uniform="s_cols")
        grid.columnconfigure(1, weight=3, uniform="s_cols")
        grid.rowconfigure(0, weight=1)

        # Left: Scrollable song list (8 songs)
        list_card = tk.Frame(
            grid,
            bg=BG_CARD,
            padx=10,
            pady=10,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
        )
        list_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        list_card.rowconfigure(1, weight=1)
        list_card.columnconfigure(0, weight=1)

        tk.Label(
            list_card,
            text=f"SONGS ({len(BUILT_IN_SONGS)} TRACKS — AUTO NEXT)",
            font=("Helvetica", 9, "bold"),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        ).grid(row=0, column=0, sticky="w", pady=(0, 6))

        list_wrap = tk.Frame(list_card, bg=BG_CARD)
        list_wrap.grid(row=1, column=0, sticky="nsew")
        list_wrap.rowconfigure(0, weight=1)
        list_wrap.columnconfigure(0, weight=1)

        sb = tk.Scrollbar(list_wrap, orient="vertical")
        sb.grid(row=0, column=1, sticky="ns")

        self.song_listbox = tk.Listbox(
            list_wrap,
            bg=BG_CARD_ALT,
            fg=TEXT_PRIMARY,
            selectbackground=TOYOTA_RED,
            selectforeground="#FFFFFF",
            font=("Helvetica", 10, "bold"),
            relief="flat",
            highlightthickness=0,
            activestyle="none",
            yscrollcommand=sb.set,
        )
        self.song_listbox.grid(row=0, column=0, sticky="nsew", padx=(0, 4))
        sb.config(command=self.song_listbox.yview)

        for idx, song in enumerate(BUILT_IN_SONGS):
            self.song_listbox.insert(
                tk.END, f" {idx + 1}. {song['name']} ({song['bpm']} BPM)"
            )
        self.song_listbox.selection_set(0)
        self.song_listbox.bind("<<ListboxSelect>>", self._on_listbox_select)
        self.song_listbox.bind(
            "<Double-Button-1>", lambda _e: self._play_from_listbox()
        )

        # Right: Controls & Volume
        ctrl_card = tk.Frame(
            grid,
            bg=BG_CARD,
            padx=16,
            pady=14,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
        )
        ctrl_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        tk.Label(
            ctrl_card,
            text="NOW PLAYING",
            font=("Helvetica", 9, "bold"),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        ).pack(anchor="w")

        first_song = BUILT_IN_SONGS[self.song_idx]
        self.now_lbl = tk.Label(
            ctrl_card,
            text=first_song["name"],
            font=("Helvetica", 18, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
        )
        self.now_lbl.pack(anchor="w", pady=(4, 2))

        self.meta_lbl = tk.Label(
            ctrl_card,
            text=f"{first_song['bpm']} BPM  •  Lead + Bass + Drums",
            font=("Helvetica", 10),
            fg=ACCENT_BLUE,
            bg=BG_CARD,
        )
        self.meta_lbl.pack(anchor="w", pady=(0, 4))

        self.state_lbl = tk.Label(
            ctrl_card,
            text="Tap PLAY to start and auto-advance through songs",
            font=("Helvetica", 10),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        )
        self.state_lbl.pack(anchor="w", pady=(0, 12))

        action_row = tk.Frame(ctrl_card, bg=BG_CARD)
        action_row.pack(fill="x", pady=(0, 14))
        action_row.columnconfigure(0, weight=2)
        action_row.columnconfigure(1, weight=1)
        action_row.columnconfigure(2, weight=1)
        action_row.columnconfigure(3, weight=1)

        tk.Button(
            action_row,
            text="▶ PLAY",
            font=("Helvetica", 11, "bold"),
            fg="#FFFFFF",
            bg=TOYOTA_RED,
            activebackground=TOYOTA_RED_DARK,
            activeforeground="#FFFFFF",
            relief="flat",
            pady=10,
            cursor="hand2",
            command=self.play_current,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 4))

        tk.Button(
            action_row,
            text="■ STOP",
            font=("Helvetica", 10, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD_ALT,
            relief="flat",
            pady=10,
            cursor="hand2",
            command=self.stop_sound,
        ).grid(row=0, column=1, sticky="ew", padx=3)

        tk.Button(
            action_row,
            text="⏭ NEXT",
            font=("Helvetica", 10, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD_ALT,
            relief="flat",
            pady=10,
            cursor="hand2",
            command=self.next_song,
        ).grid(row=0, column=2, sticky="ew", padx=3)

        self.loop_btn = tk.Button(
            action_row,
            text="REPEAT: OFF",
            font=("Helvetica", 8, "bold"),
            fg=TEXT_MUTED,
            bg=BG_CARD_ALT,
            relief="flat",
            pady=12,
            cursor="hand2",
            command=self.toggle_loop,
        )
        self.loop_btn.grid(row=0, column=3, sticky="ew", padx=(4, 0))

        # Volume row
        vol_row = tk.Frame(ctrl_card, bg=BG_CARD)
        vol_row.pack(fill="x")

        tk.Label(
            vol_row,
            text="VOLUME:",
            font=("Helvetica", 10, "bold"),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            vol_row,
            text="−",
            font=("Helvetica", 12, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD_ALT,
            relief="flat",
            padx=12,
            pady=3,
            cursor="hand2",
            command=lambda: self.adjust_vol(-15),
        ).pack(side="left", padx=(0, 4))

        self.vol_lbl = tk.Label(
            vol_row,
            text=f"{self.volume}%",
            font=("Helvetica", 12, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
            width=6,
        )
        self.vol_lbl.pack(side="left")

        tk.Button(
            vol_row,
            text="+",
            font=("Helvetica", 12, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD_ALT,
            relief="flat",
            padx=12,
            pady=3,
            cursor="hand2",
            command=lambda: self.adjust_vol(15),
        ).pack(side="left", padx=(4, 8))

        self.mute_btn = tk.Button(
            vol_row,
            text="MUTE",
            font=("Helvetica", 9, "bold"),
            fg=AMBER_WARN,
            bg=BG_CARD_ALT,
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2",
            command=self.toggle_mute,
        )
        self.mute_btn.pack(side="left")

        # Footer
        footer = tk.Frame(container, bg=BG_MAIN)
        footer.pack(fill="x", side="bottom")

        self.clock_lbl = tk.Label(
            footer, font=("Helvetica", 10), fg=TEXT_MUTED, bg=BG_MAIN
        )
        self.clock_lbl.pack(side="left")

        self._highlight_song()

    def _highlight_song(self):
        self.song_listbox.selection_clear(0, tk.END)
        self.song_listbox.selection_set(self.song_idx)
        self.song_listbox.see(self.song_idx)

    def _on_listbox_select(self, _event):
        sel = self.song_listbox.curselection()
        if sel:
            idx = sel[0]
            if idx != self.song_idx:
                self.song_idx = idx
                song = BUILT_IN_SONGS[self.song_idx]
                self.now_lbl.config(text=song["name"])
                self.meta_lbl.config(text=f"{song['bpm']} BPM  •  Lead + Bass + Drums")

    def _play_from_listbox(self):
        sel = self.song_listbox.curselection()
        if sel:
            self.song_idx = sel[0]
        self.play_current()

    def next_song(self):
        self.song_idx = (self.song_idx + 1) % len(BUILT_IN_SONGS)
        self._highlight_song()
        self.play_current()

    def play_current(self):
        song = BUILT_IN_SONGS[self.song_idx]
        self.now_lbl.config(text=song["name"])
        self.meta_lbl.config(text=f"{song['bpm']} BPM  •  Lead + Bass + Drums")
        self._highlight_song()

        if not self.player.can_play():
            self.state_lbl.config(
                text="No system WAV player detected on this OS.", fg=AMBER_WARN
            )
            return

        eff_vol = 0 if self.muted else self.volume
        wav_data, duration_sec = build_song_wav_bytes(song, volume_pct=eff_vol)
        self.player.play_wav_bytes(wav_data, loop=self.loop_song)
        self.is_playing = True
        self._song_end_time = time.monotonic() + duration_sec

        mode_note = "Repeating track" if self.loop_song else "Auto-advancing to next track"
        self.state_lbl.config(
            text="Muted (0% sound)" if eff_vol == 0 else mode_note,
            fg=AMBER_WARN if eff_vol == 0 else GREEN_OK,
        )

    def stop_sound(self):
        self.player.stop()
        self.is_playing = False
        self._song_end_time = 0.0
        self.state_lbl.config(text="Stopped", fg=TEXT_MUTED)

    def toggle_loop(self):
        self.loop_song = not self.loop_song
        self.loop_btn.config(
            text="REPEAT: ON" if self.loop_song else "REPEAT: OFF",
            fg=GREEN_OK if self.loop_song else TEXT_MUTED,
        )
        if self.is_playing:
            self.play_current()

    def adjust_vol(self, delta: int):
        self.muted = False
        self.volume = max(0, min(100, self.volume + delta))
        self._refresh_vol_ui()
        if self.is_playing:
            self.play_current()

    def toggle_mute(self):
        self.muted = not self.muted
        self._refresh_vol_ui()
        if self.is_playing:
            self.play_current()

    def _refresh_vol_ui(self):
        if self.muted or self.volume == 0:
            self.vol_lbl.config(text="MUTED", fg=AMBER_WARN)
            self.mute_btn.config(text="UNMUTE", fg=GREEN_OK)
        else:
            self.vol_lbl.config(text=f"{self.volume}%", fg=TEXT_PRIMARY)
            self.mute_btn.config(text="MUTE", fg=AMBER_WARN)

    def _poll_next_song(self):
        if self.is_playing and not self.loop_song and self._song_end_time > 0:
            if time.monotonic() >= self._song_end_time:
                self.next_song()
        self._advance_job = self.root.after(250, self._poll_next_song)

    def _update_clock(self):
        if self.clock_lbl.winfo_exists():
            self.clock_lbl.config(
                text=datetime.now().strftime("%I:%M %p   |   %a, %b %d")
            )
        self._clock_job = self.root.after(1000, self._update_clock)

    def on_close(self):
        for job in (self._clock_job, self._advance_job):
            if job is not None:
                try:
                    self.root.after_cancel(job)
                except Exception:
                    pass
        self.player.stop()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = SimpleAudioApp(root)
    root.mainloop()
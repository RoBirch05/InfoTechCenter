from datetime import datetime
import io
import math
import os
import platform
import shutil
import struct
import subprocess
import tempfile
import threading
import tkinter as tk
import wave

VERSION = "v1.0"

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

# Simple built-in melodies: list of (freq_hz, duration_sec)
BUILT_IN_TUNES = [
    {
        "name": "Trailhead Chime",
        "notes": [
            (440.0, 0.22),
            (554.37, 0.22),
            (659.25, 0.22),
            (880.0, 0.38),
            (659.25, 0.22),
            (554.37, 0.35),
        ],
    },
    {
        "name": "Night Cruise Pulse",
        "notes": [
            (329.63, 0.24),
            (0.0, 0.08),
            (329.63, 0.24),
            (392.0, 0.24),
            (440.0, 0.24),
            (392.0, 0.36),
        ],
    },
    {
        "name": "4WD Low Beat",
        "notes": [
            (220.0, 0.25),
            (220.0, 0.25),
            (293.66, 0.25),
            (329.63, 0.25),
            (293.66, 0.25),
            (220.0, 0.40),
        ],
    },
]


def build_melody_wav_bytes(
    notes: list[tuple[float, float]], volume_pct: int = 60
) -> bytes:
    """Generate a simple WAV file in memory from (frequency_hz, seconds) notes."""
    amp_scale = max(0.0, min(1.0, volume_pct / 100.0)) * 0.35
    buf = io.BytesIO()

    with wave.open(buf, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)  # 16-bit PCM
        wav_file.setframerate(SAMPLE_RATE)

        frames = bytearray()
        for freq, dur in notes:
            num_samples = max(1, int(SAMPLE_RATE * dur))
            for i in range(num_samples):
                t = i / SAMPLE_RATE
                env = min(1.0, i / 120.0, (num_samples - i) / 120.0)
                if freq <= 0.0:
                    sample_val = 0.0
                else:
                    sample_val = amp_scale * env * math.sin(2.0 * math.pi * freq * t)
                clamped = max(-1.0, min(1.0, sample_val))
                frames.extend(struct.pack("<h", int(clamped * 32767)))

        wav_file.writeframes(bytes(frames))

    return buf.getvalue()


class SimpleSoundPlayer:
    """Plays generated WAV tunes using built-in tools without extra packages."""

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
    """800x480 simple built-in synth music player for 1999 Toyota 4Runner."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(f"1999 Toyota 4Runner - Simple Audio ({VERSION})")
        self.root.geometry("800x480")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_MAIN)

        self.player = SimpleSoundPlayer()
        self.tune_idx = 0
        self.volume = 60
        self.muted = False
        self.loop_enabled = True
        self.is_playing = False
        self._clock_job = None

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self._build_ui()
        self._update_clock()

    def _build_ui(self):
        tk.Frame(self.root, bg=TOYOTA_RED, height=6).pack(fill="x", side="top")
        tk.Frame(self.root, bg=TOYOTA_RED, height=4).pack(fill="x", side="bottom")

        container = tk.Frame(self.root, bg=BG_MAIN)
        container.pack(fill="both", expand=True, padx=24, pady=12)

        # Header
        hdr = tk.Frame(container, bg=BG_MAIN)
        hdr.pack(fill="x", pady=(0, 10))

        left = tk.Frame(hdr, bg=BG_MAIN)
        left.pack(side="left", anchor="w")

        tk.Label(
            left,
            text=f"1999 TOYOTA 4RUNNER  •  SIMPLE AUDIO {VERSION.upper()}",
            font=("Helvetica", 10, "bold"),
            fg=TOYOTA_RED,
            bg=BG_MAIN,
        ).pack(anchor="w")

        tk.Label(
            left,
            text="CABIN SOUND PLAYER",
            font=("Helvetica", 20, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_MAIN,
        ).pack(anchor="w")

        badge_txt = "SOUND READY" if self.player.can_play() else "VISUAL ONLY"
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
        grid.pack(fill="both", expand=True, pady=(0, 8))
        grid.columnconfigure(0, weight=2, uniform="s_cols")
        grid.columnconfigure(1, weight=3, uniform="s_cols")
        grid.rowconfigure(0, weight=1)

        # Left: Pick a simple tune
        list_card = tk.Frame(
            grid,
            bg=BG_CARD,
            padx=14,
            pady=12,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
        )
        list_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        tk.Label(
            list_card,
            text="PICK A SOUND / TUNE",
            font=("Helvetica", 9, "bold"),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        ).pack(anchor="w", pady=(0, 8))

        self.tune_buttons = []
        for i, tune in enumerate(BUILT_IN_TUNES):
            btn = tk.Button(
                list_card,
                text=f"♪  {tune['name']}",
                anchor="w",
                font=("Helvetica", 11, "bold"),
                fg=TEXT_PRIMARY,
                bg=BG_CARD_ALT,
                activebackground=BORDER_SUBTLE,
                activeforeground=TEXT_PRIMARY,
                relief="flat",
                padx=12,
                pady=10,
                cursor="hand2",
                command=lambda idx=i: self.select_and_play(idx),
            )
            btn.pack(fill="x", pady=4)
            self.tune_buttons.append(btn)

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

        self.now_lbl = tk.Label(
            ctrl_card,
            text=BUILT_IN_TUNES[self.tune_idx]["name"],
            font=("Helvetica", 18, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
        )
        self.now_lbl.pack(anchor="w", pady=(4, 2))

        self.state_lbl = tk.Label(
            ctrl_card,
            text="Tap PLAY on any tune to hear sound",
            font=("Helvetica", 10),
            fg=ACCENT_BLUE,
            bg=BG_CARD,
        )
        self.state_lbl.pack(anchor="w", pady=(0, 14))

        action_row = tk.Frame(ctrl_card, bg=BG_CARD)
        action_row.pack(fill="x", pady=(0, 14))
        action_row.columnconfigure(0, weight=2)
        action_row.columnconfigure(1, weight=1)
        action_row.columnconfigure(2, weight=1)

        self.play_btn = tk.Button(
            action_row,
            text="▶ PLAY",
            font=("Helvetica", 12, "bold"),
            fg="#FFFFFF",
            bg=TOYOTA_RED,
            activebackground=TOYOTA_RED_DARK,
            activeforeground="#FFFFFF",
            relief="flat",
            pady=10,
            cursor="hand2",
            command=self.play_current,
        )
        self.play_btn.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        tk.Button(
            action_row,
            text="■ STOP",
            font=("Helvetica", 11, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD_ALT,
            relief="flat",
            pady=10,
            cursor="hand2",
            command=self.stop_sound,
        ).grid(row=0, column=1, sticky="ew", padx=3)

        self.loop_btn = tk.Button(
            action_row,
            text="LOOP: ON",
            font=("Helvetica", 9, "bold"),
            fg=GREEN_OK,
            bg=BG_CARD_ALT,
            relief="flat",
            pady=12,
            cursor="hand2",
            command=self.toggle_loop,
        )
        self.loop_btn.grid(row=0, column=2, sticky="ew", padx=(6, 0))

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

        self._highlight_tune()

    def _highlight_tune(self):
        for i, btn in enumerate(self.tune_buttons):
            active = i == self.tune_idx
            btn.config(
                fg=TOYOTA_RED if active else TEXT_PRIMARY,
                bg="#241518" if active else BG_CARD_ALT,
            )

    def select_and_play(self, idx: int):
        self.tune_idx = idx % len(BUILT_IN_TUNES)
        self._highlight_tune()
        self.play_current()

    def play_current(self):
        tune = BUILT_IN_TUNES[self.tune_idx]
        self.now_lbl.config(text=tune["name"])
        self._highlight_tune()

        if not self.player.can_play():
            self.state_lbl.config(
                text="No system WAV player detected on this OS.", fg=AMBER_WARN
            )
            return

        eff_vol = 0 if self.muted else self.volume
        wav_data = build_melody_wav_bytes(tune["notes"], volume_pct=eff_vol)
        self.player.play_wav_bytes(wav_data, loop=self.loop_enabled)
        self.is_playing = True
        self.state_lbl.config(
            text="Muted (0% sound)" if eff_vol == 0 else "Playing built-in tune",
            fg=AMBER_WARN if eff_vol == 0 else GREEN_OK,
        )

    def stop_sound(self):
        self.player.stop()
        self.is_playing = False
        self.state_lbl.config(text="Stopped", fg=TEXT_MUTED)

    def toggle_loop(self):
        self.loop_enabled = not self.loop_enabled
        self.loop_btn.config(
            text="LOOP: ON" if self.loop_enabled else "LOOP: OFF",
            fg=GREEN_OK if self.loop_enabled else TEXT_MUTED,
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

    def _update_clock(self):
        if self.clock_lbl.winfo_exists():
            self.clock_lbl.config(
                text=datetime.now().strftime("%I:%M %p   |   %a, %b %d")
            )
        self._clock_job = self.root.after(1000, self._update_clock)

    def on_close(self):
        if self._clock_job is not None:
            try:
                self.root.after_cancel(self._clock_job)
            except Exception:
                pass
        self.player.stop()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = SimpleAudioApp(root)
    root.mainloop()
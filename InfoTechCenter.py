from datetime import datetime
import tkinter as tk

VERSION = "v1.0"

# Color palette (Toyota TRD / instrument cluster inspired)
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


class AudioSystemView(tk.Frame):
    """800x480 Audio & Media player view for the 1999 4Runner infotainment UI."""

    def __init__(self, parent, on_navigate=None, **kwargs):
        super().__init__(parent, bg=BG_MAIN, **kwargs)
        self.on_navigate = on_navigate
        self._tick_job = None
        self._clock_job = None

        self.sources = ["BLUETOOTH", "USB / MP3", "AUX IN"]
        self.eq_presets = ["TRD BASS", "FLAT", "VOCAL"]

        self.tracks = [
            {
                "title": "Overland Horizon",
                "artist": "Cascade Drive",
                "album": "High Desert Sessions",
                "duration_sec": 214,
            },
            {
                "title": "Midnight on M-89",
                "artist": "Lakefront Collective",
                "album": "Northern Miles",
                "duration_sec": 188,
            },
            {
                "title": "Locking Hub Groove",
                "artist": "Trailhead Beats",
                "album": "4WD Instrumental",
                "duration_sec": 242,
            },
            {
                "title": "Pine Ridge Sunset",
                "artist": "Amber & Pine",
                "album": "Backcountry FM",
                "duration_sec": 201,
            },
        ]

        self.audio_state = {
            "source_idx": 0,
            "eq_idx": 0,
            "track_idx": 0,
            "elapsed_sec": 47,
            "is_playing": True,
            "volume": 65,
            "muted": False,
        }

        self._build_ui()
        self._refresh_ui()
        self._schedule_tick()
        self._update_clock()

    def _build_ui(self):
        # Top & bottom accent bars
        tk.Frame(self, bg=TOYOTA_RED, height=6).pack(fill="x", side="top")
        tk.Frame(self, bg=TOYOTA_RED, height=4).pack(fill="x", side="bottom")

        container = tk.Frame(self, bg=BG_MAIN)
        container.pack(fill="both", expand=True, padx=26, pady=10)

        # --- Header ---
        header_row = tk.Frame(container, bg=BG_MAIN)
        header_row.pack(fill="x", pady=(0, 8))

        header_left = tk.Frame(header_row, bg=BG_MAIN)
        header_left.pack(side="left", anchor="w")

        tk.Label(
            header_left,
            text=f"1999 TOYOTA 4RUNNER  •  AUDIO SYSTEM {VERSION.upper()}",
            font=("Helvetica", 10, "bold"),
            fg=TOYOTA_RED,
            bg=BG_MAIN,
        ).pack(anchor="w")

        tk.Label(
            header_left,
            text="CABIN MEDIA & SOUND",
            font=("Helvetica", 20, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_MAIN,
        ).pack(anchor="w")

        header_right = tk.Frame(header_row, bg=BG_MAIN)
        header_right.pack(side="right", anchor="center")

        self.source_btn = tk.Button(
            header_right,
            text="SOURCE: BLUETOOTH",
            font=("Helvetica", 9, "bold"),
            fg=ACCENT_BLUE,
            bg=BG_CARD,
            activebackground=BG_CARD_ALT,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
            padx=12,
            pady=6,
            cursor="hand2",
            command=self.cycle_source,
        )
        self.source_btn.pack(anchor="e", pady=(0, 4))

        self.eq_btn = tk.Button(
            header_right,
            text="EQ: TRD BASS",
            font=("Helvetica", 9, "bold"),
            fg=GREEN_OK,
            bg=BG_CARD,
            activebackground=BG_CARD_ALT,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
            padx=12,
            pady=4,
            cursor="hand2",
            command=self.cycle_eq,
        )
        self.eq_btn.pack(anchor="e")

        # --- Main Two-Column Body ---
        body_grid = tk.Frame(container, bg=BG_MAIN)
        body_grid.pack(fill="both", expand=True, pady=(0, 8))
        body_grid.columnconfigure(0, weight=3, uniform="audio_cols")
        body_grid.columnconfigure(1, weight=2, uniform="audio_cols")
        body_grid.rowconfigure(0, weight=1)

        # Left Card: Now Playing + Transport + Progress
        now_card = tk.Frame(
            body_grid,
            bg=BG_CARD,
            padx=18,
            pady=14,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
        )
        now_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        tk.Label(
            now_card,
            text="NOW PLAYING",
            font=("Helvetica", 9, "bold"),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        ).pack(anchor="w")

        self.track_title_label = tk.Label(
            now_card,
            text="",
            font=("Helvetica", 18, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
        )
        self.track_title_label.pack(anchor="w", pady=(6, 2))

        self.artist_album_label = tk.Label(
            now_card,
            text="",
            font=("Helvetica", 11),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        )
        self.artist_album_label.pack(anchor="w", pady=(0, 12))

        # Progress bar
        bar_bg = tk.Frame(now_card, bg=BG_CARD_ALT, height=8)
        bar_bg.pack(fill="x", pady=(0, 4))
        bar_bg.pack_propagate(False)

        self.progress_fill = tk.Frame(bar_bg, bg=TOYOTA_RED, height=8, width=10)
        self.progress_fill.place(x=0, y=0, relheight=1.0, width=10)
        self.bar_bg = bar_bg

        time_row = tk.Frame(now_card, bg=BG_CARD)
        time_row.pack(fill="x", pady=(0, 14))

        self.elapsed_label = tk.Label(
            time_row, text="0:00", font=("Helvetica", 9), fg=TEXT_MUTED, bg=BG_CARD
        )
        self.elapsed_label.pack(side="left")

        self.duration_label = tk.Label(
            time_row, text="0:00", font=("Helvetica", 9), fg=TEXT_MUTED, bg=BG_CARD
        )
        self.duration_label.pack(side="right")

        # Transport controls (big touch-friendly buttons)
        transport_row = tk.Frame(now_card, bg=BG_CARD)
        transport_row.pack(fill="x")
        transport_row.columnconfigure(0, weight=1)
        transport_row.columnconfigure(1, weight=2)
        transport_row.columnconfigure(2, weight=1)

        tk.Button(
            transport_row,
            text="⏮ PREV",
            font=("Helvetica", 11, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD_ALT,
            activebackground=BORDER_SUBTLE,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            pady=10,
            cursor="hand2",
            command=self.prev_track,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 6))

        self.play_btn = tk.Button(
            transport_row,
            text="⏸ PAUSE",
            font=("Helvetica", 12, "bold"),
            fg="#FFFFFF",
            bg=TOYOTA_RED,
            activebackground=TOYOTA_RED_DARK,
            activeforeground="#FFFFFF",
            relief="flat",
            pady=10,
            cursor="hand2",
            command=self.toggle_play,
        )
        self.play_btn.grid(row=0, column=1, sticky="ew", padx=6)

        tk.Button(
            transport_row,
            text="NEXT ⏭",
            font=("Helvetica", 11, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD_ALT,
            activebackground=BORDER_SUBTLE,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            pady=10,
            cursor="hand2",
            command=self.next_track,
        ).grid(row=0, column=2, sticky="ew", padx=(6, 0))

        # Right Column: Volume Card + Quick Queue Card
        right_col = tk.Frame(body_grid, bg=BG_MAIN)
        right_col.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        right_col.rowconfigure(0, weight=1)
        right_col.rowconfigure(1, weight=1)
        right_col.columnconfigure(0, weight=1)

        # Volume Card
        vol_card = tk.Frame(
            right_col,
            bg=BG_CARD,
            padx=14,
            pady=12,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
        )
        vol_card.grid(row=0, column=0, sticky="nsew", pady=(0, 6))

        vol_top = tk.Frame(vol_card, bg=BG_CARD)
        vol_top.pack(fill="x")

        tk.Label(
            vol_top,
            text="VOLUME",
            font=("Helvetica", 9, "bold"),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        ).pack(side="left")

        self.vol_val_label = tk.Label(
            vol_top,
            text="65%",
            font=("Helvetica", 14, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
        )
        self.vol_val_label.pack(side="right")

        vol_btns = tk.Frame(vol_card, bg=BG_CARD)
        vol_btns.pack(fill="x", pady=(10, 0))
        vol_btns.columnconfigure(0, weight=1)
        vol_btns.columnconfigure(1, weight=1)
        vol_btns.columnconfigure(2, weight=1)

        tk.Button(
            vol_btns,
            text="−",
            font=("Helvetica", 14, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD_ALT,
            activebackground=BORDER_SUBTLE,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            pady=4,
            cursor="hand2",
            command=lambda: self.adjust_volume(-5),
        ).grid(row=0, column=0, sticky="ew", padx=(0, 4))

        tk.Button(
            vol_btns,
            text="+",
            font=("Helvetica", 14, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD_ALT,
            activebackground=BORDER_SUBTLE,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            pady=4,
            cursor="hand2",
            command=lambda: self.adjust_volume(5),
        ).grid(row=0, column=1, sticky="ew", padx=4)

        self.mute_btn = tk.Button(
            vol_btns,
            text="MUTE",
            font=("Helvetica", 9, "bold"),
            fg=AMBER_WARN,
            bg=BG_CARD_ALT,
            activebackground=BORDER_SUBTLE,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            pady=8,
            cursor="hand2",
            command=self.toggle_mute,
        )
        self.mute_btn.grid(row=0, column=2, sticky="ew", padx=(4, 0))

        # Queue / Track Selector Card
        queue_card = tk.Frame(
            right_col,
            bg=BG_CARD,
            padx=14,
            pady=10,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
        )
        queue_card.grid(row=1, column=0, sticky="nsew", pady=(6, 0))

        tk.Label(
            queue_card,
            text="QUICK TRACKS",
            font=("Helvetica", 9, "bold"),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        ).pack(anchor="w", pady=(0, 4))

        self.queue_buttons = []
        for idx, trk in enumerate(self.tracks):
            btn = tk.Button(
                queue_card,
                text=trk["title"],
                anchor="w",
                font=("Helvetica", 9, "bold"),
                fg=TEXT_PRIMARY,
                bg=BG_CARD_ALT,
                activebackground=BORDER_SUBTLE,
                activeforeground=TEXT_PRIMARY,
                relief="flat",
                padx=8,
                pady=3,
                cursor="hand2",
                command=lambda i=idx: self.select_track(i),
            )
            btn.pack(fill="x", pady=1)
            self.queue_buttons.append(btn)

        # --- Footer ---
        footer_row = tk.Frame(container, bg=BG_MAIN)
        footer_row.pack(fill="x", side="bottom")

        self.clock_label = tk.Label(
            footer_row, font=("Helvetica", 11), fg=TEXT_MUTED, bg=BG_MAIN
        )
        self.clock_label.pack(side="left")

        if callable(self.on_navigate):
            tk.Button(
                footer_row,
                text="← DASHBOARD",
                font=("Helvetica", 10, "bold"),
                fg=TEXT_PRIMARY,
                bg=BG_CARD,
                activebackground=BG_CARD_ALT,
                activeforeground=TEXT_PRIMARY,
                relief="flat",
                highlightbackground=BORDER_SUBTLE,
                highlightthickness=1,
                padx=14,
                pady=6,
                cursor="hand2",
                command=lambda: self.on_navigate("dashboard"),
            ).pack(side="right")

    @staticmethod
    def _fmt_time(seconds: int) -> str:
        mins, secs = divmod(max(0, int(seconds)), 60)
        return f"{mins}:{secs:02d}"

    def toggle_play(self):
        self.audio_state["is_playing"] = not self.audio_state["is_playing"]
        self._refresh_ui()

    def select_track(self, idx: int):
        self.audio_state["track_idx"] = idx % len(self.tracks)
        self.audio_state["elapsed_sec"] = 0
        self.audio_state["is_playing"] = True
        self._refresh_ui()

    def next_track(self):
        self.select_track(self.audio_state["track_idx"] + 1)

    def prev_track(self):
        if self.audio_state["elapsed_sec"] > 4:
            self.audio_state["elapsed_sec"] = 0
            self._refresh_ui()
        else:
            self.select_track(self.audio_state["track_idx"] - 1)

    def adjust_volume(self, delta: int):
        self.audio_state["muted"] = False
        new_vol = max(0, min(100, self.audio_state["volume"] + delta))
        self.audio_state["volume"] = new_vol
        self._refresh_ui()

    def toggle_mute(self):
        self.audio_state["muted"] = not self.audio_state["muted"]
        self._refresh_ui()

    def cycle_source(self):
        self.audio_state["source_idx"] = (self.audio_state["source_idx"] + 1) % len(
            self.sources
        )
        self._refresh_ui()

    def cycle_eq(self):
        self.audio_state["eq_idx"] = (self.audio_state["eq_idx"] + 1) % len(
            self.eq_presets
        )
        self._refresh_ui()

    def _refresh_ui(self):
        if not self.winfo_exists():
            return

        track = self.tracks[self.audio_state["track_idx"]]
        duration = track["duration_sec"]
        elapsed = min(self.audio_state["elapsed_sec"], duration)

        self.track_title_label.config(text=track["title"])
        self.artist_album_label.config(
            text=f"{track['artist']}  •  {track['album']}"
        )
        self.elapsed_label.config(text=self._fmt_time(elapsed))
        self.duration_label.config(text=self._fmt_time(duration))

        # Update progress bar width after geometry is known
        self.update_idletasks()
        total_w = max(1, self.bar_bg.winfo_width())
        ratio = elapsed / duration if duration > 0 else 0
        self.progress_fill.place(x=0, y=0, relheight=1.0, width=int(total_w * ratio))

        if self.audio_state["is_playing"]:
            self.play_btn.config(text="⏸ PAUSE", bg=TOYOTA_RED)
        else:
            self.play_btn.config(text="▶ PLAY", bg=GREEN_OK)

        if self.audio_state["muted"] or self.audio_state["volume"] == 0:
            self.vol_val_label.config(text="MUTED", fg=AMBER_WARN)
            self.mute_btn.config(text="UNMUTE", fg=GREEN_OK)
        else:
            vol = self.audio_state["volume"]
            self.vol_val_label.config(text=f"{vol}%", fg=TEXT_PRIMARY)
            self.mute_btn.config(text="MUTE", fg=AMBER_WARN)

        src_name = self.sources[self.audio_state["source_idx"]]
        self.source_btn.config(text=f"SOURCE: {src_name}")

        eq_name = self.eq_presets[self.audio_state["eq_idx"]]
        self.eq_btn.config(text=f"EQ: {eq_name}")

        for i, btn in enumerate(self.queue_buttons):
            active = i == self.audio_state["track_idx"]
            btn.config(
                fg=TOYOTA_RED if active else TEXT_PRIMARY,
                bg="#241518" if active else BG_CARD_ALT,
            )

    def _schedule_tick(self):
        if not self.winfo_exists():
            return
        if self.audio_state["is_playing"]:
            track = self.tracks[self.audio_state["track_idx"]]
            self.audio_state["elapsed_sec"] += 1
            if self.audio_state["elapsed_sec"] >= track["duration_sec"]:
                self.next_track()
            else:
                self._refresh_ui()
        self._tick_job = self.after(1000, self._schedule_tick)

    def _update_clock(self):
        if not self.winfo_exists():
            return
        now_str = datetime.now().strftime("%I:%M %p   |   %a, %b %d")
        self.clock_label.config(text=now_str)
        self._clock_job = self.after(1000, self._update_clock)

    def destroy(self):
        if self._tick_job is not None:
            self.after_cancel(self._tick_job)
            self._tick_job = None
        if self._clock_job is not None:
            self.after_cancel(self._clock_job)
            self._clock_job = None
        super().destroy()


if __name__ == "__main__":
    root = tk.Tk()
    root.title(f"1999 Toyota 4Runner - Audio System ({VERSION})")
    root.geometry("800x480")
    root.resizable(False, False)
    root.configure(bg=BG_MAIN)

    view = AudioSystemView(root)
    view.pack(fill="both", expand=True)
    root.mainloop()
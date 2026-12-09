from datetime import datetime
import random
import tkinter as tk

VERSION = "v2.2"

# ==============================================================================
# WINDOW & THEME CONFIGURATION (800x480 INFOTAINMENT DISPLAY)
# ==============================================================================
root = tk.Tk()
root.title(f"1999 Toyota 4Runner - Infotainment System ({VERSION})")
root.geometry("800x480")
root.resizable(False, False)
root.configure(bg="#0E0F12")

BG_MAIN = "#0E0F12"
BG_CARD = "#17191F"
BG_CARD_ALT = "#1D2028"
BG_CARD_ACTIVE = "#232834"
BORDER_SUBTLE = "#2A2E39"
TOYOTA_RED = "#EB0A1E"
TOYOTA_RED_DARK = "#B50717"
TEXT_PRIMARY = "#F8FAFC"
TEXT_MUTED = "#94A3B8"
ACCENT_BLUE = "#38BDF8"
GREEN_OK = "#22C55E"
AMBER_WARN = "#F59E0B"
RED_LOW = "#EF4444"

# ==============================================================================
# SHARED APPLICATION STATE
# ==============================================================================
app_state = {
    "driver_name": "Driver",
    "active_screen": "FUEL",  # FUEL | WEATHER | DIAG
    "weather_tab": "OVERVIEW",  # OVERVIEW | ROAD_4WD | SIMULATOR
    "transition_after_id": None,
    "auto_after_id": None,
    "auto_weather_refresh": False,
}

name_entry = None

fuel_data = {
    "percent": 78,
    "tank_gallons": 21.0,
    "avg_mpg": 16.8,
    "stations": [
        {"name": "Chevron", "dist": 1.2, "price": 3.69},
        {"name": "Shell", "dist": 2.4, "price": 3.59},
        {"name": "Costco Fuel", "dist": 4.1, "price": 3.39},
    ],
    "station_idx": 0,
    "last_updated": datetime.now().strftime("%I:%M:%S %p"),
}

weather_data = {
    "use_fahrenheit": True,
    "location_idx": 0,
    "selected_hour_idx": 0,
    "last_updated": datetime.now().strftime("%I:%M:%S %p"),
    "gear_checks": {
        "Ice Scraper & Snow Brush": True,
        "Tow Strap & Shackles": True,
        "Tire Deflator / Compressor": False,
        "Flashlight & Winter Gloves": True,
    },
    "locations": [
        {
            "name": "Richland, MI",
            "region": "SW Michigan • Trail & Highway",
            "elevation_ft": 875,
            "pressure_inhg": 29.92,
            "temp_f": 29.0,
            "feels_like_f": 19.0,
            "dew_point_f": 24.0,
            "condition": "Light Snow & Flurries",
            "icon": "❄️",
            "humidity": 82,
            "wind_mph": 14.0,
            "gust_mph": 22.0,
            "wind_dir": "NW",
            "precip_chance": 75,
            "snow_rate_in_hr": 0.6,
            "visibility_mi": 3.5,
            "road_status": "SLICK SPOTS",
            "surface_temp_f": 30.0,
            "notes": "Watch shaded curves and M-89 / Gull Lake bridges for patchy refreeze.",
            "hourly": [
                {"time": "2 PM", "icon": "❄️", "temp_f": 30.0, "precip": 70, "wind": 14},
                {"time": "3 PM", "icon": "🌨️", "temp_f": 28.0, "precip": 80, "wind": 16},
                {"time": "4 PM", "icon": "🌨️", "temp_f": 26.0, "precip": 65, "wind": 15},
                {"time": "5 PM", "icon": "☁️", "temp_f": 24.0, "precip": 35, "wind": 12},
                {"time": "6 PM", "icon": "🌙", "temp_f": 21.0, "precip": 15, "wind": 10},
            ],
        },
        {
            "name": "Grand Rapids, MI",
            "region": "West Michigan • US-131 Corridor",
            "elevation_ft": 656,
            "pressure_inhg": 30.04,
            "temp_f": 31.0,
            "feels_like_f": 23.0,
            "dew_point_f": 24.0,
            "condition": "Lake-Effect Clouds",
            "icon": "⛅",
            "humidity": 74,
            "wind_mph": 11.0,
            "gust_mph": 17.0,
            "wind_dir": "WNW",
            "precip_chance": 40,
            "snow_rate_in_hr": 0.2,
            "visibility_mi": 7.0,
            "road_status": "WET / TREATED",
            "surface_temp_f": 32.0,
            "notes": "Main highways salted and wet; lake-effect bands shifting north/south.",
            "hourly": [
                {"time": "2 PM", "icon": "⛅", "temp_f": 32.0, "precip": 35, "wind": 11},
                {"time": "3 PM", "icon": "❄️", "temp_f": 30.0, "precip": 45, "wind": 13},
                {"time": "4 PM", "icon": "☁️", "temp_f": 28.0, "precip": 30, "wind": 12},
                {"time": "5 PM", "icon": "🌙", "temp_f": 25.0, "precip": 15, "wind": 9},
                {"time": "6 PM", "icon": "🌙", "temp_f": 23.0, "precip": 10, "wind": 8},
            ],
        },
        {
            "name": "Traverse City, MI",
            "region": "Northern MI • Winter Overlook",
            "elevation_ft": 624,
            "pressure_inhg": 29.78,
            "temp_f": 22.0,
            "feels_like_f": 10.0,
            "dew_point_f": 18.0,
            "condition": "Blowing Snow",
            "icon": "🌬️",
            "humidity": 88,
            "wind_mph": 19.0,
            "gust_mph": 29.0,
            "wind_dir": "N",
            "precip_chance": 85,
            "snow_rate_in_hr": 1.2,
            "visibility_mi": 1.8,
            "road_status": "SNOW COVERED",
            "surface_temp_f": 21.0,
            "notes": "Drifting snow across open ridges and bay overlooks; engage 4WD High early.",
            "hourly": [
                {"time": "2 PM", "icon": "🌬️", "temp_f": 22.0, "precip": 85, "wind": 19},
                {"time": "3 PM", "icon": "❄️", "temp_f": 20.0, "precip": 80, "wind": 18},
                {"time": "4 PM", "icon": "❄️", "temp_f": 18.0, "precip": 70, "wind": 16},
                {"time": "5 PM", "icon": "☁️", "temp_f": 16.0, "precip": 45, "wind": 14},
                {"time": "6 PM", "icon": "🌙", "temp_f": 14.0, "precip": 25, "wind": 12},
            ],
        },
    ],
}

diag_data = {
    "coolant_f": 192,
    "battery_v": 14.1,
    "rpm": 780,
    "dtc_codes": ["No Active Codes"],
    "last_updated": datetime.now().strftime("%I:%M:%S %p"),
}


# ==============================================================================
# UTILITY & TIMER HELPERS
# ==============================================================================
def cancel_timers():
    if app_state["transition_after_id"] is not None:
        root.after_cancel(app_state["transition_after_id"])
        app_state["transition_after_id"] = None
    if app_state["auto_after_id"] is not None:
        root.after_cancel(app_state["auto_after_id"])
        app_state["auto_after_id"] = None


def clear_window():
    cancel_timers()
    for widget in root.winfo_children():
        widget.destroy()


def update_clock(label, fmt="%I:%M %p   |   %a, %b %d"):
    if label.winfo_exists():
        label.config(text=datetime.now().strftime(fmt))
        root.after(1000, lambda: update_clock(label, fmt))


# ==============================================================================
# FUEL CALCULATIONS
# ==============================================================================
def get_fuel_color(pct: int) -> str:
    if pct <= 15:
        return RED_LOW
    if pct <= 30:
        return AMBER_WARN
    return GREEN_OK


def compute_fuel_metrics() -> dict:
    pct = max(0, min(100, int(fuel_data["percent"])))
    gallons_left = (pct / 100.0) * fuel_data["tank_gallons"]
    gallons_needed = max(0.0, fuel_data["tank_gallons"] - gallons_left)
    est_range = int(round(gallons_left * fuel_data["avg_mpg"]))
    station = fuel_data["stations"][fuel_data["station_idx"] % len(fuel_data["stations"])]
    est_fill_cost = gallons_needed * station["price"]

    return {
        "pct": pct,
        "gallons_left_text": f"{gallons_left:.1f} gal left",
        "range_text": f"{est_range} mi",
        "mpg_text": f"{fuel_data['avg_mpg']:.1f} MPG",
        "station_text": f"{station['name']}  •  {station['dist']:.1f} mi",
        "price_text": f"${station['price']:.2f} / gal",
        "fill_cost_text": f"Est. fill: ${est_fill_cost:.2f}",
        "color": get_fuel_color(pct),
        "updated_text": f"Updated {fuel_data['last_updated']}",
    }


# ==============================================================================
# WEATHER CALCULATIONS
# ==============================================================================
def get_current_location() -> dict:
    locs = weather_data["locations"]
    return locs[weather_data["location_idx"] % len(locs)]


def format_temp(temp_f: float, use_f: bool, include_unit: bool = True) -> str:
    if use_f:
        val = int(round(temp_f))
        return f"{val}°F" if include_unit else f"{val}°"
    val_c = int(round((temp_f - 32.0) * 5.0 / 9.0))
    return f"{val_c}°C" if include_unit else f"{val_c}°"


def get_road_color(road_status: str) -> str:
    upper = road_status.upper()
    if "SNOW COVERED" in upper or "ICE" in upper or "BLIZZARD" in upper:
        return RED_LOW
    if "SLICK" in upper or "WET" in upper or "FOG" in upper:
        return AMBER_WARN
    return GREEN_OK


def evaluate_traction_profile(loc: dict) -> dict:
    status = loc["road_status"].upper()
    if "SNOW COVERED" in status or loc["visibility_mi"] <= 2.0 or loc["wind_mph"] >= 22:
        return {
            "mode": "4WD HIGH (H4)",
            "mode_color": RED_LOW,
            "speed_cap": "35–45 MPH MAX",
            "following_dist": "6+ SECONDS",
        }
    if "SLICK" in status or loc["temp_f"] <= 32 or loc["precip_chance"] >= 65:
        return {
            "mode": "4WD READY / H4 ON SLIP",
            "mode_color": AMBER_WARN,
            "speed_cap": "45–55 MPH MAX",
            "following_dist": "4–5 SECONDS",
        }
    return {
        "mode": "2WD HIGH (H2)",
        "mode_color": GREEN_OK,
        "speed_cap": "POSTED LIMIT",
        "following_dist": "3–4 SECONDS",
    }


def compute_weather_alert(loc: dict) -> tuple[str, str, str] | None:
    status_upper = loc["road_status"].upper()
    if "SNOW COVERED" in status_upper or loc["visibility_mi"] <= 2.0 or loc["gust_mph"] >= 26:
        return (
            "#2A1215",
            RED_LOW,
            f"⚠ WINTER HAZARD ({loc['name']}): {loc['condition']} • Vis {loc['visibility_mi']:.1f} mi • Gusts {int(loc['gust_mph'])} mph",
        )
    if "SLICK" in status_upper or loc["temp_f"] <= 32:
        return (
            "#291E0B",
            AMBER_WARN,
            f"⚡ FREEZING / TRACTION NOTICE ({loc['name']}): Temp {format_temp(loc['temp_f'], weather_data['use_fahrenheit'])} • Road: {loc['road_status']}",
        )
    return None


# ==============================================================================
# DIAGNOSTICS CALCULATIONS
# ==============================================================================
def get_coolant_status(temp_f: int) -> tuple[str, str]:
    if temp_f >= 225:
        return RED_LOW, "OVERHEATING"
    if temp_f >= 208:
        return AMBER_WARN, "WARM"
    return GREEN_OK, "NORMAL"


def get_battery_status(volts: float) -> tuple[str, str]:
    if volts < 12.2 or volts > 14.8:
        return RED_LOW, "OUT OF RANGE"
    if volts < 13.5:
        return AMBER_WARN, "LOW CHARGE"
    return GREEN_OK, "CHARGING OK"


# ==============================================================================
# SCREEN 1: WELCOME CONSOLE & AUTO-TRANSITION
# ==============================================================================
def show_welcome():
    global name_entry
    clear_window()

    tk.Frame(root, bg=TOYOTA_RED, height=8).pack(fill="x", side="top")
    tk.Frame(root, bg=TOYOTA_RED, height=4).pack(fill="x", side="bottom")

    main_frame = tk.Frame(root, bg=BG_MAIN)
    main_frame.pack(expand=True, fill="both", padx=60, pady=24)

    tk.Label(
        main_frame,
        text="🚙 1999 Toyota 4Runner",
        font=("Helvetica", 24, "bold"),
        fg=TEXT_PRIMARY,
        bg=BG_MAIN,
        anchor="w",
    ).pack(anchor="w", pady=(0, 2))

    tk.Label(
        main_frame,
        text="DRIVER & PASSENGER WELCOME CONSOLE",
        font=("Helvetica", 11, "bold"),
        fg=TOYOTA_RED,
        bg=BG_MAIN,
        anchor="w",
    ).pack(anchor="w", pady=(0, 14))

    seatbelt_card = tk.Frame(
        main_frame,
        bg=BG_CARD,
        padx=18,
        pady=10,
        highlightbackground=ACCENT_BLUE,
        highlightthickness=1,
    )
    seatbelt_card.pack(fill="x", pady=(0, 16))

    tk.Label(
        seatbelt_card,
        text="🛡️ Friendly Reminder: Please buckle up for a safe ride.",
        font=("Helvetica", 11, "bold"),
        fg=ACCENT_BLUE,
        bg=BG_CARD,
        anchor="w",
    ).pack(anchor="w")

    input_card = tk.Frame(
        main_frame,
        bg=BG_CARD,
        padx=20,
        pady=14,
        highlightbackground=TOYOTA_RED,
        highlightthickness=1,
    )
    input_card.pack(fill="x", pady=(0, 16))

    tk.Label(
        input_card,
        text="Enter Driver Name:",
        font=("Helvetica", 12, "bold"),
        fg=TEXT_PRIMARY,
        bg=BG_CARD,
        anchor="w",
    ).pack(anchor="w", pady=(0, 6))

    name_entry = tk.Entry(
        input_card,
        font=("Helvetica", 14),
        bg=BG_CARD_ALT,
        fg=TEXT_PRIMARY,
        insertbackground=TOYOTA_RED,
        relief="flat",
        highlightbackground=BORDER_SUBTLE,
        highlightthickness=1,
    )
    name_entry.pack(fill="x", ipady=6, pady=(0, 6))
    name_entry.bind("<Return>", lambda event: show_welcome_preview())
    name_entry.focus_set()

    if app_state["driver_name"] != "Driver":
        name_entry.insert(0, app_state["driver_name"])

    bottom_frame = tk.Frame(main_frame, bg=BG_MAIN)
    bottom_frame.pack(fill="x", pady=(2, 0))

    time_label = tk.Label(bottom_frame, font=("Helvetica", 11), fg=TEXT_MUTED, bg=BG_MAIN)
    time_label.pack(side="left")
    update_clock(time_label, "%I:%M %p  •  %A, %B %d")

    tk.Button(
        bottom_frame,
        text="🚀 Start Driving",
        font=("Helvetica", 13, "bold"),
        bg=TOYOTA_RED,
        fg="white",
        activebackground=TOYOTA_RED_DARK,
        activeforeground="white",
        padx=24,
        pady=8,
        relief="flat",
        cursor="hand2",
        command=show_welcome_preview,
    ).pack(side="right")


def show_welcome_preview(delay_ms=5000):
    global name_entry
    if name_entry is not None and name_entry.winfo_exists():
        entered_text = name_entry.get().strip()
        if entered_text:
            app_state["driver_name"] = entered_text

    clear_window()

    tk.Frame(root, bg=TOYOTA_RED, height=8).pack(fill="x", side="top")
    tk.Frame(root, bg=TOYOTA_RED, height=4).pack(fill="x", side="bottom")

    main_frame = tk.Frame(root, bg=BG_MAIN)
    main_frame.pack(expand=True, fill="both", padx=60, pady=35)

    tk.Label(
        main_frame,
        text=f"🏔️ Welcome back, {app_state['driver_name']}",
        font=("Helvetica", 26, "bold"),
        fg=TEXT_PRIMARY,
        bg=BG_MAIN,
        anchor="w",
    ).pack(anchor="w", pady=(0, 4))

    tk.Label(
        main_frame,
        text="1999 TOYOTA 4RUNNER  •  LOADING INFOTAINMENT...",
        font=("Helvetica", 12, "bold"),
        fg=TOYOTA_RED,
        bg=BG_MAIN,
        anchor="w",
    ).pack(anchor="w", pady=(0, 24))

    card = tk.Frame(
        main_frame,
        bg=BG_CARD,
        padx=24,
        pady=18,
        highlightbackground=TOYOTA_RED,
        highlightthickness=1,
    )
    card.pack(fill="x", pady=(0, 20))

    tk.Label(
        card,
        text="🟢 All Systems Normal  •  4WD Ready  •  Opening Fuel, Weather & Diagnostics...",
        font=("Helvetica", 12, "bold"),
        fg=GREEN_OK,
        bg=BG_CARD,
        anchor="w",
    ).pack(anchor="w", pady=(0, 6))

    dash_clock = tk.Label(card, font=("Helvetica", 12), fg=TEXT_MUTED, bg=BG_CARD, anchor="w")
    dash_clock.pack(anchor="w")
    update_clock(dash_clock, "%I:%M %p  •  %A, %B %d")

    tk.Button(
        main_frame,
        text="Skip to Dashboard ▸",
        font=("Helvetica", 10, "bold"),
        bg=BG_CARD_ALT,
        fg=ACCENT_BLUE,
        activebackground=BORDER_SUBTLE,
        activeforeground=TEXT_PRIMARY,
        padx=14,
        pady=6,
        relief="flat",
        highlightbackground=BORDER_SUBTLE,
        highlightthickness=1,
        cursor="hand2",
        command=lambda: show_main_shell("FUEL"),
    ).pack(anchor="w")

    app_state["transition_after_id"] = root.after(delay_ms, lambda: show_main_shell("FUEL"))


# ==============================================================================
# UNIFIED MAIN SHELL (FUEL, WEATHER & DIAGNOSTICS)
# ==============================================================================
def show_main_shell(initial_screen="FUEL"):
    app_state["active_screen"] = initial_screen
    clear_window()

    tk.Frame(root, bg=TOYOTA_RED, height=6).pack(fill="x", side="top")
    tk.Frame(root, bg=TOYOTA_RED, height=4).pack(fill="x", side="bottom")

    container = tk.Frame(root, bg=BG_MAIN)
    container.pack(fill="both", expand=True, padx=24, pady=10)

    # Top Navigation Bar
    nav_bar = tk.Frame(container, bg=BG_MAIN)
    nav_bar.pack(fill="x", pady=(0, 8))

    nav_left = tk.Frame(nav_bar, bg=BG_MAIN)
    nav_left.pack(side="left")

    tk.Label(
        nav_left,
        text=f"4RUNNER {VERSION.upper()}  •  {app_state['driver_name'].upper()}",
        font=("Helvetica", 9, "bold"),
        fg=TOYOTA_RED,
        bg=BG_MAIN,
    ).pack(anchor="w")

    nav_buttons = {}
    btn_row = tk.Frame(nav_bar, bg=BG_MAIN)
    btn_row.pack(side="right")

    content_area = tk.Frame(container, bg=BG_MAIN)
    content_area.pack(fill="both", expand=True)

    def switch_screen(screen_name: str):
        app_state["active_screen"] = screen_name
        if screen_name != "WEATHER" and app_state["auto_after_id"] is not None:
            root.after_cancel(app_state["auto_after_id"])
            app_state["auto_after_id"] = None
        render_content()

    nav_items = [
        ("FUEL", "⛽ FUEL"),
        ("WEATHER", "🌤️ WEATHER"),
        ("DIAG", "🛠️ DIAGNOSTICS"),
    ]
    for key, label in nav_items:
        b = tk.Button(
            btn_row,
            text=label,
            font=("Helvetica", 9, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
            activebackground=TOYOTA_RED,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            padx=10,
            pady=5,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
            cursor="hand2",
            command=lambda k=key: switch_screen(k),
        )
        b.pack(side="left", padx=(0, 5))
        nav_buttons[key] = b

    tk.Button(
        btn_row,
        text="🔒 PROFILE",
        font=("Helvetica", 9, "bold"),
        fg=TEXT_MUTED,
        bg=BG_CARD,
        activebackground=BORDER_SUBTLE,
        activeforeground=TEXT_PRIMARY,
        relief="flat",
        padx=10,
        pady=5,
        highlightbackground=BORDER_SUBTLE,
        highlightthickness=1,
        cursor="hand2",
        command=show_welcome,
    ).pack(side="left")

    def render_content():
        for k, btn in nav_buttons.items():
            if k == app_state["active_screen"]:
                btn.config(bg=TOYOTA_RED, fg="#FFFFFF", highlightbackground=TOYOTA_RED)
            else:
                btn.config(bg=BG_CARD, fg=TEXT_PRIMARY, highlightbackground=BORDER_SUBTLE)

        for w in content_area.winfo_children():
            w.destroy()

        screen = app_state["active_screen"]
        if screen == "WEATHER":
            build_weather_view(content_area)
        elif screen == "DIAG":
            build_diagnostics_view(content_area)
        else:
            build_fuel_view(content_area)

    render_content()


# ==============================================================================
# VIEW A: FUEL & STATION MONITOR
# ==============================================================================
def build_fuel_view(parent: tk.Frame):
    header_row = tk.Frame(parent, bg=BG_MAIN)
    header_row.pack(fill="x", pady=(0, 6))

    tk.Label(
        header_row,
        text="FUEL & STATION MONITOR",
        font=("Helvetica", 18, "bold"),
        fg=TEXT_PRIMARY,
        bg=BG_MAIN,
    ).pack(side="left")

    updated_label = tk.Label(header_row, text="", font=("Helvetica", 9), fg=TEXT_MUTED, bg=BG_MAIN)
    updated_label.pack(side="right")

    alert_banner = tk.Frame(
        parent, bg="#2A1215", padx=14, pady=5, highlightbackground=RED_LOW, highlightthickness=1
    )
    alert_label = tk.Label(alert_banner, text="", font=("Helvetica", 9, "bold"), fg="#FCA5A5", bg="#2A1215")
    alert_label.pack(anchor="w")

    gauge_card = tk.Frame(
        parent, bg=BG_CARD, padx=16, pady=10, highlightbackground=BORDER_SUBTLE, highlightthickness=1
    )
    gauge_card.pack(fill="x", pady=(0, 8))

    gauge_top = tk.Frame(gauge_card, bg=BG_CARD)
    gauge_top.pack(fill="x", pady=(0, 6))

    tk.Label(gauge_top, text="FUEL TANK LEVEL", font=("Helvetica", 9, "bold"), fg=TEXT_MUTED, bg=BG_CARD).pack(
        side="left"
    )

    gauge_right = tk.Frame(gauge_top, bg=BG_CARD)
    gauge_right.pack(side="right")

    gallons_label = tk.Label(gauge_right, text="", font=("Helvetica", 11, "bold"), fg=TEXT_MUTED, bg=BG_CARD)
    gallons_label.pack(side="left", padx=(0, 12))

    fuel_pct_label = tk.Label(gauge_right, text="", font=("Helvetica", 18, "bold"), fg=GREEN_OK, bg=BG_CARD)
    fuel_pct_label.pack(side="left")

    gauge_canvas = tk.Canvas(
        gauge_card, height=18, bg=BG_CARD_ALT, highlightthickness=1, highlightbackground=BORDER_SUBTLE, bd=0
    )
    gauge_canvas.pack(fill="x")

    def draw_gauge(pct: int, color: str):
        if not gauge_canvas.winfo_exists():
            return
        gauge_canvas.update_idletasks()
        width = gauge_canvas.winfo_width()
        height = gauge_canvas.winfo_height()
        gauge_canvas.delete("all")
        fill_w = int((pct / 100.0) * width)
        if fill_w > 0:
            gauge_canvas.create_rectangle(0, 0, fill_w, height, fill=color, outline="")
        for frac in (0.25, 0.5, 0.75):
            x_tick = int(width * frac)
            gauge_canvas.create_line(x_tick, 0, x_tick, height, fill="#334155", width=1)

    grid_row = tk.Frame(parent, bg=BG_MAIN)
    grid_row.pack(fill="x", pady=(0, 8))
    grid_row.columnconfigure(0, weight=1, uniform="fcols")
    grid_row.columnconfigure(1, weight=1, uniform="fcols")
    grid_row.columnconfigure(2, weight=2, uniform="fcols")

    range_card = tk.Frame(
        grid_row, bg=BG_CARD, padx=14, pady=10, highlightbackground=BORDER_SUBTLE, highlightthickness=1
    )
    range_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
    tk.Label(range_card, text="EST. RANGE", font=("Helvetica", 9, "bold"), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
    range_val_label = tk.Label(
        range_card, text="", font=("Helvetica", 17, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD
    )
    range_val_label.pack(anchor="w", pady=(6, 0))

    mpg_card = tk.Frame(
        grid_row, bg=BG_CARD, padx=14, pady=10, highlightbackground=BORDER_SUBTLE, highlightthickness=1
    )
    mpg_card.grid(row=0, column=1, sticky="nsew", padx=6)
    tk.Label(mpg_card, text="AVG ECONOMY", font=("Helvetica", 9, "bold"), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
    mpg_val_label = tk.Label(mpg_card, text="", font=("Helvetica", 17, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD)
    mpg_val_label.pack(anchor="w", pady=(6, 0))

    station_card = tk.Frame(
        grid_row, bg=BG_CARD_ALT, padx=14, pady=10, highlightbackground=ACCENT_BLUE, highlightthickness=1
    )
    station_card.grid(row=0, column=2, sticky="nsew", padx=(6, 0))

    station_header = tk.Frame(station_card, bg=BG_CARD_ALT)
    station_header.pack(fill="x")
    tk.Label(
        station_header, text="GAS STATION • REGULAR", font=("Helvetica", 9, "bold"), fg=ACCENT_BLUE, bg=BG_CARD_ALT
    ).pack(side="left")
    price_val_label = tk.Label(
        station_header, text="", font=("Helvetica", 12, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD_ALT
    )
    price_val_label.pack(side="right")

    station_val_label = tk.Label(
        station_card, text="", font=("Helvetica", 14, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD_ALT
    )
    station_val_label.pack(anchor="w", pady=(5, 2))

    station_footer = tk.Frame(station_card, bg=BG_CARD_ALT)
    station_footer.pack(fill="x")
    fill_cost_label = tk.Label(station_footer, text="", font=("Helvetica", 10), fg=TEXT_MUTED, bg=BG_CARD_ALT)
    fill_cost_label.pack(side="left")

    def refresh_fuel_ui():
        if not fuel_pct_label.winfo_exists():
            return
        info = compute_fuel_metrics()
        fuel_pct_label.config(text=f"{info['pct']}%", fg=info["color"])
        gallons_label.config(text=info["gallons_left_text"])
        range_val_label.config(text=info["range_text"])
        mpg_val_label.config(text=info["mpg_text"])
        station_val_label.config(text=info["station_text"])
        price_val_label.config(text=info["price_text"])
        fill_cost_label.config(text=info["fill_cost_text"])
        updated_label.config(text=info["updated_text"])

        alert_banner.pack_forget()
        if info["pct"] <= 10:
            alert_banner.config(bg="#2A1215", highlightbackground=RED_LOW)
            alert_label.config(
                text="⚠ CRITICAL FUEL: Tank at 10% or lower — refuel as soon as possible.",
                bg="#2A1215",
                fg="#FCA5A5",
            )
            alert_banner.pack(fill="x", pady=(0, 6), before=gauge_card)
        elif info["pct"] <= 20:
            alert_banner.config(bg="#291E0B", highlightbackground=AMBER_WARN)
            alert_label.config(
                text="⚡ LOW FUEL WARNING: Tank at or below 20% — consider stopping at a nearby station.",
                bg="#291E0B",
                fg="#FDE68A",
            )
            alert_banner.pack(fill="x", pady=(0, 6), before=gauge_card)

        draw_gauge(info["pct"], info["color"])

    def cycle_station():
        fuel_data["station_idx"] = (fuel_data["station_idx"] + 1) % len(fuel_data["stations"])
        refresh_fuel_ui()

    def simulate_fuel_refresh():
        fuel_data["percent"] = max(5, min(100, fuel_data["percent"] + random.choice([-4, -2, -1, 0, 2])))
        fuel_data["avg_mpg"] = round(max(11.0, min(22.0, fuel_data["avg_mpg"] + random.uniform(-0.3, 0.3))), 1)
        for st in fuel_data["stations"]:
            st["dist"] = round(max(0.2, st["dist"] + random.uniform(-0.2, 0.2)), 1)
            st["price"] = round(max(2.20, st["price"] + random.uniform(-0.04, 0.04)), 2)
        fuel_data["last_updated"] = datetime.now().strftime("%I:%M:%S %p")
        refresh_fuel_ui()

    tk.Button(
        station_footer,
        text="NEXT STATION ▸",
        font=("Helvetica", 8, "bold"),
        bg=BG_CARD,
        fg=ACCENT_BLUE,
        activebackground=BORDER_SUBTLE,
        activeforeground=TEXT_PRIMARY,
        relief="flat",
        padx=8,
        pady=2,
        cursor="hand2",
        command=cycle_station,
    ).pack(side="right")

    footer_row = tk.Frame(parent, bg=BG_MAIN)
    footer_row.pack(fill="x", side="bottom")
    clock_lbl = tk.Label(footer_row, font=("Helvetica", 10), fg=TEXT_MUTED, bg=BG_MAIN)
    clock_lbl.pack(side="left")
    update_clock(clock_lbl)

    tk.Button(
        footer_row,
        text="REFRESH FUEL DATA",
        font=("Helvetica", 10, "bold"),
        bg=TOYOTA_RED,
        fg="#FFFFFF",
        activebackground=TOYOTA_RED_DARK,
        activeforeground="#FFFFFF",
        relief="flat",
        padx=16,
        pady=6,
        cursor="hand2",
        command=simulate_fuel_refresh,
    ).pack(side="right")

    root.after(40, refresh_fuel_ui)


# ==============================================================================
# VIEW B: WEATHER & TRAIL MONITOR
# ==============================================================================
def build_weather_view(parent: tk.Frame):
    top_row = tk.Frame(parent, bg=BG_MAIN)
    top_row.pack(fill="x", pady=(0, 6))

    tk.Label(
        top_row,
        text="WEATHER & TRAIL MONITOR",
        font=("Helvetica", 17, "bold"),
        fg=TEXT_PRIMARY,
        bg=BG_MAIN,
    ).pack(side="left")

    ctrl_right = tk.Frame(top_row, bg=BG_MAIN)
    ctrl_right.pack(side="right")

    loc_btn = tk.Button(
        ctrl_right,
        text="",
        font=("Helvetica", 8, "bold"),
        fg=ACCENT_BLUE,
        bg=BG_CARD,
        relief="flat",
        padx=8,
        pady=3,
        highlightbackground=BORDER_SUBTLE,
        highlightthickness=1,
        cursor="hand2",
    )
    loc_btn.pack(side="left", padx=(0, 5))

    unit_btn = tk.Button(
        ctrl_right,
        text="",
        font=("Helvetica", 8, "bold"),
        fg=TEXT_PRIMARY,
        bg=BG_CARD,
        relief="flat",
        padx=8,
        pady=3,
        highlightbackground=BORDER_SUBTLE,
        highlightthickness=1,
        cursor="hand2",
    )
    unit_btn.pack(side="left", padx=(0, 5))

    auto_btn = tk.Button(
        ctrl_right,
        text="",
        font=("Helvetica", 8, "bold"),
        fg=TEXT_MUTED,
        bg=BG_CARD,
        relief="flat",
        padx=8,
        pady=3,
        highlightbackground=BORDER_SUBTLE,
        highlightthickness=1,
        cursor="hand2",
    )
    auto_btn.pack(side="left")

    tab_bar = tk.Frame(parent, bg=BG_MAIN)
    tab_bar.pack(fill="x", pady=(0, 6))
    tab_buttons = {}

    alert_frame = tk.Frame(
        parent, bg="#2A1215", padx=12, pady=4, highlightbackground=RED_LOW, highlightthickness=1
    )
    alert_lbl = tk.Label(alert_frame, text="", font=("Helvetica", 9, "bold"), fg="#FCA5A5", bg="#2A1215", anchor="w")
    alert_lbl.pack(fill="x")

    body_frame = tk.Frame(parent, bg=BG_MAIN)
    body_frame.pack(fill="both", expand=True)

    footer_row = tk.Frame(parent, bg=BG_MAIN)
    footer_row.pack(fill="x", side="bottom", pady=(4, 0))
    clock_lbl = tk.Label(footer_row, font=("Helvetica", 10), fg=TEXT_MUTED, bg=BG_MAIN)
    clock_lbl.pack(side="left")
    update_clock(clock_lbl)

    def simulate_weather_refresh():
        loc = get_current_location()
        loc["temp_f"] = round(max(-15.0, min(105.0, loc["temp_f"] + random.uniform(-2.0, 2.0))), 1)
        loc["feels_like_f"] = round(loc["temp_f"] - random.uniform(4.0, 11.0), 1)
        loc["wind_mph"] = round(max(0.0, min(40.0, loc["wind_mph"] + random.uniform(-2.5, 2.5))), 1)
        loc["gust_mph"] = round(max(loc["wind_mph"], min(55.0, loc["wind_mph"] + random.uniform(4.0, 12.0))), 1)
        loc["humidity"] = int(max(25, min(100, loc["humidity"] + random.choice([-4, -2, 0, 2, 4]))))
        loc["precip_chance"] = int(max(0, min(100, loc["precip_chance"] + random.choice([-10, -5, 0, 5, 10]))))
        loc["visibility_mi"] = round(max(0.5, min(10.0, loc["visibility_mi"] + random.uniform(-0.8, 0.8))), 1)
        loc["surface_temp_f"] = round(loc["temp_f"] + random.uniform(-2.0, 2.0), 1)

        if loc["visibility_mi"] <= 2.0 or loc["wind_mph"] >= 18:
            loc["road_status"] = "SNOW COVERED"
            loc["condition"] = "Blowing & Heavy Snow"
            loc["icon"] = "🌬️"
        elif loc["temp_f"] <= 32 or loc["precip_chance"] >= 60:
            loc["road_status"] = "SLICK SPOTS"
            loc["condition"] = "Light Snow & Flurries"
            loc["icon"] = "❄️"
        else:
            loc["road_status"] = "WET / TREATED"
            loc["condition"] = "Partly Cloudy"
            loc["icon"] = "⛅"

        weather_data["last_updated"] = datetime.now().strftime("%I:%M:%S %p")
        render_weather_body()

    tk.Button(
        footer_row,
        text="REFRESH WEATHER",
        font=("Helvetica", 10, "bold"),
        bg=TOYOTA_RED,
        fg="#FFFFFF",
        activebackground=TOYOTA_RED_DARK,
        activeforeground="#FFFFFF",
        relief="flat",
        padx=16,
        pady=5,
        cursor="hand2",
        command=simulate_weather_refresh,
    ).pack(side="right")

    def schedule_auto_tick():
        if not app_state["auto_weather_refresh"] or not body_frame.winfo_exists():
            return
        simulate_weather_refresh()
        app_state["auto_after_id"] = root.after(5000, schedule_auto_tick)

    def cycle_loc():
        weather_data["location_idx"] = (weather_data["location_idx"] + 1) % len(weather_data["locations"])
        weather_data["selected_hour_idx"] = 0
        render_weather_body()

    def toggle_unit():
        weather_data["use_fahrenheit"] = not weather_data["use_fahrenheit"]
        render_weather_body()

    def toggle_auto():
        app_state["auto_weather_refresh"] = not app_state["auto_weather_refresh"]
        if app_state["auto_weather_refresh"]:
            schedule_auto_tick()
        elif app_state["auto_after_id"] is not None:
            root.after_cancel(app_state["auto_after_id"])
            app_state["auto_after_id"] = None
        render_weather_body()

    loc_btn.config(command=cycle_loc)
    unit_btn.config(command=toggle_unit)
    auto_btn.config(command=toggle_auto)

    def set_tab(tab_key: str):
        app_state["weather_tab"] = tab_key
        render_weather_body()

    for t_key, t_label in [
        ("OVERVIEW", "🌤️ OVERVIEW"),
        ("ROAD_4WD", "🏔️ ROAD & 4WD"),
        ("SIMULATOR", "🎛️ SIMULATOR"),
    ]:
        b = tk.Button(
            tab_bar,
            text=t_label,
            font=("Helvetica", 8, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
            activebackground=TOYOTA_RED,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            padx=10,
            pady=4,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
            cursor="hand2",
            command=lambda k=t_key: set_tab(k),
        )
        b.pack(side="left", padx=(0, 6))
        tab_buttons[t_key] = b

    def render_weather_body():
        if not body_frame.winfo_exists():
            return
        loc = get_current_location()
        use_f = weather_data["use_fahrenheit"]

        loc_btn.config(text=f"{loc['name'].split(',')[0].upper()} ▸")
        unit_btn.config(text="°F" if use_f else "°C")
        auto_btn.config(
            text="AUTO: ON" if app_state["auto_weather_refresh"] else "AUTO: OFF",
            fg=GREEN_OK if app_state["auto_weather_refresh"] else TEXT_MUTED,
        )

        for k, btn in tab_buttons.items():
            if k == app_state["weather_tab"]:
                btn.config(bg=TOYOTA_RED, fg="#FFFFFF", highlightbackground=TOYOTA_RED)
            else:
                btn.config(bg=BG_CARD, fg=TEXT_PRIMARY, highlightbackground=BORDER_SUBTLE)

        alert_info = compute_weather_alert(loc)
        alert_frame.pack_forget()
        if alert_info is not None:
            bg_c, border_c, msg = alert_info
            alert_frame.config(bg=bg_c, highlightbackground=border_c)
            alert_lbl.config(text=msg, bg=bg_c)
            alert_frame.pack(fill="x", pady=(0, 5), before=body_frame)

        for w in body_frame.winfo_children():
            w.destroy()

        tab = app_state["weather_tab"]
        if tab == "ROAD_4WD":
            _build_road_tab(body_frame, loc, use_f, render_weather_body)
        elif tab == "SIMULATOR":
            _build_sim_tab(body_frame, loc, render_weather_body)
        else:
            _build_overview_tab(body_frame, loc, use_f, render_weather_body)

    render_weather_body()


def _build_overview_tab(parent: tk.Frame, loc: dict, use_f: bool, redraw_cb):
    hero = tk.Frame(parent, bg=BG_CARD, padx=14, pady=6, highlightbackground=BORDER_SUBTLE, highlightthickness=1)
    hero.pack(fill="x", pady=(0, 5))

    h_left = tk.Frame(hero, bg=BG_CARD)
    h_left.pack(side="left", anchor="w")
    tk.Label(h_left, text=f"{loc['name']}  •  {loc['region']}", font=("Helvetica", 12, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w")
    tk.Label(
        h_left,
        text=f"{loc['icon']}  {loc['condition']}  |  Elev: {loc['elevation_ft']} ft  |  Baro: {loc['pressure_inhg']:.2f} inHg",
        font=("Helvetica", 9),
        fg=TEXT_MUTED,
        bg=BG_CARD,
    ).pack(anchor="w")

    h_right = tk.Frame(hero, bg=BG_CARD)
    h_right.pack(side="right", anchor="e")
    tk.Label(h_right, text=format_temp(loc["temp_f"], use_f), font=("Helvetica", 20, "bold"), fg=ACCENT_BLUE, bg=BG_CARD).pack(anchor="e")
    tk.Label(h_right, text=f"Feels {format_temp(loc['feels_like_f'], use_f)}", font=("Helvetica", 9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="e")

    metrics = tk.Frame(parent, bg=BG_MAIN)
    metrics.pack(fill="x", pady=(0, 5))
    for c in range(3):
        metrics.columnconfigure(c, weight=1, uniform="wm")

    c1 = tk.Frame(metrics, bg=BG_CARD, padx=10, pady=6, highlightbackground=BORDER_SUBTLE, highlightthickness=1)
    c1.grid(row=0, column=0, sticky="nsew", padx=(0, 4))
    tk.Label(c1, text="WIND & VISIBILITY", font=("Helvetica", 8, "bold"), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
    tk.Label(c1, text=f"{int(round(loc['wind_mph']))} mph {loc['wind_dir']}", font=("Helvetica", 13, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w")
    tk.Label(c1, text=f"Gusts {int(round(loc['gust_mph']))} mph • Vis {loc['visibility_mi']:.1f} mi", font=("Helvetica", 8), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")

    c2 = tk.Frame(metrics, bg=BG_CARD, padx=10, pady=6, highlightbackground=BORDER_SUBTLE, highlightthickness=1)
    c2.grid(row=0, column=1, sticky="nsew", padx=4)
    tk.Label(c2, text="PRECIP & HUMIDITY", font=("Helvetica", 8, "bold"), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
    tk.Label(c2, text=f"{int(round(loc['precip_chance']))}% Chance", font=("Helvetica", 13, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w")
    tk.Label(c2, text=f"Humidity {int(round(loc['humidity']))}% • Snow {loc['snow_rate_in_hr']:.1f} in/hr", font=("Helvetica", 8), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")

    traction = evaluate_traction_profile(loc)
    c3 = tk.Frame(metrics, bg=BG_CARD_ALT, padx=10, pady=6, highlightbackground=ACCENT_BLUE, highlightthickness=1)
    c3.grid(row=0, column=2, sticky="nsew", padx=(4, 0))
    tk.Label(c3, text="ROAD & 4WD", font=("Helvetica", 8, "bold"), fg=ACCENT_BLUE, bg=BG_CARD_ALT).pack(anchor="w")
    tk.Label(c3, text=loc["road_status"], font=("Helvetica", 13, "bold"), fg=get_road_color(loc["road_status"]), bg=BG_CARD_ALT).pack(anchor="w")
    tk.Label(c3, text=f"{traction['mode']} • {traction['speed_cap']}", font=("Helvetica", 8), fg=TEXT_MUTED, bg=BG_CARD_ALT).pack(anchor="w")

    hourly_box = tk.Frame(parent, bg=BG_CARD, padx=10, pady=6, highlightbackground=BORDER_SUBTLE, highlightthickness=1)
    hourly_box.pack(fill="both", expand=True)

    sel_idx = weather_data["selected_hour_idx"] % len(loc["hourly"])
    chosen = loc["hourly"][sel_idx]
    top_h = tk.Frame(hourly_box, bg=BG_CARD)
    top_h.pack(fill="x", pady=(0, 4))
    tk.Label(top_h, text="HOURLY FORECAST (CLICK SLOT)", font=("Helvetica", 8, "bold"), fg=TEXT_MUTED, bg=BG_CARD).pack(side="left")
    tk.Label(
        top_h,
        text=f"{chosen['time']}: {format_temp(chosen['temp_f'], use_f)} | Precip {chosen['precip']}% | Wind {chosen['wind']} mph",
        font=("Helvetica", 8, "bold"),
        fg=ACCENT_BLUE,
        bg=BG_CARD,
    ).pack(side="right")

    slots_row = tk.Frame(hourly_box, bg=BG_CARD)
    slots_row.pack(fill="both", expand=True)

    def select_hour(i: int):
        weather_data["selected_hour_idx"] = i
        redraw_cb()

    for idx, h in enumerate(loc["hourly"]):
        slots_row.columnconfigure(idx, weight=1, uniform="hs")
        is_sel = idx == sel_idx
        bg_c = BG_CARD_ACTIVE if is_sel else BG_CARD_ALT
        btn = tk.Button(
            slots_row,
            bg=bg_c,
            activebackground=BG_CARD_ACTIVE,
            relief="flat",
            highlightbackground=TOYOTA_RED if is_sel else BORDER_SUBTLE,
            highlightthickness=1,
            cursor="hand2",
            pady=3,
            command=lambda i=idx: select_hour(i),
        )
        btn.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 3, 0 if idx == 4 else 3))
        tk.Label(btn, text=h["time"], font=("Helvetica", 8, "bold"), fg=TEXT_MUTED, bg=bg_c).pack()
        tk.Label(btn, text=f"{h['icon']} {format_temp(h['temp_f'], use_f, False)}", font=("Helvetica", 10, "bold"), fg=TEXT_PRIMARY, bg=bg_c).pack()
        tk.Label(btn, text=f"{h['precip']}%", font=("Helvetica", 8), fg=ACCENT_BLUE, bg=bg_c).pack()


def _build_road_tab(parent: tk.Frame, loc: dict, use_f: bool, redraw_cb):
    traction = evaluate_traction_profile(loc)
    split = tk.Frame(parent, bg=BG_MAIN)
    split.pack(fill="both", expand=True)
    split.columnconfigure(0, weight=3, uniform="rc")
    split.columnconfigure(1, weight=2, uniform="rc")

    left = tk.Frame(split, bg=BG_CARD, padx=12, pady=8, highlightbackground=BORDER_SUBTLE, highlightthickness=1)
    left.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
    tk.Label(left, text="4RUNNER TRACTION ADVISORY", font=("Helvetica", 8, "bold"), fg=TOYOTA_RED, bg=BG_CARD).pack(anchor="w")
    tk.Label(left, text=traction["mode"], font=("Helvetica", 15, "bold"), fg=traction["mode_color"], bg=BG_CARD).pack(anchor="w", pady=(2, 2))
    tk.Label(left, text=f"Speed: {traction['speed_cap']}  •  Gap: {traction['following_dist']}", font=("Helvetica", 9, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w")
    tk.Label(left, text=f"Air: {format_temp(loc['temp_f'], use_f)}  |  Pavement: {format_temp(loc['surface_temp_f'], use_f)}", font=("Helvetica", 9), fg=ACCENT_BLUE, bg=BG_CARD).pack(anchor="w", pady=(2, 4))
    tk.Label(left, text=loc["notes"], font=("Helvetica", 9), fg=TEXT_MUTED, bg=BG_CARD, wraplength=380, justify="left").pack(anchor="w", pady=(0, 6))

    btn_row = tk.Frame(left, bg=BG_CARD)
    btn_row.pack(anchor="w")

    def set_road(state: str):
        loc["road_status"] = state
        redraw_cb()

    for r_state in ["CLEAR / DRY", "WET / TREATED", "SLICK SPOTS", "SNOW COVERED"]:
        cur = loc["road_status"].upper() == r_state
        tk.Button(
            btn_row,
            text=r_state,
            font=("Helvetica", 8, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD_ACTIVE if cur else BG_CARD_ALT,
            relief="flat",
            padx=6,
            pady=3,
            highlightbackground=ACCENT_BLUE if cur else BORDER_SUBTLE,
            highlightthickness=1,
            cursor="hand2",
            command=lambda s=r_state: set_road(s),
        ).pack(side="left", padx=(0, 4))

    right = tk.Frame(split, bg=BG_CARD_ALT, padx=12, pady=8, highlightbackground=ACCENT_BLUE, highlightthickness=1)
    right.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
    tk.Label(right, text="WINTER & RECOVERY KIT", font=("Helvetica", 8, "bold"), fg=ACCENT_BLUE, bg=BG_CARD_ALT).pack(anchor="w", pady=(0, 4))

    def toggle_gear(item: str):
        weather_data["gear_checks"][item] = not weather_data["gear_checks"][item]
        redraw_cb()

    for item, checked in weather_data["gear_checks"].items():
        tk.Button(
            right,
            text=f"{'☑' if checked else '☐'}  {item}",
            font=("Helvetica", 9, "bold" if checked else "normal"),
            fg=GREEN_OK if checked else TEXT_MUTED,
            bg=BG_CARD,
            anchor="w",
            relief="flat",
            padx=8,
            pady=3,
            cursor="hand2",
            command=lambda k=item: toggle_gear(k),
        ).pack(fill="x", pady=(0, 3))


def _build_sim_tab(parent: tk.Frame, loc: dict, redraw_cb):
    sim = tk.Frame(parent, bg=BG_CARD, padx=14, pady=8, highlightbackground=BORDER_SUBTLE, highlightthickness=1)
    sim.pack(fill="both", expand=True)
    tk.Label(sim, text=f"MANUAL SENSOR OVERRIDE — {loc['name'].upper()}", font=("Helvetica", 9, "bold"), fg=ACCENT_BLUE, bg=BG_CARD).pack(anchor="w", pady=(0, 4))

    def make_slider(label_txt, frm, to, val, res=1):
        row = tk.Frame(sim, bg=BG_CARD)
        row.pack(fill="x", pady=(0, 2))
        tk.Label(row, text=label_txt, font=("Helvetica", 9, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD, width=18, anchor="w").pack(side="left")
        sc = tk.Scale(row, from_=frm, to=to, resolution=res, orient="horizontal", bg=BG_CARD, fg=TEXT_PRIMARY, troughcolor=BG_CARD_ALT, highlightthickness=0, length=340)
        sc.set(val)
        sc.pack(side="left")
        return sc

    t_sc = make_slider("Ambient Temp (°F):", -15, 95, int(round(loc["temp_f"])))
    w_sc = make_slider("Wind Speed (mph):", 0, 45, int(round(loc["wind_mph"])))
    v_sc = make_slider("Visibility (miles):", 0.5, 10.0, loc["visibility_mi"], 0.5)

    def apply_vals():
        loc["temp_f"] = float(t_sc.get())
        loc["wind_mph"] = float(w_sc.get())
        loc["gust_mph"] = round(loc["wind_mph"] + 6.0, 1)
        loc["visibility_mi"] = float(v_sc.get())
        loc["feels_like_f"] = round(loc["temp_f"] - (loc["wind_mph"] * 0.45), 1)
        loc["surface_temp_f"] = round(loc["temp_f"] - 1.0, 1)
        app_state["weather_tab"] = "OVERVIEW"
        redraw_cb()

    tk.Button(
        sim,
        text="APPLY & VIEW OVERVIEW",
        font=("Helvetica", 9, "bold"),
        fg="#FFFFFF",
        bg=TOYOTA_RED,
        activebackground=TOYOTA_RED_DARK,
        relief="flat",
        padx=14,
        pady=4,
        cursor="hand2",
        command=apply_vals,
    ).pack(anchor="w", pady=(4, 0))


# ==============================================================================
# VIEW C: ENGINE & SYSTEM DIAGNOSTICS
# ==============================================================================
def build_diagnostics_view(parent: tk.Frame):
    header_row = tk.Frame(parent, bg=BG_MAIN)
    header_row.pack(fill="x", pady=(0, 6))

    tk.Label(
        header_row,
        text="ENGINE & SYSTEM DIAGNOSTICS",
        font=("Helvetica", 17, "bold"),
        fg=TEXT_PRIMARY,
        bg=BG_MAIN,
    ).pack(side="left")

    right_hdr = tk.Frame(header_row, bg=BG_MAIN)
    right_hdr.pack(side="right")

    updated_label = tk.Label(right_hdr, text="", font=("Helvetica", 8), fg=TEXT_MUTED, bg=BG_MAIN)
    updated_label.pack(side="left", padx=(0, 8))

    status_badge = tk.Label(
        right_hdr,
        text="● SYSTEM READY",
        font=("Helvetica", 9, "bold"),
        fg=GREEN_OK,
        bg=BG_CARD,
        padx=10,
        pady=3,
        highlightbackground=BORDER_SUBTLE,
        highlightthickness=1,
    )
    status_badge.pack(side="left")

    alert_banner = tk.Frame(
        parent, bg="#2A1215", padx=12, pady=4, highlightbackground=RED_LOW, highlightthickness=1
    )
    alert_label = tk.Label(alert_banner, text="", font=("Helvetica", 9, "bold"), fg="#FCA5A5", bg="#2A1215", anchor="w")
    alert_label.pack(fill="x")

    top_grid = tk.Frame(parent, bg=BG_MAIN)
    top_grid.pack(fill="x", pady=(0, 8))
    for c in range(3):
        top_grid.columnconfigure(c, weight=1, uniform="diag_cols")

    # Coolant Card
    coolant_card = tk.Frame(
        top_grid, bg=BG_CARD, padx=14, pady=10, highlightbackground=BORDER_SUBTLE, highlightthickness=1
    )
    coolant_card.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
    tk.Label(coolant_card, text="COOLANT TEMP", font=("Helvetica", 8, "bold"), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
    coolant_val_label = tk.Label(coolant_card, text="", font=("Helvetica", 18, "bold"), fg=GREEN_OK, bg=BG_CARD)
    coolant_val_label.pack(anchor="w", pady=(4, 2))
    coolant_sub_label = tk.Label(coolant_card, text="", font=("Helvetica", 8, "bold"), fg=GREEN_OK, bg=BG_CARD)
    coolant_sub_label.pack(anchor="w")

    # Battery Card
    battery_card = tk.Frame(
        top_grid, bg=BG_CARD, padx=14, pady=10, highlightbackground=BORDER_SUBTLE, highlightthickness=1
    )
    battery_card.grid(row=0, column=1, sticky="nsew", padx=5)
    tk.Label(battery_card, text="BATTERY / ALTERNATOR", font=("Helvetica", 8, "bold"), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
    battery_val_label = tk.Label(battery_card, text="", font=("Helvetica", 18, "bold"), fg=GREEN_OK, bg=BG_CARD)
    battery_val_label.pack(anchor="w", pady=(4, 2))
    battery_sub_label = tk.Label(battery_card, text="", font=("Helvetica", 8, "bold"), fg=GREEN_OK, bg=BG_CARD)
    battery_sub_label.pack(anchor="w")

    # RPM Card
    rpm_card = tk.Frame(
        top_grid, bg=BG_CARD, padx=14, pady=10, highlightbackground=BORDER_SUBTLE, highlightthickness=1
    )
    rpm_card.grid(row=0, column=2, sticky="nsew", padx=(5, 0))
    tk.Label(rpm_card, text="ENGINE SPEED", font=("Helvetica", 8, "bold"), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
    rpm_val_label = tk.Label(rpm_card, text="", font=("Helvetica", 18, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD)
    rpm_val_label.pack(anchor="w", pady=(4, 2))
    rpm_sub_label = tk.Label(rpm_card, text="", font=("Helvetica", 8, "bold"), fg=TEXT_MUTED, bg=BG_CARD)
    rpm_sub_label.pack(anchor="w")

    # Trouble Codes Card
    dtc_card = tk.Frame(
        parent, bg=BG_CARD_ALT, padx=16, pady=10, highlightbackground=ACCENT_BLUE, highlightthickness=1
    )
    dtc_card.pack(fill="x", pady=(0, 8))

    dtc_header = tk.Frame(dtc_card, bg=BG_CARD_ALT)
    dtc_header.pack(fill="x")
    tk.Label(dtc_header, text="OBD-II TROUBLE CODES (DTC)", font=("Helvetica", 8, "bold"), fg=ACCENT_BLUE, bg=BG_CARD_ALT).pack(
        side="left"
    )

    dtc_val_label = tk.Label(
        dtc_card,
        text="",
        font=("Helvetica", 13, "bold"),
        fg=GREEN_OK,
        bg=BG_CARD_ALT,
        anchor="w",
        justify="left",
    )
    dtc_val_label.pack(anchor="w", pady=(4, 0))

    def refresh_diag_ui():
        if not coolant_val_label.winfo_exists():
            return
        coolant = int(diag_data["coolant_f"])
        volts = float(diag_data["battery_v"])
        rpm = int(diag_data["rpm"])
        codes = diag_data["dtc_codes"]

        coolant_color, coolant_state = get_coolant_status(coolant)
        battery_color, battery_state = get_battery_status(volts)
        rpm_state = "IDLE" if rpm <= 950 else ("CRUISE" if rpm <= 2400 else "HIGH RPM")

        coolant_val_label.config(text=f"{coolant} °F", fg=coolant_color)
        coolant_sub_label.config(text=coolant_state, fg=coolant_color)

        battery_val_label.config(text=f"{volts:.1f} V", fg=battery_color)
        battery_sub_label.config(text=battery_state, fg=battery_color)

        rpm_val_label.config(text=f"{rpm} RPM")
        rpm_sub_label.config(text=rpm_state)

        has_faults = not (len(codes) == 1 and codes[0] == "No Active Codes")
        dtc_val_label.config(text="  •  ".join(codes), fg=AMBER_WARN if has_faults else GREEN_OK)

        any_warning = has_faults or coolant >= 208 or volts < 13.5 or volts > 14.8
        status_badge.config(
            text="● CHECK ALERT" if any_warning else "● SYSTEM READY",
            fg=AMBER_WARN if any_warning else GREEN_OK,
        )
        updated_label.config(text=f"Scanned {diag_data['last_updated']}")

        alert_banner.pack_forget()
        if coolant >= 225 or volts < 12.2 or volts > 14.8:
            alert_banner.config(bg="#2A1215", highlightbackground=RED_LOW)
            alert_label.config(
                text="⚠ CRITICAL SENSOR ALERT: Check coolant temperature and charging voltage immediately.",
                bg="#2A1215",
                fg="#FCA5A5",
            )
            alert_banner.pack(fill="x", pady=(0, 6), before=top_grid)
        elif coolant >= 208 or volts < 13.5 or has_faults:
            alert_banner.config(bg="#291E0B", highlightbackground=AMBER_WARN)
            alert_label.config(
                text="⚡ DIAGNOSTIC NOTICE: Elevated reading or active trouble code detected.",
                bg="#291E0B",
                fg="#FDE68A",
            )
            alert_banner.pack(fill="x", pady=(0, 6), before=top_grid)

    def clear_codes():
        diag_data["dtc_codes"] = ["No Active Codes"]
        diag_data["last_updated"] = datetime.now().strftime("%I:%M:%S %p")
        refresh_diag_ui()

    def simulate_diag_refresh():
        diag_data["coolant_f"] = max(175, min(230, diag_data["coolant_f"] + random.randint(-3, 5)))
        diag_data["battery_v"] = round(max(11.8, min(15.0, diag_data["battery_v"] + random.uniform(-0.3, 0.3))), 1)
        diag_data["rpm"] = max(650, min(3400, diag_data["rpm"] + random.choice([-150, -50, 0, 100, 350])))
        diag_data["dtc_codes"] = random.choice([
            ["No Active Codes"],
            ["No Active Codes"],
            ["P0171 (System Too Lean)"],
            ["P0300 (Random Misfire)", "P0115 (ECT Sensor)"],
        ])
        diag_data["last_updated"] = datetime.now().strftime("%I:%M:%S %p")
        refresh_diag_ui()

    tk.Button(
        dtc_header,
        text="CLEAR CODES",
        font=("Helvetica", 8, "bold"),
        bg=BG_CARD,
        fg=ACCENT_BLUE,
        activebackground=BORDER_SUBTLE,
        activeforeground=TEXT_PRIMARY,
        relief="flat",
        padx=8,
        pady=2,
        cursor="hand2",
        command=clear_codes,
    ).pack(side="right")

    footer_row = tk.Frame(parent, bg=BG_MAIN)
    footer_row.pack(fill="x", side="bottom")
    clock_lbl = tk.Label(footer_row, font=("Helvetica", 10), fg=TEXT_MUTED, bg=BG_MAIN)
    clock_lbl.pack(side="left")
    update_clock(clock_lbl)

    tk.Button(
        footer_row,
        text="SCAN SENSORS",
        font=("Helvetica", 10, "bold"),
        bg=TOYOTA_RED,
        fg="#FFFFFF",
        activebackground=TOYOTA_RED_DARK,
        activeforeground="#FFFFFF",
        relief="flat",
        padx=16,
        pady=5,
        cursor="hand2",
        command=simulate_diag_refresh,
    ).pack(side="right")

    refresh_diag_ui()


# ==============================================================================
# LAUNCH APPLICATION
# ==============================================================================
show_welcome()
root.mainloop()
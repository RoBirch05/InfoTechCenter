from datetime import datetime
import random
import tkinter as tk

VERSION = "v1.3"

# Initialize main window (800x480 infotainment display)
root = tk.Tk()
root.title(f"1999 Toyota 4Runner - Weather Monitor ({VERSION})")
root.geometry("800x480")
root.resizable(False, False)
root.configure(bg="#0E0F12")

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
RED_LOW = "#EF4444"

# Weather & road-condition state (numeric values make alerts & unit math clean)
weather_data = {
    "use_fahrenheit": True,
    "location_idx": 0,
    "last_updated": datetime.now().strftime("%I:%M:%S %p"),
    "locations": [
        {
            "name": "Richland, MI",
            "region": "SW Michigan • Trail & Highway",
            "temp_f": 29,
            "feels_like_f": 19,
            "condition": "Light Snow & Flurries",
            "icon": "❄️",
            "humidity": 82,
            "wind_mph": 14,
            "wind_dir": "NW",
            "precip_chance": 75,
            "visibility_mi": 3.5,
            "road_status": "SLICK SPOTS",
            "hourly": [
                {"time": "2 PM", "icon": "❄️", "temp_f": 30, "precip": 70},
                {"time": "3 PM", "icon": "🌨️", "temp_f": 28, "precip": 80},
                {"time": "4 PM", "icon": "🌨️", "temp_f": 26, "precip": 65},
                {"time": "5 PM", "icon": "☁️", "temp_f": 24, "precip": 35},
                {"time": "6 PM", "icon": "🌙", "temp_f": 21, "precip": 15},
            ],
        },
        {
            "name": "Grand Rapids, MI",
            "region": "West Michigan • US-131 Corridor",
            "temp_f": 31,
            "feels_like_f": 23,
            "condition": "Lake-Effect Clouds",
            "icon": "⛅",
            "humidity": 74,
            "wind_mph": 11,
            "wind_dir": "WNW",
            "precip_chance": 40,
            "visibility_mi": 7.0,
            "road_status": "WET / TREATED",
            "hourly": [
                {"time": "2 PM", "icon": "⛅", "temp_f": 32, "precip": 35},
                {"time": "3 PM", "icon": "❄️", "temp_f": 30, "precip": 45},
                {"time": "4 PM", "icon": "☁️", "temp_f": 28, "precip": 30},
                {"time": "5 PM", "icon": "🌙", "temp_f": 25, "precip": 15},
                {"time": "6 PM", "icon": "🌙", "temp_f": 23, "precip": 10},
            ],
        },
        {
            "name": "Traverse City, MI",
            "region": "Northern MI • Winter Overlook",
            "temp_f": 22,
            "feels_like_f": 10,
            "condition": "Blowing Snow",
            "icon": "🌬️",
            "humidity": 88,
            "wind_mph": 19,
            "wind_dir": "N",
            "precip_chance": 85,
            "visibility_mi": 1.8,
            "road_status": "SNOW COVERED",
            "hourly": [
                {"time": "2 PM", "icon": "🌬️", "temp_f": 22, "precip": 85},
                {"time": "3 PM", "icon": "❄️", "temp_f": 20, "precip": 80},
                {"time": "4 PM", "icon": "❄️", "temp_f": 18, "precip": 70},
                {"time": "5 PM", "icon": "☁️", "temp_f": 16, "precip": 45},
                {"time": "6 PM", "icon": "🌙", "temp_f": 14, "precip": 25},
            ],
        },
    ],
}


def f_to_c(temp_f: float) -> float:
    return (temp_f - 32.0) * 5.0 / 9.0


def format_temp(temp_f: float, use_f: bool, include_unit: bool = True) -> str:
    if use_f:
        val = int(round(temp_f))
        return f"{val}°F" if include_unit else f"{val}°"
    val_c = int(round(f_to_c(temp_f)))
    return f"{val_c}°C" if include_unit else f"{val_c}°"


def get_road_color(road_status: str) -> str:
    upper = road_status.upper()
    if "SNOW COVERED" in upper or "ICE" in upper or "BLIZZARD" in upper:
        return RED_LOW
    if "SLICK" in upper or "WET" in upper or "FOG" in upper:
        return AMBER_WARN
    return GREEN_OK


def get_4wd_advisory(loc: dict) -> str:
    status = loc["road_status"].upper()
    if "SNOW COVERED" in status or loc["visibility_mi"] <= 2.0:
        return "4WD HIGH Recommended • Low Vis"
    if "SLICK" in status or loc["precip_chance"] >= 70:
        return "4WD Ready • Watch Bridges"
    return "2WD / Auto Ready • Clear Traction"


def compute_weather_metrics(data: dict) -> dict:
    locs = data["locations"]
    idx = data["location_idx"] % len(locs)
    loc = locs[idx]
    use_f = bool(data["use_fahrenheit"])

    return {
        "location_name": loc["name"],
        "region": loc["region"],
        "icon": loc["icon"],
        "condition": loc["condition"],
        "temp_text": format_temp(loc["temp_f"], use_f, include_unit=True),
        "feels_like_text": f"Feels like {format_temp(loc['feels_like_f'], use_f, include_unit=True)}",
        "humidity_text": f"{int(round(loc['humidity']))}%",
        "wind_text": f"{int(round(loc['wind_mph']))} mph {loc['wind_dir']}",
        "precip_text": f"{int(round(loc['precip_chance']))}%",
        "visibility_text": f"{loc['visibility_mi']:.1f} mi",
        "road_status": loc["road_status"],
        "road_color": get_road_color(loc["road_status"]),
        "advisory_text": get_4wd_advisory(loc),
        "hourly": [
            {
                "time": item["time"],
                "icon": item["icon"],
                "temp": format_temp(item["temp_f"], use_f, include_unit=False),
                "precip": f"{int(round(item['precip']))}%",
            }
            for item in loc["hourly"]
        ],
        "unit_badge_text": "°F" if use_f else "°C",
        "updated_text": f"Updated {data['last_updated']}",
    }


def update_clock(label):
    if label.winfo_exists():
        now_str = datetime.now().strftime("%I:%M %p   |   %a, %b %d")
        label.config(text=now_str)
        root.after(1000, lambda: update_clock(label))


# --- Top & Bottom Accent Bars ---
tk.Frame(root, bg=TOYOTA_RED, height=6).pack(fill="x", side="top")
tk.Frame(root, bg=TOYOTA_RED, height=4).pack(fill="x", side="bottom")

# --- Main Layout Container ---
container = tk.Frame(root, bg=BG_MAIN)
container.pack(fill="both", expand=True, padx=26, pady=12)

# --- Header Row ---
header_row = tk.Frame(container, bg=BG_MAIN)
header_row.pack(fill="x", pady=(0, 8))

header_left = tk.Frame(header_row, bg=BG_MAIN)
header_left.pack(side="left", anchor="w")

tk.Label(
    header_left,
    text=f"1999 TOYOTA 4RUNNER  •  WEATHER {VERSION.upper()}",
    font=("Helvetica", 10, "bold"),
    fg=TOYOTA_RED,
    bg=BG_MAIN,
).pack(anchor="w")

tk.Label(
    header_left,
    text="WEATHER & ROAD MONITOR",
    font=("Helvetica", 21, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_MAIN,
).pack(anchor="w")

header_right = tk.Frame(header_row, bg=BG_MAIN)
header_right.pack(side="right", anchor="center")

updated_label = tk.Label(
    header_right,
    text="",
    font=("Helvetica", 9),
    fg=TEXT_MUTED,
    bg=BG_MAIN,
)
updated_label.pack(anchor="e", pady=(0, 4))

controls_right = tk.Frame(header_right, bg=BG_MAIN)
controls_right.pack(anchor="e")


def toggle_temp_unit():
    weather_data["use_fahrenheit"] = not weather_data["use_fahrenheit"]
    refresh_display()


unit_btn = tk.Button(
    controls_right,
    text="°F",
    font=("Helvetica", 9, "bold"),
    fg=ACCENT_BLUE,
    bg=BG_CARD,
    activebackground=BORDER_SUBTLE,
    activeforeground=TEXT_PRIMARY,
    relief="flat",
    padx=8,
    pady=3,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
    cursor="hand2",
    command=toggle_temp_unit,
)
unit_btn.pack(side="left", padx=(0, 6))

status_badge = tk.Label(
    controls_right,
    text="● LIVE WEATHER",
    font=("Helvetica", 10, "bold"),
    fg=GREEN_OK,
    bg=BG_CARD,
    padx=12,
    pady=4,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
status_badge.pack(side="left")

# --- Optional Weather / Road Alert Banner ---
alert_banner = tk.Frame(
    container,
    bg="#2A1215",
    padx=14,
    pady=6,
    highlightbackground=RED_LOW,
    highlightthickness=1,
)
alert_label = tk.Label(
    alert_banner,
    text="",
    font=("Helvetica", 10, "bold"),
    fg="#FCA5A5",
    bg="#2A1215",
)
alert_label.pack(anchor="w")

# --- Primary Current Weather Card ---
hero_card = tk.Frame(
    container,
    bg=BG_CARD,
    padx=18,
    pady=10,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
hero_card.pack(fill="x", pady=(0, 8))

hero_left = tk.Frame(hero_card, bg=BG_CARD)
hero_left.pack(side="left", anchor="w")

loc_top_row = tk.Frame(hero_left, bg=BG_CARD)
loc_top_row.pack(fill="x")

location_label = tk.Label(
    loc_top_row,
    text="Richland, MI",
    font=("Helvetica", 15, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD,
)
location_label.pack(side="left")


def cycle_location():
    weather_data["location_idx"] = (weather_data["location_idx"] + 1) % len(
        weather_data["locations"]
    )
    refresh_display()


next_loc_btn = tk.Button(
    loc_top_row,
    text="NEXT LOCATION ▸",
    font=("Helvetica", 8, "bold"),
    bg=BG_CARD_ALT,
    fg=ACCENT_BLUE,
    activebackground=BORDER_SUBTLE,
    activeforeground=TEXT_PRIMARY,
    relief="flat",
    padx=8,
    pady=2,
    cursor="hand2",
    command=cycle_location,
)
next_loc_btn.pack(side="left", padx=(10, 0))

region_label = tk.Label(
    hero_left,
    text="SW Michigan • Trail & Highway",
    font=("Helvetica", 9),
    fg=TEXT_MUTED,
    bg=BG_CARD,
)
region_label.pack(anchor="w", pady=(1, 4))

cond_row = tk.Frame(hero_left, bg=BG_CARD)
cond_row.pack(anchor="w")

cond_icon_label = tk.Label(
    cond_row,
    text="❄️",
    font=("Helvetica", 16),
    bg=BG_CARD,
    fg=TEXT_PRIMARY,
)
cond_icon_label.pack(side="left", padx=(0, 6))

cond_text_label = tk.Label(
    cond_row,
    text="Light Snow & Flurries",
    font=("Helvetica", 12, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD,
)
cond_text_label.pack(side="left")

hero_right = tk.Frame(hero_card, bg=BG_CARD)
hero_right.pack(side="right", anchor="e")

temp_main_label = tk.Label(
    hero_right,
    text="29°F",
    font=("Helvetica", 24, "bold"),
    fg=ACCENT_BLUE,
    bg=BG_CARD,
)
temp_main_label.pack(anchor="e")

feels_like_label = tk.Label(
    hero_right,
    text="Feels like 19°F",
    font=("Helvetica", 10),
    fg=TEXT_MUTED,
    bg=BG_CARD,
)
feels_like_label.pack(anchor="e")

# --- Middle Grid: Wind, Precip/Humidity, and Road/4WD Status ---
grid_row = tk.Frame(container, bg=BG_MAIN)
grid_row.pack(fill="x", pady=(0, 8))
grid_row.columnconfigure(0, weight=1, uniform="wcols")
grid_row.columnconfigure(1, weight=1, uniform="wcols")
grid_row.columnconfigure(2, weight=2, uniform="wcols")

# Card 1: Wind & Visibility
wind_card = tk.Frame(
    grid_row,
    bg=BG_CARD,
    padx=14,
    pady=10,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
wind_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

tk.Label(
    wind_card,
    text="WIND & VISIBILITY",
    font=("Helvetica", 9, "bold"),
    fg=TEXT_MUTED,
    bg=BG_CARD,
).pack(anchor="w")

wind_val_label = tk.Label(
    wind_card,
    text="14 mph NW",
    font=("Helvetica", 15, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD,
)
wind_val_label.pack(anchor="w", pady=(4, 2))

vis_val_label = tk.Label(
    wind_card,
    text="Vis: 3.5 mi",
    font=("Helvetica", 10),
    fg=TEXT_MUTED,
    bg=BG_CARD,
)
vis_val_label.pack(anchor="w")

# Card 2: Precipitation & Humidity
precip_card = tk.Frame(
    grid_row,
    bg=BG_CARD,
    padx=14,
    pady=10,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
precip_card.grid(row=0, column=1, sticky="nsew", padx=6)

tk.Label(
    precip_card,
    text="PRECIP & HUMIDITY",
    font=("Helvetica", 9, "bold"),
    fg=TEXT_MUTED,
    bg=BG_CARD,
).pack(anchor="w")

precip_val_label = tk.Label(
    precip_card,
    text="75%",
    font=("Helvetica", 15, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD,
)
precip_val_label.pack(anchor="w", pady=(4, 2))

humidity_val_label = tk.Label(
    precip_card,
    text="Humidity: 82%",
    font=("Helvetica", 10),
    fg=TEXT_MUTED,
    bg=BG_CARD,
)
humidity_val_label.pack(anchor="w")

# Card 3: Road Conditions & 4Runner Traction Advisory
road_card = tk.Frame(
    grid_row,
    bg=BG_CARD_ALT,
    padx=16,
    pady=10,
    highlightbackground=ACCENT_BLUE,
    highlightthickness=1,
)
road_card.grid(row=0, column=2, sticky="nsew", padx=(6, 0))

tk.Label(
    road_card,
    text="ROAD SURFACE • 4RUNNER ADVISORY",
    font=("Helvetica", 9, "bold"),
    fg=ACCENT_BLUE,
    bg=BG_CARD_ALT,
).pack(anchor="w")

road_status_label = tk.Label(
    road_card,
    text="SLICK SPOTS",
    font=("Helvetica", 15, "bold"),
    fg=AMBER_WARN,
    bg=BG_CARD_ALT,
)
road_status_label.pack(anchor="w", pady=(4, 2))

advisory_label = tk.Label(
    road_card,
    text="4WD Ready • Watch Bridges",
    font=("Helvetica", 10),
    fg=TEXT_MUTED,
    bg=BG_CARD_ALT,
)
advisory_label.pack(anchor="w")

# --- Hourly Strip Card ---
hourly_card = tk.Frame(
    container,
    bg=BG_CARD,
    padx=14,
    pady=8,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
hourly_card.pack(fill="x", pady=(0, 8))

tk.Label(
    hourly_card,
    text="UPCOMING HOURLY OUTLOOK",
    font=("Helvetica", 9, "bold"),
    fg=TEXT_MUTED,
    bg=BG_CARD,
).pack(anchor="w", pady=(0, 6))

hourly_slots_frame = tk.Frame(hourly_card, bg=BG_CARD)
hourly_slots_frame.pack(fill="x")

hourly_widgets = []
for i in range(5):
    hourly_slots_frame.columnconfigure(i, weight=1, uniform="hcols")
    slot = tk.Frame(
        hourly_slots_frame,
        bg=BG_CARD_ALT,
        padx=8,
        pady=5,
        highlightbackground=BORDER_SUBTLE,
        highlightthickness=1,
    )
    slot.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 4, 0 if i == 4 else 4))

    t_lbl = tk.Label(slot, text="", font=("Helvetica", 9, "bold"), fg=TEXT_MUTED, bg=BG_CARD_ALT)
    t_lbl.pack()

    c_row = tk.Frame(slot, bg=BG_CARD_ALT)
    c_row.pack(pady=1)

    ic_lbl = tk.Label(c_row, text="", font=("Helvetica", 11), fg=TEXT_PRIMARY, bg=BG_CARD_ALT)
    ic_lbl.pack(side="left", padx=(0, 4))

    tp_lbl = tk.Label(c_row, text="", font=("Helvetica", 11, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD_ALT)
    tp_lbl.pack(side="left")

    pr_lbl = tk.Label(slot, text="", font=("Helvetica", 8), fg=ACCENT_BLUE, bg=BG_CARD_ALT)
    pr_lbl.pack()

    hourly_widgets.append((t_lbl, ic_lbl, tp_lbl, pr_lbl))


def update_alert_banner(loc: dict):
    alert_banner.pack_forget()
    status_upper = loc["road_status"].upper()
    if "SNOW COVERED" in status_upper or loc["visibility_mi"] <= 2.0 or loc["wind_mph"] >= 20:
        alert_banner.config(bg="#2A1215", highlightbackground=RED_LOW)
        alert_label.config(
            text="⚠ WINTER ROAD ALERT: Heavy snow, low visibility, or strong gusts — drive with caution.",
            bg="#2A1215",
            fg="#FCA5A5",
        )
        alert_banner.pack(fill="x", pady=(0, 8), before=hero_card)
    elif "SLICK" in status_upper or loc["temp_f"] <= 32:
        alert_banner.config(bg="#291E0B", highlightbackground=AMBER_WARN)
        alert_label.config(
            text="⚡ FREEZING / SLICK ADVISORY: Near- or below-freezing temps — watch for black ice.",
            bg="#291E0B",
            fg="#FDE68A",
        )
        alert_banner.pack(fill="x", pady=(0, 8), before=hero_card)


def refresh_display():
    info = compute_weather_metrics(weather_data)
    current_loc = weather_data["locations"][weather_data["location_idx"] % len(weather_data["locations"])]

    location_label.config(text=info["location_name"])
    region_label.config(text=info["region"])
    cond_icon_label.config(text=info["icon"])
    cond_text_label.config(text=info["condition"])
    temp_main_label.config(text=info["temp_text"])
    feels_like_label.config(text=info["feels_like_text"])
    wind_val_label.config(text=info["wind_text"])
    vis_val_label.config(text=f"Vis: {info['visibility_text']}")
    precip_val_label.config(text=info["precip_text"])
    humidity_val_label.config(text=f"Humidity: {info['humidity_text']}")
    road_status_label.config(text=info["road_status"], fg=info["road_color"])
    advisory_label.config(text=info["advisory_text"])
    unit_btn.config(text=info["unit_badge_text"])
    updated_label.config(text=info["updated_text"])

    for idx, slot_data in enumerate(info["hourly"]):
        if idx < len(hourly_widgets):
            t_lbl, ic_lbl, tp_lbl, pr_lbl = hourly_widgets[idx]
            t_lbl.config(text=slot_data["time"])
            ic_lbl.config(text=slot_data["icon"])
            tp_lbl.config(text=slot_data["temp"])
            pr_lbl.config(text=f"Precip {slot_data['precip']}")

    update_alert_banner(current_loc)


def simulate_weather_refresh():
    # Replace this block with real ambient temp / barometric sensor or weather API data
    loc = weather_data["locations"][weather_data["location_idx"] % len(weather_data["locations"])]
    loc["temp_f"] = round(max(-15.0, min(105.0, loc["temp_f"] + random.uniform(-2.0, 2.0))), 1)
    loc["feels_like_f"] = round(loc["temp_f"] - random.uniform(3.0, 10.0), 1)
    loc["wind_mph"] = round(max(0.0, min(45.0, loc["wind_mph"] + random.uniform(-3.0, 3.0))), 1)
    loc["humidity"] = int(max(20, min(100, loc["humidity"] + random.choice([-4, -2, 0, 2, 4]))))
    loc["precip_chance"] = int(
        max(0, min(100, loc["precip_chance"] + random.choice([-10, -5, 0, 5, 10])))
    )
    loc["visibility_mi"] = round(
        max(0.5, min(10.0, loc["visibility_mi"] + random.uniform(-0.8, 0.8))), 1
    )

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

    for idx, item in enumerate(loc["hourly"]):
        item["temp_f"] = round(
            max(-20.0, min(105.0, loc["temp_f"] - idx * random.uniform(0.5, 2.0))), 1
        )
        item["precip"] = int(
            max(0, min(100, item["precip"] + random.choice([-5, 0, 5])))
        )

    weather_data["last_updated"] = datetime.now().strftime("%I:%M:%S %p")
    refresh_display()


# --- Footer: Clock & Refresh Button ---
footer_row = tk.Frame(container, bg=BG_MAIN)
footer_row.pack(fill="x", side="bottom")

clock_label = tk.Label(
    footer_row,
    font=("Helvetica", 11),
    fg=TEXT_MUTED,
    bg=BG_MAIN,
)
clock_label.pack(side="left")
update_clock(clock_label)

refresh_btn = tk.Button(
    footer_row,
    text="REFRESH WEATHER",
    font=("Helvetica", 11, "bold"),
    bg=TOYOTA_RED,
    fg="#FFFFFF",
    activebackground=TOYOTA_RED_DARK,
    activeforeground="#FFFFFF",
    relief="flat",
    padx=18,
    pady=8,
    cursor="hand2",
    command=simulate_weather_refresh,
)
refresh_btn.pack(side="right")

# Initial render after window is mapped
root.after(50, refresh_display)
root.mainloop()
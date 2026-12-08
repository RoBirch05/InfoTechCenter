from datetime import datetime
import random
import tkinter as tk

# Initialize main window
root = tk.Tk()
root.title("1999 Toyota 4Runner - Fuel Monitor")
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

# Fuel state (numeric percentage makes gauge math & color logic easy)
fuel_data = {
    "percent": 78,
    "tank_gallons": 21.0,  # Typical 3rd-gen 4Runner capacity ~18.5-21 gal
    "avg_mpg": 16.8,
    "station_name": "Chevron",
    "station_dist": 1.2,
    "station_price": 3.69,
    "last_updated": "Just now",
}


def get_fuel_color(pct: int) -> str:
    if pct <= 15:
        return RED_LOW
    if pct <= 30:
        return AMBER_WARN
    return GREEN_OK


def format_fuel_summary(data: dict) -> dict:
    pct = max(0, min(100, int(data["percent"])))
    gallons_left = (pct / 100.0) * data["tank_gallons"]
    est_range = int(round(gallons_left * data["avg_mpg"]))
    return {
        "pct": pct,
        "range_text": f"{est_range} mi",
        "mpg_text": f"{data['avg_mpg']:.1f} MPG",
        "station_text": f"{data['station_name']}  •  {data['station_dist']:.1f} mi",
        "price_text": f"${data['station_price']:.2f} / gal",
        "color": get_fuel_color(pct),
    }


def update_clock(label):
    if label.winfo_exists():
        now_str = datetime.now().strftime("%I:%M %p   |   %a, %b %d")
        label.config(text=now_str)
        root.after(1000, lambda: update_clock(label))


# Top & bottom accent bars
tk.Frame(root, bg=TOYOTA_RED, height=6).pack(fill="x", side="top")
tk.Frame(root, bg=TOYOTA_RED, height=4).pack(fill="x", side="bottom")

# Main layout container
container = tk.Frame(root, bg=BG_MAIN)
container.pack(fill="both", expand=True, padx=28, pady=16)

# --- Header ---
header_row = tk.Frame(container, bg=BG_MAIN)
header_row.pack(fill="x", pady=(0, 14))

header_left = tk.Frame(header_row, bg=BG_MAIN)
header_left.pack(side="left", anchor="w")

tk.Label(
    header_left,
    text="1999 TOYOTA 4RUNNER",
    font=("Helvetica", 10, "bold"),
    fg=TOYOTA_RED,
    bg=BG_MAIN,
).pack(anchor="w")

tk.Label(
    header_left,
    text="FUEL & STATION MONITOR",
    font=("Helvetica", 22, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_MAIN,
).pack(anchor="w")

status_badge = tk.Label(
    header_row,
    text="● LIVE SENSORS",
    font=("Helvetica", 10, "bold"),
    fg=GREEN_OK,
    bg=BG_CARD,
    padx=12,
    pady=6,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
status_badge.pack(side="right", anchor="center")

# --- Primary Fuel Gauge Card ---
gauge_card = tk.Frame(
    container,
    bg=BG_CARD,
    padx=20,
    pady=16,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
gauge_card.pack(fill="x", pady=(0, 12))

gauge_top = tk.Frame(gauge_card, bg=BG_CARD)
gauge_top.pack(fill="x", pady=(0, 10))

tk.Label(
    gauge_top,
    text="FUEL TANK LEVEL",
    font=("Helvetica", 10, "bold"),
    fg=TEXT_MUTED,
    bg=BG_CARD,
).pack(side="left")

fuel_pct_label = tk.Label(
    gauge_top,
    text="78%",
    font=("Helvetica", 20, "bold"),
    fg=GREEN_OK,
    bg=BG_CARD,
)
fuel_pct_label.pack(side="right")

# Canvas progress bar for a clean visual gauge
gauge_canvas = tk.Canvas(
    gauge_card,
    height=20,
    bg=BG_CARD_ALT,
    highlightthickness=1,
    highlightbackground=BORDER_SUBTLE,
    bd=0,
)
gauge_canvas.pack(fill="x")


def draw_gauge(pct: int, color: str):
    gauge_canvas.update_idletasks()
    width = gauge_canvas.winfo_width()
    height = gauge_canvas.winfo_height()
    gauge_canvas.delete("all")
    fill_w = int((pct / 100.0) * width)
    if fill_w > 0:
        gauge_canvas.create_rectangle(0, 0, fill_w, height, fill=color, outline="")


# --- Middle Grid: Range, MPG, and Nearest Gas Station ---
grid_row = tk.Frame(container, bg=BG_MAIN)
grid_row.pack(fill="x", pady=(0, 14))
grid_row.columnconfigure(0, weight=1, uniform="cols")
grid_row.columnconfigure(1, weight=1, uniform="cols")
grid_row.columnconfigure(2, weight=2, uniform="cols")

# Card 1: Estimated Range
range_card = tk.Frame(
    grid_row,
    bg=BG_CARD,
    padx=16,
    pady=14,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
range_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

tk.Label(
    range_card,
    text="EST. RANGE",
    font=("Helvetica", 9, "bold"),
    fg=TEXT_MUTED,
    bg=BG_CARD,
).pack(anchor="w")

range_val_label = tk.Label(
    range_card,
    text="312 mi",
    font=("Helvetica", 18, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD,
)
range_val_label.pack(anchor="w", pady=(6, 0))

# Card 2: Average MPG
mpg_card = tk.Frame(
    grid_row,
    bg=BG_CARD,
    padx=16,
    pady=14,
    highlightbackground=BORDER_SUBTLE,
    highlightthickness=1,
)
mpg_card.grid(row=0, column=1, sticky="nsew", padx=6)

tk.Label(
    mpg_card,
    text="AVG ECONOMY",
    font=("Helvetica", 9, "bold"),
    fg=TEXT_MUTED,
    bg=BG_CARD,
).pack(anchor="w")

mpg_val_label = tk.Label(
    mpg_card,
    text="16.8 MPG",
    font=("Helvetica", 18, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD,
)
mpg_val_label.pack(anchor="w", pady=(6, 0))

# Card 3: Nearest Gas Station & Price
station_card = tk.Frame(
    grid_row,
    bg=BG_CARD_ALT,
    padx=18,
    pady=14,
    highlightbackground=ACCENT_BLUE,
    highlightthickness=1,
)
station_card.grid(row=0, column=2, sticky="nsew", padx=(6, 0))

station_header = tk.Frame(station_card, bg=BG_CARD_ALT)
station_header.pack(fill="x")

tk.Label(
    station_header,
    text="NEAREST STATION • REGULAR",
    font=("Helvetica", 9, "bold"),
    fg=ACCENT_BLUE,
    bg=BG_CARD_ALT,
).pack(side="left")

price_val_label = tk.Label(
    station_header,
    text="$3.69 / gal",
    font=("Helvetica", 13, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD_ALT,
)
price_val_label.pack(side="right")

station_val_label = tk.Label(
    station_card,
    text="Chevron  •  1.2 mi",
    font=("Helvetica", 16, "bold"),
    fg=TEXT_PRIMARY,
    bg=BG_CARD_ALT,
)
station_val_label.pack(anchor="w", pady=(8, 0))


def refresh_display():
    info = format_fuel_summary(fuel_data)
    fuel_pct_label.config(text=f"{info['pct']}%", fg=info["color"])
    range_val_label.config(text=info["range_text"])
    mpg_val_label.config(text=info["mpg_text"])
    station_val_label.config(text=info["station_text"])
    price_val_label.config(text=info["price_text"])
    draw_gauge(info["pct"], info["color"])


def simulate_sensor_refresh():
    # Replace this block with real OBD-II / fuel sensor & gas price API calls
    fuel_data["percent"] = max(5, min(100, fuel_data["percent"] + random.choice([-2, -1, 0, 1])))
    fuel_data["avg_mpg"] = round(max(11.0, min(22.0, fuel_data["avg_mpg"] + random.uniform(-0.3, 0.3))), 1)
    fuel_data["station_dist"] = round(max(0.2, fuel_data["station_dist"] + random.uniform(-0.2, 0.2)), 1)
    fuel_data["station_price"] = round(max(2.20, fuel_data["station_price"] + random.uniform(-0.05, 0.05)), 2)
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
    text="REFRESH FUEL DATA",
    font=("Helvetica", 11, "bold"),
    bg=TOYOTA_RED,
    fg="#FFFFFF",
    activebackground=TOYOTA_RED_DARK,
    activeforeground="#FFFFFF",
    relief="flat",
    padx=18,
    pady=8,
    cursor="hand2",
    command=simulate_sensor_refresh,
)
refresh_btn.pack(side="right")

# Initial render after window is mapped so Canvas width is accurate
root.after(50, refresh_display)
root.mainloop()
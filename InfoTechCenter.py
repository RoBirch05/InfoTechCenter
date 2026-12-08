from datetime import datetime
import tkinter as tk

# Initialize main window
root = tk.Tk()
root.title("1999 Toyota 4Runner - Fuel Monitor")
root.geometry("800x480")
root.configure(bg="#141417")  # Deep carbon-gray background

# Global variables for fuel metrics
fuel_level = "78%"
range_miles = "312 miles"
avg_mpg = "16.8 MPG"
nearest_station_name = "Chevron"
nearest_station_dist = "1.2 miles"
nearest_station_price = "$3.69 / gal"


# Safe clock updater
def update_clock(label):
    if label.winfo_exists():
        current_time = datetime.now().strftime("%I:%M %p  •  %A, %B %d")
        label.config(text=current_time)
        root.after(1000, lambda: update_clock(label))


# Function to show the Fuel Status Screen
def show_fuel_screen():
    for widget in root.winfo_children():
        widget.destroy()

    # Bold Toyota Red Top & Bottom Accent Bars
    top_bar = tk.Frame(root, bg="#EB0A1E", height=8)
    top_bar.pack(fill="x", side="top")

    bottom_bar = tk.Frame(root, bg="#EB0A1E", height=4)
    bottom_bar.pack(fill="x", side="bottom")

    # Main Container
    main_frame = tk.Frame(root, bg="#141417")
    main_frame.pack(expand=True, fill="both", padx=60, pady=25)

    # Header section
    title_label = tk.Label(
        main_frame,
        text="⛽ Fuel & Range Diagnostics",
        font=("Helvetica", 24, "bold"),
        fg="#FFFFFF",
        bg="#141417",
        anchor="w",
    )
    title_label.pack(anchor="w", pady=(0, 2))

    subtitle_label = tk.Label(
        main_frame,
        text="1999 TOYOTA 4RUNNER  •  LIVE SENSOR MONITOR",
        font=("Helvetica", 11, "bold"),
        fg="#EB0A1E",  # Red sub-header
        bg="#141417",
        anchor="w",
    )
    subtitle_label.pack(anchor="w", pady=(0, 14))

    # Fuel Stats Grid / Cards Container
    stats_card = tk.Frame(
        main_frame,
        bg="#1E1E24",
        padx=20,
        pady=16,
        highlightbackground="#EB0A1E",
        highlightthickness=1,
    )
    stats_card.pack(fill="x", pady=(0, 14))

    # Fuel Level & Estimated Range
    level_label = tk.Label(
        stats_card,
        text=f"📊 Fuel Tank Level: {fuel_level}  (Est. Range: {range_miles})",
        font=("Helvetica", 13, "bold"),
        fg="#4ADE80",
        bg="#1E1E24",
        anchor="w",
    )
    level_label.pack(anchor="w", pady=(0, 8))

    mpg_label = tk.Label(
        stats_card,
        text=f"📈 Average Fuel Economy: {avg_mpg}",
        font=("Helvetica", 12),
        fg="#FFFFFF",
        bg="#1E1E24",
        anchor="w",
    )
    mpg_label.pack(anchor="w")

    # Nearest Station & Gas Prices Card
    station_card = tk.Frame(
        main_frame,
        bg="#1E1E24",
        padx=20,
        pady=16,
        highlightbackground="#38BDF8",
        highlightthickness=1,
    )
    station_card.pack(fill="x", pady=(0, 16))

    station_title = tk.Label(
        station_card,
        text="📍 Nearest Gas Station",
        font=("Helvetica", 12, "bold"),
        fg="#38BDF8",
        bg="#1E1E24",
        anchor="w",
    )
    station_title.pack(anchor="w", pady=(0, 4))

    station_details = tk.Label(
        station_card,
        text=f"{nearest_station_name} — {nearest_station_dist} away\nRegular Unleaded: {nearest_station_price}",
        font=("Helvetica", 12),
        fg="#FFFFFF",
        bg="#1E1E24",
        anchor="w",
        justify="left",
    )
    station_details.pack(anchor="w")

    # Bottom bar layout (Clock on left, Refresh/Action button on right)
    bottom_frame = tk.Frame(main_frame, bg="#141417")
    bottom_frame.pack(fill="x", pady=(2, 0))

    time_label = tk.Label(
        bottom_frame, font=("Helvetica", 11), fg="#A1A1AA", bg="#141417"
    )
    time_label.pack(side="left")
    update_clock(time_label)

    # Toyota Red "Refresh Sensors" Button
    refresh_btn = tk.Button(
        bottom_frame,
        text="🔄 Refresh Status",
        font=("Helvetica", 12, "bold"),
        bg="#EB0A1E",
        fg="white",
        activebackground="#B91C1C",
        activeforeground="white",
        padx=20,
        pady=8,
        relief="flat",
        cursor="hand2",
        command=show_fuel_screen,
    )
    refresh_btn.pack(side="right")


# Start directly on the Fuel screen
show_fuel_screen()

# Run main application loop
root.mainloop()
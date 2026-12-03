from datetime import datetime
import tkinter as tk

# Initialize main window
root = tk.Tk()
root.title("Car Dashboard System")
root.geometry("800x480")
root.configure(bg="#0F172A")

# Global variable to store the driver's name default
driver_name = "Driver"
name_entry = None


# Helper function to update clocks dynamically
def update_clock(label):
    current_time = datetime.now().strftime("%I:%M %p  •  %A, %B %d")
    label.config(text=current_time)
    root.after(1000, lambda: update_clock(label))


# Function to clear window and show the Main Dashboard personalized
def show_dashboard():
    global driver_name, name_entry

    # Save the name from the input box if something was typed
    entered_text = name_entry.get().strip()
    if entered_text:
        driver_name = entered_text

    for widget in root.winfo_children():
        widget.destroy()

    # Dashboard UI with personalized greeting
    dash_title = tk.Label(
        root,
        text=f"🚘 Welcome back, {driver_name}!",
        font=("Helvetica", 28, "bold"),
        fg="#F8FAFC",
        bg="#0F172A",
    )
    dash_title.pack(pady=(100, 20))

    dash_status = tk.Label(
        root,
        text="System Online • Navigation, Climate & Audio Ready",
        font=("Helvetica", 16),
        fg="#22C55E",  # Green status text
        bg="#0F172A",
    )
    dash_status.pack(pady=(0, 50))

    # Button to go back to the welcome screen
    back_btn = tk.Button(
        root,
        text="🔒 Lock & Return to Welcome",
        font=("Helvetica", 14, "bold"),
        bg="#3B82F6",
        fg="white",
        padx=20,
        pady=10,
        relief="flat",
        cursor="hand2",
        command=show_welcome,
    )
    back_btn.pack()


# Function to clear window and show the Welcome Screen
def show_welcome():
    global name_entry

    for widget in root.winfo_children():
        widget.destroy()

    # Welcome Header
    title_label = tk.Label(
        root,
        text="🚗 Welcome to Your Vehicle!",
        font=("Helvetica", 24, "bold"),
        fg="#F8FAFC",
        bg="#0F172A",
    )
    title_label.pack(pady=(25, 10))

    # Seatbelt Reminder Banner
    seatbelt_label = tk.Label(
        root,
        text="⚠️ SAFETY REMINDER: Please fasten your seatbelts before departure!",
        font=("Helvetica", 13, "bold"),
        fg="#FACC15",  # Amber warning color
        bg="#1E293B",  # Dark card background
        padx=20,
        pady=10,
    )
    seatbelt_label.pack(pady=(0, 15))

    # Name Input Prompt
    prompt_label = tk.Label(
        root,
        text="Who is driving today? Type your name below:",
        font=("Helvetica", 14),
        fg="#38BDF8",
        bg="#0F172A",
    )
    prompt_label.pack(pady=(0, 5))

    # Text Entry Widget for Name
    name_entry = tk.Entry(
        root,
        font=("Helvetica", 16),
        bg="#1E293B",
        fg="#FFFFFF",
        insertbackground="white",  # Cursor color
        justify="center",
        relief="flat",
        width=20,
    )
    name_entry.pack(ipadx=10, ipady=8, pady=(0, 15))

    # If we already have a name stored, pre-fill it
    if driver_name != "Driver":
        name_entry.insert(0, driver_name)

    # Live Clock
    time_label = tk.Label(
        root, font=("Helvetica", 12), fg="#94A3B8", bg="#0F172A"
    )
    time_label.pack(pady=(0, 15))
    update_clock(time_label)

    # "Start Driving" Button
    start_btn = tk.Button(
        root,
        text="🚀 Start Driving",
        font=("Helvetica", 16, "bold"),
        bg="#22C55E",  # Green button
        fg="white",
        padx=30,
        pady=10,
        relief="flat",
        cursor="hand2",
        command=show_dashboard,
    )
    start_btn.pack()


# Start the app on the welcome screen
show_welcome()

# Run the application loop
root.mainloop()
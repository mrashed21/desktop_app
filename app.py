import customtkinter as ctk
import sqlite3
import threading
import time
from datetime import datetime
import winsound

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

DB_NAME = "alarms.db"


# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alarms (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        hour INTEGER,
        minute INTEGER,
        label TEXT,
        repeat_type TEXT,
        is_active INTEGER
    )
    """)

    conn.commit()
    conn.close()


def add_alarm(hour, minute, label, repeat_type):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO alarms (hour, minute, label, repeat_type, is_active) VALUES (?, ?, ?, ?, 1)",
        (hour, minute, label, repeat_type)
    )

    conn.commit()
    conn.close()


def get_alarms():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM alarms")
    data = cursor.fetchall()

    conn.close()
    return data


def toggle_alarm(alarm_id, status):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE alarms SET is_active=? WHERE id=?",
        (status, alarm_id)
    )

    conn.commit()
    conn.close()


def delete_alarm(alarm_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM alarms WHERE id=?", (alarm_id,))

    conn.commit()
    conn.close()


# ---------------- SCHEDULER ----------------
def alarm_checker(app):
    while True:
        now = datetime.now()
        current_hour = now.hour
        current_minute = now.minute

        alarms = get_alarms()

        for alarm in alarms:
            alarm_id, hour, minute, label, repeat_type, is_active = alarm

            if not is_active:
                continue

            if hour == current_hour and minute == current_minute:
                trigger_alarm(app, label)

                if repeat_type == "once":
                    toggle_alarm(alarm_id, 0)

        time.sleep(30)


def trigger_alarm(app, label):
    def popup():
        win = ctk.CTkToplevel(app)
        win.title("⏰ Alarm")
        win.geometry("300x200")

        label_widget = ctk.CTkLabel(
            win,
            text=f"⏰ {label}",
            font=("Arial", 20, "bold")
        )
        label_widget.pack(pady=30)

        stop_btn = ctk.CTkButton(
            win,
            text="Stop",
            command=win.destroy
        )
        stop_btn.pack(pady=10)

    threading.Thread(target=popup).start()

    # sound
    for _ in range(5):
        winsound.Beep(1000, 500)


# ---------------- UI ----------------
class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Alarm App")
        self.geometry("800x600")

        self.main = ctk.CTkFrame(self)
        self.main.pack(fill="both", expand=True, padx=20, pady=20)

        self.build_ui()

        # start scheduler
        threading.Thread(target=alarm_checker, args=(self,), daemon=True).start()

    def build_ui(self):
        title = ctk.CTkLabel(self.main, text="⏰ Alarm App", font=("Arial", 28, "bold"))
        title.pack(pady=10)

        # inputs
        input_frame = ctk.CTkFrame(self.main)
        input_frame.pack(pady=10)

        self.hour_entry = ctk.CTkEntry(input_frame, width=80, placeholder_text="HH")
        self.hour_entry.pack(side="left", padx=5)

        self.minute_entry = ctk.CTkEntry(input_frame, width=80, placeholder_text="MM")
        self.minute_entry.pack(side="left", padx=5)

        self.label_entry = ctk.CTkEntry(input_frame, width=200, placeholder_text="Label")
        self.label_entry.pack(side="left", padx=5)

        self.repeat_menu = ctk.CTkOptionMenu(
            input_frame,
            values=["once", "daily"]
        )
        self.repeat_menu.set("once")
        self.repeat_menu.pack(side="left", padx=5)

        add_btn = ctk.CTkButton(
            input_frame,
            text="Add Alarm",
            command=self.add_alarm_ui
        )
        add_btn.pack(side="left", padx=5)

        # list
        self.list_frame = ctk.CTkFrame(self.main)
        self.list_frame.pack(fill="both", expand=True, pady=20)

        self.load_alarms()

    def load_alarms(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        alarms = get_alarms()

        for alarm in alarms:
            alarm_id, hour, minute, label, repeat_type, is_active = alarm

            row = ctk.CTkFrame(self.list_frame)
            row.pack(fill="x", pady=5, padx=5)

            text = f"{hour:02}:{minute:02} | {label} | {repeat_type}"
            lbl = ctk.CTkLabel(row, text=text)
            lbl.pack(side="left", padx=10)

            toggle = ctk.CTkSwitch(
                row,
                text="ON",
                command=lambda i=alarm_id, s=is_active: self.toggle_alarm_ui(i, s)
            )
            if is_active:
                toggle.select()
            toggle.pack(side="left", padx=10)

            del_btn = ctk.CTkButton(
                row,
                text="Delete",
                width=80,
                command=lambda i=alarm_id: self.delete_alarm_ui(i)
            )
            del_btn.pack(side="right", padx=10)

    def add_alarm_ui(self):
        try:
            hour = int(self.hour_entry.get())
            minute = int(self.minute_entry.get())
            label = self.label_entry.get()
            repeat_type = self.repeat_menu.get()

            add_alarm(hour, minute, label, repeat_type)

            self.load_alarms()

            self.hour_entry.delete(0, "end")
            self.minute_entry.delete(0, "end")
            self.label_entry.delete(0, "end")

        except:
            print("Invalid input")

    def toggle_alarm_ui(self, alarm_id, current_status):
        new_status = 0 if current_status else 1
        toggle_alarm(alarm_id, new_status)
        self.load_alarms()

    def delete_alarm_ui(self, alarm_id):
        delete_alarm(alarm_id)
        self.load_alarms()


# ---------------- RUN ----------------
if __name__ == "__main__":
    init_db()
    app = App()
    app.mainloop()
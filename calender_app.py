import json
import os
import threading
import time
from datetime import datetime, datetime as dt
from tkinter import *
from tkinter import messagebox, simpledialog
from tkcalendar import Calendar
from plyer import notification

# ---------------------- File Path ------------------------
REMINDER_FILE = "reminders.json"

# ---------------------- Load & Save ------------------------
def load_reminders():
    if os.path.exists(REMINDER_FILE):
        with open(REMINDER_FILE, "r") as f:
            return json.load(f)
    return {}

def save_reminders():
    with open(REMINDER_FILE, "w") as f:
        json.dump(reminders, f)

def sort_reminders():
    for date in reminders:
        reminders[date].sort(key=lambda r: dt.strptime(r['time'], "%I:%M %p"))

# ---------------------- Notification Thread ------------------------
def reminder_checker():
    while True:
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        weekday = now.strftime("%A")
        day = now.day
        time_str = now.strftime("%I:%M %p")

        for r_date, r_list in reminders.items():
            for reminder in r_list:
                r_time = reminder["time"]
                r_text = reminder["text"]
                r_repeat = reminder.get("repeat", "Once")

                trigger = False

                if r_repeat == "Once" and r_date == date_str and r_time == time_str:
                    trigger = True
                elif r_repeat == "Daily" and r_time == time_str:
                    trigger = True
                elif r_repeat == "Weekly":
                    orig_day = datetime.strptime(r_date, "%Y-%m-%d").strftime("%A")
                    if orig_day == weekday and r_time == time_str:
                        trigger = True
                elif r_repeat == "Monthly":
                    orig_day = int(r_date.split("-")[2])
                    if day == orig_day and r_time == time_str:
                        trigger = True

                if trigger and r_text not in shown_reminders:
                    shown_reminders.add(r_text)
                    notification.notify(
                        title="🔔 Reminder",
                        message=f"{r_text} ({r_repeat})",
                        timeout=10,
                        app_name="Calendar App"
                    )

        time.sleep(30)

# ---------------------- Add Reminder ------------------------
def add_reminder():
    date = cal.get_date()
    time_input = simpledialog.askstring("Reminder Time", "Enter time (HH:MM AM/PM):", parent=root)
    text_input = simpledialog.askstring("Reminder Text", "Enter reminder note:", parent=root)
    repeat_input = simpledialog.askstring("Repeat (Once/Daily/Weekly/Monthly):", "Repeat type?", parent=root)

    if time_input and text_input:
        reminder_entry = {
            "time": time_input,
            "text": text_input,
            "repeat": repeat_input or "Once"
        }
        reminders.setdefault(date, []).append(reminder_entry)
        sort_reminders()
        save_reminders()
        update_calendar()
        messagebox.showinfo("Success", "Reminder added!")

# ---------------------- Show Reminders ------------------------
def show_reminders():
    date = cal.get_date()
    if date in reminders:
        lines = []
        for reminder in reminders[date]:
            lines.append(f"{reminder['time']} - {reminder['text']} ({reminder.get('repeat', 'Once')})")
        reminder_text = "\n".join(lines)
    else:
        reminder_text = "No reminders set for this date."
    messagebox.showinfo("Reminders", f"Reminders for {date}:\n\n{reminder_text}")

# ---------------------- Delete Reminder with Dropdown ------------------------
def delete_reminder():
    date = cal.get_date()
    if date in reminders and reminders[date]:
        delete_win = Toplevel(root)
        delete_win.title("Delete Reminder")

        Label(delete_win, text=f"Select reminder to delete for {date}:").pack(pady=10)

        selected_var = StringVar(delete_win)
        options = [f"{r['time']} - {r['text']} ({r['repeat']})" for r in reminders[date]]
        selected_var.set(options[0])

        dropdown = OptionMenu(delete_win, selected_var, *options)
        dropdown.pack(pady=5)

        def confirm_delete():
            selected_index = options.index(selected_var.get())
            del reminders[date][selected_index]
            if not reminders[date]:
                del reminders[date]
            sort_reminders()
            save_reminders()
            update_calendar()
            messagebox.showinfo("Deleted", "Reminder deleted.")
            delete_win.destroy()

        Button(delete_win, text="Delete", command=confirm_delete).pack(pady=10)

    else:
        messagebox.showinfo("No Reminder", "No reminders set for this date.")

# ---------------------- Edit Reminder ------------------------
def edit_reminder():
    date = cal.get_date()
    if date in reminders and reminders[date]:
        edit_win = Toplevel(root)
        edit_win.title("Edit Reminder")

        Label(edit_win, text=f"Select reminder to edit for {date}:").pack(pady=10)

        selected_var = StringVar(edit_win)
        options = [f"{r['time']} - {r['text']} ({r['repeat']})" for r in reminders[date]]
        selected_var.set(options[0])

        dropdown = OptionMenu(edit_win, selected_var, *options)
        dropdown.pack(pady=5)

        def confirm_edit():
            idx = options.index(selected_var.get())
            current = reminders[date][idx]

            new_time = simpledialog.askstring("New Time", "Enter new time:", initialvalue=current['time'], parent=edit_win)
            new_text = simpledialog.askstring("New Text", "Enter new text:", initialvalue=current['text'], parent=edit_win)
            new_repeat = simpledialog.askstring("New Repeat", "Enter new repeat:", initialvalue=current['repeat'], parent=edit_win)

            if new_time and new_text:
                reminders[date][idx] = {
                    "time": new_time,
                    "text": new_text,
                    "repeat": new_repeat or "Once"
                }
                sort_reminders()
                save_reminders()
                update_calendar()
                messagebox.showinfo("Updated", "Reminder updated successfully.")
                edit_win.destroy()

        Button(edit_win, text="Edit", command=confirm_edit).pack(pady=10)

    else:
        messagebox.showinfo("No Reminder", "No reminders set for this date.")

# ---------------------- Update Calendar Highlighting ------------------------
def update_calendar():
    cal.calevent_remove('all')
    today = datetime.now().date()
    cal.calevent_create(today, "Today", "today")
    cal.tag_config("today", background="lightblue")

    for date_str in reminders:
        try:
            y, m, d = map(int, date_str.split('-'))
            cal.calevent_create(datetime(y, m, d), "Reminder", "reminder")
        except:
            continue
    cal.tag_config("reminder", background="yellow")

# ---------------------- Main Window ------------------------
root = Tk()
root.title("📅 Calendar Reminder App")
root.geometry("400x460")
root.resizable(False, False)

reminders = load_reminders()
shown_reminders = set()

cal = Calendar(root, selectmode='day', date_pattern="yyyy-mm-dd")
cal.pack(pady=20)
update_calendar()

Button(root, text="➕ Add Reminder", command=add_reminder).pack(pady=5)
Button(root, text="👁 Show Reminders", command=show_reminders).pack(pady=5)
Button(root, text="✏️ Edit Reminder", command=edit_reminder).pack(pady=5)
Button(root, text="❌ Delete Reminder", command=delete_reminder).pack(pady=5)

threading.Thread(target=reminder_checker, daemon=True).start()
root.mainloop()

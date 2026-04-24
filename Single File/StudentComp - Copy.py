import tkinter as tk
from tkinter import ttk, messagebox
import json
import random
from pathlib import Path
from datetime import datetime, timedelta

# -------------------------------
# File paths for persistence
# -------------------------------
DATA_DIR = Path.home() / ".student_utility"
DATA_DIR.mkdir(exist_ok=True)
TODO_FILE = DATA_DIR / "todo.json"
BUDGET_FILE = DATA_DIR / "budget.json"
NOTEPAD_FILE = DATA_DIR / "notepad.txt"
SCHEDULE_FILE = DATA_DIR / "schedule.json"
STATS_FILE = DATA_DIR / "stats.json"

# -------------------------------
# Goodwill Messages
# -------------------------------
GOOD_MESSAGES = [
    "Welcome back! You're doing great 🙌",
    "Keep pushing forward, success is near 🚀",
    "Believe in yourself, you've got this 💪",
    "One step at a time, progress matters 🌱",
    "Stay consistent, the results will follow ⭐",
    "Small progress is still progress 🌸",
    "Your future self will thank you 🕊️",
    "Discipline beats motivation every time 🔑",
    "Focus on the process, not just the goal 🎯",
    "You're stronger than you think 🔥",
    "Don't stop until you're proud 🌟",
    "A little effort each day builds big change ⏳",
    "You are capable of amazing things 🌈",
    "Hard work always pays off 💼",
    "The best time to start was yesterday. The next best is now ⏰",
    "Dream big, start small, act now ✨",
    "One hour of focus today saves ten tomorrow ⏱️",
    "You've made it this far, don't quit now 🛤️",
    "Courage is the first step to success 🦁",
    "Consistency creates miracles 🌠",
    "Winners are just learners who never quit 📖",
    "Your goals are closer than you imagine 🧭",
    "Push yourself, no one else will do it for you ⚡",
    "Every day is a chance to improve 🌞",
    "Keep going, your hard work will shine 🌹"
]

# -------------------------------
# Default Pomodoro Durations (minutes)
# -------------------------------
DEFAULT_WORK_MIN = 25
DEFAULT_BREAK_MIN = 5

# -------------------------------
# Statistics tracking
# -------------------------------
stats = {
    "pomodoros_completed": 0,
    "tasks_completed": 0,
    "total_study_minutes": 0,
    "streak_days": 0,
    "last_active_date": None
}

def load_stats():
    global stats
    if STATS_FILE.exists():
        try:
            stats = json.loads(STATS_FILE.read_text(encoding="utf-8"))
            update_streak()
        except (IOError, json.JSONDecodeError):
            pass

def save_stats():
    try:
        STATS_FILE.write_text(json.dumps(stats), encoding="utf-8")
    except IOError:
        pass

def update_streak():
    global stats
    today = datetime.now().date().isoformat()
    last = stats.get("last_active_date")
    
    if last != today:
        if last:
            last_date = datetime.fromisoformat(last).date()
            yesterday = datetime.now().date() - timedelta(days=1)
            if last_date == yesterday:
                stats["streak_days"] += 1
            elif last_date < yesterday:
                stats["streak_days"] = 1
        else:
            stats["streak_days"] = 1
        stats["last_active_date"] = today
        save_stats()

# -------------------------------
# Notepad Functions
# -------------------------------
def save_note_event(event=None):
    try:
        NOTEPAD_FILE.write_text(notepad_text.get("1.0", tk.END), encoding="utf-8")
        notepad_status.config(text="✓ Saved")
        root.after(2000, lambda: notepad_status.config(text=""))
    except IOError as e:
        messagebox.showerror("Save Error", f"{e}")

def load_note():
    if NOTEPAD_FILE.exists():
        try:
            content = NOTEPAD_FILE.read_text(encoding="utf-8")
            notepad_text.delete("1.0", tk.END)
            notepad_text.insert(tk.END, content)
        except IOError:
            pass

def search_notes():
    search_term = search_entry.get().strip()
    if not search_term:
        notepad_text.tag_remove("highlight", "1.0", tk.END)
        return
    
    notepad_text.tag_remove("highlight", "1.0", tk.END)
    notepad_text.tag_config("highlight", background="yellow", foreground="black")
    
    start = "1.0"
    while True:
        pos = notepad_text.search(search_term, start, stopindex=tk.END, nocase=True)
        if not pos:
            break
        end = f"{pos}+{len(search_term)}c"
        notepad_text.tag_add("highlight", pos, end)
        start = end

# -------------------------------
# To-Do List Functions with Priority
# -------------------------------
def add_task(event=None):
    task = todo_entry.get().strip()
    priority = priority_var.get()
    if task:
        prefix = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}[priority]
        todo_listbox.insert(tk.END, f"{prefix} {task}")
        todo_entry.delete(0, tk.END)
        save_todo_data()
        refresh_dashboard()

def complete_task():
    selected = todo_listbox.curselection()
    if selected:
        stats["tasks_completed"] += len(selected)
        save_stats()
        for i in reversed(selected):
            todo_listbox.delete(i)
        save_todo_data()
        refresh_dashboard()
        update_stats_display()

def delete_task():
    for i in reversed(todo_listbox.curselection()):
        todo_listbox.delete(i)
    save_todo_data()
    refresh_dashboard()

def load_todo_data():
    if TODO_FILE.exists():
        try:
            tasks = json.loads(TODO_FILE.read_text(encoding="utf-8"))
            for t in tasks:
                todo_listbox.insert(tk.END, t)
        except (IOError, json.JSONDecodeError):
            pass

def save_todo_data():
    try:
        TODO_FILE.write_text(json.dumps(list(todo_listbox.get(0, tk.END))), encoding="utf-8")
    except IOError as e:
        messagebox.showerror("Save Error", f"{e}")

def get_todo_preview(n=3):
    return todo_listbox.get(0, tk.END)[:n]

# -------------------------------
# Budget Manager Functions with Categories
# -------------------------------
balance = 0.0
budget_categories = {}

def add_income():
    global balance
    try:
        amt = float(income_entry.get())
        cat = income_cat_var.get()
        balance += amt
        update_budget_display(f"✅ Income [{cat}]: +${amt:.2f}")
        income_entry.delete(0, tk.END)
        save_budget_data()
        refresh_dashboard()
    except ValueError:
        messagebox.showerror("Error", "Enter a valid number")

def add_expense():
    global balance
    try:
        amt = float(expense_entry.get())
        cat = expense_cat_var.get()
        balance -= amt
        
        if cat not in budget_categories:
            budget_categories[cat] = 0
        budget_categories[cat] += amt
        
        update_budget_display(f"❌ Expense [{cat}]: -${amt:.2f}")
        expense_entry.delete(0, tk.END)
        save_budget_data()
        refresh_dashboard()
        update_category_breakdown()
    except ValueError:
        messagebox.showerror("Error", "Enter a valid number")

def update_budget_display(text=None):
    if text:
        budget_listbox.insert(tk.END, text)
        budget_listbox.see(tk.END)
    balance_label.config(text=f"Balance: ${balance:.2f}")
    
    if balance < 0:
        balance_label.config(foreground="red")
    elif balance < 50:
        balance_label.config(foreground="orange")
    else:
        balance_label.config(foreground="green")

def update_category_breakdown():
    category_text.config(state="normal")
    category_text.delete("1.0", tk.END)
    
    if budget_categories:
        category_text.insert(tk.END, "Spending by Category:\n\n", "header")
        total_expenses = sum(budget_categories.values())
        
        for cat, amt in sorted(budget_categories.items(), key=lambda x: x[1], reverse=True):
            percentage = (amt / total_expenses * 100) if total_expenses > 0 else 0
            bar = "█" * int(percentage / 5)
            category_text.insert(tk.END, f"{cat}: ${amt:.2f} ({percentage:.1f}%)\n{bar}\n\n")
    else:
        category_text.insert(tk.END, "No expenses tracked yet")
    
    category_text.config(state="disabled")

def load_budget_data():
    global balance, budget_categories
    if BUDGET_FILE.exists():
        try:
            data = json.loads(BUDGET_FILE.read_text(encoding="utf-8"))
            balance = data.get("balance", 0.0)
            budget_categories = data.get("categories", {})
            for e in data.get("entries", []):
                budget_listbox.insert(tk.END, e)
            update_budget_display()
            update_category_breakdown()
        except (IOError, json.JSONDecodeError):
            pass

def save_budget_data():
    try:
        BUDGET_FILE.write_text(json.dumps({
            "balance": balance,
            "entries": list(budget_listbox.get(0, tk.END)),
            "categories": budget_categories
        }), encoding="utf-8")
    except IOError as e:
        messagebox.showerror("Save Error", f"{e}")

# -------------------------------
# Pomodoro Timer Logic with Stats
# -------------------------------
is_running = False
is_work = True
remaining = DEFAULT_WORK_MIN * 60
timer_job = None

def format_time():
    m, s = divmod(remaining, 60)
    return f"{m:02d}:{s:02d}"

def tick():
    global remaining, is_running, is_work, timer_job
    if remaining > 0:
        remaining -= 1
        pomodoro_label.config(text=format_time())
        refresh_dashboard()
        timer_job = root.after(1000, tick)
    else:
        is_running = False
        if is_work:
            stats["pomodoros_completed"] += 1
            stats["total_study_minutes"] += work_var.get()
            save_stats()
            update_stats_display()
            msg = "Work session complete! Take a break. 🎉"
        else:
            msg = "Break over! Ready for another session? 💪"
        
        messagebox.showinfo("Pomodoro", msg)
        is_work = not is_work
        remaining = (work_var.get() if is_work else break_var.get()) * 60
        pomodoro_label.config(text=format_time())
        start_btn.config(state="normal")
        pause_btn.config(state="disabled")
        refresh_dashboard()

def start_timer():
    global is_running, remaining
    if not is_running:
        remaining = (work_var.get() if is_work else break_var.get()) * 60
        is_running = True
        start_btn.config(state="disabled")
        pause_btn.config(state="normal")
        tick()

def pause_timer():
    global is_running
    if is_running and timer_job:
        root.after_cancel(timer_job)
        is_running = False
        start_btn.config(state="normal")
        pause_btn.config(state="disabled")

def reset_timer():
    global is_running, is_work, remaining, timer_job
    if timer_job:
        root.after_cancel(timer_job)
    is_running = False
    is_work = True
    remaining = work_var.get() * 60
    pomodoro_label.config(text=format_time())
    start_btn.config(state="normal")
    pause_btn.config(state="disabled")
    refresh_dashboard()

# -------------------------------
# Class Schedule Functions
# -------------------------------
schedule_items = []

def add_schedule_item():
    day = day_var.get()
    time = time_entry.get().strip()
    course = course_entry.get().strip()
    location = location_entry.get().strip()
    
    if time and course:
        item = f"{day} | {time} | {course}" + (f" | {location}" if location else "")
        schedule_listbox.insert(tk.END, item)
        schedule_items.append({"day": day, "time": time, "course": course, "location": location})
        
        time_entry.delete(0, tk.END)
        course_entry.delete(0, tk.END)
        location_entry.delete(0, tk.END)
        save_schedule()

def delete_schedule_item():
    selected = schedule_listbox.curselection()
    if selected:
        for i in reversed(selected):
            schedule_listbox.delete(i)
            schedule_items.pop(i)
        save_schedule()

def save_schedule():
    try:
        SCHEDULE_FILE.write_text(json.dumps(schedule_items), encoding="utf-8")
    except IOError:
        pass

def load_schedule():
    global schedule_items
    if SCHEDULE_FILE.exists():
        try:
            schedule_items = json.loads(SCHEDULE_FILE.read_text(encoding="utf-8"))
            for item in schedule_items:
                loc = f" | {item['location']}" if item.get('location') else ""
                schedule_listbox.insert(tk.END, f"{item['day']} | {item['time']} | {item['course']}{loc}")
        except (IOError, json.JSONDecodeError):
            pass

# -------------------------------
# Dashboard Refresh
# -------------------------------
def refresh_dashboard():
    home_balance_label.config(text=f"Net Balance: ${balance:.2f}")
    
    home_tasks_list.delete(0, tk.END)
    pv = get_todo_preview()
    if pv:
        for t in pv:
            home_tasks_list.insert(tk.END, f"• {t}")
        if todo_listbox.size() > len(pv):
            home_tasks_list.insert(tk.END, "…")
    else:
        home_tasks_list.insert(tk.END, "No tasks yet 🎉")
    
    status = "Work" if is_work else "Break"
    home_pomo_status.config(text=f"Pomodoro: {status} {format_time()}")

def update_stats_display():
    stats_text = f"""
📊 Your Progress

🍅 Pomodoros Completed: {stats['pomodoros_completed']}
✅ Tasks Completed: {stats['tasks_completed']}
⏱️ Total Study Time: {stats['total_study_minutes']} minutes
🔥 Current Streak: {stats['streak_days']} days

Keep it up! Consistency is key.
    """
    home_stats_label.config(text=stats_text.strip())

# -------------------------------
# Main App Setup
# -------------------------------
root = tk.Tk()
root.title("Student Utility App - Enhanced")
root.geometry("700x650")
root.columnconfigure(0, weight=1)
root.rowconfigure(0, weight=1)

# Theming & Fonts
style = ttk.Style(root)
style.theme_use("clam")
style.configure("TNotebook.Tab",
    padding=[14,10],
    font=("Segoe UI Semibold",11),
    background="#e0e0e0"
)
style.configure("TFrame", background="#f0f2f5")
style.configure("TLabel",
    background="#f0f2f5",
    font=("Segoe UI",10)
)
style.configure("Header.TLabel",
    font=("Segoe UI",15,"bold"),
    foreground="#333"
)
style.configure("TButton",
    font=("Segoe UI",10,"bold"),
    padding=6
)
style.map("TButton",
    background=[("active","#d0d3d8")],
    foreground=[("disabled","#888")]
)
style.configure("TEntry",
    padding=6,
    font=("Segoe UI",10)
)

# Bindings
root.bind_all("<Control-s>", save_note_event)

notebook = ttk.Notebook(root)
notebook.grid(sticky="nsew")

# --- Home Tab ---
home = ttk.Frame(notebook)
notebook.add(home, text="🏠 Home")
home.columnconfigure(0, weight=1)
home.rowconfigure(3, weight=1)

goodwill_label = ttk.Label(home, text=random.choice(GOOD_MESSAGES),
    style="Header.TLabel", wraplength=650)
goodwill_label.grid(row=0, column=0, sticky="ew", padx=20, pady=(15,10))

home_balance_label = ttk.Label(home, text="Net Balance: $0.00",
    font=("Segoe UI",11))
home_balance_label.grid(row=1, column=0, sticky="ew", padx=20, pady=5)

ttk.Label(home, text="Tasks To-Do:", font=("Segoe UI",11,"bold"))\
    .grid(row=2, column=0, sticky="w", padx=20, pady=(10,5))

home_tasks_frame = ttk.Frame(home)
home_tasks_frame.grid(row=3, column=0, sticky="nsew", padx=20, pady=(0,10))
home_tasks_frame.columnconfigure(0, weight=1)
home_tasks_frame.rowconfigure(0, weight=1)

home_tasks_list = tk.Listbox(home_tasks_frame,
    font=("Segoe UI",10), bd=0, highlightthickness=1)
home_tasks_list.grid(row=0, column=0, sticky="nsew")

home_pomo_status = ttk.Label(home, text="Pomodoro: --:--",
    font=("Segoe UI",10,"italic"))
home_pomo_status.grid(row=4, column=0, sticky="w", padx=20, pady=(0,10))

home_stats_label = ttk.Label(home, text="",
    font=("Segoe UI",9), justify="left")
home_stats_label.grid(row=5, column=0, sticky="w", padx=20, pady=(0,15))

# --- Notepad Tab ---
notepad = ttk.Frame(notebook)
notebook.add(notepad, text="📝 Notepad")
notepad.columnconfigure(0, weight=1)
notepad.rowconfigure(1, weight=1)

search_frame = ttk.Frame(notepad)
search_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10,5))
ttk.Label(search_frame, text="Search:").pack(side="left", padx=(0,5))
search_entry = ttk.Entry(search_frame, width=30)
search_entry.pack(side="left", padx=(0,5))
ttk.Button(search_frame, text="Find", command=search_notes).pack(side="left")
notepad_status = ttk.Label(search_frame, text="", foreground="green")
notepad_status.pack(side="right", padx=10)

notepad_text = tk.Text(notepad, wrap="word",
    font=("Consolas",11), bd=1, highlightthickness=1)
notepad_text.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0,10))
notepad_text.bind("<KeyRelease>", save_note_event)

# --- To-Do Tab ---
todo = ttk.Frame(notebook)
notebook.add(todo, text="✅ To-Do List")
todo.columnconfigure((0,1), weight=1)
todo.rowconfigure(3, weight=1)

input_frame = ttk.Frame(todo)
input_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=(10,5))
ttk.Label(input_frame, text="Priority:").pack(side="left", padx=(0,5))
priority_var = tk.StringVar(value="Medium")
ttk.Combobox(input_frame, textvariable=priority_var, 
    values=["High", "Medium", "Low"], state="readonly", width=10).pack(side="left", padx=(0,10))

todo_entry = ttk.Entry(todo, font=("Segoe UI",10))
todo_entry.grid(row=1, column=0, columnspan=2, sticky="ew",
    padx=10, pady=(0,5))
todo_entry.bind("<Return>", add_task)

ttk.Button(todo, text="Add Task", command=add_task)\
    .grid(row=2, column=0, sticky="ew", padx=(10,5))
ttk.Button(todo, text="✓ Complete", command=complete_task)\
    .grid(row=2, column=1, sticky="ew", padx=(5,10))

todo_listbox = tk.Listbox(todo, selectmode=tk.MULTIPLE,
    font=("Segoe UI",10), bd=0, highlightthickness=1)
todo_listbox.grid(row=3, column=0, columnspan=2,
    sticky="nsew", padx=10, pady=(5,5))

ttk.Button(todo, text="Delete Selected", command=delete_task)\
    .grid(row=4, column=0, columnspan=2, sticky="ew", padx=10, pady=(0,10))

# --- Budget Tab ---
budget = ttk.Frame(notebook)
notebook.add(budget, text="💰 Budget Manager")
budget.columnconfigure((0,1), weight=1)
budget.rowconfigure(4, weight=1)

ttk.Label(budget, text="Income:", font=("Segoe UI",10))\
    .grid(row=0, column=0, sticky="e", padx=10, pady=(10,2))
income_entry = ttk.Entry(budget, font=("Segoe UI",10))
income_entry.grid(row=0, column=1, sticky="ew", padx=10, pady=(10,2))

income_cat_var = tk.StringVar(value="Allowance")
ttk.Combobox(budget, textvariable=income_cat_var,
    values=["Allowance", "Scholarship", "Part-time", "Gift", "Other"], width=12)\
    .grid(row=1, column=0, sticky="e", padx=10, pady=2)
ttk.Button(budget, text="Add Income", command=add_income)\
    .grid(row=1, column=1, sticky="ew", padx=10, pady=2)

ttk.Label(budget, text="Expense:", font=("Segoe UI",10))\
    .grid(row=2, column=0, sticky="e", padx=10, pady=(10,2))
expense_entry = ttk.Entry(budget, font=("Segoe UI",10))
expense_entry.grid(row=2, column=1, sticky="ew", padx=10, pady=(10,2))

expense_cat_var = tk.StringVar(value="Food")
ttk.Combobox(budget, textvariable=expense_cat_var,
    values=["Food", "Transport", "Books", "Entertainment", "Supplies", "Bills", "Other"], width=12)\
    .grid(row=3, column=0, sticky="e", padx=10, pady=2)
ttk.Button(budget, text="Add Expense", command=add_expense)\
    .grid(row=3, column=1, sticky="ew", padx=10, pady=2)

budget_listbox = tk.Listbox(budget,
    font=("Segoe UI",9), bd=0, highlightthickness=1)
budget_listbox.grid(row=4, column=0, columnspan=2,
    sticky="nsew", padx=10, pady=10)

balance_label = ttk.Label(budget, text="Balance: $0.00",
    font=("Segoe UI",12,"bold"))
balance_label.grid(row=5, column=0, columnspan=2, pady=(0,10))

category_text = tk.Text(budget, height=6, font=("Segoe UI",9), 
    bd=1, highlightthickness=1, state="disabled")
category_text.grid(row=6, column=0, columnspan=2, sticky="ew", padx=10, pady=(0,10))
category_text.tag_config("header", font=("Segoe UI",10,"bold"))

# --- Pomodoro Tab ---
pomodoro = ttk.Frame(notebook)
notebook.add(pomodoro, text="🍅 Pomodoro Timer")
pomodoro.columnconfigure(0, weight=1)
pomodoro.rowconfigure(2, weight=1)

cfg = ttk.Frame(pomodoro)
cfg.grid(row=0, column=0, sticky="ew", padx=10, pady=(10,5))
ttk.Label(cfg, text="Work (min):", font=("Segoe UI",10)).grid(row=0, column=0, padx=5)
work_var = tk.IntVar(value=DEFAULT_WORK_MIN)
ttk.Entry(cfg, textvariable=work_var, width=5, font=("Segoe UI",10)).grid(row=0, column=1, padx=5)
ttk.Label(cfg, text="Break (min):", font=("Segoe UI",10)).grid(row=0, column=2, padx=5)
break_var = tk.IntVar(value=DEFAULT_BREAK_MIN)
ttk.Entry(cfg, textvariable=break_var, width=5, font=("Segoe UI",10)).grid(row=0, column=3, padx=5)

pomodoro_label = ttk.Label(pomodoro, text=format_time(),
    font=("Segoe UI",36,"bold"))
pomodoro_label.grid(row=1, column=0, pady=15)

bf = ttk.Frame(pomodoro)
bf.grid(row=2, column=0, pady=(0,20))
start_btn = ttk.Button(bf, text="▶ Start", command=start_timer, width=10)
start_btn.grid(row=0, column=0, padx=5)
pause_btn = ttk.Button(bf, text="⏸ Pause", command=pause_timer, state="disabled", width=10)
pause_btn.grid(row=0, column=1, padx=5)
reset_btn = ttk.Button(bf, text="🔄 Reset", command=reset_timer, width=10)
reset_btn.grid(row=0, column=2, padx=5)

# --- Schedule Tab ---
schedule = ttk.Frame(notebook)
notebook.add(schedule, text="📅 Schedule")
schedule.columnconfigure((0,1,2), weight=1)
schedule.rowconfigure(3, weight=1)

ttk.Label(schedule, text="Day:").grid(row=0, column=0, sticky="e", padx=(10,5), pady=(10,5))
day_var = tk.StringVar(value="Monday")
ttk.Combobox(schedule, textvariable=day_var,
    values=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    state="readonly", width=12).grid(row=0, column=1, columnspan=2, sticky="w", pady=(10,5))

ttk.Label(schedule, text="Time:").grid(row=1, column=0, sticky="e", padx=(10,5), pady=5)
time_entry = ttk.Entry(schedule, width=15)
time_entry.grid(row=1, column=1, columnspan=2, sticky="w", pady=5)

ttk.Label(schedule, text="Course:").grid(row=2, column=0, sticky="e", padx=(10,5), pady=5)
course_entry = ttk.Entry(schedule, width=25)
course_entry.grid(row=2, column=1, sticky="ew", padx=(0,5), pady=5)

ttk.Label(schedule, text="Location:").grid(row=2, column=2, sticky="e", padx=5, pady=5)
location_entry = ttk.Entry(schedule, width=15)
location_entry.grid(row=2, column=2, sticky="e", padx=(0,10), pady=5)

schedule_listbox = tk.Listbox(schedule, font=("Segoe UI",9), bd=0, highlightthickness=1)
schedule_listbox.grid(row=3, column=0, columnspan=3, sticky="nsew", padx=10, pady=(5,5))

button_frame = ttk.Frame(schedule)
button_frame.grid(row=4, column=0, columnspan=3, pady=(0,10))
ttk.Button(button_frame, text="Add Class", command=add_schedule_item).pack(side="left", padx=5)
ttk.Button(button_frame, text="Delete Selected", command=delete_schedule_item).pack(side="left", padx=5)

# Initialize Data and UI
load_stats()
load_note()
load_todo_data()
load_budget_data()
load_schedule()
refresh_dashboard()
update_stats_display()

root.mainloop()
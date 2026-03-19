import tkinter as tk
from tkinter import ttk, messagebox
import json
import random
from pathlib import Path

# -------------------------------
# File paths for persistence
# -------------------------------
DATA_DIR = Path.home() / ".student_utility"
DATA_DIR.mkdir(exist_ok=True)
TODO_FILE = DATA_DIR / "todo.json"
BUDGET_FILE = DATA_DIR / "budget.json"
NOTEPAD_FILE = DATA_DIR / "notepad.txt"

# -------------------------------
# Goodwill Messages
# -------------------------------
GOOD_MESSAGES = [
    "Welcome back! You're doing great 🙌",
    "Keep pushing forward, success is near 🚀",
    "Believe in yourself, you’ve got this 💪",
    "One step at a time, progress matters 🌱",
    "Stay consistent, the results will follow ⭐",
    "Small progress is still progress 🌸",
    "Your future self will thank you 🕊️",
    "Discipline beats motivation every time 🔑",
    "Focus on the process, not just the goal 🎯",
    "You’re stronger than you think 🔥",
    "Don’t stop until you’re proud 🌟",
    "A little effort each day builds big change ⏳",
    "You are capable of amazing things 🌈",
    "Hard work always pays off 💼",
    "The best time to start was yesterday. The next best is now ⏰",
    "Dream big, start small, act now ✨",
    "One hour of focus today saves ten tomorrow ⏱️",
    "You’ve made it this far, don’t quit now 🛤️",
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
# Notepad Functions
# -------------------------------
def save_note_event(event=None):
    try:
        NOTEPAD_FILE.write_text(notepad_text.get("1.0", tk.END), encoding="utf-8")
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

# -------------------------------
# To-Do List Functions
# -------------------------------
def add_task(event=None):
    task = todo_entry.get().strip()
    if task:
        todo_listbox.insert(tk.END, task)
        todo_entry.delete(0, tk.END)
        save_todo_data()
        refresh_dashboard()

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
# Budget Manager Functions
# -------------------------------
balance = 0.0

def add_income():
    global balance
    try:
        amt = float(income_entry.get())
        balance += amt
        update_budget_display(f"Income: +{amt:.2f}")
        income_entry.delete(0, tk.END)
        save_budget_data()
        refresh_dashboard()
    except ValueError:
        messagebox.showerror("Error", "Enter a valid number")

def add_expense():
    global balance
    try:
        amt = float(expense_entry.get())
        balance -= amt
        update_budget_display(f"Expense: -{amt:.2f}")
        expense_entry.delete(0, tk.END)
        save_budget_data()
        refresh_dashboard()
    except ValueError:
        messagebox.showerror("Error", "Enter a valid number")

def update_budget_display(text=None):
    if text:
        budget_listbox.insert(tk.END, text)
    balance_label.config(text=f"Balance: {balance:.2f}")

def load_budget_data():
    global balance
    if BUDGET_FILE.exists():
        try:
            data = json.loads(BUDGET_FILE.read_text(encoding="utf-8"))
            balance = data.get("balance", 0.0)
            for e in data.get("entries", []):
                budget_listbox.insert(tk.END, e)
            update_budget_display()
        except (IOError, json.JSONDecodeError):
            pass

def save_budget_data():
    try:
        BUDGET_FILE.write_text(json.dumps({
            "balance": balance,
            "entries": list(budget_listbox.get(0, tk.END))
        }), encoding="utf-8")
    except IOError as e:
        messagebox.showerror("Save Error", f"{e}")

# -------------------------------
# Pomodoro Timer Logic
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
        msg = "Work done! Break time." if is_work else "Break over! Back to work."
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
# Dashboard Refresh (no goodwill)
# -------------------------------
def refresh_dashboard():
    home_balance_label.config(text=f"Net Balance: {balance:.2f}")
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

# -------------------------------
# Main App Setup
# -------------------------------
root = tk.Tk()
root.title("Student Utility App")
root.geometry("620x600")
root.columnconfigure(0, weight=1)
root.rowconfigure(0, weight=1)

# Theming & Fonts
style = ttk.Style(root)
style.theme_use("clam")
style.configure("TNotebook.Tab",
    padding=[14,10],
    font=("Segoe UI Semibold",12),
    background="#e0e0e0"
)
style.configure("TFrame", background="#f0f2f5")
style.configure("TLabel",
    background="#f0f2f5",
    font=("Segoe UI",11)
)
style.configure("Header.TLabel",
    font=("Segoe UI",16,"bold"),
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
    font=("Segoe UI",11)
)

# Bindings
root.bind_all("<Control-s>", save_note_event)

notebook = ttk.Notebook(root)
notebook.grid(sticky="nsew")

# --- Home Tab ---
home = ttk.Frame(notebook)
notebook.add(home, text="Home")
home.columnconfigure(0, weight=1)
home.rowconfigure(3, weight=1)

goodwill_label = ttk.Label(home, text=random.choice(GOOD_MESSAGES),
    style="Header.TLabel", wraplength=580)
goodwill_label.grid(row=0, column=0, sticky="ew", padx=20, pady=(20,10))

home_balance_label = ttk.Label(home, text="Net Balance: 0.00",
    font=("Segoe UI",12))
home_balance_label.grid(row=1, column=0, sticky="ew", padx=20, pady=5)

ttk.Label(home, text="Tasks To-Do:", font=("Segoe UI",12,"bold"))\
    .grid(row=2, column=0, sticky="w", padx=20, pady=(10,5))

home_tasks_frame = ttk.Frame(home)
home_tasks_frame.grid(row=3, column=0, sticky="nsew", padx=20, pady=(0,10))
home_tasks_frame.columnconfigure(0, weight=1)
home_tasks_frame.rowconfigure(0, weight=1)

home_tasks_list = tk.Listbox(home_tasks_frame,
    font=("Segoe UI",10), bd=0, highlightthickness=1)
home_tasks_list.grid(row=0, column=0, sticky="nsew")
ttk.Scrollbar(home_tasks_frame, orient="vertical",
    command=home_tasks_list.yview).grid(row=0, column=1, sticky="ns")
home_tasks_list.config(yscrollcommand=lambda f,l: None)

home_pomo_status = ttk.Label(home, text="Pomodoro: --:--",
    font=("Segoe UI",11,"italic"))
home_pomo_status.grid(row=4, column=0, sticky="w", padx=20, pady=(0,20))

# --- Notepad Tab ---
notepad = ttk.Frame(notebook)
notebook.add(notepad, text="Notepad")
notepad.columnconfigure(0, weight=1)
notepad.rowconfigure(0, weight=1)

notepad_text = tk.Text(notepad, wrap="word",
    font=("Consolas",12), bd=1, highlightthickness=1)
notepad_text.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
notepad_text.bind("<KeyRelease>", save_note_event)

# --- To-Do Tab ---
todo = ttk.Frame(notebook)
notebook.add(todo, text="To-Do List")
todo.columnconfigure((0,1), weight=1)
todo.rowconfigure(2, weight=1)

todo_entry = ttk.Entry(todo, font=("Segoe UI",11))
todo_entry.grid(row=0, column=0, columnspan=2, sticky="ew",
    padx=10, pady=(10,5))
todo_entry.bind("<Return>", add_task)

ttk.Button(todo, text="Add Task", command=add_task)\
    .grid(row=1, column=0, sticky="ew", padx=(10,5))
ttk.Button(todo, text="Delete Task", command=delete_task)\
    .grid(row=1, column=1, sticky="ew", padx=(5,10))

todo_listbox = tk.Listbox(todo, selectmode=tk.MULTIPLE,
    font=("Segoe UI",10), bd=0, highlightthickness=1)
todo_listbox.grid(row=2, column=0, columnspan=2,
    sticky="nsew", padx=10, pady=(5,10))
ttk.Scrollbar(todo, orient="vertical",
    command=todo_listbox.yview).grid(row=2, column=2,
    sticky="ns", pady=(5,10), padx=(0,10))
todo_listbox.config(yscrollcommand=lambda f,l: None)

# --- Budget Tab ---
budget = ttk.Frame(notebook)
notebook.add(budget, text="Budget Manager")
budget.columnconfigure((0,1), weight=1)
budget.rowconfigure(4, weight=1)

ttk.Label(budget, text="Income:", font=("Segoe UI",11))\
    .grid(row=0, column=0, sticky="e", padx=10, pady=(10,2))
income_entry = ttk.Entry(budget, font=("Segoe UI",11))
income_entry.grid(row=0, column=1, sticky="ew", padx=10, pady=(10,2))
ttk.Button(budget, text="Add Income", command=add_income)\
    .grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=2)

ttk.Label(budget, text="Expense:", font=("Segoe UI",11))\
    .grid(row=2, column=0, sticky="e", padx=10, pady=(10,2))
expense_entry = ttk.Entry(budget, font=("Segoe UI",11))
expense_entry.grid(row=2, column=1, sticky="ew", padx=10, pady=(10,2))
ttk.Button(budget, text="Add Expense", command=add_expense)\
    .grid(row=3, column=0, columnspan=2, sticky="ew", padx=10, pady=2)

budget_listbox = tk.Listbox(budget,
    font=("Segoe UI",10), bd=0, highlightthickness=1)
budget_listbox.grid(row=4, column=0, columnspan=2,
    sticky="nsew", padx=10, pady=10)
ttk.Scrollbar(budget, orient="vertical",
    command=budget_listbox.yview).grid(row=4, column=2,
    sticky="ns", pady=10, padx=(0,10))
budget_listbox.config(yscrollcommand=lambda f,l: None)

balance_label = ttk.Label(budget, text="Balance: 0.00",
    font=("Segoe UI",12,"bold"))
balance_label.grid(row=5, column=0, columnspan=2, pady=(0,10))

# --- Pomodoro Tab ---
pomodoro = ttk.Frame(notebook)
notebook.add(pomodoro, text="Pomodoro Timer")
pomodoro.columnconfigure(0, weight=1)
pomodoro.rowconfigure(2, weight=1)

cfg = ttk.Frame(pomodoro)
cfg.grid(row=0, column=0, sticky="ew", padx=10, pady=(10,5))
ttk.Label(cfg, text="Work (min):", font=("Segoe UI",11)).grid(row=0, column=0, padx=5)
work_var = tk.IntVar(value=DEFAULT_WORK_MIN)
ttk.Entry(cfg, textvariable=work_var, width=5, font=("Segoe UI",11)).grid(row=0, column=1, padx=5)
ttk.Label(cfg, text="Break (min):", font=("Segoe UI",11)).grid(row=0, column=2, padx=5)
break_var = tk.IntVar(value=DEFAULT_BREAK_MIN)
ttk.Entry(cfg, textvariable=break_var, width=5, font=("Segoe UI",11)).grid(row=0, column=3, padx=5)

pomodoro_label = ttk.Label(pomodoro, text=format_time(),
    font=("Segoe UI",28,"bold"))
pomodoro_label.grid(row=1, column=0, pady=10)

bf = ttk.Frame(pomodoro)
bf.grid(row=2, column=0, pady=(0,20))
start_btn = ttk.Button(bf, text="Start", command=start_timer); start_btn.grid(row=0, column=0, padx=5)
pause_btn = ttk.Button(bf, text="Pause", command=pause_timer, state="disabled"); pause_btn.grid(row=0, column=1, padx=5)
reset_btn = ttk.Button(bf, text="Reset", command=reset_timer); reset_btn.grid(row=0, column=2, padx=5)

# Initialize Data and UI
load_note()
load_todo_data()
load_budget_data()
refresh_dashboard()

root.mainloop()

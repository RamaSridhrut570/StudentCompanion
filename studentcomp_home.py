import random

import tkinter as tk
from tkinter import ttk


def create_home_tab(ctx, notebook):
    home = ttk.Frame(notebook)
    notebook.add(home, text="Home")
    home.columnconfigure(0, weight=1)
    home.rowconfigure(3, weight=1)

    ctx.goodwill_label = ttk.Label(
        home,
        text=random.choice(ctx.good_messages),
        style="Header.TLabel",
        wraplength=580,
    )
    ctx.goodwill_label.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))

    ctx.home_balance_label = ttk.Label(home, text="Net Balance: 0.00", font=("Arial", 10))
    ctx.home_balance_label.grid(row=1, column=0, sticky="ew", padx=20, pady=5)

    ttk.Label(home, text="Tasks To-Do:", font=("Arial", 10)).grid(
        row=2, column=0, sticky="w", padx=20, pady=(10, 5)
    )

    home_tasks_frame = ttk.Frame(home)
    home_tasks_frame.grid(row=3, column=0, sticky="nsew", padx=20, pady=(0, 10))
    home_tasks_frame.columnconfigure(0, weight=1)
    home_tasks_frame.rowconfigure(0, weight=1)

    ctx.home_tasks_list = tk.Listbox(home_tasks_frame, font=("Arial", 9), bd=0, highlightthickness=1)
    ctx.home_tasks_list.grid(row=0, column=0, sticky="nsew")
    ttk.Scrollbar(home_tasks_frame, orient="vertical", command=ctx.home_tasks_list.yview).grid(
        row=0, column=1, sticky="ns"
    )
    ctx.home_tasks_list.config(yscrollcommand=lambda _first, _last: None)

    ctx.home_pomo_status = ttk.Label(home, text="Pomodoro: --:--", font=("Arial", 9))
    ctx.home_pomo_status.grid(row=4, column=0, sticky="w", padx=20, pady=(0, 20))
    return home


def refresh_dashboard(ctx) -> None:
    if ctx.home_balance_label is not None:
        ctx.home_balance_label.config(text=f"Net Balance: {ctx.balance:.2f}")

    if ctx.home_tasks_list is not None:
        ctx.home_tasks_list.delete(0, tk.END)
        if ctx.todo_listbox is not None:
            tasks = ctx.todo_listbox.get(0, tk.END)[:3]
            if tasks:
                for task in tasks:
                    ctx.home_tasks_list.insert(tk.END, f"• {task}")
                if ctx.todo_listbox.size() > len(tasks):
                    ctx.home_tasks_list.insert(tk.END, "…")
            else:
                ctx.home_tasks_list.insert(tk.END, "No tasks yet 🎉")

    if ctx.home_pomo_status is not None:
        status = "Work" if ctx.is_work else "Break"
        minutes, seconds = divmod(ctx.remaining, 60)
        ctx.home_pomo_status.config(text=f"Pomodoro: {status} {minutes:02d}:{seconds:02d}")
import tkinter as tk
from tkinter import ttk, messagebox

from studentcomp_home import refresh_dashboard


def create_pomodoro_tab(ctx, notebook):
    pomodoro = ttk.Frame(notebook)
    notebook.add(pomodoro, text="Pomodoro Timer")
    pomodoro.columnconfigure(0, weight=1)
    pomodoro.rowconfigure(2, weight=1)

    cfg = ttk.Frame(pomodoro)
    cfg.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
    ttk.Label(cfg, text="Work (min):", font=("Arial", 9)).grid(row=0, column=0, padx=5)
    ctx.work_var = tk.IntVar(value=ctx.default_work_min)
    ttk.Entry(cfg, textvariable=ctx.work_var, width=5, font=("Arial", 9)).grid(row=0, column=1, padx=5)
    ttk.Label(cfg, text="Break (min):", font=("Arial", 9)).grid(row=0, column=2, padx=5)
    ctx.break_var = tk.IntVar(value=ctx.default_break_min)
    ttk.Entry(cfg, textvariable=ctx.break_var, width=5, font=("Arial", 9)).grid(row=0, column=3, padx=5)

    ctx.pomodoro_label = ttk.Label(pomodoro, text=format_time(ctx), font=("Arial", 20))
    ctx.pomodoro_label.grid(row=1, column=0, pady=10)

    button_frame = ttk.Frame(pomodoro)
    button_frame.grid(row=2, column=0, pady=(0, 20))
    ctx.start_btn = ttk.Button(button_frame, text="Start", command=lambda: start_timer(ctx))
    ctx.start_btn.grid(row=0, column=0, padx=5)
    ctx.pause_btn = ttk.Button(button_frame, text="Pause", command=lambda: pause_timer(ctx), state="disabled")
    ctx.pause_btn.grid(row=0, column=1, padx=5)
    ttk.Button(button_frame, text="Reset", command=lambda: reset_timer(ctx)).grid(row=0, column=2, padx=5)
    return pomodoro


def _current_minutes(ctx):
    if ctx.is_work:
        return ctx.work_var.get() if ctx.work_var is not None else ctx.default_work_min
    return ctx.break_var.get() if ctx.break_var is not None else ctx.default_break_min


def format_time(ctx):
    minutes, seconds = divmod(ctx.remaining, 60)
    return f"{minutes:02d}:{seconds:02d}"


def tick(ctx):
    if ctx.remaining > 0:
        ctx.remaining -= 1
        if ctx.pomodoro_label is not None:
            ctx.pomodoro_label.config(text=format_time(ctx))
        refresh_dashboard(ctx)
        ctx.timer_job = ctx.root.after(1000, lambda: tick(ctx))
        return

    ctx.is_running = False
    ctx.timer_job = None
    message = "Work done! Break time." if ctx.is_work else "Break over! Back to work."
    messagebox.showinfo("Pomodoro", message)
    ctx.is_work = not ctx.is_work
    ctx.remaining = _current_minutes(ctx) * 60
    if ctx.pomodoro_label is not None:
        ctx.pomodoro_label.config(text=format_time(ctx))
    if ctx.start_btn is not None:
        ctx.start_btn.config(state="normal")
    if ctx.pause_btn is not None:
        ctx.pause_btn.config(state="disabled")
    refresh_dashboard(ctx)


def start_timer(ctx):
    if not ctx.is_running:
        ctx.remaining = _current_minutes(ctx) * 60
        ctx.is_running = True
        if ctx.start_btn is not None:
            ctx.start_btn.config(state="disabled")
        if ctx.pause_btn is not None:
            ctx.pause_btn.config(state="normal")
        tick(ctx)


def pause_timer(ctx):
    if ctx.is_running and ctx.timer_job is not None:
        ctx.root.after_cancel(ctx.timer_job)
        ctx.timer_job = None
        ctx.is_running = False
        if ctx.start_btn is not None:
            ctx.start_btn.config(state="normal")
        if ctx.pause_btn is not None:
            ctx.pause_btn.config(state="disabled")


def reset_timer(ctx):
    if ctx.timer_job is not None:
        ctx.root.after_cancel(ctx.timer_job)
        ctx.timer_job = None
    ctx.is_running = False
    ctx.is_work = True
    ctx.remaining = (ctx.work_var.get() if ctx.work_var is not None else ctx.default_work_min) * 60
    if ctx.pomodoro_label is not None:
        ctx.pomodoro_label.config(text=format_time(ctx))
    if ctx.start_btn is not None:
        ctx.start_btn.config(state="normal")
    if ctx.pause_btn is not None:
        ctx.pause_btn.config(state="disabled")
    refresh_dashboard(ctx)
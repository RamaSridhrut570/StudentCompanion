import json

import tkinter as tk
from tkinter import messagebox


def save_notepad_text(ctx) -> None:
    if ctx.notepad_text is None:
        return
    try:
        ctx.notepad_file.write_text(ctx.notepad_text.get("1.0", tk.END), encoding="utf-8")
    except OSError as exc:
        messagebox.showerror("Save Error", f"{exc}")


def load_notepad_text(ctx) -> None:
    if ctx.notepad_text is None or not ctx.notepad_file.exists():
        return
    try:
        content = ctx.notepad_file.read_text(encoding="utf-8")
        ctx.notepad_text.delete("1.0", tk.END)
        ctx.notepad_text.insert(tk.END, content)
    except OSError:
        pass


def load_todo_items(ctx) -> None:
    if ctx.todo_listbox is None or not ctx.todo_file.exists():
        return
    try:
        tasks = json.loads(ctx.todo_file.read_text(encoding="utf-8"))
        for task in tasks:
            ctx.todo_listbox.insert(tk.END, task)
    except (OSError, json.JSONDecodeError):
        pass


def save_todo_items(ctx) -> None:
    if ctx.todo_listbox is None:
        return
    try:
        ctx.todo_file.write_text(
            json.dumps(list(ctx.todo_listbox.get(0, tk.END))),
            encoding="utf-8",
        )
    except OSError as exc:
        messagebox.showerror("Save Error", f"{exc}")


def load_budget_items(ctx) -> None:
    if ctx.budget_listbox is None or not ctx.budget_file.exists():
        return
    try:
        data = json.loads(ctx.budget_file.read_text(encoding="utf-8"))
        ctx.balance = data.get("balance", 0.0)
        for entry in data.get("entries", []):
            ctx.budget_listbox.insert(tk.END, entry)
        if ctx.balance_label is not None:
            ctx.balance_label.config(text=f"Balance: {ctx.balance:.2f}")
    except (OSError, json.JSONDecodeError):
        pass


def save_budget_items(ctx) -> None:
    if ctx.budget_listbox is None:
        return
    try:
        ctx.budget_file.write_text(
            json.dumps({
                "balance": ctx.balance,
                "entries": list(ctx.budget_listbox.get(0, tk.END)),
            }),
            encoding="utf-8",
        )
    except OSError as exc:
        messagebox.showerror("Save Error", f"{exc}")
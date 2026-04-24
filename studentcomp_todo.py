import tkinter as tk
from tkinter import ttk

from studentcomp_home import refresh_dashboard
from studentcomp_storage import load_todo_items, save_todo_items


def create_todo_tab(ctx, notebook):
    todo = ttk.Frame(notebook)
    notebook.add(todo, text="To-Do List")
    todo.columnconfigure((0, 1), weight=1)
    todo.rowconfigure(2, weight=1)

    ctx.todo_entry = ttk.Entry(todo, font=("Arial", 9))
    ctx.todo_entry.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=(10, 5))
    ctx.todo_entry.bind("<Return>", lambda event: add_task(ctx, event))

    ttk.Button(todo, text="Add Task", command=lambda: add_task(ctx)).grid(
        row=1, column=0, sticky="ew", padx=(10, 5)
    )
    ttk.Button(todo, text="Delete Task", command=lambda: delete_task(ctx)).grid(
        row=1, column=1, sticky="ew", padx=(5, 10)
    )

    ctx.todo_listbox = tk.Listbox(todo, selectmode=tk.MULTIPLE, font=("Arial", 9), bd=0, highlightthickness=1)
    ctx.todo_listbox.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=10, pady=(5, 10))
    ttk.Scrollbar(todo, orient="vertical", command=ctx.todo_listbox.yview).grid(
        row=2, column=2, sticky="ns", pady=(5, 10), padx=(0, 10)
    )
    ctx.todo_listbox.config(yscrollcommand=lambda _first, _last: None)
    return todo


def add_task(ctx, _event=None):
    if ctx.todo_entry is None or ctx.todo_listbox is None:
        return
    task = ctx.todo_entry.get().strip()
    if task:
        ctx.todo_listbox.insert(tk.END, task)
        ctx.todo_entry.delete(0, tk.END)
        save_todo_items(ctx)
        refresh_dashboard(ctx)


def delete_task(ctx):
    if ctx.todo_listbox is None:
        return
    for index in reversed(ctx.todo_listbox.curselection()):
        ctx.todo_listbox.delete(index)
    save_todo_items(ctx)
    refresh_dashboard(ctx)


def load_todo_data(ctx):
    load_todo_items(ctx)
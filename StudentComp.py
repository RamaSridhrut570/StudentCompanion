import tkinter as tk
from tkinter import ttk

from studentcomp_budget import create_budget_tab, load_budget_data
from studentcomp_config import DEFAULT_BREAK_MIN, DEFAULT_WORK_MIN, GOOD_MESSAGES
from studentcomp_context import AppContext
from studentcomp_home import create_home_tab, refresh_dashboard
from studentcomp_notepad import create_notepad_tab, load_note, save_note_event
from studentcomp_pomodoro import create_pomodoro_tab
from studentcomp_todo import create_todo_tab, load_todo_data


def build_styles(root):
    style = ttk.Style(root)
    style.theme_use("alt")
    style.configure(
        "TNotebook.Tab",
        padding=[8, 5],
        font=("Arial", 10),
    )
    style.configure("TFrame", background="white")
    style.configure("TLabel", background="white", font=("Arial", 9))
    style.configure("Header.TLabel", font=("Arial", 12), foreground="#000")
    style.configure("TButton", font=("Arial", 9), padding=4)
    style.configure("TEntry", padding=4, font=("Arial", 9))


def main():
    root = tk.Tk()
    root.title("Student Utility App")
    root.geometry("620x600")
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)

    build_styles(root)

    ctx = AppContext(root=root)
    ctx.remaining = DEFAULT_WORK_MIN * 60
    ctx.default_work_min = DEFAULT_WORK_MIN
    ctx.default_break_min = DEFAULT_BREAK_MIN
    ctx.good_messages = GOOD_MESSAGES

    notebook = ttk.Notebook(root)
    notebook.grid(sticky="nsew")

    create_home_tab(ctx, notebook)
    create_notepad_tab(ctx, notebook)
    create_todo_tab(ctx, notebook)
    create_budget_tab(ctx, notebook)
    create_pomodoro_tab(ctx, notebook)

    root.bind_all("<Control-s>", lambda event: save_note_event(ctx, event))

    load_note(ctx)
    load_todo_data(ctx)
    load_budget_data(ctx)
    refresh_dashboard(ctx)

    root.mainloop()


if __name__ == "__main__":
    main()
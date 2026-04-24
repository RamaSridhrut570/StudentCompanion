import tkinter as tk
from tkinter import ttk

from studentcomp_storage import load_notepad_text, save_notepad_text


def create_notepad_tab(ctx, notebook):
    notepad = ttk.Frame(notebook)
    notebook.add(notepad, text="Notepad")
    notepad.columnconfigure(0, weight=1)
    notepad.rowconfigure(0, weight=1)

    ctx.notepad_text = tk.Text(notepad, wrap="word", font=("Courier", 10), bd=1, highlightthickness=1)
    ctx.notepad_text.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
    ctx.notepad_text.bind("<KeyRelease>", lambda event: save_note_event(ctx, event))
    return notepad


def save_note_event(ctx, _event=None):
    save_notepad_text(ctx)


def load_note(ctx):
    load_notepad_text(ctx)
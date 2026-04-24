import tkinter as tk
from tkinter import ttk, messagebox

from studentcomp_home import refresh_dashboard
from studentcomp_storage import load_budget_items, save_budget_items


def create_budget_tab(ctx, notebook):
    budget = ttk.Frame(notebook)
    notebook.add(budget, text="Budget Manager")
    budget.columnconfigure((0, 1), weight=1)
    budget.rowconfigure(4, weight=1)

    ttk.Label(budget, text="Income:", font=("Arial", 9)).grid(row=0, column=0, sticky="e", padx=10, pady=(10, 2))
    ctx.income_entry = ttk.Entry(budget, font=("Arial", 9))
    ctx.income_entry.grid(row=0, column=1, sticky="ew", padx=10, pady=(10, 2))
    ttk.Button(budget, text="Add Income", command=lambda: add_income(ctx)).grid(
        row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=2
    )

    ttk.Label(budget, text="Expense:", font=("Arial", 9)).grid(row=2, column=0, sticky="e", padx=10, pady=(10, 2))
    ctx.expense_entry = ttk.Entry(budget, font=("Arial", 9))
    ctx.expense_entry.grid(row=2, column=1, sticky="ew", padx=10, pady=(10, 2))
    ttk.Button(budget, text="Add Expense", command=lambda: add_expense(ctx)).grid(
        row=3, column=0, columnspan=2, sticky="ew", padx=10, pady=2
    )

    ctx.budget_listbox = tk.Listbox(budget, font=("Arial", 9), bd=0, highlightthickness=1)
    ctx.budget_listbox.grid(row=4, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)
    ttk.Scrollbar(budget, orient="vertical", command=ctx.budget_listbox.yview).grid(
        row=4, column=2, sticky="ns", pady=10, padx=(0, 10)
    )
    ctx.budget_listbox.config(yscrollcommand=lambda _first, _last: None)

    ctx.balance_label = ttk.Label(budget, text="Balance: 0.00", font=("Arial", 10))
    ctx.balance_label.grid(row=5, column=0, columnspan=2, pady=(0, 10))
    return budget


def add_income(ctx):
    if ctx.income_entry is None:
        return
    try:
        amount = float(ctx.income_entry.get())
        ctx.balance += amount
        update_budget_display(ctx, f"Income: +{amount:.2f}")
        ctx.income_entry.delete(0, tk.END)
        save_budget_items(ctx)
        refresh_dashboard(ctx)
    except ValueError:
        messagebox.showerror("Error", "Enter a valid number")


def add_expense(ctx):
    if ctx.expense_entry is None:
        return
    try:
        amount = float(ctx.expense_entry.get())
        ctx.balance -= amount
        update_budget_display(ctx, f"Expense: -{amount:.2f}")
        ctx.expense_entry.delete(0, tk.END)
        save_budget_items(ctx)
        refresh_dashboard(ctx)
    except ValueError:
        messagebox.showerror("Error", "Enter a valid number")


def update_budget_display(ctx, text=None):
    if text and ctx.budget_listbox is not None:
        ctx.budget_listbox.insert(tk.END, text)
    if ctx.balance_label is not None:
        ctx.balance_label.config(text=f"Balance: {ctx.balance:.2f}")


def load_budget_data(ctx):
    load_budget_items(ctx)
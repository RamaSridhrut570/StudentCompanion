from dataclasses import dataclass

import tkinter as tk

from studentcomp_config import (
    BUDGET_FILE,
    DATA_DIR,
    DEFAULT_BREAK_MIN,
    DEFAULT_WORK_MIN,
    GOOD_MESSAGES,
    NOTEPAD_FILE,
    TODO_FILE,
)


@dataclass
class AppContext:
    root: tk.Tk
    data_dir: object = DATA_DIR
    todo_file: object = TODO_FILE
    budget_file: object = BUDGET_FILE
    notepad_file: object = NOTEPAD_FILE
    good_messages: list[str] = None
    default_work_min: int = DEFAULT_WORK_MIN
    default_break_min: int = DEFAULT_BREAK_MIN
    balance: float = 0.0
    is_running: bool = False
    is_work: bool = True
    remaining: int = DEFAULT_WORK_MIN * 60
    timer_job: object = None
    goodwill_label: object = None
    home_balance_label: object = None
    home_tasks_list: object = None
    home_pomo_status: object = None
    notepad_text: object = None
    todo_entry: object = None
    todo_listbox: object = None
    income_entry: object = None
    expense_entry: object = None
    budget_listbox: object = None
    balance_label: object = None
    pomodoro_label: object = None
    start_btn: object = None
    pause_btn: object = None
    work_var: object = None
    break_var: object = None

    def __post_init__(self) -> None:
        if self.good_messages is None:
            self.good_messages = GOOD_MESSAGES
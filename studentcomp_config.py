from pathlib import Path


DATA_DIR = Path.home() / ".student_utility"
DATA_DIR.mkdir(exist_ok=True)

TODO_FILE = DATA_DIR / "todo.json"
BUDGET_FILE = DATA_DIR / "budget.json"
NOTEPAD_FILE = DATA_DIR / "notepad.txt"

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
    "Keep going, your hard work will shine 🌹",
]

DEFAULT_WORK_MIN = 25
DEFAULT_BREAK_MIN = 5
"""Read-only "What's new" viewer for CHANGELOG.md, opened from the main
window so players can see what changed without visiting GitHub."""
import tkinter as tk
from tkinter import ttk

from . import changelog as changelog_mod


def show_changelog(master: tk.Widget) -> None:
    win = tk.Toplevel(master)
    win.title("WoW MultiFish - What's new")
    win.geometry("520x420")

    text = tk.Text(win, wrap="word", padx=10, pady=10)
    scrollbar = ttk.Scrollbar(win, command=text.yview)
    text.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    text.pack(side="left", fill="both", expand=True)

    text.insert("1.0", changelog_mod.read_changelog())
    text.configure(state="disabled")

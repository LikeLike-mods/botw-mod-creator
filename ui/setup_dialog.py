# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""A small window to choose the folders of the game and of the mods."""

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from botwlibs.data import game_paths

FIELDS = (
    ("GAME", "Game folder (the 'content' folder of the base game)"),
    ("UPDATE", "Update folder (the 'content' folder of the update)"),
    ("DLC", "DLC folder (optional: the 'content/0010' folder of the DLC)"),
    ("OUTPUT", "Output folder (where the mods are created)"),
)

def run_setup(parent=None):
    """Show the window and wait until it is closed.

    Args:
        parent: The main window, or ``None`` at startup.

    Returns:
        ``True`` if valid folders were saved, ``False`` if the window was closed.
    """
    root = tk.Tk() if parent is None else tk.Toplevel(parent)
    root.title("Folders")
    root.resizable(False, False)
    result = {"saved": False}
    variables = {}

    def browse(var):
        folder = filedialog.askdirectory(parent=root)
        if folder:
            var.set(folder)

    def save():
        values = {key: var.get().strip() for key, var in variables.items()}

        for key in ("GAME", "UPDATE"):
            if values[key]:
                values[key] = game_paths.normalize(values[key])
                variables[key].set(values[key])

        if values["DLC"]:
            values["DLC"] = game_paths.normalize_dlc(values["DLC"])

        for key, value in values.items():
            variables[key].set(value)
                
        problems = game_paths.check(values["GAME"], values["UPDATE"], 
                                    values["OUTPUT"], values["DLC"])
        
        if problems:
            messagebox.showerror("Folders", "\n".join(problems), parent=root)
            return
        
        Path(values["OUTPUT"]).mkdir(parents=True, exist_ok=True)
        game_paths.save_config(values["GAME"], values["UPDATE"], values["OUTPUT"], values["DLC"])
        result["saved"] = True
        root.destroy()

    current = {"GAME": game_paths.GAME, "UPDATE": game_paths.UPDATE,
                "DLC": game_paths.DLC, "OUTPUT": game_paths.OUTPUT}
    
    frame = ttk.Frame(root, padding=12)
    frame.pack()
    for row, (key, label) in enumerate(FIELDS):
        ttk.Label(frame, text=label).grid(row=2 * row, column=0, columnspan=2, sticky="w")
        shown = str(current[key]) if str(current[key]) != "." else ""
        var = tk.StringVar(value=shown)
        variables[key] = var
        ttk.Entry(frame, textvariable=var, width=70).grid(
            row=2 * row + 1, column=0, sticky="we", pady=(0, 8))
        ttk.Button(frame, text="Browse...", command=lambda v=var: browse(v)).grid(
            row=2 * row + 1, column=1, padx=4)
    ttk.Button(frame, text="Save", command=save).grid(
        row=2 * len(FIELDS), column=0, sticky="e", pady=4)

    if parent is None:
        root.mainloop()
    else:
        root.grab_set()
        parent.wait_window(root)
    return result["saved"]
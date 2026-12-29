# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""A window showing the files of an actor as a tree."""

import tkinter as tk
from tkinter import ttk

from botwlibs.anatomy import anatomy
from botwlibs.names import actor_label


def show_anatomy(parent, actor):
    """Open the "Understand" window of an actor."""
    root = anatomy(actor)   # avant de créer la fenêtre : une erreur n'en laisse pas une vide

    win = tk.Toplevel(parent)
    win.title(f"Understand: {actor_label(actor.name)}")
    win.geometry("980x480")

    ttk.Label(win, padding=8, wraplength=940, text=(
        "An actor is one pack of files. The ActorLink says which file does what. "
        "Values shown below are the game's original ones."
    )).pack(anchor="w")

    frame = ttk.Frame(win)
    frame.pack(fill="both", expand=True)
    tree = ttk.Treeview(frame, columns=("detail",))
    tree.heading("#0", text="File or value")
    tree.heading("detail", text="Where / role")
    tree.column("#0", width=560)
    tree.column("detail", width=390)
    scroll = ttk.Scrollbar(frame, command=tree.yview)
    tree.config(yscrollcommand=scroll.set)
    tree.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    def add(parent_id, node):
        item = tree.insert(parent_id, "end", text=node.text, values=(node.detail,), open=True)
        for child in node.children:
            add(item, child)

    add("", root)
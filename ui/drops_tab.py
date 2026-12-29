# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""The "Drops" tab of the main window: every line of every drop table."""

import tkinter as tk
from tkinter import ttk

from botwlibs.names import item_choices, item_to_text, item_from_text, is_known_item

MAX_LINES = 20   # garde-fou : nombre de lignes lues par table


def drop_tables(actor):
    """Return ``[(table name, [line number, ...]), ...]`` for an actor."""
    try:
        params = actor._params("drop")
        header = params.objects["Header"].params
        count = int(getattr(header["TableNum"], "v", header["TableNum"]))
        names = [str(header[f"Table{t:02d}"]) for t in range(1, count + 1)]
    except (KeyError, AttributeError):   # AttributeError : fichier « Dummy » absent
        return []   # pas de table de drop
    tables = []
    for name in names:
        lines = []
        for i in range(1, MAX_LINES + 1):
            try:
                actor.get(f"drop:{name}:{i:02d}:item")
                actor.get(f"drop:{name}:{i:02d}:chance")
            except KeyError:
                break
            lines.append(f"{i:02d}")
        tables.append((name, lines))
    return tables


class DropsTab(ttk.Frame):
    """A list of the drop tables, one row (item, chance) per line of the chosen one."""

    def __init__(self, parent):
        super().__init__(parent, padding=10)
        self.rows = []   # (field_id, variable, texte d'origine, valeur d'origine, libellé)
        self.message = ttk.Label(self, text="Choose an enemy on the left", foreground="gray")
        self.message.pack(anchor="w")
        self.book = None

    def load(self, actor, changes):
        """Show the drop tables of an actor, with the changes of the project."""
        if self.book is not None:
            self.book.destroy()
        self.book = None
        self.rows = []
        tables = drop_tables(actor)
        if not tables:
            self.message.config(text="No drop table for this enemy")
            return
        self.message.config(text="Chances of a table should add up to 100 %")
        self.book = ttk.Frame(self)
        self.book.pack(fill="x")
        names = [name for name, _ in tables]
        bar = ttk.Frame(self.book)
        bar.pack(anchor="w", pady=4)
        ttk.Label(bar, text=f"Table ({len(names)}):").pack(side="left")
        box = ttk.Combobox(bar, values=names, state="readonly", width=35)
        box.pack(side="left", padx=6)
        box.current(0)
        frames = [self._add_table(actor, changes, name, lines) for name, lines in tables]
        frames[0].pack(fill="x")

        def show_table(_):
            for frame in frames:
                frame.pack_forget()
            frames[box.current()].pack(fill="x")

        box.bind("<<ComboboxSelected>>", show_table)
        self.mark(changes)

    def _add_table(self, actor, changes, name, lines):
        tab = ttk.Frame(self.book, padding=6)
        total = ttk.Label(tab, text="")
        chances = []

        def update_total(*_):
            try:
                value = sum(float(v.get()) for v in chances)
            except ValueError:
                total.config(text="Total: ?", foreground="red")
                return
            ok = abs(value - 100) < 0.01
            total.config(text=f"Total: {value:g} %", foreground="gray" if ok else "red")

        for row, number in enumerate(lines):
            for column, kind in enumerate(("item", "chance")):
                field_id = f"drop:{name}:{number}:{kind}"
                original = actor.get(field_id)
                value = changes.get(field_id, original)
                show = item_to_text if kind == "item" else (lambda v: f"{v:g}")
                var = tk.StringVar(value=show(value))
                if kind == "item":
                    label = ttk.Label(tab, text=f"Item {int(number)}")
                    label.grid(row=row, column=0, sticky="w")
                    ttk.Combobox(tab, textvariable=var, values=item_choices(),
                                 width=42).grid(row=row, column=1, padx=6, pady=1)
                else:
                    ttk.Entry(tab, textvariable=var, width=7).grid(row=row, column=2)
                    ttk.Label(tab, text="%").grid(row=row, column=3, sticky="w")
                    chances.append(var)
                    var.trace_add("write", update_total)
                self.rows.append((field_id, var, show(original), original, label))
        total.grid(row=len(lines), column=1, columnspan=3, sticky="e")
        update_total()
        return tab

    def read(self):
        """Return ``[(field_id, value, original), ...]``.

        Raises:
            ValueError: If an item is unknown or a chance is invalid.
        """
        result = []
        for field_id, var, original_text, original, _ in self.rows:
            text = var.get().strip()
            if not text or text == original_text:
                value = original
            elif field_id.endswith(":item"):
                value = item_from_text(text)
                if not is_known_item(value):
                    raise ValueError(f"Unknown item: {value}")
            else:
                value = float(text.replace(",", "."))
                if not 0 <= value <= 100:
                    raise ValueError("A chance must be between 0 and 100.")
            result.append((field_id, value, original))
        return result

    def mark(self, changes):
        """Color the label of the lines that are changed in the project."""
        changed = {label for field_id, *_, label in self.rows if field_id in changes}
        for *_, label in self.rows:
            label.config(style="Modified.TLabel" if label in changed else "TLabel")
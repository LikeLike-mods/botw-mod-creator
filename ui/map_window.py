# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""The map window: every object of the game's map, drawn in 2D from above."""

import tkinter as tk
from collections import Counter, defaultdict
from tkinter import ttk, messagebox


from botwlibs.actor_types import type_of
from botwlibs.mapdata import COLUMNS, CELL, X_MIN, Z_MIN, all_units, read_unit
from botwlibs.terrain import Relief
from botwlibs.names import actor_label

KINDS = ("Dynamic", "Static")
MAX_POINTS = 8000
COLORS = ["#e6194b", "#3cb44b", "#4363d8", "#f58231",
          "#911eb4", "#46f0f0", "#f032e6", "#bcf60c",
          "#911f34", "#030361", "#240208", "#28df04",]


class MapWindow(tk.Toplevel):
    """A window showing the objects of the map.

    Main attributes:
        objects: ``{kind: [MapObject]}``, everything read so far.
        index: ``{kind: {actor name: [MapObject]}}``.
        counts: ``{kind: Counter of actor names}``.
        items: ``{canvas item: MapObject}`` for the points on screen.
        scale, ox, oy: pixels per meter and screen position of the map's (0, 0).
    """

    def __init__(self, parent):
        super().__init__(parent)
        self.title("Map")
        self.geometry("1150x720")

        self.objects = {k: [] for k in KINDS}
        self.index = {k: defaultdict(list) for k in KINDS}
        self.counts = {k: Counter() for k in KINDS}
        self.queue = []          # (carré, type) qui restent à lire
        self.requested = set()   # types de fichiers déjà demandés
        self.loading = False
        self.type_names = []     # noms internes, dans l'ordre de la liste
        self.items = {}

        self.scale, self.ox, self.oy = 0.05, 0.0, 0.0
        self.relief = None
        self._relief_photo = None
        self.marker = None      # (x, z) du repère jaune

        self._press = self._last = (0, 0)
        self._moved = False

        self.app = parent       # la fenêtre principale
        self.selected = None    # dernier objet cliqué sur la carte

        self.build_left()
        self.build_canvas()
        self.request("Dynamic")
        self.auto_fit = True

    # ---------- construction ----------
    def build_left(self):
        left = ttk.Frame(self, padding=10)
        left.pack(side="left", fill="y")

        self.kind_vars = {}
        for kind, text in (("Dynamic", "Dynamic"),
                           ("Static", "Static (state always in memory)")):
            var = tk.BooleanVar(value=(kind == "Dynamic"))
            ttk.Checkbutton(left, text=text, variable=var,
                            command=lambda k=kind: self.on_kind_toggle(k)).pack(anchor="w")
            self.kind_vars[kind] = var

        self.show_relief = tk.BooleanVar(value=False)
        ttk.Checkbutton(left, text="Relief (terrain heights)", variable=self.show_relief,
                        command=self.on_relief_toggle).pack(anchor="w")

        goto = ttk.Frame(left)
        goto.pack(fill="x", pady=(6, 0))
        ttk.Label(goto, text="Go to x z:").pack(side="left")
        self.goto_text = tk.StringVar()
        entry = ttk.Entry(goto, textvariable=self.goto_text, width=16)
        entry.pack(side="left", padx=4)
        entry.bind("<Return>", lambda e: self.goto())
        ttk.Button(goto, text="Go", command=self.goto).pack(side="left")

        ttk.Label(left, text="Object types (Ctrl+click for several)").pack(
            anchor="w", pady=(8, 0))
        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *a: self.refresh_types())
        ttk.Entry(left, textvariable=self.search).pack(fill="x")

        frame = ttk.Frame(left)
        frame.pack(fill="both", expand=True, pady=5)
        self.listbox = tk.Listbox(frame, width=44, selectmode="extended",
                                  exportselection=False)
        scroll = ttk.Scrollbar(frame, command=self.listbox.yview)
        self.listbox.config(yscrollcommand=scroll.set)
        self.listbox.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.listbox.bind("<<ListboxSelect>>", lambda e: self.redraw())

        self.progress = ttk.Label(left, text="", foreground="gray", wraplength=300)
        self.progress.pack(anchor="w")
        self.info = ttk.Label(left, text="Click a point for details",
                              wraplength=300, justify="left")
        ttk.Button(left, text="Fit view", command=self.reset_view).pack(anchor="w")
        self.info.pack(anchor="w", pady=6)

        self.edit_button = ttk.Button(left, text="Edit in main window",
                                      state="disabled", command=self.edit_selected)
        self.edit_button.pack(anchor="w")

    def build_canvas(self):
        self.canvas = tk.Canvas(self, bg="#1e1e1e", highlightthickness=0)
        self.canvas.pack(side="right", fill="both", expand=True)
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<MouseWheel>", self.on_wheel)
        self.canvas.bind("<Motion>", self.on_motion)
        self.canvas.bind("<Configure>", self.on_resize)

    # ---------- chargement ----------
    def request(self, kind):
        """Start reading the files of one kind (once)."""
        if kind in self.requested:
            return
        self.requested.add(kind)
        self.queue += [(unit, kind) for unit in all_units()]
        if not self.loading:
            self.loading = True
            self.after(10, self.load_next)

    def load_next(self):
        """Read one square, then schedule the next one (keeps the window alive)."""
        if not self.winfo_exists():
            return
        if not self.queue:
            self.loading = False
            total = sum(len(v) for v in self.objects.values())
            self.progress.config(text=f"{total} objects loaded")
            self.refresh_types()
            return

        unit, kind = self.queue.pop(0)
        try:
            objs = read_unit(unit, kind)
        except Exception as e:
            objs = []
            self.progress.config(text=f"Error in {unit} ({kind}): {e}")
        self.objects[kind] += objs
        self.counts[kind].update(o.name for o in objs)
        for o in objs:
            self.index[kind][o.name].append(o)

        if len(self.queue) % 8 == 0:
            self.progress.config(text=f"Loading... {len(self.queue)} files left")
            self.refresh_types()
        self.after(1, self.load_next)

    def on_kind_toggle(self, kind):
        if self.kind_vars[kind].get():
            self.request(kind)
        self.refresh_types()
        self.redraw()

    # ---------- liste des types ----------
    def active_kinds(self):
        return [k for k in KINDS if self.kind_vars[k].get()]

    def selected_names(self):
        return [self.type_names[i] for i in self.listbox.curselection()]

    def refresh_types(self):
        """Fill the list with the object types that match the search text."""
        selected = set(self.selected_names())
        search = self.search.get().lower()
        total = Counter()
        for kind in self.active_kinds():
            total.update(self.counts[kind])

        self.listbox.delete(0, "end")
        self.type_names = []
        for name, count in total.most_common():
            label = actor_label(name)
            if search in label.lower():
                self.listbox.insert("end", f"{label}  x{count}")
                self.type_names.append(name)
                if name in selected:
                    self.listbox.selection_set("end")

    # ---------- dessin ----------
    def to_screen(self, x, z):
        return self.ox + x * self.scale, self.oy + z * self.scale

    def fit_view(self):
        """Zoom out so that the whole map fits in the window."""
        w = max(self.canvas.winfo_width(), 100)
        h = max(self.canvas.winfo_height(), 100)
        self.scale = min(w / (10 * CELL), h / (8 * CELL)) * 0.95
        self.ox, self.oy = w / 2, h / 2    # le (0, 0) du jeu est au centre de la carte
        self.redraw()

    def on_resize(self, event):
        """Keep the whole map in view while the window is resized (unless the user moved it)."""
        if self.auto_fit:
            self.fit_view()

    def reset_view(self):
        """Back to the full map view."""
        self.auto_fit = True
        self.fit_view()

    def draw_grid(self):
        c = self.canvas
        relief = self.show_relief.get() and self.relief is not None
        line = "#9a9a9a" if relief else "#3a3a3a"
        text = "#e0e0e0" if relief else "#555555"
        left, top = self.to_screen(X_MIN, Z_MIN)
        right, bottom = self.to_screen(X_MIN + 10 * CELL, Z_MIN + 8 * CELL)
        for i in range(11):
            sx, _ = self.to_screen(X_MIN + i * CELL, 0)
            c.create_line(sx, top, sx, bottom, fill=line, tags="map")
        for j in range(9):
            _, sy = self.to_screen(0, Z_MIN + j * CELL)
            c.create_line(left, sy, right, sy, fill=line, tags="map")
        if CELL * self.scale >= 45:    # assez zoomé pour écrire les noms des carrés
            for j in range(8):
                for i in range(10):
                    cx, cy = self.to_screen(X_MIN + (i + 0.5) * CELL,
                                            Z_MIN + (j + 0.5) * CELL)
                    c.create_text(cx, cy, text=f"{COLUMNS[i]}-{j + 1}", fill=text, tags="map")

    def redraw(self):
        c = self.canvas
        c.delete("all")
        self.items = {}
        w, h = c.winfo_width(), c.winfo_height()

        if self.show_relief.get() and self.relief is not None and w > 1 and h > 1:
            data = self.relief.ppm(w, h, self.ox, self.oy, self.scale)
            self._relief_photo = tk.PhotoImage(width=w, height=h, data=data, format="PPM")
            c.create_image(0, 0, image=self._relief_photo, anchor="nw", tags="map")
        self.draw_grid()

        names = self.selected_names()
        colors = {name: COLORS[i % len(COLORS)] for i, name in enumerate(names)}
        points = [(o, colors[name])
                  for name in names
                  for kind in self.active_kinds()
                  for o in self.index[kind].get(name, ())]

        if self.marker is not None:
            mx, my = self.to_screen(*self.marker)
            c.create_oval(mx - 9, my - 9, mx + 9, my + 9, outline="#ffff00", width=2, tags="map")
            c.create_line(mx - 14, my, mx + 14, my, fill="#ffff00", tags="map")
            c.create_line(mx, my - 14, mx, my + 14, fill="#ffff00", tags="map")
        
        note = ""
        if len(points) > MAX_POINTS:
            step = len(points) // MAX_POINTS + 1
            note = f" (showing 1 point out of {step})"
            points = points[::step]

        w, h = c.winfo_width(), c.winfo_height()
        for o, color in points:
            sx, sy = self.to_screen(o.x, o.z)
            if -5 <= sx <= w + 5 and -5 <= sy <= h + 5:
                item = c.create_rectangle(sx - 2, sy - 2, sx + 2, sy + 2,
                                          fill=color, outline="", tags="map")
                self.items[item] = o

        for i, name in enumerate(names[:len(COLORS)]):    # légende (ne bouge pas)
            c.create_text(10, 10 + 16 * i, anchor="nw", fill=colors[name],
                          text=actor_label(name))
        if note:
            c.create_text(10, h - 10, anchor="sw", fill="#aaaaaa",
                          text=f"{len(points)} points{note}")

    # ----------- MAP ---------------- 

    def on_relief_toggle(self):
        """Build the relief the first time it is asked for, then redraw."""
        if self.show_relief.get() and self.relief is None:
            self.progress.config(text="Building the relief...")
            self.update_idletasks()
            try:
                self.relief = Relief()
            except Exception as e:
                self.show_relief.set(False)
                messagebox.showerror("Relief", str(e), parent=self)
                return
            self.progress.config(text="Relief ready.")
        self.redraw()

    def goto(self):
        """Center the view on the coordinates typed by the user and mark them."""
        parts = self.goto_text.get().replace(",", " ").split()
        try:
            x, z = float(parts[0]), float(parts[1])
        except (IndexError, ValueError):
            messagebox.showinfo("Map", "Type two numbers, x then z. For example: -880 1805",
                                parent=self)
            return
        self.marker = (x, z)
        self.auto_fit = False
        self.scale = max(self.scale, 0.25)
        self.ox = self.canvas.winfo_width() / 2 - x * self.scale
        self.oy = self.canvas.winfo_height() / 2 - z * self.scale
        self.redraw()

    # ---------- souris ----------
    def on_press(self, event):
        self._press = self._last = (event.x, event.y)
        self._moved = False

    def on_drag(self, event):
        dx, dy = event.x - self._last[0], event.y - self._last[1]
        self._last = (event.x, event.y)
        self.canvas.move("map", dx, dy)
        self.ox += dx
        self.oy += dy
        if abs(event.x - self._press[0]) + abs(event.y - self._press[1]) > 3:
            self._moved = True

    def on_release(self, event):
        if self._moved:
            self.redraw()    # on redessine les bords qui étaient hors de l'écran
        else:
            self.pick(event.x, event.y)

    def on_wheel(self, event):
        new_scale = min(max(self.scale * (1.25 if event.delta > 0 else 0.8), 0.01), 3.0)
        factor = new_scale / self.scale
        self.ox = event.x - (event.x - self.ox) * factor
        self.oy = event.y - (event.y - self.oy) * factor
        self.scale = new_scale
        self.redraw()

    def on_motion(self, event):
        x = (event.x - self.ox) / self.scale
        z = (event.y - self.oy) / self.scale
        col, row = int((x - X_MIN) // CELL), int((z - Z_MIN) // CELL)
        square = f"{COLUMNS[col]}-{row + 1}" if 0 <= col < 10 and 0 <= row < 8 else "outside"
        self.title(f"Map   x = {x:.0f}   z = {z:.0f}   square {square}")

    def pick(self, x, y):
        """Show the details of the point under the mouse, if any."""
        hits = [i for i in self.canvas.find_overlapping(x - 6, y - 6, x + 6, y + 6)
                if i in self.items]
        if not hits:
            return
        o = self.items[hits[-1]]

        self.selected = o
        self.edit_button.config(state="normal" if type_of(o.name) else "disabled")

        self.info.config(text=(f"{actor_label(o.name)}\n"
                               f"x = {o.x:.1f}   y = {o.y:.1f}   z = {o.z:.1f}\n"
                               f"square {o.unit} ({o.kind})\n"
                               f"HashId {o.hash_id}"))

        used = Counter(other.drop_table or "not set"
                       for k in self.active_kinds()
                       for other in self.index[k].get(o.name, ()))
        lines = "\n".join(f"  {name}: {count}" for name, count in used.most_common())
        self.info.config(text=self.info.cget("text")
                         + f"\n\nDrop table: {o.drop_table or 'not set'}"
                         + f"\nAll copies of this actor:\n{lines}")

    def edit_selected(self):
        """Show the selected object in the main window's editor."""
        o = self.selected
        if o is None:
            return
        if self.app.goto_actor(type_of(o.name), o.name):
            self.app.lift()
        else:
            messagebox.showinfo("Map", f"{o.name} cannot be found in the main window's list.",
                                parent=self)
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from botwlibs.data.game_paths import UPDATE
from botwlibs.weapons import Weapon
from botwlibs.weapon_fields import load_fields
from core.project import Project, PROJECTS_DIR
from core.generator import generate


def list_weapons():
    folder = UPDATE / "Actor" / "Pack"
    return sorted(p.stem for p in folder.glob("Weapon_*.sbactorpack"))


def parse_value(field, text):
    """Texte -> valeur du bon type, avec vérification des limites."""
    value = int(text) if field["type"] == "int" else float(text)
    if value < field["min"] or value > field["max"]:
        raise ValueError(
            f"{field['label']} must be between {field['min']} and {field['max']}."
        )
    return value


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BOTW Mod Creator")
        self.geometry("950x560")

        self.project = Project("MyMod")
        self.all_weapons = list_weapons()
        self.fields = load_fields()
        self.cache = {}      # nom de l'arme -> Weapon (valeurs d'origine seulement)
        self.current = None  # nom de l'arme affichée
        self.shown = []      # noms affichés dans la liste (même ordre)
        self.entries = {}

        self.columnconfigure(1, weight=1)
        self.build_left()
        self.build_right()
        self.build_bottom()

    # ---------- gauche : liste des armes ----------
    def build_left(self):
        left = ttk.Frame(self, padding=10)
        left.grid(row=0, column=0, sticky="ns")
        ttk.Label(left, text="Weapons (● = in the project)").pack(anchor="w")

        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *a: self.refresh_list())
        ttk.Entry(left, textvariable=self.search).pack(fill="x")

        frame = ttk.Frame(left)
        frame.pack(fill="both", expand=True, pady=5)
        self.listbox = tk.Listbox(frame, width=32, height=20, exportselection=False)
        scroll = ttk.Scrollbar(frame, command=self.listbox.yview)
        self.listbox.config(yscrollcommand=scroll.set)
        self.listbox.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.listbox.bind("<<ListboxSelect>>", self.on_select)
        self.refresh_list()

    def refresh_list(self):
        text = self.search.get().lower()
        self.listbox.delete(0, "end")
        self.shown = []
        for name in self.all_weapons:
            if text in name.lower():
                mark = "● " if self.project.find("weapon", name) else "   "
                self.listbox.insert("end", mark + name)
                self.shown.append(name)

    # ---------- droite : champs de l'arme ----------
    def build_right(self):
        right = ttk.Frame(self, padding=10)
        right.grid(row=0, column=1, sticky="nsew")

        self.title_label = ttk.Label(
            right, text="Choose a weapon on the left", font=("Segoe UI", 12, "bold")
        )
        self.title_label.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        for i, f in enumerate(self.fields, start=1):
            ttk.Label(right, text=f["label"]).grid(row=2 * i - 1, column=0, sticky="w")
            if f["type"] == "bool":
                var = tk.BooleanVar(value=False)
                ttk.Checkbutton(right, variable=var).grid(
                    row=2 * i - 1, column=1, sticky="w", padx=8
                )
            else:
                var = tk.StringVar()
                ttk.Entry(right, textvariable=var, width=12).grid(
                    row=2 * i - 1, column=1, sticky="w", padx=8
                )
            ttk.Label(
                right, text=f["description"], foreground="gray", wraplength=450
            ).grid(row=2 * i, column=0, columnspan=2, sticky="w", pady=(0, 6))
            self.entries[f["id"]] = var

        ttk.Button(
            right, text="Apply to project", command=self.apply_to_project
        ).grid(row=2 * len(self.fields) + 1, column=0, columnspan=2, sticky="w", pady=10)

    # ---------- bas : projet + génération ----------
    def build_bottom(self):
        bottom = ttk.Frame(self, padding=10)
        bottom.grid(row=1, column=0, columnspan=2, sticky="ew")

        ttk.Label(bottom, text="Mod name:").pack(side="left")
        self.mod_name = tk.StringVar(value=self.project.name)
        ttk.Entry(bottom, textvariable=self.mod_name, width=20).pack(side="left", padx=6)

        ttk.Button(bottom, text="Open project", command=self.open_project).pack(side="left", padx=3)
        ttk.Button(bottom, text="Save project", command=self.save_project).pack(side="left", padx=3)
        ttk.Button(bottom, text="Generate mod", command=self.generate_mod).pack(side="left", padx=3)

        self.status = ttk.Label(bottom, text="")
        self.status.pack(side="left", padx=10)

    # ---------- actions ----------
    def get_weapon(self, name):
        if name not in self.cache:
            self.cache[name] = Weapon(name)
        return self.cache[name]

    def on_select(self, event):
        selection = self.listbox.curselection()
        if not selection:
            return
        name = self.shown[selection[0]]
        try:
            weapon = self.get_weapon(name)
        except Exception as e:
            messagebox.showerror("Error", f"Cannot open {name}:\n{e}")
            return

        self.current = name
        self.title_label.config(text=name)
        element = self.project.find("weapon", name)
        changes = element.changes if element else {}

        for f in self.fields:
            var = self.entries[f["id"]]
            try:
                value = changes.get(f["id"], weapon.get(f["id"]))
            except Exception:
                value = None  # ce champ n'existe pas pour cette arme
                
            if f["type"] == "bool":
                var.set(bool(value))
            else:
                var.set("" if value is None else str(value))
        self.status.config(text="")

    def apply_to_project(self):
        if self.current is None:
            messagebox.showinfo("Info", "Choose a weapon first.")
            return
        weapon = self.get_weapon(self.current)

        # on lit et on vérifie tout avant de toucher au projet
        updates = []
        try:
            for f in self.fields:
                try:
                    original = weapon.get(f["id"])
                except Exception:
                    continue  # champ absent pour cette arme

                var = self.entries[f["id"]]
                if f["type"] == "bool":
                    value = var.get()
                else:
                    text = var.get().strip()
                    if text == "":
                        continue
                    value = parse_value(f, text)
                updates.append((f["id"], value, original))
        except ValueError as e:
            messagebox.showerror("Invalid value", str(e))
            return

        for field_id, value, original in updates:
            if value == original:
                self.project.remove_change("weapon", self.current, field_id)
            else:
                self.project.set_change("weapon", self.current, field_id, value)

        self.refresh_list()
        count = len(self.project.elements)
        self.status.config(text=f"{count} weapon(s) in the project")

    def save_project(self):
        self.project.name = self.mod_name.get().strip() or "MyMod"
        path = self.project.save()
        self.status.config(text=f"Project saved: {path.name}")

    def open_project(self):
        path = filedialog.askopenfilename(
            initialdir=PROJECTS_DIR, filetypes=[("Project", "*.json")]
        )
        if not path:
            return
        self.project = Project.load(path)
        self.mod_name.set(self.project.name)
        self.current = None
        self.title_label.config(text="Choose a weapon on the left")
        self.refresh_list()
        self.status.config(text=f"Opened: {self.project.name}")

    def generate_mod(self):
        self.project.name = self.mod_name.get().strip() or "MyMod"
        report = generate(self.project)
        self.project.save()

        if report.ok:
            self.status.config(text=f"Mod written: {len(report.written)} weapon(s)")
            messagebox.showinfo("Done", f"Mod written in:\n{report.mod_dir}")
        else:
            lines = "\n".join(f"{actor}: {msg}" for actor, msg in report.errors)
            self.status.config(text=f"{len(report.written)} written, {len(report.errors)} error(s)")
            messagebox.showwarning("Done with errors", lines)


if __name__ == "__main__":
    App().mainloop()
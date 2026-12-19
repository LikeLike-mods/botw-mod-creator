import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from botwlibs.data.game_paths import UPDATE
from botwlibs.actor import Actor
from botwlibs.actor_types import all_types
from botwlibs.names import item_choices, item_to_text, item_from_text, is_known_item, actor_label
from core.project import Project, PROJECTS_DIR
from core.generator import generate

TITLE_EMPTY = "Choose an item on the left"


def list_actors(definition):
    """Liste les acteurs d'un type, d'après son ou ses préfixes (ex. Weapon_)."""
    prefixes = definition["prefix"]
    if isinstance(prefixes, str):
        prefixes = [prefixes]

    folder = UPDATE / "Actor" / "Pack"
    names = set()
    for prefix in prefixes:
        names.update(p.stem for p in folder.glob(f"{prefix}*.sbactorpack"))
    return sorted(names)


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
        self.types = all_types()
        self.definition = self.types[0]          # type affiché
        self.fields = self.definition["fields"]
        self.all_actors = list_actors(self.definition)
        self.cache = {}      # (type, nom) -> Actor (valeurs d'origine seulement)
        self.current = None  # nom de l'acteur affiché
        self.shown = []      # noms affichés dans la liste (même ordre)
        self.entries = {}

        self.columnconfigure(1, weight=1)
        self.build_left()
        self.build_right()
        self.build_bottom()

    # ---------- gauche : type + liste des acteurs ----------
    def build_left(self):
        left = ttk.Frame(self, padding=10)
        left.grid(row=0, column=0, sticky="ns")

        ttk.Label(left, text="Type").pack(anchor="w")
        self.type_box = ttk.Combobox(
            left, state="readonly", values=[t["label"] for t in self.types]
        )
        self.type_box.current(0)
        self.type_box.pack(fill="x", pady=(0, 8))
        self.type_box.bind("<<ComboboxSelected>>", self.on_type_change)

        ttk.Label(left, text="Items (● = in the project)").pack(anchor="w")

        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *a: self.refresh_list())
        ttk.Entry(left, textvariable=self.search).pack(fill="x")

        frame = ttk.Frame(left)
        frame.pack(fill="both", expand=True, pady=5)
        self.listbox = tk.Listbox(frame, width=46, height=20, exportselection=False)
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
        for name in self.all_actors:
            label = actor_label(name)
            if text in label.lower():
                mark = "● " if self.project.find(self.definition["type"], name) else "   "
                self.listbox.insert("end", mark + label)
                self.shown.append(name)

    def on_type_change(self, event):
        self.definition = self.types[self.type_box.current()]
        self.fields = self.definition["fields"]
        self.all_actors = list_actors(self.definition)
        self.current = None
        self.title_label.config(text=TITLE_EMPTY)
        self.build_fields()
        self.refresh_list()

    # ---------- droite : champs de l'acteur ----------
    def build_right(self):
        right = ttk.Frame(self, padding=10)
        right.grid(row=0, column=1, sticky="nsew")

        self.title_label = ttk.Label(
            right, text=TITLE_EMPTY, font=("Segoe UI", 12, "bold")
        )
        self.title_label.pack(anchor="w", pady=(0, 10))

        self.fields_frame = ttk.Frame(right)
        self.fields_frame.pack(fill="x")

        ttk.Button(right, text="Apply to project", command=self.apply_to_project).pack(anchor="w", pady=10)

        ttk.Button(right, text="Reset this item", command=self.reset_current).pack(anchor="w")

        self.build_fields()

    def build_fields(self):
        """(Re)construit les champs d'après le type choisi, un onglet par groupe."""
        for child in self.fields_frame.winfo_children():
            child.destroy()
        self.entries = {}

        # Regrouper les champs par "group" (dans l'ordre d'apparition)
        groups = {}
        for f in self.fields:
            groups.setdefault(f.get("group", "General"), []).append(f)

        notebook = ttk.Notebook(self.fields_frame)
        notebook.pack(fill="x")

        for group_name, group_fields in groups.items():
            tab = ttk.Frame(notebook, padding=10)
            notebook.add(tab, text=group_name)

            for i, f in enumerate(group_fields):
                ttk.Label(tab, text=f["label"]).grid(
                    row=2 * i, 
                    column=0, 
                    sticky="w")

                if f["type"] == "bool":
                    var = tk.BooleanVar(value=False)
                    ttk.Checkbutton(tab, variable=var).grid(
                        row=2 * i, 
                        column=1, 
                        sticky="w", 
                        padx=8)

                elif f.get("options"):
                    var = tk.StringVar()
                    ttk.Combobox(
                        tab, textvariable=var, values=f["options"],
                        state="readonly", width=35
                    ).grid(row=2 * i, column=1, sticky="w", padx=8)
                    
                elif f.get("choices") == "items":
                    var = tk.StringVar()
                    ttk.Combobox(
                        tab, textvariable=var, values=item_choices(), width=45
                    ).grid(row=2 * i, column=1, sticky="w", padx=8)
                else:
                    var = tk.StringVar()
                    ttk.Entry(tab, textvariable=var, width=12).grid(
                        row=2 * i, column=1, sticky="w", padx=8
                    )

                ttk.Label(
                    tab, text=f["description"], foreground="gray", wraplength=450
                ).grid(row=2 * i + 1, column=0, columnspan=2, sticky="w", pady=(0, 6))
                self.entries[f["id"]] = var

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
    def get_actor(self, name):
        key = (self.definition["type"], name)
        if key not in self.cache:
            self.cache[key] = Actor(self.definition["type"], name)
        return self.cache[key]

    def on_select(self, event):
        selection = self.listbox.curselection()
        if not selection:
            return
        name = self.shown[selection[0]]
        try:
            actor = self.get_actor(name)
        except Exception as e:
            messagebox.showerror("Error", f"Cannot open {name}:\n{e}")
            return

        self.current = name
        self.title_label.config(text=actor_label(name))
        element = self.project.find(self.definition["type"], name)
        changes = element.changes if element else {}

        for f in self.fields:
            var = self.entries[f["id"]]
            try:
                value = changes.get(f["id"], actor.get(f["id"]))
            except Exception:
                value = None  # ce champ n'existe pas pour cet acteur

            if f["type"] == "bool":
                var.set(bool(value))
            elif f.get("choices") == "items" and value is not None:
                var.set(item_to_text(value))
            else:
                var.set("" if value is None else str(value))

        self.status.config(text="")

    def apply_to_project(self):
        if self.current is None:
            messagebox.showinfo("Info", "Choose an item first.")
            return
        actor = self.get_actor(self.current)
        type_name = self.definition["type"]

        # on lit et on vérifie tout avant de toucher au projet
        updates = []
        try:
            for f in self.fields:
                try:
                    original = actor.get(f["id"])
                except Exception:
                    continue  # champ absent pour cet acteur

                var = self.entries[f["id"]]
                if f["type"] == "bool":
                    value = var.get()
                else:
                    text = var.get().strip()

                    if text == "":
                        continue

                    if f.get("options"):
                        value = text
                        if value not in f["options"]:
                            raise ValueError(f"Invalid value for {f['label']}: {value}")
                        
                    elif f.get("choices") == "items":
                        value = item_from_text(text)

                        if not is_known_item(value):
                            raise ValueError(f"Unknown item: {value}")
                        
                    elif f["type"] in ("str32", "str64"):
                        value = text
                    else:
                        value = parse_value(f, text)

                updates.append((f["id"], value, original))
        except ValueError as e:
            messagebox.showerror("Invalid value", str(e))
            return

        for field_id, value, original in updates:
            if value == original:
                self.project.remove_change(type_name, self.current, field_id)
            else:
                self.project.set_change(type_name, self.current, field_id, value)

        self.refresh_list()
        count = len(self.project.elements)
        self.status.config(text=f"{count} item(s) in the project")

    def reset_current(self):
        """Annule toutes les modifications de l'acteur affiché."""
        if self.current is None:
            return
        type_name = self.definition["type"]
        for f in self.fields:
            self.project.remove_change(type_name, self.current, f["id"])

        self.refresh_list()
        if self.current in self.shown:
            self.listbox.selection_set(self.shown.index(self.current))
            self.on_select(None)   # recharge les valeurs d'origine
        self.status.config(text=f"{len(self.project.elements)} item(s) in the project")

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
        self.title_label.config(text=TITLE_EMPTY)
        self.refresh_list()
        self.status.config(text=f"Opened: {self.project.name}")

    def generate_mod(self):
        self.project.name = self.mod_name.get().strip() or "MyMod"
        report = generate(self.project)
        self.project.save()

        if report.ok:
            self.status.config(text=f"Mod written: {len(report.written)} item(s)")
            messagebox.showinfo("Done", f"Mod written in:\n{report.mod_dir}")
        else:
            lines = "\n".join(f"{actor}: {msg}" for actor, msg in report.errors)
            self.status.config(text=f"{len(report.written)} written, {len(report.errors)} error(s)")
            messagebox.showwarning("Done with errors", lines)
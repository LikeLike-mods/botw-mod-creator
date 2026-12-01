import tkinter as tk
from tkinter import ttk, messagebox

from botwlibs.paths import UPDATE
from botwlibs.modbuilder import create_mod_folder
from botwlibs.weapons import Weapon
from botwlibs.weapon_fields import load_fields


def list_weapons():
    folder = UPDATE / "Actor" / "Pack"
    return sorted(p.stem for p in folder.glob("Weapon_*.sbactorpack"))


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BOTW Mod Creator")
        self.geometry("900x520")

        self.all_weapons = list_weapons()
        self.fields = load_fields()
        self.modified = set()
        self.weapons = {}
        self.entries = {}

        self.build_left()
        self.build_right()
        self.build_bottom()


    def build_left(self):
        left = ttk.Frame(self, padding=10)
        left.grid(row=0, column=0, sticky="ns")
        ttk.Label(left, text="Weapons").pack(anchor="w")

        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *args: self.filter())
        ttk.Entry(left, textvariable=self.search).pack(fill="x")

        frame = ttk.Frame(left)
        frame.pack(fill="both", expand=True, pady=5)

        self.listbox = tk.Listbox(frame, 
                                  width=30, 
                                  height=20, 
                                  exportselection=False)
        
        scroll = ttk.Scrollbar(frame, command=self.listbox.yview)

        self.listbox.config(yscrollcommand=scroll.set)

        self.listbox.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.listbox.bind("<<ListboxSelect>>", self.on_select)
        self.filter()

    def filter(self):
        text = self.search.get().lower()
        self.listbox.delete(0, "end")

        for name in self.all_weapons:
            if text in name.lower():
                self.listbox.insert("end", name)

    # --- right : wepons ---
    def build_right(self):

        self.columnconfigure(1, weight= 1)
        
        right = ttk.Frame(self, padding= 10)
        right.grid(row= 0, column= 1, sticky="nsew")

        

        for i, f in enumerate(self.fields, start=1):
            ttk.Label(right, text=f["label"]).grid(row=2 * i - 1, column=0, sticky="w")

            if f["type"] == "bool":
                var = tk.BooleanVar(value=False)
                ttk.Checkbutton(right, variable=var, width=10).grid(
                    row=2*i-1,
                    column=1,
                    sticky="w",
                    padx=8
                )
            else:
                var = tk.StringVar()
                ttk.Entry(right, textvariable = var, width = 12).grid(
                    row=2*i-1, 
                    column=1, 
                    sticky="w", 
                    padx=8
                )

            ttk.Label(right, text=f["description"], foreground="gray", wraplength=450
                ).grid(row = 2 * i, 
                    column = 0, 
                    columnspan = 2, 
                    sticky ="w", 
                    pady=(0, 6)
                )

            self.entries[f["id"]] = var

    # --- Bootom: name of mod + button ---
    def build_bottom(self):
        bottom = ttk.Frame(self, padding=10)

        bottom.grid(row=1, 
                    column=0, 
                    columnspan=2, 
                    sticky="ew")

        ttk.Label(bottom, text="Name of the mod:").pack(side="left")

        self.mod_name = tk.StringVar(value="MyMod")

        ttk.Entry(bottom, textvariable=self.mod_name, width=24).pack(side="left", padx=6)

        ttk.Button(bottom, text="Genereted the mod", command=self.generate).pack(
            side="left", padx=6
        )
        ttk.Button(bottom, 
                   text="Add to mod", 
                   command=self.add_to_mod).pack(side="left", padx=6)
        self.status = ttk.Label(bottom, text="")
        self.status.pack(side="left", padx=10)


    def get_weapon(self, name):

        if name not in self.weapons:
            self.weapons[name] = Weapon(name)

        return self.weapons[name]





    # --- actions ---
    def on_select(self, event):
        selection = self.listbox.curselection()

        if not selection:
            return
        
        name = self.listbox.get(selection[0])

        try:
            self.weapon = self.get_weapon(name)
            
        except Exception as e:
            messagebox.showerror("Error", f"Impossiblity to open {name} :\n{e}")
            return

        self.title_label.config(text=name)

        for f in self.fields:
            var = self.entries[f["id"]]
            try:
                value = self.weapon.get(f["id"])
            except Exception:
                value = None  #don't exist

            if f["type"] == "bool":
                var.set(bool(value))
            else:
                var.set("" if value is None else str(value))

        self.status.config(text="")


    def apply_fields(self):
        changed = False
        for f in self.fields:
            var = self.entries[f["id"]]
            try:
                current = self.weapon.get(f["id"])
            except Exception:
                continue  #weapon don't exist

            if f["type"] == "bool":
                if var.get() != current:
                    self.weapon.set(f["id"], var.get())
                    changed = True
                continue

            text = var.get().strip()
            if text == "" or text == str(current):
                continue
            value = int(text) if f["type"] == "int" else float(text)
            self.weapon.set(f["id"], value)
            changed = True
        return changed

    def add_to_mod(self):
        if self.weapon is None:
            messagebox.showinfo("Info", "Choose a weapon")
            return
        try:
            if self.apply_fields():
                self.modified.add(self.weapon.name)
        except ValueError as e:
            messagebox.showerror("Invalid value", str(e))
            return
        names = ", ".join(sorted(self.modified))
        self.status.config(text=f"In the mod ({len(self.modified)}): {names}")

    def generate(self):
        if not self.modified:
            messagebox.showinfo("Info", "No weapon in the mod yet. Use 'Add to mod' first.")
            return

        name = self.mod_name.get().strip() or "MyMod"
        mod_dir = create_mod_folder(name, "Mod created with BOTW Mod Creator")
        for weapon_name in sorted(self.modified):
            self.weapons[weapon_name].save(mod_dir)

        self.status.config(text=f"Written: {len(self.modified)} weapon(s) in {mod_dir}")

if __name__ == "__main__":
    App().mainloop()
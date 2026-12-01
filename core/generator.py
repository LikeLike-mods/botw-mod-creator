from botwlibs.modbuilder import create_mod_folder
from botwlibs.weapons import Weapon


def _build_weapon(element, mod_dir):
    """Applique les changements d'une arme et écrit son pack dans le mod."""
    weapon = Weapon(element.actor)
    for field_id, value in element.changes.items():
        weapon.set(field_id, value)   # la validation min/max se fait ici
    return weapon.save(mod_dir)


# Un constructeur par type d'élément : on en ajoutera d'autres plus tard
BUILDERS = {
    "weapon": _build_weapon,
}


class BuildReport:
    """Le résultat d'une génération : ce qui a marché, ce qui a échoué."""

    def __init__(self):
        self.mod_dir = None
        self.written = []   # chemins des packs écrits
        self.errors = []    # liste de (acteur, message)

    @property
    def ok(self):
        return not self.errors


def generate(project, description=""):
    report = BuildReport()

    if not project.elements:
        report.errors.append(("-", "Le projet est vide."))
        return report

    report.mod_dir = create_mod_folder(
        project.name, description or "Mod created with BOTW Mod Creator"
    )

    for element in project.elements:
        builder = BUILDERS.get(element.type)
        if builder is None:
            report.errors.append((element.actor, f"Type inconnu : {element.type}"))
            continue
        try:
            report.written.append(builder(element, report.mod_dir))
        except KeyError as e:
            report.errors.append((element.actor, f"Champ inconnu : {e}"))
        except Exception as e:
            report.errors.append((element.actor, str(e)))

    return report
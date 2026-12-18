from botwlibs.modbuilder import create_mod_folder
from botwlibs.  actor import Actor


def _build_element(element, mod_dir):
    """Applique les changements d'une arme et écrit son pack dans le mod."""
    actor = Actor(element.type, element.actor)
    for field_id, value in element.changes.items():
        actor.set(field_id, value)   # la validation min/max se fait ici
    return actor.save(mod_dir)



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
        try:
            report.written.append(_build_element(element, report.mod_dir))
        except KeyError as e:
            report.errors.append((element.actor, f"Champ inconnu : {e}"))
        except Exception as e:
            report.errors.append((element.actor, str(e)))

    return report
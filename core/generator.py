from botwlibs.modbuilder import create_mod_folder
from botwlibs.actor import Actor
from botwlibs.actorinfo import write_actorinfo


def _build_element(element, mod_dir):
    actor = Actor(element.type, element.actor)

    for field_id, value in element.changes.items():
        actor.set(field_id, value)

    return actor.save(mod_dir), actor.info_changes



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

    info_changes = {}
    for element in project.elements:
        try:
            path, changes = _build_element(element, report.mod_dir)
            report.written.append(path)
            if changes:
                info_changes[element.actor] = changes
        except KeyError as e:
            report.errors.append((element.actor, f"Champ inconnu : {e}"))
        except Exception as e:
            report.errors.append((element.actor, str(e)))

    if info_changes:
        try:
            write_actorinfo(report.mod_dir, info_changes)
        except Exception as e:
            report.errors.append(("ActorInfo", str(e)))

    return report
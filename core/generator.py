# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""Turning a project into a mod: one modified pack per actor, plus ActorInfo."""

from botwlibs.modbuilder import create_mod_folder
from botwlibs.actor import Actor
from botwlibs.actorinfo import write_actorinfo


def _build_element(element, mod_dir):
    """Apply the changes of one element and write its pack into the mod.

    Returns:
        A tuple ``(path of the pack written, ActorInfo changes of this actor)``.
    """
    actor = Actor(element.type, element.actor)

    for field_id, value in element.changes.items():
        actor.set(field_id, value)

    return actor.save(mod_dir), actor.info_changes



class BuildReport:
    """The result of a generation: what worked and what failed.

    Attributes:
        mod_dir: Folder of the mod that was created.
        written: Paths of the packs that were written.
        errors: List of ``(actor, message)`` for everything that failed.
    """

    def __init__(self):
        """Create an empty report."""

        self.mod_dir = None
        self.written = []   # chemins des packs écrits
        self.errors = []    # liste de (acteur, message)

    @property
    def ok(self):
        """``True`` if the generation finished without any error."""
        return not self.errors


def generate(project, description=""):
    """Generate the mod of a project.

    An actor that fails does not stop the others: its error is added to the
    report. ActorInfo is written last, once, with the changes of every actor.

    Args:
        project: The ``Project`` to turn into a mod.
        description: Text shown in Cemu's graphic pack list.

    Returns:
        A ``BuildReport``.
    """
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
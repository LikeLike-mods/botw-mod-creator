from core.project import Project
from core.generator import generate


project = Project.load("projects/MonMod.json")
report = generate(project)

print("Dossier du mod :", report.mod_dir)
print("Packs écrits :", len(report.written))
for path in report.written:
    print("  +", path.name)
for actor, message in report.errors:
    print("  ERREUR", actor, ":", message)
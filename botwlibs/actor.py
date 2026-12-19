import string

import oead

from .actorinfo import info_key
from .actorpack import ActorPack
from .actor_types import load_type

_TYPES = {
    "int": oead.S32, 
    "float": oead.F32, 
    "bool": bool,
    "str32" : oead.FixedSafeString32,
    "str64": oead.FixedSafeString64
    }

MAIN = "main"   # nom interne du fichier principal (params_file)


def _unwrap(value):
    return getattr(value, "v", value)


class Actor:
    def __init__(self, type_name, name):
        self.type_name = type_name
        self.name = name

        self.definition = load_type(type_name)
        self._fields = {f["id"]: f for f in self.definition["fields"]}

        self.pack = ActorPack(name)

        # L'ActorLink dit quel fichier utiliser pour chaque rôle
        link = self.pack.get_params(f"Actor/ActorLink/{name}.bxml")
        self._link = link.objects["LinkTarget"]
        self.gparam = str(self._link.params["GParamUser"])

        # Les modèles de chemins : le fichier principal + les fichiers extra
        self._templates = {MAIN: self.definition["params_file"]}
        self._templates.update(self.definition.get("files", {}))

        self._loaded = {}      # clé de fichier -> paramètres lus (à la demande)
        self._dirty = set()    # fichiers réellement modifiés
        self.info_changes = {}

    # ---------- gestion des fichiers ----------
    def _path(self, key):
        """Construit le chemin d'un fichier en remplaçant les {...}."""
        template = self._templates[key]
        values = {}
        for _, field_name, _, _ in string.Formatter().parse(template):
            if not field_name:
                continue
            if field_name == "name":
                values[field_name] = self.name
            elif field_name == "gparam":
                values[field_name] = self.gparam
            else:
                values[field_name] = str(self._link.params[field_name])
        return template.format(**values)

    def _params(self, key):
        """Lit un fichier de paramètres une seule fois, quand on en a besoin."""
        if key not in self._loaded:
            self._loaded[key] = self.pack.get_params(self._path(key))
        return self._loaded[key]

    def _file_key(self, field):
        return field.get("file", MAIN)


    def _object(self, params, field):
        """
        Trouve la section d'un champ, en descendant dans les sous-listes si besoin.
        """
        node = params
        if field.get("list"):
            for name in field["list"].split("/"):
                node = node.lists[name]
        return node.objects[field["section"]]

    # ---------- lecture / écriture des champs ----------
    def get(self, field_id):
        f = self._fields[field_id]
        params = self._params(self._file_key(f))
        raw = self._object(params, f).params[f["param"]]

        if f["type"] in ("str32","str64"):
            return str(raw)
        value = _unwrap(raw)
        if f["type"] == "int":
            return int(value)
        if f["type"] == "float":
            return float(value)
        return bool(value)

    def set(self, field_id, value):
        f = self._fields[field_id]
        if f["type"] in ("int", "float"):
            if value < f["min"] or value > f["max"]:
                raise ValueError(f"{f['label']} must be between {f['min']} and {f['max']}.")
            value = int(value) if f["type"] == "int" else float(value)

        key = self._file_key(f)
        params = self._params(key)
        new_value = oead.aamp.Parameter(_TYPES[f["type"]](value))
        
        self._object(params, f).params[f["param"]] = new_value
        self._dirty.add(key)

        if key == MAIN and f.get("info", True):
            self.info_changes[info_key(f)] = value

    def describe(self):
        lines = []
        for fid, f in self._fields.items():
            try:
                lines.append(f"{f['label']} : {self.get(fid)}  ({f['description']})")
            except Exception:
                lines.append(f"{f['label']} : (indisponible pour cet acteur)")
        return "\n".join(lines)

    def save(self, mod_dir):
        # On ne réécrit dans le pack que les fichiers vraiment modifiés
        for key in self._dirty:
            self.pack.set_params(self._path(key), self._loaded[key])
        return self.pack.save(mod_dir)
import oead

from .actorpack import ActorPack
from .actor_types import load_type

_TYPES = {
    "int": oead.S32,
    "float": oead.F32,
    "bool": bool
}

def _unwrap(value):
    return getattr(value, "v", value)

class Actor:
    def __init__(self, type_name, name):
        self.type_name = type_name
        self.name = name

        self.definition = load_type(type_name)
        self._fields = {f["id"]: f for f in self.definition["fields"]}

        self.pack = ActorPack(name)


        # L'ActorLink dit quel fichier de paramètres généraux utiliser
        link = self.pack.get_params(f"Actor/ActorLink/{name}.bxml")
        self.gparam = str(link.objects["LinkTarget"].params["GParamUser"])

        self._path = self.definition["params_file"].format(name=name, gparam=self.gparam)
        self._params = self.pack.get_params(self._path)

    def get(self, field_id):
        f = self._fields[field_id]
        value = _unwrap(self._params.objects[f["section"]].params[f["param"]])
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

        self._params.objects[f["section"]].params[f["param"]] = _TYPES[f["type"]](value)

    def describe(self):
        return "\n".join(
            f"{f['label']} : {self.get(fid)}  ({f['description']})"
            for fid, f in self._fields.items()
        )

    def save(self, mod_dir):
        self.pack.set_params(self._path, self._params)
        return self.pack.save(mod_dir)


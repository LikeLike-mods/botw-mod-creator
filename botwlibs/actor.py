# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""The generic ``Actor`` class: reads and edits the values of any actor.

What can be edited is not written in the code but in the JSON file of the
actor's type (``botwlibs/data/types/<type>.json``). Each editable value
is a *field*, an object with these keys:

    id           Unique name used in projects (e.g. ``"attack"``).
    section      Name of the AAMP object holding the value (e.g. ``"Attack"``).
    param        Name of the parameter inside that object (e.g. ``"Power"``).
    type         ``"int"``, ``"float"``, ``"bool"``, ``"str32"`` or ``"str64"``.
    min, max     Allowed range (numbers only).
    label        Name shown in the interface.
    description  Help text shown under the field.
    group        Tab of the interface (default ``"General"``).
    file         Optional. Key of an extra file declared in the type's
                 ``"files"`` (e.g. ``"damage"``, ``"drop"``). Without it,
                 the field is in the main parameter file.
    list         Optional. Sub-list of the file to look into,
                 e.g. ``"damage_param"``.
    options      Optional. Fixed list of allowed values (drop-down).
    choices      Optional. ``"items"`` gives a drop-down of game items.
    info         Optional. ``false`` to not copy the value into ActorInfo.
    info_key     Optional. ActorInfo key, if it differs from the default.

File paths in a type definition may contain placeholders: ``{name}`` (the
actor name), ``{gparam}`` (the general parameter file chosen by the
actor's ActorLink) or any other key of the ActorLink's ``LinkTarget``
(e.g. ``{DamageParamUser}``).
"""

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
    """Return the plain value of an oead number (``S32``, ``F32``...), or the
    value itself if it is already a plain one.
    """
    return getattr(value, "v", value)


class Actor:
    """One actor of the game (a weapon, an enemy, an armor...) that can be edited.

    Typical use::

        actor = Actor("weapon", "Weapon_Sword_001")
        actor.get("attack")        # read a value
        actor.set("attack", 50)    # change it
        actor.save(mod_dir)        # write the modified pack into the mod

    Values changed with ``set`` that are also shown in the game's menus are
    collected in ``info_changes``, so that ``ActorInfo`` can be updated too.
    """
    def __init__(self, type_name, name):
        """Open an actor.

        Args:
            type_name: Type of the actor, e.g. ``"weapon"`` or ``"enemy"``.
            name: Actor name, e.g. ``"Enemy_Bokoblin_Junior"``.

        Raises:
            ValueError: If the type is unknown.
            FileNotFoundError: If the actor pack does not exist.
        """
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
        """Build the path of one of the actor's parameter files inside its pack.

        The placeholders of the type's path template (``{name}``, ``{gparam}``,
        ``{DamageParamUser}``...) are replaced using the actor's name and its
        ActorLink.

        Args:
            key: ``MAIN`` for the main file, or a key of the type's ``"files"``.
        """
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
        """Return the parameters of a file, reading it only the first time.

        Args:
            key: ``MAIN`` for the main file, or a key of the type's ``"files"``."""
        if key not in self._loaded:
            self._loaded[key] = self.pack.get_params(self._path(key))
        return self._loaded[key]

    def _file_key(self, field):
        """Return which file a field lives in (``MAIN`` unless the field has ``file``)."""
        return field.get("file", MAIN)


    def _object(self, params, field):
        """
        Find the AAMP object (section) that holds a field.

        Goes down into the field's ``list`` (sub-lists separated by ``/``) first,
        if it has one.
        """
        node = params
        if field.get("list"):
            for name in field["list"].split("/"):
                node = node.lists[name]
        return node.objects[field["section"]]

    # ---------- lecture / écriture des champs ----------
    def field(self, field_id):
        """Return a field definition.

        Besides the fields of the JSON file, ``drop:<table>:<NN>:item`` and
        ``drop:<table>:<NN>:chance`` stand for any line of a drop table.

        Raises:
            KeyError: If the field does not exist.
        """
        if not field_id.startswith("drop:"):
            return self._fields[field_id]
        _, table, number, kind = field_id.split(":")
        common = {"id": field_id, "file": "drop", "section": table,
                  "label": f"{table}: {kind} {int(number)}"}
        if kind == "item":
            return {**common, "type": "str64", "param": f"ItemName{number}", "choices": "items"}
        return {**common, "type": "float", "param": f"ItemProbability{number}",
                "min": 0, "max": 100}

    def get(self, field_id):
        """Read the current value of a field in the game's data.

        Args:
            field_id: The ``id`` of the field, e.g. ``"attack"``.

        Returns:
            An ``int``, ``float``, ``bool`` or ``str`` depending on the field type.

        Raises:
            KeyError: If the field or its section does not exist for this actor.
        """
        f = self.field(field_id)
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
        """Change the value of a field.

        The value is checked against the field's ``min`` and ``max``. Nothing is
        written to disk until ``save`` is called. If the field is in the main file,
        the new value is also remembered in ``info_changes`` for ActorInfo.

        Args:
            field_id: The ``id`` of the field.
            value: The new value.

        Raises:
            ValueError: If the value is outside the allowed range.
        """
        f = self.field(field_id)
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


    def models(self):
        """Return the 3D models of the actor, from its ``ModelList``.

        Returns:
            A list of ``(file, model)``: ``file`` is the name of a file of the
            game's ``Model`` folder (without ``.sbfres``) and ``model`` the
            name of a model inside that file. The first one is the main one.
        """
        user = str(self._link.params["ModelUser"])
        params = self.pack.get_params(f"Actor/ModelList/{user}.bmodellist")
        result = []
        for data in params.lists["ModelData"].lists.values():
            folder = str(data.objects["Base"].params["Folder"])
            for unit in data.lists["Unit"].objects.values():
                result.append((folder, str(unit.params["UnitName"])))
        return result


    def describe(self):
        """Return a text listing every field with its current value.

        Fields that do not exist for this actor are reported as unavailable.
        Handy to check an actor from the command line.
        """
        lines = []
        for fid, f in self._fields.items():
            try:
                lines.append(f"{f['label']} : {self.get(fid)}  ({f['description']})")
            except Exception:
                lines.append(f"{f['label']} : (indisponible pour cet acteur)")
        return "\n".join(lines)

    def save(self, mod_dir):
        """Write the modified actor pack into the mod folder.

        Only the files that were really changed are put back in the pack.

        Args:
            mod_dir: Folder of the mod being generated.

        Returns:
            The path of the pack that was written.
        """
        for key in self._dirty:
            self.pack.set_params(self._path(key), self._loaded[key])
        return self.pack.save(mod_dir)
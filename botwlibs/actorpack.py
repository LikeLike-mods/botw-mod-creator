# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""Reading and writing actor packs (``.sbactorpack`` files).

An actor pack is a Yaz0-compressed SARC archive. It contains the
parameter files (AAMP format) of one actor: stats, drops, damage, links...
"""


from pathlib import Path
import oead

from .paths import find_file
from .data.game_paths import OUTPUT


class ActorPack:
    """
    One actor pack from the game, opened so that it can be edited.
    
    Parameter files are read with ``get_params``, replaced with ``set_params``
    (in memory only), and everything is written to a mod folder with ``save``.
    """
    def __init__(self, name):
        """Open the pack of an actor.

        Args:
            name: Actor name, e.g. ``"Weapon_Sword_001"``.

        Raises:
            FileNotFoundError: If the pack is not in the update or the base game.
        """        

        self.name = name

        path = find_file(f"Actor/Pack/{name}.sbactorpack")
        if path is None:
            raise FileNotFoundError(f"Pack introuvable : {name}")

        self.archive = oead.Sarc(oead.yaz0.decompress(path.read_bytes()))
        self.writer = oead.SarcWriter.from_sarc(self.archive)


    def get_params(self, internal_path : Path):
        """Read a parameter file (AAMP) stored inside the pack.

        Args:
            internal_path: Path inside the archive,
                e.g. ``"Actor/GeneralParamList/Weapon_Sword_001.bgparamlist"``.

        Returns:
            An ``oead.aamp.ParameterIO`` that can be read and modified.
        """
        data = bytes(self.archive.get_file(internal_path).data)
        return oead.aamp.ParameterIO.from_binary(data)

    def set_params(self, internal_path : Path, params):
        """Replace a parameter file inside the pack.

        The change only lives in memory until ``save`` is called.

        Args:
            internal_path: Path inside the archive.
            params: The ``oead.aamp.ParameterIO`` to store there.
        """
        self.writer.files[str(internal_path)] = params.to_binary()

    def save(self, mod_dir):
        """Write the pack to ``<mod_dir>/content/Actor/Pack/<name>.sbactorpack``.

        Args:
            mod_dir: Folder of the mod being generated.

        Returns:
            The path of the file that was written.
        """
        
        dest = Path(mod_dir) / "content" / "Actor" / "Pack"
        dest.mkdir(parents=True, exist_ok= True)
        
        alignment, data = self.writer.write()
        out = dest / f"{self.name}.sbactorpack"
        out.write_bytes(oead.yaz0.compress(data, alignment))
        return out
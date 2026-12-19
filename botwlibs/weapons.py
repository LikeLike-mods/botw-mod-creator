# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""Shortcut class for weapons."""


from .actor import Actor


class Weapon(Actor):
    """An ``Actor`` of type ``"weapon"`` (swords, bows, shields...).

    The fields come from ``botwlibs/data/types/weapon.json``.
    """
    def __init__(self, name):
        """Open a weapon.
        
        Args:
            name: Actor name, e.g. ``"Weapon_Sword_001"``.
        """
        super().__init__("weapon", name)
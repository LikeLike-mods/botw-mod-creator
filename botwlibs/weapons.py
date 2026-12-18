from .actor import Actor


class Weapon(Actor):
    def __init__(self, name):
        super().__init__("weapon", name)
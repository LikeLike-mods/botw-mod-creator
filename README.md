# botw-mod-creator

A simple graphical tool to modify items and enemies in *The Legend of Zelda:
Breath of the Wild* (Wii U / Cemu) **without editing game files by hand**.

Pick an item, change a few values, generate a mod, play.

**Ver 0.2.3**

## What you can edit

| Type | Examples of editable values |
|---|---|
| Weapons (swords, bows, shields...) | Damage, durability, guard power, prices, throw range |
| Enemies | Health, speed, attack power, guard chance, damage taken, every line of every drop table |
| Armors | Defence, effect and effect level, armor set, prices |
| Food and ingredients | Health restored, effect, effect level and duration, prices |

Damage, defence and health restored also update the values shown in the
inventory menus.

## What you can explore

- **3D preview**: the model of an item is shown next to its values (drag to rotate,
  mouse wheel to zoom). It is grey: textures are not read yet.
- **Understand**: the files of an actor as a tree, where each value comes from, and its
  drop tables.
- **Map**: every object of the game's map seen from above, with terrain relief,
  coordinates and *Go to*. Click a point to see its details and drop table, or edit its actor.

## Requirements

- Python 3.10 or newer (from source only)
- `pip install PySide6 oead numpy moderngl` (from source only)
- A GPU that supports OpenGL 3.3 for the 3D preview (without it, the tool shows no preview)
- Your **own** dump of Breath of the Wild (Wii U) with the game and the update.
  **This tool does not include any game files.**
- Cemu

## Setup

On the first launch, a window asks for the folders:

- **Game**: the `content` folder of the base game
- **Update**: the `content` folder of the update
- **DLC**: the `content\0010` folder of the DLC (optional)
- **Output**: the folder where your mods will be created (it must be different from the others)

They are saved in `config.json`. You can change them later with **Game folders**.

## Usage

**Windows (easiest):** download the zip from the
[Releases page](https://github.com/LikeLike-mods/botw-mod-creator/releases),
unzip it and run `BOTWModCreator.exe`. Keep the `_internal` folder next to it.

**From source:**

```
python main.py
```

Then:

1. Create or open a project on the welcome screen.
2. Click **Add**, then **Modify existing object**. Choose a type, then an object: its values
   open in a tab (drops have their own sub-tab).
3. Each modified object gets a card with its 3D model. Double-click a card to edit it again.
4. Check everything with **Show changes**, cancel an item's changes with **Reset**,
   and save with **Ctrl+S**.
5. Click **Generate mod**.
6. Enable the mod as a graphic pack in Cemu, and restart the game.

## Known limitations

- **Texts are not modified.** Names and descriptions are stored in the game's language
  files, which this tool does not edit yet.
- **Other mods:** the generated mod contains a full `ActorInfo.product.sbyml`. If another
  mod changes the same file, only one of them will apply. Compatibility with BCML has not
  been tested.
- **Wii U / Cemu only.** The Switch version is not supported.
- Some descriptions are marked "to test in game": their effect has not been confirmed.
- It only **modifies** existing items. Creating new items is not supported yet.
- Drop lines cannot be added or removed.
- **The map is read-only.**
- **The 3D preview is simple:** no textures, and the skeleton is ignored.

## Documentation

[`docs/FORMATS.md`](docs/FORMATS.md) explains how the game files are organised (actors,
3D models, map), what was checked on a real dump and what is only a guess.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE.md).

This project is not affiliated with or endorsed by Nintendo. *The Legend of Zelda* and
*Breath of the Wild* are trademarks of Nintendo. This tool does not contain any game files:
you need your own copy of the game.

Copyright (C) 2026 LikeLike-mods

## Credits

- `botwlibs/data/botw_names.json`: actor and item names, from
  [MrCheeze/botw-tools](https://github.com/MrCheeze/botw-tools).
  Names and texts are © Nintendo.
- [oead](https://github.com/zeldamods/oead) (GPLv2+): reading and writing game files.
- [PySide6](https://doc.qt.io/qtforpython-6/) (LGPL): the interface.
- [numpy](https://numpy.org) and [moderngl](https://github.com/moderngl/moderngl): the 3D preview.
- Thanks to the BOTW modding community for the explanations on how the game works.

## About this project

I built this tool with the help of an AI assistant (Claude). I chose what it does,
tested its main features in the game (Cemu), and I maintain it.
Features marked "to test in game" are not confirmed yet.

If you prefer not to use AI-assisted projects, that's completely fine, no hard feelings.
If you find a bug, please open an issue and I'll look into it.

# Enjoy!

# botw-mod-creator

# BETA HERE ! DO NOT TRY TO LUNCH IT !

A simple graphical tool to modify items and enemies in *The Legend of the Zelda:
Breath of the Wild* (Wii U / Cemu) **without editing game files by hand**.

Pick an item, change a few values, generate a mod, play.

**Ver 0.0.26**

## What you can edit

| Type | Examples of editable values |
|---|---|
| Weapons (swords, bows, shields...) | Damage, durability, guard power, prices, throw range |
| Enemies | Health, speed, attack power, guard chance, damage taken, drops |
| Armors | Defence, effect and effect level, armor set, prices |
| Food and ingredients | Health restored, effect, effect level and duration, prices |

Damage, defence and health restored also update the values shown in the
inventory menus.


## What you can explore
 
- **3D preview**: the model of the selected item is shown next to its values (drag to
  rotate, mouse wheel to zoom). It is grey: textures are not read yet.
- **Map**: *Open map* shows every object of the game's map seen from above. Search an object
  type (for example `Hinox`, `Korok`), click a point to see its details, and use *Edit in
  main window* to jump to the item's values.
- **Changes**: *Show changes* lists everything your project changes, with the original
  value and the new one. In the editor, the original value is shown next to each field and
  the modified fields are orange.

## Requirements

- Python 3.10 or newer
- `pip install oead numpy moderngl`
- A GPU that supports OpenGL 3.3 for the 3D preview (without it, the tool still works but
  shows no preview)
- Your **own** dump of Breath of the Wild (Wii U) with the game and the update.
  **This tool does not include any game files.**
- Cemu


## Setup

on the first launch, a window asks for three folders:

- **Game**: the `content` folder of the base game
- **Update**: the `content` folder of the update
- **Dlc**: the `content\0010` folder of the dlc (optionel)
- **Output**: the folder where your mods will be created (it must be different from the two others)

They are saved in `config.json` You can change them later with the **Folders** button.


## Usage

```
python main.py
```

1. Choose a **type** (Weapons, Enemies, Armors, Food).
2. Select an item in the list (use the search box, or tick *Modified only*).
3. Change the values in the tabs, then click **Apply to project**.
4. Click **Show changes** to check everything before generating.
5. Enter a **mod name** and click **Generate mod**.
6. Enable the generated mod as a graphic pack in Cemu, and restart the game.
 
You can also **Save project** and **Open project** to come back to your changes later.
"Reset this item" cancels all changes made to the selected item. The tool warns you
before closing with unsaved changes.

## Known limitations

- **Texts are not modified.** Names and descriptions are stored in the game's language
  files, which this tool does not edit yet.
- **Other mods:** the generated mod contains a full `ActorInfo.product.sbyml`. If another
  mod changes the same file, only one of them will apply. Tools such as BCML exist to merge
  mods; compatibility with them has not been tested.
- **Wii U / Cemu only.** The Switch version is not supported.
- Some descriptions in the tool are marked "to test in game": the effect of those values
  has not been confirmed.
- It only **modifies** existing items. Creating new items is not supported yet.
- **The map is read-only.** You can look at it, not change it yet.
- **The 3D preview is simple:** no textures, and the skeleton is ignored, so some animated
  characters may look odd.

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
- [numpy](https://numpy.org) and [moderngl](https://github.com/moderngl/moderngl): the 3D preview.
- Thanks to the BOTW modding community for the explanations on how the game works.

## About this project

I built this tool with the help of an AI assistant (Claude). I chose what it does,
tested its main features in the game (Cemu), and I maintain it.
Features marked "to test in game" are not confirmed yet.

If you prefer not to use AI-assisted projects, that's completely fine, no hard feelings
If you find a bug, please open an issue and I'll look into it


# Enjoy!



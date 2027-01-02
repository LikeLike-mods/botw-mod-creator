## 0.2.3 Uptate tool for a .exe file
- Update `README.md`
- Update `version.py`
- Update `game_paths.py`
- Update `project.py`
- Add `app_dir.py` 

## 0.2.2 Explanations in "Understand" and Qt folders window
- Update `README.md`
- Update `version.py`
- Add `explanations.json`: what each file of an actor is and what it changes in game
- Update `understand.py`: explanation panel, click a line to learn what it is
- Update `main.py`: the Qt folders window opens on first launch
- Update `folders.py`

## 0.2.1 New cards and "Modify existing object" tab
- Update `README.md`
- Update `version.py`
- Update `workspace.py`
- Update `editor.py`: show the type of the object
- Add `cards.py`: cards with the 3D model
- Add `new_object.py`: choose a type, then an object
- Delete `picker.py`
- Update icons

# 0.2.0 New Qt interface (PySide6), with my own icons and logo
- Update `README.md`
- Update `version.py`
- Add `main_qt.py`
- Add `style.qss`: the theme
- Add `welcome.py`: recent, new and open projects
- Add `workspace.py`: project cards, tool bar and tabs
- Add `picker.py`: search and choose an actor
- Add `editor.py`
- Add `drops.py`
- Add `understand.py`
- Add `model_view.py`: 3D preview
- Add `map_tab.py` & `map_view.py`
- Add `changes.py`: show changes
- Add `folders.py`: game folders
- Add icons


## 0.1.2 Add Drops tab for all drop tables; show drop table on the map
- Update `README.md`
- Update `version.py`
- Update `main_window.py`
- Update `map_window.py`
- Update `project.py`
- Update `mapdata.py`
- Update `anatomy.py`
- Update `actor.py`
- Add `drops_tab.py`

## 0.1.1 'Understand' Window: helps to understand the obj in botw
- Update `main_window.py`
- Update `README.md`
- Update `version.py`
- Update `actorinfo.py`
- Add `anatomy.py`
- Add `anatomy_window.py`: show to the user the stats of an actor

# 0.1.0 First 'True'/Stable  Version
- Update `README.md`
- Add `CHANGELOG.md` to follow the progress & steps
- Update `botw_names.json` After test in game
- Add `version.py`
- Update `map_window.py`
- Update `main_window.py`


---
---

## 0.0.26 Relief 
- Add relief to the map
- Update `map_window.py`
- Update `setup_dialog.py`
- Update `game_paths.py`
- Update `mapdata.py`
- Add `terrain.py`


## 0.0.25 Knowledge & map update
- Update `README.md`
- Update `map_window.py`
- Update `main_window.py`
- Update `actor_types.py`
- Add `FORMATS.md`: knowledge which help this tool


## 0.0.24  Add 2D map & change summary and folder setup window
- Update `README.md`
- Update `main_window.py`
- Update `game_paths.py`
- Add `map_data.py`: read zone of the map
- Add `setup_dialog.py`
- Add `map_window.py`: show the map

## 0.0.23 Improve the UI : show change in the mod
- Update `README.md`
- Update `main_window.py`

## 0.0.22 Bug fix & small upgrade
- Update `README.md`
- Update `main_window.py`
- Update `modbuilder.py`


## 0.0.21 3d Render
- Update `README.md`
- Update `actor.py`
- Update `main_window.py`
- Add `bfres.py`: read 3d models
- Add `model_view.py`: Render the 3d models

## 0.0.20 **First working version**; Add documentation to all fonc
- Update all `.py`
- Delete `weapons_fields.py`: not use anymore
- Update `README.md`

## 0.0.19 Food now editable
- Update `README.md`
- Update `actor.py`
- Update `main_window.py`
- Add `food.json` work with `actor_type` & `actor`
- Add `actorinfo.py`
- Update `core\generetor.py`

## 0.0.18 Armor now editable
- Update `README.md`
- Update `actor.py`
- Update `names.py`
- Update `main_window.py`
- Add `armor.json` work with `actor_type` & `actor`


## 0.0.17
- Update `README.md`
- Rework (big) of `actor.py`
- Add file `botw_names.json` from [here](https://github.com/MrCheeze/botw-tools)
- Add `names.py`
- Delete `weapons_fields.json`: not use anymore
- Update `main_window.py`

## 0.0.16
- Update `README.md`
- Update `enemy.json` & `weapons.json`
- Rework `main_window.py`

## 0.0.15 Add Enemy modification
- Add `enemy.json` work with `actor_type` & `actor`
- Update `README.md`
- Update `actor.py`

### 0.0.14 
- Update `main_window.py`
- Update `README.md`

## 0.0.13
- Update `README.md`
- Update `actor_types.py`
- Update `core\generetor.py`

## 0.0.12 Rework of modded elments
- Add `actor.py`
- Update `weapons.py`: work with `Actor` class
- Update `README.md`


## 0.0.11
- Add file (minor) :
    - `actor_types.py`
    - `weapons.py`


## 0.0.10
- Update file (minor) :
    - `actorpack.py`
    - `main_window.py`
    - `verif.py`
    - `README.md`

## 0.0.9 Better Gui Update
- Create lib `core`:
    - Add file:
        - `__init__.py`
        - `generator.py` generate the project/mod
        - `project.py`
- Create `main.py`, start it and the magic begin!
- `test.py` has join the game
- Create lib `ui`:
    - Add file:
        - `__init__.py`
        - `main_window.py` **x1000 BETTER UI**
- Delete `gui.py` cause we have now **x1000 BETTER UI**


## 0.0.8
- Update `gui.py`

### Clean `game_paths.py`

## 0.0.7 **NPC TERROR** >:)
- Update `README.md`
- Update `actorpack.py`
- Create file `game_paths.py`: to put your game paths in
- Add "Npc terror" in `weapons_fields.json`
- Update file (minor) :
    - `modbuilder.py`
    - `gui.py`
    - `paths.py`

## 0.0.6 *First 'working ver'*
- Improve `README.md`: add instructions
- Update file (minor) :
    - `weapons_fields.json`
    - `modbuilder.py`
    - `actorpack.py`
    - `paths.py`
- `test.py` is not longer accesible
- Add `gui.py`: simple gui to create more easy experiance with the tool

## 0.0.5
- Add json file `weapons_fields`: 7 types
- Create file `weapons_fields.py` to read the json file

## 0.0.4
- Create file `weapons.py`

## 0.0.3
- Create file `modbuilder.py`
- Add methode `save` to `actorpack.py`
- Add file `test.py` (testing on dump)
- Add file `.gitignore`

### 0.0.2
- Remove `.pyc` files

## 0.0.1
- Add file `actorpack.py`
- Add file `README.md`
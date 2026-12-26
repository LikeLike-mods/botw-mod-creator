# Game file formats (Breath of the Wild, Wii U)
 
This document explains how the game files used by the tool are organised, as far
as we understood them while building it. It is meant for people who want to
understand the game's data, or to extend the tool.
 
**How reliable is it?** Each statement is marked:
 
- ✅ **checked**: observed directly on a real dump of the game and the update. The tool relies on it.
- ❓ **inferred**: deduced from the data or from general knowledge of the formats, not fully verified. Treat it as a hint, and check it before building on it.
 
Only the *structure* of the files is described here. No game data is included.
 
---
 
## 1. The building blocks
 
Almost every file is a combination of a few basic formats:
 
| Format | What it is | Where you meet it | Library |
|---|---|---|---|
| **Yaz0** | Compression (like a zip) | Every extension that starts with `s`: `.sbactorpack`, `.sbyml`, `.smubin`, `.sbfres` | `oead.yaz0` |
| **SARC** | Archive (a folder stored in one file) | `.sbactorpack`, `.pack` | `oead.Sarc`, `oead.SarcWriter` |
| **AAMP** | Parameter files (lists, objects, values) | `.bgparamlist`, `.bxml`, `.bmodellist`, `.bdrop`, `.bdmgparam`... | `oead.aamp` |
| **BYML** | "Binary YAML": dictionaries and lists | `.sbyml` (ActorInfo), `.smubin` (map) | `oead.byml` |
| **BFRES** | Graphics resources (models, textures) | `.sbfres` | `botwlibs/bfres.py` (this tool) |
 
So `.sbactorpack` = Yaz0(SARC), `.sbyml` = Yaz0(BYML), `.smubin` = Yaz0(BYML) and
`.sbfres` = Yaz0(BFRES). ✅ A `.pack` file (for example `TitleBG.pack`) is a plain
SARC, **not** compressed. ✅
 
**AAMP.** ✅ A file is a tree: lists contain lists and objects, objects contain
parameters. Values are typed (`S32`, `F32`, `bool`, fixed-size strings, vectors,
colors). Names are stored as hashes: `oead` knows the usual ones, the others show up
as plain numbers (for example `452881839`). That is normal.
 
**BYML.** ✅ Numbers are typed too (`S32`, `U32`, `F32`). When a value is written
back, it must keep its original type.
 
**BFRES.** ✅ The Wii U version is **big endian** (read numbers with `>` in
`struct`), and its pointers are **relative**: the target of a pointer is *its own
position plus the number it holds*.
 
---
 
## 2. The `content` folder
 
```
content/
├─ Actor/    Pack/ (one pack per actor), ActorInfo.product.sbyml, ...
├─ Event/  Font/  Layout/
├─ Map/      MainField/<square>/<square>_Dynamic.smubin
├─ Model/    <name>.sbfres, <name>.Tex1.sbfres, <name>.Tex2.sbfres, <name>_Animation.sbfres
├─ Movie/
├─ Pack/     TitleBG.pack, ...
├─ Physics/  Sound/  System/
├─ Terrain/  UI/  Voice/
```
 
✅ The update has the same layout as the base game and **overrides** it: a file is
looked up in the update first, then in the base game.
 
---
 
## 3. Actors
 
An **actor** is anything the game can place: a weapon, an enemy, an armor, an
ingredient, a tree... Its definition is `Actor/Pack/<ActorName>.sbactorpack`. ✅
 
### 3.1 What is inside a pack
 
A pack is a SARC of AAMP files. ✅ For example, a sword contains (among others):
 
```
Actor/ActorLink/Weapon_Sword_001.bxml
Actor/GeneralParamList/Weapon_Sword_001.bgparamlist
Actor/ModelList/Weapon_Sword_001.bmodellist
Actor/Physics/Weapon_Sword_001.bphysics
Actor/ASList/EquipItemCommon.baslist
...
```
 
An enemy has many more files (animations `Actor/AS/*.bas`, `DropTable`,
`DamageParam`, `AIProgram`, ragdoll, awareness...). ✅
 
### 3.2 The ActorLink: a table of contents
 
`Actor/ActorLink/<ActorName>.bxml` has an object `LinkTarget`. Each key gives the
**name** of a file in a given folder of the pack. ✅
 
| Key | Folder in the pack | Sword | Red Bokoblin (`Enemy_Bokoblin_Junior`) |
|---|---|---|---|
| `GParamUser` | `Actor/GeneralParamList/` | `Weapon_Sword_001` | `Bokoblin_Junior` |
| `ModelUser` | `Actor/ModelList/` | `Weapon_Sword_001` | `Enemy_Bokoblin_Junior` |
| `PhysicsUser` | `Actor/Physics/` | `Weapon_Sword_001` | `Bokoblin` |
| `ASUser` | `Actor/ASList/` | `EquipItemCommon` | `Bokoblin` |
| `AnimationInfo` | `Actor/AnimationInfo/` | `Dummy` | `Enemy_Bokoblin_Junior` |
 
The file name is **not always the actor name** (`Bokoblin_Junior` vs
`Enemy_Bokoblin_Junior`), so always go through the ActorLink. Other keys of
`LinkTarget` are used the same way (`DamageParamUser`, `DropTableUser`...). ✅
 
### 3.3 GeneralParamList
 
This is where most of the editable numbers are, in named sections. ✅ Examples used
by the tool:
 
| Section | Parameters (examples) |
|---|---|
| `General` | `Life` (health, durability) |
| `Attack` | `Power`, `Range`, `GuardBreakPower` |
| `Item` | `SellingPrice`, `BuyingPrice` |
| `CureItem` | `HitPointRecover`, `EffectType`, `EffectLevel`, `EffectiveTime` |
| `Armor`, `ArmorEffect`, `SeriesArmor` | `DefenceAddLevel`, `StarNum`, `EffectType`, `SeriesType` |
| `EnemyLevel` | `GuardPer`, `IsJustGuard`, `IsCounterAttack` |
 
The tool describes each editable value in `botwlibs/data/types/*.json` (one file
per type). Several values are marked "to test in game": their effect is not
confirmed.
 
### 3.4 ActorInfo
 
`Actor/ActorInfo.product.sbyml` is a BYML catalogue of all actors (a list `Actors`,
each entry with a `name`). ✅ The menus (inventory, item descriptions) read their
numbers **from this catalogue**, not from the packs. So a value shown in a menu
(damage, defence, health restored, prices) must be changed in the pack **and** in
ActorInfo, with a key such as `itemSellingPrice`. ✅
 
### 3.5 An edit applies to the actor, not to one copy
 
✅ A map object is only a *placement* of an actor: it points to the actor by name.
Changing a pack changes **every placed copy of that actor**. Variants are separate
actors with separate packs (for example `Enemy_Bokoblin_Junior`,
`Enemy_Bokoblin_Middle`, `Enemy_Bokoblin_Senior` for red, blue and black Bokoblins).
❓ The weapons carried by enemies are, as far as we can tell, actors of their own.
 
### 3.6 What a mod looks like (Cemu graphic pack)
 
```
<mod name>/
├─ rules.txt
└─ content/
   └─ Actor/
      ├─ Pack/<ActorName>.sbactorpack     (one per modified actor)
      └─ ActorInfo.product.sbyml          (only if a menu value changed)
```
 
`rules.txt` has a `[Definition]` section with `titleIds`, `name`, `path`,
`description`, `version = 7` and `default = false`. ✅ The mod contains a full copy
of ActorInfo, so two mods that both change it conflict. ✅ Tools such as BCML exist
to merge mods; the compatibility has not been tested.
 
---
 
## 4. 3D models
 
### 4.1 From an actor to its model
 
✅
 
```
ActorLink / LinkTarget / ModelUser
  → Actor/ModelList/<ModelUser>.bmodellist   (inside the pack)
      → ModelData / ModelData_0 / Base / Folder     = file in content/Model/ (without .sbfres)
      → ModelData_0 / Unit / Unit_0 / UnitName      = model inside that file
```
 
| Actor | `Folder` (file) | `UnitName` (model in the file) |
|---|---|---|
| `Weapon_Sword_001` | `Weapon_Sword_001` | `Weapon_Sword_001` |
| `Enemy_Bokoblin_Junior` | `Enemy_Bokoblin` | `Bokoblin_Red` |
 
So a `.sbfres` can contain **several models**, chosen by name. ✅ The textures are in
separate files (`<Folder>.Tex1.sbfres`, `<Folder>.Tex2.sbfres`), and animations in
`<Folder>_Animation.sbfres`. ✅ The ModelList also has a `ControllerInfo` with a
`BaseScale` (✅ present) and, for enemies, material animations such as
`VariationMatAnim: Bokoblin_Color` (❓ probably the way colour variants are made).
 
### 4.2 The BFRES header (Wii U)
 
All numbers are big endian. Offsets below are from the start of the file.
 
| Offset | Size | Meaning |
|---|---|---|
| `0x00` | 4 | `FRES` ✅ |
| `0x04` | 4 | Version (`04 05 00 03` on the sword) ✅ value, ❓ meaning |
| `0x08` | 2 | Byte order mark `FE FF` = big endian ✅ |
| `0x0A` | 2 | Header size (16) ✅ |
| `0x0C` | 4 | File size ✅ (equals the size after Yaz0 decompression) |
| `0x10` | 4 | `0x100`, probably the alignment ❓ |
| `0x14` | 4 | Relative pointer to the file name ✅ |
| `0x18` | 4 | Size of the text zone ✅ |
| `0x1C` | 4 | Relative pointer to the text zone (names of everything) ✅ |
| `0x20` | 4 | Relative pointer to the **index of models** ✅ |
 
### 4.3 Indexes ("dictionaries")
 
An index maps names to data. ✅ At position `g`:
 
- `g + 4`: number of entries (s32)
- entries are 16-byte nodes, starting at `g + 8`; **the first node is the root and is skipped**
- in a node: `+8` relative pointer to the name, `+12` relative pointer to the data
 
### 4.4 The model (FMDL), its vertices (FVTX) and shapes (FSHP)
 
A model starts with `FMDL`. Offsets are from the start of the `FMDL` block:
 
| Offset | Meaning |
|---|---|
| `+0` | `FMDL` ✅ |
| `+4` | Relative pointer to the model name ✅ |
| `+12` | Pointer to the skeleton `FSKL` ✅ (not read by the tool) |
| `+16` | Pointer to the array of `FVTX` blocks (32 bytes each) ✅ |
| `+20` | Pointer to the **index of shapes** (`FSHP`) ✅ |
| `+24` | Pointer to the index of materials ❓ |
| `+32...` | Counts (vertex buffers, shapes, materials) ❓ |
 
**FVTX (vertices).** ✅ Offsets from the start of the block:
 
| Offset | Meaning |
|---|---|
| `+4` | Number of attributes (1 byte) |
| `+5` | Number of buffers (1 byte) |
| `+8` | Number of vertices (u32) |
| `+16` | Relative pointer to the attribute array |
| `+24` | Relative pointer to the buffer array |
 
An **attribute** (12 bytes) describes one piece of data stored for each vertex: ✅
 
| Offset | Meaning |
|---|---|
| `+0` | Relative pointer to its name: `_p0` position, `_n0` normal, `_t0` tangent, `_b0` bitangent, `_u0` texture coordinates |
| `+4` | Index of the buffer it lives in (1 byte) |
| `+6` | Offset inside one vertex (u16) |
| `+8` | Format (u32) |
 
Formats seen so far:
 
| Format | Meaning | Used for |
|---|---|---|
| `0x080F` | 4 × half-precision float | positions ✅ (4th value is 1) |
| `0x0007` | 2 × unsigned 16-bit, divide by 65535 | texture coordinates ✅ |
| `0x020B` | probably packed 10-10-10-2 signed | normals ❓ (not decoded) |
| `0x020A` | probably 4 × signed byte | tangents, bitangents ❓ (not decoded) |
 
A **buffer** (24 bytes) holds the raw vertex data: ✅ `+4` size in bytes
(= number of vertices × stride), `+12` the **stride** (size of one vertex) in the
upper 16 bits, `+20` relative pointer to the data. On the sword: 466 vertices, three
buffers of 8, 12 and 4 bytes per vertex.
 
**FSHP (shapes).** One shape = one mesh of the model. Offsets from the start of the block:
 
| Offset | Meaning |
|---|---|
| `+4` | Relative pointer to the shape name ✅ |
| `+18` | Index of its vertex buffer block (u16) ✅ |
| `+23` | Number of levels of detail (1 byte) ❓ read as a 16-bit number at first, which failed on enemies |
| `+32` | Relative pointer to its `FVTX` ✅ |
| `+36` | Relative pointer to the array of levels of detail ✅ |
 
A **level of detail** (LOD, 28 bytes): ✅
 
| Offset | Meaning |
|---|---|
| `+0` | Primitive type: `4` = triangles |
| `+4` | Index format: `4` = 16-bit indices ✅ (`9` = 32-bit ❓ from memory of the GX2 enums) |
| `+8` | Number of indices |
| `+20` | Relative pointer to an index buffer object, which has a relative pointer to the data at `+20` |
| `+24` | **First vertex**: the number to add to every index |
 
Level 0 is the most detailed. All levels share the same vertex buffers. On the sword:
466 vertices, LOD 0 has 356 triangles and LOD 1 has 88 (its vertices start at 357). ✅
 
### 4.5 What the tool does *not* read
 
- **Skeleton and skinning**: vertices are shown as stored, in the model's rest pose. ❓ Some parts of animated characters may look misplaced.
- **Textures** (`.Tex1` / `.Tex2`): the pixels are stored in the Wii U's "swizzled" GX2 layout and must be rearranged first. The preview is therefore grey.
- **Materials, normals, tangents, animations.**
 
---
 
## 5. The map
 
### 5.1 The grid
 
✅ The main map is a grid of **10 columns (A to J, west to east) × 8 rows (1 to 8,
north to south)** of squares of 1000 m. Coordinates are in meters: **x** grows to
the east (-5000 to 5000), **z** grows to the south (-4000 to 4000), and **y** is the
height. Square `A-1` is the north-west corner (Hebra); the point (0, 0) is the middle
of the map.
 
For example x = -415, z = 3374 is in square `E-8`: column = (x + 5000) // 1000,
row = (z + 4000) // 1000 + 1. ✅
 
Objects can lie **outside their square** (by several hundred meters for some logic
objects, ✅ seen in `A-1`), so read an object's position, not its file name.
 
### 5.2 The files
 
Each square has two BYML files, each with a list `Objs` (and `Rails`): ✅
 
| File | Where it is |
|---|---|
| `<square>_Dynamic.smubin` | `content/Map/MainField/<square>/` |
| `<square>_Static.smubin` | **inside** `content/Pack/TitleBG.pack` (a SARC) |
 
**Static vs Dynamic.** ✅ A community member explained it: the state of **Static**
objects is **always kept in memory**, which matters when logic is linked to the
actor. Because the memory is limited, there is a **hard limit** to the number of
actors in Static. That is why some mods remove Koroks, which are in Static. Both
kinds can contain things you can touch, and in `A-1` we also saw many invisible
logic objects (`LinkTagAnd`, `LinkTagOr`, `Area`, `SwitchTimeLag`) in Static. 

In our dump Dynamic has 183,253 objects in total. Adding actors to Static is risky; adding
or moving them in Dynamic is safer. ❓
 
### 5.3 An object
 
✅ Example (a tree), keys as seen on the dump:
 
```
UnitConfigName   'Obj_TreeConiferous_A_Snow_01'   the actor name
Translate        [x, y, z]                        floats, meters
Rotate           3.006                            here a single float (rotation around the vertical axis)
HashId           U32                              unique identifier, used by links between objects
SRTHash          S32                              ❓ looks like a hash of scale/rotation/translation
!Parameters      {DropTable: 'Normal', ...}       settings of this copy only
```
 
❓ `Rotate` may also be a list of 3 values, and a `Scale` may exist for some objects.
`UnitConfigName` is the link to the actor packs (section 3), which gives the 3D model
(section 4).
 
---
 
## 6. Writing safely
 
- **Never write into the dump.** The tool only reads `GAME` and `UPDATE`, and writes to a separate `OUTPUT` folder. The setup window refuses an output folder that contains, or is inside, a game folder.
- **Keep the types** of numbers (`S32`, `U32`, `F32`...) when writing BYML or AAMP values back.
- **ActorInfo is a full copy**: it conflicts with other mods that change it.
- **A generated mod folder is cleaned** (`content/Actor`) before it is regenerated, so removed items do not stay in the mod.
- **Static has a hard limit** (see 5.2).
 
## 7. References
 
- [oead](https://github.com/zeldamods/oead): reading and writing Yaz0, SARC, AAMP and BYML.
- [MrCheeze/botw-tools](https://github.com/MrCheeze/botw-tools): the table of actor and item names.
- Switch Toolbox can open Wii U BFRES files and is useful to compare with this tool (not used by it).
 
Thanks to Nebroc.bfevfl for this help (discord Zelda BOTW Modding Center)
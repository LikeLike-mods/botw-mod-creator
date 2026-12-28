# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""Reading 3D models (``.sbfres`` files): vertices, UV and triangles.

A Wii U BFRES is a Yaz0-compressed file, written in big endian. Pointers are
*relative*: the target of a pointer is its own position plus the number it
holds. Only the formats seen so far are supported (see ``_FORMATS``).
"""

import struct
from pathlib import Path

import oead
from .paths import find_file

_FORMATS = {
    0x080F : ">4e", # 4 flottants de 16 bits (positions)
    0x0007 : ">2H" # 2 entiers de 16 bits (UV, à diviser par 65535)
}


class Mesh:
    """One shape of a model.

    Attributes:
        name: Name of the shape.
        positions: ``[(x, y, z), ...]``.
        uvs: ``[(u, v), ...]``, empty if the format is not supported.
        lods: ``lods[0]`` is the most detailed level; each level is a list of
            triangles ``(a, b, c)`` that index ``positions``.
    """

    def __init__(self, name, positions, uvs, lods):
        self.name = name
        self.positions = positions
        self.uvs = uvs
        self.lods = lods

class Model:
    """A 3D model read from ``Model/<name>.sbfres``.

    Attributes:
        meshes: The shapes of the model, as a list of ``Mesh``.
    """

    def __init__(self, name, model_name=None):
        """Open and read a model.

        Args:
            name: File name without extension, e.g. ``"Enemy_Bokoblin"``.
            model_name: Which model of the file to read (see ``Actor.models``).
                By default, the first one.

        Raises:
            FileNotFoundError: If the file is not in the update or the base game.
            ValueError: If the file is not a BFRES, uses an unknown format,
                or has no model with this name.
        """
        path = find_file(f"Model/{name}.sbfres")

        if path is None:
            raise FileNotFoundError(f"Model not found: {name}")
        
        self.name = name
        self.data = oead.yaz0.decompress(path.read_bytes())

        if self.data[:4] != b"FRES":
            raise ValueError(f"{name} is not a BFRES file")
        
        self.model_names = []   # tous les modèles contenus dans le fichier
        self.meshes = self._read_meshes(model_name)

    # ---------- lecture bas niveau ------------

    def _u8(self, p):
        return self.data[p]
    
    def _u16(self, p):
        return struct.unpack_from(">H", self.data, p)[0]

    def _u32(self, p):
        return struct.unpack_from(">I", self.data, p)[0]

    def _s32(self, p):
        return struct.unpack_from(">i", self.data, p)[0]

    def _rel(self, p):
        """Target of the relative pointer stored at position ``p``."""
        return p + self._s32(p)

    def _text(self, p):
        return self.data[p:self.data.index(b"\0", p)].decode("ascii", "replace")

    def _dict(self, group):
        """Read an index: returns ``[(name, position), ...]``."""
        entries = []
        for i in range(self._s32(group + 4)):
            node = group + 8 + 16 * (i + 1)   # +1 : on saute le nœud racine
            entries.append((self._text(self._rel(node + 8)), self._rel(node + 12)))
        return entries

     # ---------- structure du modèle ----------
    def _read_meshes(self, model_name):
        models = self._dict(self._rel(0x20))
        self.model_names = [n for n, _ in models]

        if model_name is None:
            fmdl = models[0][1]
        elif model_name in self.model_names:
            fmdl = dict(models)[model_name]
        else:
            raise ValueError(
                f"No model '{model_name}' in {self.name} "
                f"(available: {self.model_names})"
            )

        fvtx_array = self._rel(fmdl + 16)
        meshes = []

        for name, fshp in self._dict(self._rel(fmdl + 20)):
            fvtx = fvtx_array + 32 * self._u16(fshp + 18)

            positions, uvs = self._read_vertices(fvtx)

            lod_array = self._rel(fshp + 36)
            lod_count = self._u8(fshp + 23)

            if not 1 <= lod_count <= 8:
                raise ValueError(
                    f"Shape {name}: unexpected LOD count {lod_count} "
                    f"(header bytes: {self.data[fshp + 12:fshp + 28].hex(' ')})"
                )

            lods = [
                self._read_lod(lod_array + 28 * i)
                for i in range(lod_count)
            ]

            # Création du véritable objet Mesh
            meshes.append(Mesh(name, positions, uvs, lods))

        return meshes

    def _read_vertices(self, fvtx):
        n_attr, n_buf = self._u8(fvtx + 4), self._u8(fvtx + 5)
        n_vert = self._u32(fvtx + 8)
        attr_array = self._rel(fvtx + 16)
        buf_array = self._rel(fvtx + 24)

        buffers = []   # (début des données, taille d'un sommet)
        for i in range(n_buf):
            b = buf_array + 24 * i
            buffers.append((self._rel(b + 20), self._u32(b + 12) >> 16))

        attrs = {}     # nom -> (tampon, décalage, format)
        for i in range(n_attr):
            a = attr_array + 12 * i
            attrs[self._text(self._rel(a))] = (
                self._u8(a + 4), self._u16(a + 6), self._u32(a + 8))

        def read(name):
            buffer_index, offset, fmt = attrs[name]
            if fmt not in _FORMATS:
                raise ValueError(f"Attribute {name}: unsupported format {fmt:#06x}")
            start, stride = buffers[buffer_index]
            return [struct.unpack_from(_FORMATS[fmt], self.data, start + v * stride + offset)
                    for v in range(n_vert)]

        positions = [p[:3] for p in read("_p0")]
        uvs = []
        if "_u0" in attrs and attrs["_u0"][2] == 0x0007:
            uvs = [(u / 65535, v / 65535) for u, v in read("_u0")]
        return positions, uvs

    def _read_lod(self, rec):
        """Read one level of detail: a list of triangles."""

        primitive = self._u32(rec)
        if primitive != 4:
            raise ValueError(f"Unsupported primitive type: {primitive} (4 = triangles)")

        index_format = self._u32(rec + 4)
        count = self._u32(rec + 8)
        first_vertex = self._u32(rec + 24)
        data_pos = self._rel(self._rel(rec + 20) + 20)

        if index_format == 4:
            code = "H"      # indices sur 16 bits (vu sur l'épée)
        elif index_format == 9:
            code = "I"      # indices sur 32 bits (d'après ma mémoire du format, à confirmer)
        else:
            raise ValueError(f"Unsupported index format: {index_format}")
        
        idx = [i + first_vertex
               for i in struct.unpack_from(f">{count}{code}", self.data, data_pos)]
        
        return [tuple(idx[i:i + 3]) for i in range(0, count - count % 3, 3)]
    # ---------- export ----------
    def export_obj(self, path, lod=0):
        """Write the model as a Wavefront ``.obj`` file (opens in Blender).

        Args:
            path: Output file.
            lod: Level of detail (0 = the most detailed one).
        """
        lines = []
        v_offset = uv_offset = 0
        for mesh in self.meshes:
            lines.append(f"o {mesh.name}")
            lines += [f"v {x:.5f} {y:.5f} {z:.5f}" for x, y, z in mesh.positions]
            lines += [f"vt {u:.5f} {1 - v:.5f}" for u, v in mesh.uvs]
            for tri in mesh.lods[min(lod, len(mesh.lods) - 1)]:
                if mesh.uvs:
                    refs = [f"{v_offset + i + 1}/{uv_offset + i + 1}" for i in tri]
                else:
                    refs = [str(v_offset + i + 1) for i in tri]
                lines.append("f " + " ".join(refs))
            v_offset += len(mesh.positions)
            uv_offset += len(mesh.uvs)
        Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")

    def merged(self, lod=0):
        """Return ``(positions, triangles)`` with every shape of the model in one list."""
        positions, triangles = [], []
        for mesh in self.meshes:
            base = len(positions)
            positions += mesh.positions
            level = mesh.lods[min(lod, len(mesh.lods) - 1)]
            triangles += [(a + base, b + base, c + base) for a, b, c in level]
        return positions, triangles
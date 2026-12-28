# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""The relief of the map, drawn from the terrain heights of the game.

``Terrain/A/MainField/5000000000.hght.sstera`` is the coarsest height tile. It is
a Yaz0-compressed SARC with one file: a grid of 256 x 256 unsigned 16-bit values
(little endian) that covers a square of 16000 m centered on the point (0, 0) of
the game. Rows go towards +z (south), columns towards +x (east).

The conversion to meters was fitted against the height of the objects of the map
(error of about 30 m): enough to find one's way, not to measure.
"""

import numpy as np
import oead

from .paths import find_file

WORLD = 16000.0            # côté du carré couvert par la tuile, en mètres
GRID = 256                 # valeurs par côté
METERS_PER_UNIT = 0.01218  # hauteur (m) = valeur * METERS_PER_UNIT + HEIGHT_OFFSET
HEIGHT_OFFSET = 6.6

X_MIN, X_MAX = -5000.0, 5000.0    # zone jouable
Z_MIN, Z_MAX = -4000.0, 4000.0
RES = 10.0                        # mètres par pixel de l'image de relief
BACKGROUND = (30, 30, 30)

# couleur selon l'altitude : 0 = le plus bas, 1 = le plus haut
_STOPS = [0.0, 0.12, 0.35, 0.6, 0.82, 1.0]
_COLORS = np.array([(35, 55, 85), (55, 85, 65), (105, 125, 75),
                    (150, 130, 90), (190, 180, 170), (245, 245, 245)], dtype=float)


def _bilinear(grid, col, row):
    """Read a 2D grid at fractional columns and rows (arrays of the same shape)."""
    n = grid.shape[0]
    col = np.clip(col, 0, n - 1.001)
    row = np.clip(row, 0, n - 1.001)
    c0, r0 = col.astype(int), row.astype(int)
    fc, fr = col - c0, row - r0
    return (grid[r0, c0] * (1 - fc) * (1 - fr) + grid[r0, c0 + 1] * fc * (1 - fr)
            + grid[r0 + 1, c0] * (1 - fc) * fr + grid[r0 + 1, c0 + 1] * fc * fr)


def _blur(grid):
    """Smooth a grid with a 3 x 3 kernel (removes the blocky look of the shading)."""
    p = np.pad(grid, 1, mode="edge")
    return (p[:-2, :-2] + 2 * p[:-2, 1:-1] + p[:-2, 2:]
            + 2 * p[1:-1, :-2] + 4 * p[1:-1, 1:-1] + 2 * p[1:-1, 2:]
            + p[2:, :-2] + 2 * p[2:, 1:-1] + p[2:, 2:]) / 16


class Relief:
    """The shaded relief of the playable area, ready to be drawn.

    Attributes:
        rgb: ``uint8`` array (rows, columns, 3): the image, at ``RES`` meters per pixel,
            from (``X_MIN``, ``Z_MIN``) to (``X_MAX``, ``Z_MAX``).
    """

    def __init__(self):
        path = find_file("Terrain/A/MainField/5000000000.hght.sstera")
        if path is None:
            raise FileNotFoundError("Terrain tile 5000000000 not found in the game folders")
        sarc = oead.Sarc(oead.yaz0.decompress(path.read_bytes()))
        raw = bytes(list(sarc.get_files())[0].data)
        heights = np.frombuffer(raw, dtype="<u2").reshape(GRID, GRID).astype(float)
        self.rgb = self._build(heights * METERS_PER_UNIT + HEIGHT_OFFSET)

    @staticmethod
    def _build(meters):
        cell = WORLD / GRID
        smooth = _blur(meters)
        dz_dx = np.gradient(smooth, axis=1) / cell
        dz_dz = np.gradient(smooth, axis=0) / cell
        shade_grid = np.clip(0.75 + 0.9 * (dz_dx + dz_dz), 0.35, 1.25)   # lumière du nord-ouest

        width = int((X_MAX - X_MIN) / RES)
        height = int((Z_MAX - Z_MIN) / RES)
        xs = X_MIN + (np.arange(width) + 0.5) * RES
        zs = Z_MIN + (np.arange(height) + 0.5) * RES
        cols, rows = np.meshgrid((xs / WORLD + 0.5) * GRID - 0.5,
                                 (zs / WORLD + 0.5) * GRID - 0.5)
        elevation = _bilinear(meters, cols, rows)
        shade = _bilinear(shade_grid, cols, rows)

        low, high = np.percentile(elevation, [1, 99])
        level = np.clip((elevation - low) / (high - low), 0, 1)
        rgb = np.stack([np.interp(level, _STOPS, _COLORS[:, i]) for i in range(3)], axis=-1)
        return np.clip(rgb * shade[..., None], 0, 255).astype(np.uint8)

    def ppm(self, width, height, ox, oy, scale):
        """Draw the relief for a window of the screen, as the bytes of a PPM image.

        Args:
            width, height: Size of the image, in pixels.
            ox, oy: Screen position of the point (0, 0) of the game.
            scale: Pixels per meter.
        """
        xs = (np.arange(width) + 0.5 - ox) / scale
        zs = (np.arange(height) + 0.5 - oy) / scale
        cols = np.floor((xs - X_MIN) / RES).astype(int)
        rows = np.floor((zs - Z_MIN) / RES).astype(int)
        ok_c = (cols >= 0) & (cols < self.rgb.shape[1])
        ok_r = (rows >= 0) & (rows < self.rgb.shape[0])

        image = np.empty((height, width, 3), dtype=np.uint8)
        image[:] = BACKGROUND
        if ok_c.any() and ok_r.any():
            image[np.ix_(ok_r, ok_c)] = self.rgb[np.ix_(rows[ok_r], cols[ok_c])]
        return b"P6 %d %d 255\n" % (width, height) + image.tobytes()
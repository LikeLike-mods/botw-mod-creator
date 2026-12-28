# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""A 3D viewer for models, with a z-buffer (drawn on the CPU with numpy)."""

# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""A 3D viewer for models, drawn by the graphics card (moderngl, off-screen)."""

import math
import tkinter as tk

import moderngl
import numpy as np

_SUPERSAMPLING = 2   # on dessine 2x plus grand puis on réduit : bords plus lisses
_BACKGROUND = (30 / 255, 30 / 255, 30 / 255)

_VERTEX = """
#version 330
uniform mat4 mvp;
uniform mat4 view;
in vec3 in_position;
out vec3 v_view;

void main() {
    v_view = (view * vec4(in_position, 1.0)).xyz;
    gl_Position = mvp * vec4(in_position, 1.0);
}
"""

# La normale de chaque face est calculée à partir de la position à l'écran :
# pas besoin de lire les normales du modèle.
_FRAGMENT = """
#version 330
in vec3 v_view;
out vec4 color;

void main() {
    vec3 n = normalize(cross(dFdx(v_view), dFdy(v_view)));
    float light = abs(dot(n, normalize(vec3(0.4, 0.6, 0.7))));
    float shade = (0.3 + 0.7 * light) * 0.85;
    color = vec4(vec3(shade), 1.0);
}
"""


class ModelViewer(tk.Label):
    """Shows triangles in 3D. Drag with the mouse to rotate, wheel to zoom."""

    def __init__(self, parent, size=480, **kwargs):
        super().__init__(parent, bg="#1e1e1e", borderwidth=0, **kwargs)
        self.size = size
        self.radius = 1.0
        self.yaw, self.pitch, self.zoom = 1.2, 0.3, 1.0
        self._last = None
        self._photo = None
        self._vao = self._vbo = self._ibo = None

        big = size * _SUPERSAMPLING
        self._ctx = moderngl.create_standalone_context()
        self._prog = self._ctx.program(vertex_shader=_VERTEX, fragment_shader=_FRAGMENT)
        self._fbo = self._ctx.simple_framebuffer((big, big))

        self.bind("<ButtonPress-1>", self._press)
        self.bind("<B1-Motion>", self._drag)
        self.bind("<MouseWheel>", self._wheel)

    def show(self, positions, triangles):
        """Display a mesh, centered on its bounding box.

        Args:
            positions: ``[(x, y, z), ...]``.
            triangles: ``[(a, b, c), ...]`` indexing ``positions``.
        """
        pos = np.array(positions, dtype="f4")
        mins, maxs = pos.min(axis=0), pos.max(axis=0)
        self.radius = float((maxs - mins).max() / 2) or 1.0
        pos -= (mins + maxs) / 2

        for old in (self._vao, self._vbo, self._ibo):
            if old is not None:
                old.release()
        self._vbo = self._ctx.buffer(pos.tobytes())
        self._ibo = self._ctx.buffer(np.array(triangles, dtype="u4").tobytes())
        self._vao = self._ctx.vertex_array(
            self._prog, [(self._vbo, "3f", "in_position")], index_buffer=self._ibo)
        self.redraw()

    def destroy(self):
        self._ctx.release()
        super().destroy()

    # ---------- souris ----------
    def _press(self, event):
        self._last = (event.x, event.y)

    def _drag(self, event):
        dx, dy = event.x - self._last[0], event.y - self._last[1]
        self._last = (event.x, event.y)
        self.yaw += dx * 0.01
        self.pitch = max(-1.5, min(1.5, self.pitch + dy * 0.01))
        self.redraw()

    def _wheel(self, event):
        self.zoom *= 1.1 if event.delta > 0 else 1 / 1.1
        self.redraw()

    # ---------- dessin ----------
    def redraw(self):
        if self._vao is None:
            return
        cy, sy = math.cos(self.yaw), math.sin(self.yaw)
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
        rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])

        view = np.eye(4)
        view[:3, :3] = rx @ ry
        s = 0.9 * self.zoom / self.radius
        proj = np.diag([s, s, -0.5 / self.radius, 1.0])   # projection orthogonale
        mvp = proj @ view

        # OpenGL lit les matrices colonne par colonne, d'où le .T
        self._prog["mvp"].write(mvp.T.astype("f4").tobytes())
        self._prog["view"].write(view.T.astype("f4").tobytes())

        self._fbo.use()
        self._ctx.enable_only(moderngl.DEPTH_TEST)
        self._fbo.clear(*_BACKGROUND, 1.0)
        self._vao.render()

        big = self.size * _SUPERSAMPLING
        raw = self._fbo.read(components=3)
        img = np.frombuffer(raw, dtype=np.uint8).reshape(big, big, 3)[::-1]   # OpenGL : bas en haut
        img = img.reshape(self.size, _SUPERSAMPLING, self.size, _SUPERSAMPLING, 3)
        img = img.mean(axis=(1, 3)).astype(np.uint8)

        ppm = b"P6 %d %d 255\n" % (self.size, self.size) + img.tobytes()
        self._photo = tk.PhotoImage(width=self.size, height=self.size, data=ppm, format="PPM")
        self.config(image=self._photo)

    def clear(self):
        """Remove the displayed model."""
        for old in (self._vao, self._vbo, self._ibo):
            if old is not None:
                old.release()
        self._vao = self._vbo = self._ibo = None
        self._photo = None
        self.config(image="")
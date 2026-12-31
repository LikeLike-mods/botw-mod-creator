# Copyright (C) 2026 LikeLike-mods — GPL-3.0-or-later
"""3D preview for Qt: drawn off-screen with moderngl, then shown in a label."""

import math

import moderngl
import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QLabel

from botwlibs.bfres import Model

SIZE = 320
BIG = SIZE * 2   # on dessine 2x plus grand puis on réduit : bords plus lisses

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

_FRAGMENT = """
#version 330
in vec3 v_view;
out vec4 color;
void main() {
    vec3 n = normalize(cross(dFdx(v_view), dFdy(v_view)));
    float light = abs(dot(n, normalize(vec3(0.4, 0.6, 0.7))));
    color = vec4(vec3((0.3 + 0.7 * light) * 0.85), 1.0);
}
"""

_gl = None   # (contexte, programme, image), partagés par tous les aperçus


def _shared_gl():
    global _gl
    if _gl is None:
        ctx = moderngl.create_standalone_context()
        program = ctx.program(vertex_shader=_VERTEX, fragment_shader=_FRAGMENT)
        _gl = (ctx, program, ctx.simple_framebuffer((BIG, BIG)))
    return _gl


class ModelView(QLabel):
    """Drag to rotate, mouse wheel to zoom."""

    def __init__(self, positions, triangles):
        super().__init__()
        self.setFixedSize(SIZE, SIZE)
        ctx, program, _ = _shared_gl()
        pos = np.array(positions, dtype="f4")
        mins, maxs = pos.min(axis=0), pos.max(axis=0)
        self.radius = float((maxs - mins).max() / 2) or 1.0
        pos -= (mins + maxs) / 2                     # centré sur la boîte du modèle
        vbo = ctx.buffer(pos.tobytes())
        ibo = ctx.buffer(np.array(triangles, dtype="u4").tobytes())
        self.vao = ctx.vertex_array(program, [(vbo, "3f", "in_position")], index_buffer=ibo)
        self.yaw, self.pitch, self.zoom = 1.2, 0.3, 1.0
        self.last = None
        self.redraw()

    def redraw(self):
        ctx, program, fbo = _shared_gl()
        cy, sy = math.cos(self.yaw), math.sin(self.yaw)
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
        rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
        view = np.eye(4)
        view[:3, :3] = rx @ ry
        s = 0.9 * self.zoom / self.radius
        mvp = np.diag([s, s, -0.5 / self.radius, 1.0]) @ view
        program["mvp"].write(mvp.T.astype("f4").tobytes())
        program["view"].write(view.T.astype("f4").tobytes())

        fbo.use()
        ctx.enable_only(moderngl.DEPTH_TEST)
        fbo.clear(20 / 255, 27 / 255, 45 / 255, 1.0)
        self.vao.render()

        raw = fbo.read(components=3)
        image = QImage(raw, BIG, BIG, BIG * 3, QImage.Format_RGB888).mirrored()  # OpenGL : bas en haut
        self.setPixmap(QPixmap.fromImage(image.scaled(
            SIZE, SIZE, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)))

    def mousePressEvent(self, event):
        self.last = event.position()

    def mouseMoveEvent(self, event):
        delta = event.position() - self.last
        self.last = event.position()
        self.yaw += delta.x() * 0.01
        self.pitch = max(-1.5, min(1.5, self.pitch + delta.y() * 0.01))
        self.redraw()

    def wheelEvent(self, event):
        self.zoom *= 1.1 if event.angleDelta().y() > 0 else 1 / 1.1
        self.redraw()


def build_preview(actor):
    """Return the 3D view of an actor, or a label saying why there is none."""
    try:
        folder, unit = actor.models()[0]
        return ModelView(*Model(folder, unit).merged())
    except Exception as e:
        label = QLabel(f"No preview: {e}")
        label.setWordWrap(True)
        label.setFixedWidth(SIZE)
        return label

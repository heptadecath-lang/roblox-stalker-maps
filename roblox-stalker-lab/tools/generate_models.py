#!/usr/bin/env python3
"""Генератор .obj-моделей для локации X-18 / X-16 (Roblox).

Запуск из папки roblox-stalker-lab/:   python3 tools/generate_models.py
Результат: models/*.obj (8 файлов). Зависимостей нет, нужен только Python 3.8+.

Единицы: 1 unit = 1 stud. Y — вверх. Начало координат — центр основания модели
(у стены и двери — центр нижней грани). Размеры совпадают с Part'ами из BuildLab.
"""
import math
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models")


class Mesh:
    def __init__(self, name):
        self.name = name
        self.v, self.vt, self.vn, self.f = [], [], [], []  # f: (group, [(v,vt,vn), ...])

    def _idx(self, lst, item):
        lst.append(item)
        return len(lst)

    def quad(self, group, pts, n):
        """Четырёхугольник (4 точки против часовой, если смотреть снаружи) с нормалью n."""
        ni = self._idx(self.vn, n)
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        face = []
        for p, uv in zip(pts, uvs):
            face.append((self._idx(self.v, p), self._idx(self.vt, uv), ni))
        self.f.append((group, face))

    def box(self, group, cx, cy, cz, sx, sy, sz):
        x0, x1 = cx - sx / 2, cx + sx / 2
        y0, y1 = cy - sy / 2, cy + sy / 2
        z0, z1 = cz - sz / 2, cz + sz / 2
        self.quad(group, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1))
        self.quad(group, [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], (0, 0, -1))
        self.quad(group, [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], (1, 0, 0))
        self.quad(group, [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0))
        self.quad(group, [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], (0, 1, 0))
        self.quad(group, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0))

    def cylinder(self, group, axis, cx, cy, cz, length, diameter, seg=16, caps=True):
        """Цилиндр вдоль оси 'X' | 'Y' | 'Z'."""
        r, h = diameter / 2, length / 2

        def pt(a, t):  # a — угол, t — позиция вдоль оси
            c, s = math.cos(a) * r, math.sin(a) * r
            if axis == "Y":
                return (cx + c, cy + t, cz + s), (math.cos(a), 0, math.sin(a))
            if axis == "X":
                return (cx + t, cy + c, cz + s), (0, math.cos(a), math.sin(a))
            return (cx + c, cy + s, cz + t), (math.cos(a), math.sin(a), 0)

        for i in range(seg):
            a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
            p00, n0 = pt(a0, -h)
            p10, n1 = pt(a1, -h)
            p11, _ = pt(a1, h)
            p01, _ = pt(a0, h)
            nm = tuple((x + y) / 2 for x, y in zip(n0, n1))
            self.quad(group, [p00, p10, p11, p01], nm)
        if caps:
            dirs = {"Y": (0, 1, 0), "X": (1, 0, 0), "Z": (0, 0, 1)}[axis]
            for sign in (-1, 1):
                ni = self._idx(self.vn, tuple(sign * d for d in dirs))
                ring = []
                for i in range(seg):
                    a = 2 * math.pi * (i if sign > 0 else seg - i) / seg
                    p, _ = pt(a, sign * h)
                    ring.append((self._idx(self.v, p), self._idx(self.vt, (0.5 + math.cos(a) / 2, 0.5 + math.sin(a) / 2)), ni))
                self.f.append((group, ring))

    def torus_bend(self, group, radius, diameter, y0=0.0, seg=16, ring=12):
        """Колено трубы 90°: ось трубы идёт из (0, y0, 0) вдоль +X и поворачивает вверх (+Y)."""
        r = diameter / 2
        pts = []
        for i in range(seg + 1):
            t = (math.pi / 2) * i / seg
            cxp, cyp = radius * math.sin(t), radius * (1 - math.cos(t))
            row = []
            for j in range(ring):
                a = 2 * math.pi * j / ring
                # локальный базис: касательная (cos t, sin t, 0), нормаль в плоскости (-sin t, cos t, 0), бинормаль Z
                nx, ny = -math.sin(t), math.cos(t)
                ox = r * math.cos(a) * nx
                oy = r * math.cos(a) * ny
                oz = r * math.sin(a)
                row.append(((cxp + ox, y0 + cyp + oy, oz), (nx * math.cos(a), ny * math.cos(a), math.sin(a))))
            pts.append(row)
        for i in range(seg):
            for j in range(ring):
                k = (j + 1) % ring
                a, b, c, d = pts[i][j], pts[i + 1][j], pts[i + 1][k], pts[i][k]
                nm = tuple((a[1][q] + c[1][q]) / 2 for q in range(3))
                self.quad(group, [a[0], b[0], c[0], d[0]], nm)

    def save(self, path):
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(f"# {self.name} — X-18 / X-16 (Roblox). 1 unit = 1 stud. Сгенерировано tools/generate_models.py\n")
            fh.write(f"o {self.name}\n")
            for p in self.v:
                fh.write("v %.4f %.4f %.4f\n" % p)
            for p in self.vt:
                fh.write("vt %.4f %.4f\n" % p)
            for p in self.vn:
                fh.write("vn %.4f %.4f %.4f\n" % p)
            cur = None
            for group, face in self.f:
                if group != cur:
                    fh.write(f"g {group}\n")
                    cur = group
                fh.write("f " + " ".join(f"{a}/{b}/{c}" for a, b, c in face) + "\n")

    def bounds(self):
        xs, ys, zs = zip(*self.v)
        return (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))


def wall_concrete():
    m = Mesh("wall_concrete")
    m.box("concrete", 0, 6, 0, 8, 12, 2)               # секция стены 8 x 12 x 2
    m.box("trim", 0, 0.5, 1.05, 8, 1, 0.1)             # плинтус
    return m


def wall_doorway():
    m = Mesh("wall_doorway")                            # 16 x 12 x 2, проём 8 x 10 по центру
    m.box("concrete", -6, 6, 0, 4, 12, 2)
    m.box("concrete", 6, 6, 0, 4, 12, 2)
    m.box("concrete", 0, 11, 0, 8, 2, 2)                # перемычка над проёмом (Y 10..12)
    return m


def door_panel():
    m = Mesh("door_panel")                              # 8 x 10 x 1, как Panel в BuildLab
    m.box("panel", 0, 5, 0, 8, 10, 1)
    m.box("frame", 0, 5, 0.52, 7.2, 9.2, 0.06)
    m.box("handle", 3, 5, 0.75, 0.3, 1.2, 0.5)
    return m


def pipe_straight():
    m = Mesh("pipe_straight")                           # длина 10, диаметр 1, вдоль X
    m.cylinder("pipe", "X", 0, 0.5, 0, 10, 1.0)
    for x in (-4.75, 0, 4.75):
        m.cylinder("ring", "X", x, 0.5, 0, 0.5, 1.4)
    return m


def pipe_elbow():
    m = Mesh("pipe_elbow")                              # колено 90°: вход по X, выход вверх по Y
    m.cylinder("pipe", "X", -1.5, 0.5, 0, 3, 1.0)       # прямой участок x -3..0, ось на y = 0.5
    m.torus_bend("bend", 2.0, 1.0, y0=0.5)              # изгиб (0, 0.5) -> (2, 2.5)
    m.cylinder("pipe", "Y", 2.0, 4.0, 0, 3, 1.0)        # вертикаль y 2.5..5.5 на x = 2
    return m


def table():
    m = Mesh("table")                                   # 6 x 3, высота 3.2, как Table в BuildLab
    m.box("top", 0, 3.0, 0, 6, 0.4, 3)
    for dx in (-2.6, 2.6):
        for dz in (-1.2, 1.2):
            m.box("leg", dx, 1.4, dz, 0.4, 2.8, 0.4)
    return m


def lamp():
    m = Mesh("lamp")                                    # потолочный светильник 4 x 0.7 x 1.2
    m.box("housing", 0, 0.45, 0, 4, 0.5, 1.2)
    m.box("bulb", 0, 0.1, 0, 3.4, 0.2, 0.8)
    return m


def server_rack():
    m = Mesh("server_rack")                             # 3 x 8 x 3, как ServerRack в BuildLab
    m.box("body", 0, 4, 0, 3, 8, 3)
    for i in range(6):
        m.box("drawer", 0, 1.0 + i * 1.2, 1.52, 2.6, 0.9, 0.06)
    return m


MODELS = [wall_concrete, wall_doorway, door_panel, pipe_straight, pipe_elbow, table, lamp, server_rack]


def main():
    os.makedirs(OUT, exist_ok=True)
    for build in MODELS:
        m = build()
        path = os.path.join(OUT, m.name + ".obj")
        m.save(path)
        sx, sy, sz = m.bounds()
        print(f"{m.name + '.obj':20s} v={len(m.v):4d} f={len(m.f):3d}  размер {sx:.1f} x {sy:.1f} x {sz:.1f} studs")


if __name__ == "__main__":
    main()

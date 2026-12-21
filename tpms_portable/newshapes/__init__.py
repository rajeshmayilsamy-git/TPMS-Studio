"""50 new lattice shapes (December 2026): blends, position hybrids, new formulas, warped and combined.

Each shape is a field f(X, Y, Z) in cell radians, like the six TPMS in core.py, with the same rule:
sheet = solid where |f| < t, network = solid where f > c. Kind names are "new_A01" ... "new_E10".

Some shapes are not the same in every cell. They were designed on a preview block of `cells` cells
with the duct axis at the centre of its cross-section and the flow along +z. anchor() places that
block so its centre sits on the duct axis and in the middle of the lattice length.
The gradient is computed numerically (central differences), so no formula for it is needed.
"""
import json
import os

import numpy as np

from . import family_A_blends, family_B_hybrids, family_C_fourier, family_D_warped, family_E_combos

FAMILIES = dict(A="Blends", B="Changes with position", C="New formulas", D="Warped", E="Combined")
SHAPES = {}
_screen = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "screening.json")))
for _m in (family_A_blends, family_B_hybrids, family_C_fourier, family_D_warped, family_E_combos):
    for _s in _m.SHAPES:
        _k = "new_" + _s["id"]
        SHAPES[_k] = dict(id=_s["id"], name=_s["name"], idea=_s["idea"], f=_s["f"],
                          cells=tuple(_s.get("cells", (2, 2, 2))), **_screen[_s["id"]])
KINDS = list(SHAPES)
# Sheet forms taken out after the tests (tube 20 mm, cell 10 mm, 75 %). Their network form is fine and stays.
_THIN, _CLOSED = "walls too thin for a sound mesh", "a large part of the open space is closed off"
NO_SHEET = dict(A03=_CLOSED, B05="Gmsh could not fill it at the test size", B06=_THIN, B07=_THIN, C01=_THIN,
                C03=_CLOSED + ", " + _THIN, C10=_CLOSED, E08=_THIN)
# results of the app test (run_matrix.py): {"A01_sheet": {"cad": bool, "mesh": bool}, ...}
try:
    TESTS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "app_tests.json")))
except (OSError, ValueError):
    TESTS = {}
_H = 1e-4
_fscale = {}


def is_new(kind):
    return kind in SHAPES


def forms(kind):
    """The forms offered for this lattice."""
    return ("network",) if is_new(kind) and SHAPES[kind]["id"] in NO_SHEET else ("sheet", "network")


def check_form(kind, form):
    if form not in forms(kind):
        i = SHAPES[kind]["id"]
        raise ValueError(f"{i} has no sheet form: it was taken out after the tests ({NO_SHEET[i]}). "
                         "Use the network form.")


def label(kind):
    s = SHAPES[kind]
    return f"{s['id']}  {s['name']}" + ("" if "sheet" in forms(kind) else "  (network only)")


def evaluate(kind, X, Y, Z, grad=True):
    f = SHAPES[kind]["f"]
    v = f(X, Y, Z)
    if not grad:
        return v
    g = ((f(X + _H, Y, Z) - f(X - _H, Y, Z)) / (2 * _H),
         (f(X, Y + _H, Z) - f(X, Y - _H, Z)) / (2 * _H),
         (f(X, Y, Z + _H) - f(X, Y, Z - _H)) / (2 * _H))
    return v, g


def sample(kind, n=24):
    """Points over the whole preview block, n per cell."""
    ax = [(np.arange(k * n) + 0.5) / n * 2 * np.pi for k in SHAPES[kind]["cells"]]
    return np.meshgrid(*ax, indexing="ij")


def fscale(kind):
    """Typical size of |grad f| compared with the gyroid's (the same role as FSCALE in core.py)."""
    if kind not in _fscale:
        X, Y, Z = sample(kind, 16)
        _, g = evaluate(kind, X, Y, Z)
        gn = np.sqrt(g[0] ** 2 + g[1] ** 2 + g[2] ** 2)
        s = (np.arange(16) + 0.5) / 16 * 2 * np.pi
        A = np.meshgrid(s, s, s, indexing="ij")
        gy = np.sqrt((np.cos(A[0]) * np.cos(A[1]) - np.sin(A[2]) * np.sin(A[0])) ** 2 +
                     (-np.sin(A[0]) * np.sin(A[1]) + np.cos(A[1]) * np.cos(A[2])) ** 2 +
                     (-np.sin(A[1]) * np.sin(A[2]) + np.cos(A[2]) * np.cos(A[0])) ** 2)
        _fscale[kind] = float(np.median(gn) / np.median(gy))
    return _fscale[kind]


def anchor(kind, cell, length):
    """Offset (radians) added to the cell coordinates: puts the preview block's centre on the duct axis
    (x = y = 0) and in the middle of the lattice length (z = length / 2)."""
    cx, cy, cz = SHAPES[kind]["cells"]
    return [np.pi * cx, np.pi * cy, np.pi * cz - np.pi * length / float(cell[2])]


def warning(kind, form):
    """Text for the window when this form failed the screening checks, else ''."""
    s = SHAPES[kind]
    if s["ok"].get(form, False):
        return ""
    other = "network" if form == "sheet" else "sheet"
    hint = f" Use the {other} form." if s["ok"].get(other) else ""
    return f"This form failed the shape checks ({'; '.join(s['problems'][form])}).{hint}"

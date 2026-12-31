"""Render the expanded N-pendulum acceleration equation as a scalable figure."""
from pathlib import Path
import argparse

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.mathtext import MathTextParser

# Use STIX mathematical glyphs, matching conventional typeset equations.
plt.rcParams.update({"mathtext.fontset": "stix", "svg.fonttype": "path",
                     "svg.hashsalt": "n-pendulum-equation"})
parser = MathTextParser("path")
ink = "#211b26"
size = 19
row_height = 47
gap = 22
padding = 13
out = Path(__file__).resolve().parents[1] / "public/projects/pendulum/equation.svg"


def width(expression, fontsize=size):
    return parser.parse("$" + expression + "$", dpi=72,
                        prop=FontProperties(size=fontsize)).width


def matrix_width(rows):
    return (sum(max(width(row[i]) for row in rows)
                for i in range(len(rows[0]))) + gap * (len(rows[0]) - 1)
            + 2 * padding)


def formula(ax, expression, x, y, fontsize=size, align="left"):
    ax.text(x, y, "$" + expression + "$", fontsize=fontsize, color=ink,
            ha=align, va="center")


def bracket(ax, x, y, height, side):
    tip = 8 if side == "left" else -8
    ax.plot([x + tip, x, x, x + tip],
            [y + height / 2, y + height / 2, y - height / 2, y - height / 2],
            lw=1.6, color=ink, solid_capstyle="butt")


def matrix(ax, rows, x, y, spacing=row_height):
    columns = [max(width(row[i]) for row in rows) for i in range(len(rows[0]))]
    total = matrix_width(rows)
    height = spacing * len(rows)
    bracket(ax, x, y, height, "left")
    bracket(ax, x + total, y, height, "right")
    for r, row in enumerate(rows):
        left = x + padding
        for expression, col in zip(row, columns):
            formula(ax, expression, left + col / 2,
                    y + ((len(rows) - 1) / 2 - r) * spacing, align="center")
            left += col + gap
    return total, height


A = [
    [r"M_1\ell_1^2", r"M_2\ell_{12}\cos\Delta_{12}", r"\cdots", r"M_n\ell_{1n}\cos\Delta_{1n}"],
    [r"M_2\ell_{12}\cos\Delta_{12}", r"M_2\ell_2^2", r"\cdots", r"M_n\ell_{2n}\cos\Delta_{2n}"],
    [r"\vdots", r"\vdots", r"\ddots", r"\vdots"],
    [r"M_n\ell_{1n}\cos\Delta_{1n}", r"M_n\ell_{2n}\cos\Delta_{2n}", r"\cdots", r"M_n\ell_n^2"],
]
V = [
    [r"\sum_{j=2}^{n} M_j\ell_{1j}\dot\theta_j^2\sin\Delta_{1j}"],
    [r"-M_2\ell_{12}\dot\theta_1^2\sin\Delta_{12}+\sum_{j=3}^{n} M_j\ell_{2j}\dot\theta_j^2\sin\Delta_{2j}"],
    [r"\vdots"],
    [r"-\sum_{j=1}^{n-1} M_n\ell_{jn}\dot\theta_j^2\sin\Delta_{jn}"],
]
G = [[r"M_1g\ell_1\sin\theta_1"], [r"M_2g\ell_2\sin\theta_2"],
     [r"\vdots"], [r"M_ng\ell_n\sin\theta_n"]]
lhs = r"\ddot{\boldsymbol{\theta}}=-"
top_width = width(lhs) + 12 + matrix_width(A) + 24
bottom_width = 35 + matrix_width(V) + 42 + matrix_width(G) + 22
W = max(top_width, bottom_width) + 28
H = 560
fig = plt.figure(figsize=(W / 72, H / 72))
ax = fig.add_axes([0, 0, 1, 1])
ax.set(xlim=(0, W), ylim=(0, H))
ax.axis("off")
top_y, bottom_y = 445, 225
x = (W - top_width) / 2
formula(ax, lhs, x, top_y)
x += width(lhs) + 12
aw, ah = matrix(ax, A, x, top_y)
formula(ax, r"-1", x + aw + 1, top_y + ah / 2 - 1, fontsize=13)
x = (W - bottom_width) / 2
formula(ax, r"\times", x, bottom_y)
# The outer brackets apply to the sum of the two column vectors.
outer = x + 26
bracket(ax, outer, bottom_y, row_height * 4 + 14, "left")
x = outer + 13
vw, _ = matrix(ax, V, x, bottom_y)
x += vw + 21
formula(ax, r"+", x, bottom_y, align="center")
x += 21
gw, _ = matrix(ax, G, x, bottom_y)
bracket(ax, x + gw + 12, bottom_y, row_height * 4 + 14, "right")
# General entries remove any ambiguity in the intervening rows of the arrays.
formula(ax, r"A_{ij}=M_{\max(i,j)}\ell_{ij}\cos\Delta_{ij},"
        r"\qquad G_i=M_i g\ell_i\sin\theta_i", W / 2, 76,
        fontsize=17, align="center")
formula(ax, r"V_i=\sum_{j=1}^{n} M_{\max(i,j)}\ell_{ij}"
        r"\dot\theta_j^2\sin\Delta_{ij},\qquad i=1,\ldots,n",
        W / 2, 33, fontsize=17, align="center")
out.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out, transparent=True, metadata={"Date": None, "Title": "Expanded generalized N-pendulum acceleration equation"})
# A local preview for checking the resulting mathematical layout.
if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--preview", type=Path, help="Optional PNG preview path")
    args = cli.parse_args()
    if args.preview:
        fig.savefig(args.preview, dpi=120, facecolor="#f8f7f4")

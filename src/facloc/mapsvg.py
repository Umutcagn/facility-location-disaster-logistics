"""Dependency-free SVG map.

Provinces are dots sized by population, depots are stars, plus assignment lines."""
from __future__ import annotations

import numpy as np

from .data import Network


def map_svg(net: Network, open_sites, assign=None, title: str = "", affected=(),
            width: int = 900) -> str:
    lon_min, lon_max, lat_min, lat_max = 25.6, 45.0, 35.7, 42.3
    k = np.cos(np.radians(39))
    sx = (width - 40) / ((lon_max - lon_min) * k)
    height = int((lat_max - lat_min) * sx + 60)

    def xy(i):
        return 20 + (net.lon[i] - lon_min) * k * sx, 40 + (lat_max - net.lat[i]) * sx

    aff = set(affected)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'font-family="sans-serif" font-size="10" style="background:#f7f7f4">',
           f'<text x="20" y="22" font-size="14">{title}</text>']
    if assign is not None:
        for i in range(net.n):
            (x1, y1), (x2, y2) = xy(i), xy(int(assign[i]))
            out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                       f'stroke="#888" stroke-width="0.7"/>')
    rmax = np.sqrt(net.demand.max())
    for i in range(net.n):
        x, y = xy(i)
        r = 2 + 10 * np.sqrt(net.demand[i]) / rmax
        fill = "#e15759" if net.names[i] in aff or i in aff else "#4e79a7"
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" '
                   f'fill-opacity="0.55">'
                   f'<title>{net.names[i]}: {int(net.demand[i]):,}</title></circle>')
    for j in open_sites:
        x, y = xy(j)
        out.append(f'<rect x="{x - 6:.1f}" y="{y - 6:.1f}" width="12" height="12" fill="#f28e2b" '
                   f'stroke="#222"/><text x="{x + 8:.1f}" y="{y - 6:.1f}" font-weight="bold">'
                   f'{net.names[j]}</text>')
    out.append("</svg>")
    return "\n".join(out)

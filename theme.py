import math

PALETTE = {
    "bg_desktop": "#101218",
    "bg_menubar": "#161922",
    "bg_dock": "#1c202b",
    "bg_window": "#181b24",
    "bg_card": "#222634",
    "bg_input": "#12151d",
    "fg_primary": "#f4f6fb",
    "fg_secondary": "#9aa4b8",
    "accent_blue": "#3b82f6",
    "accent_cyan": "#22d3ee",
    "accent_green": "#22c55e",
    "accent_yellow": "#eab308",
    "accent_red": "#ef4444",
    "accent_purple": "#a855f7",
}

FONTS = {
    "title": ("Helvetica", 15, "bold"),
    "ui": ("Helvetica", 10),
    "ui_bold": ("Helvetica", 10, "bold"),
    "mono": ("Courier", 10),
    "mono_bold": ("Courier", 10, "bold"),
}


def draw_rounded_rect(canvas, x1, y1, x2, y2, r=14, **kwargs):
    points = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


def draw_app_icon(canvas, icon_type, size, color):
    pad = 4
    draw_rounded_rect(canvas, pad, pad, size - pad, size - pad, r=14, fill="#242938", outline=color, width=2)
    cx, cy = size / 2, size / 2

    if icon_type == "terminal":
        canvas.create_text(cx, cy, text=">_", fill=color, font=("Courier", int(size * 0.32), "bold"))
    elif icon_type == "globe":
        r = size * 0.28
        canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline=color, width=2)
        canvas.create_oval(cx - r * 0.5, cy - r, cx + r * 0.5, cy + r, outline=color, width=1.5)
        canvas.create_line(cx - r, cy, cx + r, cy, fill=color, width=1.5)
    elif icon_type == "key":
        r = size * 0.14
        canvas.create_oval(cx - r * 1.6, cy - r, cx - r * 0.1, cy + r, outline=color, width=2)
        canvas.create_line(cx, cy, cx + size * 0.26, cy, fill=color, width=2.5)
        canvas.create_line(cx + size * 0.16, cy, cx + size * 0.16, cy + size * 0.12, fill=color, width=2)
        canvas.create_line(cx + size * 0.24, cy, cx + size * 0.24, cy + size * 0.12, fill=color, width=2)
    elif icon_type == "lock":
        bw, bh = size * 0.38, size * 0.30
        canvas.create_rectangle(cx - bw / 2, cy - 2, cx + bw / 2, cy + bh, fill=color, outline="")
        canvas.create_arc(cx - bw * 0.32, cy - bh * 0.85, cx + bw * 0.32, cy + bh * 0.3, start=0, extent=180, style="arc", outline=color, width=2.5)
    elif icon_type == "shield":
        pts = [
            cx, cy - size * 0.28,
            cx + size * 0.24, cy - size * 0.16,
            cx + size * 0.18, cy + size * 0.16,
            cx, cy + size * 0.30,
            cx - size * 0.18, cy + size * 0.16,
            cx - size * 0.24, cy - size * 0.16,
        ]
        canvas.create_polygon(pts, fill=color, outline="")
    elif icon_type == "radar":
        for mult in (0.30, 0.20, 0.10):
            r = size * mult
            canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline=color, width=1.5)
        canvas.create_line(cx, cy, cx + size * 0.22, cy - size * 0.20, fill=color, width=2)
    elif icon_type == "folder":
        canvas.create_rectangle(cx - size * 0.26, cy - size * 0.14, cx + size * 0.26, cy + size * 0.22, fill=color, outline="")
        canvas.create_rectangle(cx - size * 0.26, cy - size * 0.22, cx - size * 0.02, cy - size * 0.12, fill=color, outline="")
    elif icon_type == "settings":
        r_out = size * 0.26
        r_in = size * 0.12
        canvas.create_oval(cx - r_out, cy - r_out, cx + r_out, cy + r_out, outline=color, width=3)
        canvas.create_oval(cx - r_in, cy - r_in, cx + r_in, cy + r_in, outline=color, width=2)
        for deg in range(0, 360, 45):
            rad = math.radians(deg)
            x1 = cx + math.cos(rad) * (r_out - 2)
            y1 = cy + math.sin(rad) * (r_out - 2)
            x2 = cx + math.cos(rad) * (r_out + 5)
            y2 = cy + math.sin(rad) * (r_out + 5)
            canvas.create_line(x1, y1, x2, y2, fill=color, width=2.5)
    elif icon_type == "gamepad":
        canvas.create_rectangle(cx - size * 0.28, cy - size * 0.14, cx + size * 0.28, cy + size * 0.16, fill=color, outline="")
        canvas.create_line(cx - size * 0.16, cy - 4, cx - size * 0.16, cy + 6, fill="#101218", width=2)
        canvas.create_line(cx - size * 0.21, cy + 1, cx - size * 0.11, cy + 1, fill="#101218", width=2)
        canvas.create_oval(cx + size * 0.10, cy - 4, cx + size * 0.16, cy + 2, fill="#101218", outline="")
        canvas.create_oval(cx + size * 0.17, cy + 1, cx + size * 0.23, cy + 7, fill="#101218", outline="")
    else:
        canvas.create_oval(cx - 12, cy - 12, cx + 12, cy + 12, fill=color, outline="")

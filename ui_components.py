"""
Custom Tkinter Canvas vector components and trace table renderers.
"""

import math
import tkinter as tk
from theme import (
    BG_MAIN, BG_CARD, BG_TAB, BORDER_SUBTLE,
    TEXT_SECONDARY, PILL_BLUE, PILL_PURPLE, PILL_EMPTY,
    STATUS_RED, STATUS_GREEN
)


def draw_rounded_rect(canvas, x1, y1, x2, y2, r, **kwargs):
    """Draw a smooth rounded rectangle polygon on a Tkinter Canvas."""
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


def draw_gradient_pill(canvas, x1, y1, x2, y2, c1, c2, outline="", width=1):
    """Draw a horizontal gradient pill shape."""
    r = (y2 - y1) / 2
    steps = max(int(x2 - x1), 1)
    r1, g1, b1 = canvas.winfo_rgb(c1)
    r2, g2, b2 = canvas.winfo_rgb(c2)

    draw_rounded_rect(canvas, x1, y1, x2, y2, r, fill=c1, outline=outline, width=width)

    for i in range(int(r), int(x2 - x1 - r)):
        ratio = i / steps
        nr = int((r1 + (r2 - r1) * ratio) / 256)
        ng = int((g1 + (g2 - g1) * ratio) / 256)
        nb = int((b1 + (b2 - b1) * ratio) / 256)
        color = f"#{nr:02x}{ng:02x}{nb:02x}"
        canvas.create_line(x1 + i, y1 + 1, x1 + i, y2 - 1, fill=color)

    if outline:
        draw_rounded_rect(canvas, x1, y1, x2, y2, r, fill="", outline=outline, width=width)


def draw_icon(canvas, icon_type, cx, cy, size=18, color="#FFFFFF"):
    """Render clean vector icons."""
    s = size / 2
    if icon_type == "chip":
        draw_rounded_rect(canvas, cx - s * 0.65, cy - s * 0.65, cx + s * 0.65, cy + s * 0.65, 4,
                          fill="", outline=color, width=2)
        for offset in (-s * 0.35, 0, s * 0.35):
            canvas.create_line(cx + offset, cy - s, cx + offset, cy - s * 0.65, fill=color, width=2)
            canvas.create_line(cx + offset, cy + s * 0.65, cx + offset, cy + s, fill=color, width=2)
            canvas.create_line(cx - s, cy + offset, cx - s * 0.65, cy + offset, fill=color, width=2)
            canvas.create_line(cx + s * 0.65, cy + offset, cx + s, cy + offset, fill=color, width=2)
        canvas.create_text(cx, cy, text="</>", fill=color, font=("Consolas", max(int(size * 0.36), 7), "bold"))

    elif icon_type == "gear":
        canvas.create_oval(cx - s * 0.45, cy - s * 0.45, cx + s * 0.45, cy + s * 0.45, outline=color, width=2.2)
        for deg in range(0, 360, 45):
            rad = math.radians(deg)
            x1, y1 = cx + math.cos(rad) * s * 0.5, cy + math.sin(rad) * s * 0.5
            x2, y2 = cx + math.cos(rad) * s * 0.85, cy + math.sin(rad) * s * 0.85
            canvas.create_line(x1, y1, x2, y2, fill=color, width=2.4)

    elif icon_type == "list":
        for dy in (-s * 0.45, 0, s * 0.45):
            canvas.create_oval(cx - s * 0.75, cy + dy - 1.5, cx - s * 0.55, cy + dy + 1.5, fill=color, outline=color)
            canvas.create_line(cx - s * 0.3, cy + dy, cx + s * 0.75, cy + dy, fill=color, width=2)

    elif icon_type == "layers":
        for dy in (-s * 0.35, 0, s * 0.35):
            pts = [cx, cy + dy - s * 0.25, cx + s * 0.75, cy + dy, cx, cy + dy + s * 0.25, cx - s * 0.75, cy + dy]
            canvas.create_polygon(pts, fill=BG_CARD if dy != -s * 0.35 else color, outline=color, width=1.6)

    elif icon_type == "db":
        canvas.create_oval(cx - s * 0.65, cy - s * 0.75, cx + s * 0.65, cy - s * 0.35, fill=color, outline=color)
        canvas.create_arc(cx - s * 0.65, cy - s * 0.3, cx + s * 0.65, cy + s * 0.15, start=180, extent=180,
                          style="arc", outline=color, width=2.5)
        canvas.create_arc(cx - s * 0.65, cy + s * 0.15, cx + s * 0.65, cy + s * 0.65, start=180, extent=180,
                          style="arc", outline=color, width=2.5)
        canvas.create_line(cx - s * 0.65, cy - s * 0.55, cx - s * 0.65, cy + s * 0.4, fill=color, width=2)
        canvas.create_line(cx + s * 0.65, cy - s * 0.55, cx + s * 0.65, cy + s * 0.4, fill=color, width=2)

    elif icon_type == "clock":
        canvas.create_oval(cx - s * 0.75, cy - s * 0.75, cx + s * 0.75, cy + s * 0.75, outline=color, width=2)
        canvas.create_line(cx, cy, cx, cy - s * 0.45, fill=color, width=2)
        canvas.create_line(cx, cy, cx + s * 0.35, cy + s * 0.2, fill=color, width=2)

    elif icon_type == "star":
        pts = []
        for i in range(10):
            r = s * 0.85 if i % 2 == 0 else s * 0.38
            ang = math.radians(i * 36 - 90)
            pts.extend([cx + math.cos(ang) * r, cy + math.sin(ang) * r])
        canvas.create_polygon(pts, fill="", outline=color, width=2)

    elif icon_type == "bulb":
        canvas.create_oval(cx - s * 0.5, cy - s * 0.7, cx + s * 0.5, cy + s * 0.3, fill="#A88BFF", outline="#D6C7FF", width=1.5)
        canvas.create_rectangle(cx - s * 0.25, cy + s * 0.3, cx + s * 0.25, cy + s * 0.65, fill="#7B68FF", outline="")

    elif icon_type == "bars":
        canvas.create_rectangle(cx - s * 0.65, cy + s * 0.1, cx - s * 0.35, cy + s * 0.7, fill=color, outline="")
        canvas.create_rectangle(cx - s * 0.15, cy - s * 0.25, cx + s * 0.15, cy + s * 0.7, fill=color, outline="")
        canvas.create_rectangle(cx + s * 0.35, cy - s * 0.65, cx + s * 0.65, cy + s * 0.7, fill=color, outline="")

    elif icon_type == "trophy":
        canvas.create_polygon([cx - s * 0.55, cy - s * 0.65, cx + s * 0.55, cy - s * 0.65,
                               cx + s * 0.35, cy + s * 0.15, cx - s * 0.35, cy + s * 0.15],
                              fill="#F6C344", outline="#FFE082", width=1.5)
        canvas.create_line(cx, cy + s * 0.15, cx, cy + s * 0.55, fill="#F6C344", width=3)
        canvas.create_rectangle(cx - s * 0.4, cy + s * 0.55, cx + s * 0.4, cy + s * 0.75, fill="#F6C344", outline="")

    elif icon_type == "play":
        canvas.create_polygon([cx - s * 0.4, cy - s * 0.55, cx + s * 0.65, cy, cx - s * 0.4, cy + s * 0.55],
                              fill=color, outline=color)

    elif icon_type == "laptop":
        draw_rounded_rect(canvas, cx - s * 0.75, cy - s * 0.55, cx + s * 0.75, cy + s * 0.35, 3,
                          fill="", outline=color, width=2)
        canvas.create_text(cx, cy - s * 0.1, text="</>", fill=color, font=("Consolas", max(int(size * 0.34), 7), "bold"))
        canvas.create_line(cx - s * 0.95, cy + s * 0.48, cx + s * 0.95, cy + s * 0.48, fill=color, width=2.5)

    elif icon_type == "expand":
        canvas.create_line(cx - s * 0.6, cy + s * 0.6, cx + s * 0.6, cy - s * 0.6, fill=color, width=1.8)
        canvas.create_line(cx + s * 0.1, cy - s * 0.6, cx + s * 0.6, cy - s * 0.6, fill=color, width=1.8)
        canvas.create_line(cx + s * 0.6, cy - s * 0.6, cx + s * 0.6, cy - s * 0.1, fill=color, width=1.8)
        canvas.create_line(cx - s * 0.6, cy + s * 0.6, cx - s * 0.1, cy + s * 0.6, fill=color, width=1.8)
        canvas.create_line(cx - s * 0.6, cy + s * 0.6, cx - s * 0.6, cy + s * 0.1, fill=color, width=1.8)


def compute_table_columns(width, frame_count):
    """Calculate responsive column coordinates so Frame pills never collide with other columns."""
    step_x = width * 0.05
    page_x = width * 0.13
    frames_left = width * 0.19
    frames_right = width * 0.57
    frames_center = (frames_left + frames_right) / 2
    status_x = width * 0.63
    action_x = width * 0.70

    avail_w = max(frames_right - frames_left, 70)
    gap = 4 if frame_count > 10 else 6
    pill_w = int((avail_w - gap * (frame_count - 1)) / max(frame_count, 1))
    pill_w = max(15, min(32, pill_w))
    total_pw = frame_count * pill_w + (frame_count - 1) * gap
    start_x = frames_center - (total_pw / 2)

    return {
        "step_x": step_x,
        "page_x": page_x,
        "frames_center": frames_center,
        "status_x": status_x,
        "action_x": action_x,
        "pill_w": pill_w,
        "gap": gap,
        "start_x": start_x,
    }


def render_trace_header(canvas, width, height, frame_count, font_size=10):
    canvas.delete("all")
    draw_rounded_rect(canvas, 0, 0, width, height + 8, 10, fill="#222959", outline=BORDER_SUBTLE, width=1)
    cols = compute_table_columns(width, frame_count)
    headers = [
        (cols["step_x"], "Step", "center"),
        (cols["page_x"], "Page", "center"),
        (cols["frames_center"], "Frames", "center"),
        (cols["status_x"], "Status", "center"),
        (cols["action_x"], "Action", "w"),
    ]
    for x, label, anchor in headers:
        canvas.create_text(x, height / 2, text=label, anchor=anchor, fill="#FFFFFF",
                           font=("Segoe UI", font_size, "bold"))


def render_trace_rows(canvas, width, trace, frame_count, row_h=44, font_size=10):
    canvas.delete("all")
    if not trace:
        return

    cols = compute_table_columns(width, frame_count)
    pill_font = max(7, font_size - 2) if frame_count > 12 else font_size

    for idx, step in enumerate(trace):
        y1 = idx * row_h
        y2 = y1 + row_h
        ymid = (y1 + y2) / 2

        row_bg = "#171D42" if idx % 2 == 0 else "#1B224C"
        canvas.create_rectangle(0, y1, width, y2, fill=row_bg, outline="")
        canvas.create_line(0, y2, width, y2, fill="#262E63", width=1)

        canvas.create_text(cols["step_x"], ymid, text=str(step.number), fill="#FFFFFF",
                           font=("Segoe UI", font_size, "bold"))
        canvas.create_text(cols["page_x"], ymid, text=str(step.page), fill="#FFFFFF",
                           font=("Segoe UI", font_size, "bold"))

        cells = step.frames + ["—"] * (frame_count - len(step.frames))
        for f_idx, val in enumerate(cells):
            px1 = cols["start_x"] + f_idx * (cols["pill_w"] + cols["gap"])
            px2 = px1 + cols["pill_w"]
            py1 = ymid - (row_h * 0.28)
            py2 = ymid + (row_h * 0.28)

            if val == "—":
                p_fill = PILL_EMPTY
                t_fill = TEXT_SECONDARY
            elif val == step.page and step.result == "FAULT":
                p_fill = PILL_PURPLE if step.number > frame_count else PILL_BLUE
                t_fill = "#FFFFFF"
            else:
                p_fill = PILL_BLUE
                t_fill = "#FFFFFF"

            draw_rounded_rect(canvas, px1, py1, px2, py2, 6, fill=p_fill, outline="")
            canvas.create_text((px1 + px2) / 2, ymid, text=str(val), fill=t_fill,
                               font=("Segoe UI", pill_font, "bold"))

        is_hit = step.result == "HIT"
        badge_bg = "#173D38" if is_hit else "#3E1E36"
        badge_fg = STATUS_GREEN if is_hit else STATUS_RED
        bx = cols["status_x"]
        draw_rounded_rect(canvas, bx - 26, ymid - 11, bx + 26, ymid + 11, 6,
                          fill=badge_bg, outline=badge_fg, width=1)
        canvas.create_text(bx, ymid, text=step.result, fill=badge_fg,
                           font=("Segoe UI", max(font_size - 2, 8), "bold"))

        canvas.create_text(cols["action_x"], ymid, text=step.action, anchor="w",
                           fill="#E2E6FF" if not is_hit else STATUS_GREEN,
                           font=("Segoe UI", font_size))

    canvas.configure(scrollregion=(0, 0, width, max(len(trace) * row_h, 200)))


class PillButton(tk.Canvas):
    """Gradient pill button with vector icon and hover state."""
    def __init__(self, parent, text, icon=None, command=None, width=220, height=46,
                 bg_parent=BG_CARD, active=True, font_size=11, **kwargs):
        super().__init__(parent, width=width, height=height, bg=bg_parent, highlightthickness=0, cursor="hand2", **kwargs)
        self.text = text
        self.icon = icon
        self.command = command
        self.active = active
        self.font_size = font_size
        self.hovered = False

        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _on_enter(self, _):
        self.hovered = True
        self.draw()

    def _on_leave(self, _):
        self.hovered = False
        self.draw()

    def _on_click(self, _):
        if self.command:
            self.command()

    def set_active(self, active):
        self.active = active
        self.draw()

    def draw(self):
        self.delete("all")
        w = self.winfo_width() or int(self["width"])
        h = self.winfo_height() or int(self["height"])
        pad = 2

        if self.active:
            c1 = "#5544F8" if not self.hovered else "#6555FF"
            c2 = "#826FFF" if not self.hovered else "#9685FF"
            draw_gradient_pill(self, pad, pad, w - pad, h - pad, c1, c2, outline="#A598FF", width=1.5)
            fg = "#FFFFFF"
        else:
            fill = "#181E42" if not self.hovered else "#222A59"
            draw_rounded_rect(self, pad, pad, w - pad, h - pad, (h - 2 * pad) / 2,
                              fill=fill, outline=BORDER_SUBTLE, width=1.2)
            fg = TEXT_SECONDARY

        cx = w / 2
        cy = h / 2
        if self.icon:
            icon_offset = max(len(self.text) * 4 + 10, 26)
            draw_icon(self, self.icon, cx - icon_offset, cy, size=max(self.font_size + 4, 14), color=fg)
            self.create_text(cx + 10, cy, text=self.text, fill=fg, font=("Segoe UI", self.font_size, "bold"))
        else:
            self.create_text(cx, cy, text=self.text, fill=fg, font=("Segoe UI", self.font_size, "bold"))


class AlgoTileButton(tk.Canvas):
    """Square-rounded algorithm selector tile (FIFO, LRU, Optimal)."""
    def __init__(self, parent, algo, icon, command=None, bg_parent=BG_CARD, **kwargs):
        super().__init__(parent, width=115, height=84, bg=bg_parent, highlightthickness=0, cursor="hand2", **kwargs)
        self.algo = algo
        self.icon = icon
        self.command = command
        self.selected = False
        self.hovered = False

        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<Enter>", lambda e: self._set_hover(True))
        self.bind("<Leave>", lambda e: self._set_hover(False))
        self.bind("<Button-1>", lambda e: self.command(self.algo) if self.command else None)

    def _set_hover(self, state):
        self.hovered = state
        self.draw()

    def set_selected(self, selected):
        self.selected = selected
        self.draw()

    def draw(self):
        self.delete("all")
        w = self.winfo_width() or 115
        h = self.winfo_height() or 84
        pad = 3

        if self.selected:
            draw_rounded_rect(self, 1, 1, w - 1, h - 1, 16, fill="", outline="#6D5BFF", width=3)
            draw_rounded_rect(self, pad, pad, w - pad, h - pad, 14, fill="#4B3EE8", outline="#B5A8FF", width=1.8)
            fg = "#FFFFFF"
        else:
            fill = "#181E42" if not self.hovered else "#212957"
            draw_rounded_rect(self, pad, pad, w - pad, h - pad, 14, fill=fill, outline=BORDER_SUBTLE, width=1.2)
            fg = TEXT_SECONDARY

        draw_icon(self, self.icon, w / 2, h * 0.37, size=22, color=fg)
        self.create_text(w / 2, h * 0.74, text=self.algo, fill=fg, font=("Segoe UI", 10, "bold"))


class GlassCard(tk.Canvas):
    """Rounded dark-indigo card with optional top-left folder tab header."""
    def __init__(self, parent, title="", icon=None, tab_mode=False, bg_parent=BG_MAIN, **kwargs):
        super().__init__(parent, bg=bg_parent, highlightthickness=0, **kwargs)
        self.title = title
        self.icon = icon
        self.tab_mode = tab_mode
        self.inner = tk.Frame(self, bg=BG_CARD)
        self.win_id = self.create_window(16, 48 if tab_mode else 46, window=self.inner, anchor="nw")
        self.bind("<Configure>", self._on_resize)

    def _on_resize(self, event):
        w, h = event.width, event.height
        self.delete("bg_shape")
        r = 18

        if self.tab_mode:
            tab_w = 195
            tab_h = 38
            pts = [
                2, r,
                2, 2 + r,
                2 + r, 2,
                tab_w - 18, 2,
                tab_w, 2,
                tab_w + 18, tab_h,
                w - r, tab_h,
                w - 2, tab_h,
                w - 2, tab_h + r,
                w - 2, h - r,
                w - 2, h - 2,
                w - r, h - 2,
                r, h - 2,
                2, h - 2,
                2, h - r,
            ]
            self.create_polygon(pts, smooth=True, fill=BG_CARD, outline=BORDER_SUBTLE, width=1.5, tags="bg_shape")
            tab_pts = [
                3, r,
                3, 3 + r,
                3 + r, 3,
                tab_w - 16, 3,
                tab_w, 3,
                tab_w + 16, tab_h,
                3, tab_h,
            ]
            self.create_polygon(tab_pts, smooth=True, fill=BG_TAB, outline="", tags="bg_shape")
            if self.icon:
                draw_icon(self, self.icon, 26, 21, size=18, color="#A89BFF")
            self.create_text(46, 21, text=self.title, anchor="w", fill="#FFFFFF",
                             font=("Segoe UI", 12, "bold"), tags="bg_shape")
            self.coords(self.win_id, 18, tab_h + 12)
            self.itemconfig(self.win_id, width=max(w - 36, 10), height=max(h - tab_h - 24, 10))
        else:
            draw_rounded_rect(self, 2, 2, w - 2, h - 2, r, fill=BG_CARD, outline=BORDER_SUBTLE, width=1.5, tags="bg_shape")
            if self.title:
                if self.icon:
                    draw_icon(self, self.icon, 28, 28, size=19, color="#A89BFF")
                self.create_text(48, 28, text=self.title, anchor="w", fill="#FFFFFF",
                                 font=("Segoe UI", 13, "bold"), tags="bg_shape")
                self.coords(self.win_id, 18, 52)
                self.itemconfig(self.win_id, width=max(w - 36, 10), height=max(h - 66, 10))
            else:
                self.coords(self.win_id, 14, 14)
                self.itemconfig(self.win_id, width=max(w - 28, 10), height=max(h - 28, 10))
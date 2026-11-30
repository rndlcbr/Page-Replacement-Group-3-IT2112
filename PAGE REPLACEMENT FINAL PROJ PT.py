"""
Page Replacement Simulator — FIFO, LRU, Optimal
Modern Cyber-Indigo Glassmorphic UI in pure Python 3 / Tkinter (Zero external dependencies).

Run:
    python page_replacement_simulator.py
"""

import math
import tkinter as tk
from tkinter import messagebox
from dataclasses import dataclass

# ==============================================================================
# COLOR PALETTE
# ==============================================================================
BG_MAIN = "#0E122B"
BG_SIDEBAR = "#111536"
BG_CARD = "#1B2145"
BG_CARD_INNER = "#141836"
BG_TAB = "#2A2B72"
BORDER_SUBTLE = "#2D3566"

ACCENT_PURPLE_LIGHT = "#7B68FF"

TEXT_PRIMARY = "#FFFFFF"
TEXT_SECONDARY = "#A2ABD6"
TEXT_MUTED = "#737CA8"

PILL_BLUE = "#3E7BFA"
PILL_PURPLE = "#5E5CE6"
PILL_EMPTY = "#262D59"

STATUS_RED = "#E85468"
STATUS_GREEN = "#38C976"


# ==============================================================================
# SIMULATION LOGIC
# ==============================================================================
def parse_reference_string(raw):
    """Accept comma- or whitespace-separated non-negative page numbers."""
    parts = raw.replace(",", " ").split()
    if not parts:
        raise ValueError("Enter a page-reference string first.")
    try:
        pages = [int(part) for part in parts]
    except ValueError:
        raise ValueError("Page references must be whole numbers separated by commas or spaces.")
    if any(page < 0 for page in pages):
        raise ValueError("Page references must be zero or greater.")
    return pages


@dataclass
class Step:
    number: int
    page: int
    frames: list
    result: str
    action: str


def simulate(pages, frame_count, algorithm):
    """Return a frame-by-frame trace for FIFO, LRU, or Optimal."""
    frames = []
    trace = []
    fifo_queue = []
    last_used = {}

    for index, page in enumerate(pages):
        if page in frames:
            result = "HIT"
            action = "Page already in memory"
            last_used[page] = index
        else:
            result = "FAULT"
            if len(frames) < frame_count:
                frames.append(page)
                action = f"Page Fault – Load {page}"
                fifo_queue.append(page)
            else:
                if algorithm == "FIFO":
                    victim = fifo_queue.pop(0)
                    slot = frames.index(victim)
                    frames[slot] = page
                    fifo_queue.append(page)
                    action = f"Page Fault – Replace {victim} (FIFO)"
                elif algorithm == "LRU":
                    victim = min(frames, key=lambda item: last_used.get(item, -1))
                    slot = frames.index(victim)
                    frames[slot] = page
                    action = f"Page Fault – Replace {victim} (LRU)"
                else:  # Optimal
                    future = pages[index + 1:]
                    distances = {}
                    for resident in frames:
                        try:
                            distances[resident] = future.index(resident)
                        except ValueError:
                            distances[resident] = float("inf")
                    victim = max(frames, key=lambda item: distances[item])
                    slot = frames.index(victim)
                    frames[slot] = page
                    action = f"Page Fault – Replace {victim} (Optimal)"
            last_used[page] = index

        trace.append(Step(index + 1, page, frames.copy(), result, action))

    hits = sum(step.result == "HIT" for step in trace)
    faults = len(trace) - hits
    total = len(trace)
    final_frames = frames.copy()
    return (
        trace,
        hits,
        faults,
        (hits / total * 100 if total else 0),
        (faults / total * 100 if total else 0),
        final_frames,
    )


# ==============================================================================
# VECTOR DRAWING HELPERS
# ==============================================================================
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
    """Render clean vector icons matching the mockup."""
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


# ==============================================================================
# SHARED TRACE TABLE RENDERER (Step | Page | Frames | HIT/FAULT | Action)
# ==============================================================================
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

        # Explicit HIT / FAULT Badge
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


# ==============================================================================
# CUSTOM CANVAS WIDGETS
# ==============================================================================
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


# ==============================================================================
# POP-OUT ENLARGED SIMULATION RESULT WINDOW
# ==============================================================================
class SimulationPopoutWindow(tk.Toplevel):
    """Dedicated enlarged window for inspecting large frame counts and long traces."""
    def __init__(self, app):
        super().__init__(app.root)
        self.app = app
        self.title("Simulation Result — Expanded View")
        self.geometry("1220x780")
        self.minsize(960, 600)
        self.configure(bg=BG_MAIN)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        top_bar = tk.Frame(self, bg=BG_CARD, padx=20, pady=14, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        top_bar.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 12))
        top_bar.grid_columnconfigure(1, weight=1)

        title_frame = tk.Frame(top_bar, bg=BG_CARD)
        title_frame.grid(row=0, column=0, sticky="w")
        tk.Label(title_frame, text="Expanded Simulation Trace", bg=BG_CARD, fg="#FFFFFF",
                 font=("Segoe UI", 15, "bold")).pack(anchor="w")
        self.sub_lbl = tk.Label(title_frame, text="", bg=BG_CARD, fg=TEXT_SECONDARY, font=("Segoe UI", 9))
        self.sub_lbl.pack(anchor="w", pady=(2, 0))

        algo_bar = tk.Frame(top_bar, bg=BG_CARD)
        algo_bar.grid(row=0, column=1)
        algo_icons = {"FIFO": "db", "LRU": "clock", "Optimal": "star"}
        self.pop_pills = {}
        for idx, algo in enumerate(("FIFO", "LRU", "Optimal")):
            pill = PillButton(algo_bar, text=algo, icon=algo_icons[algo], width=130, height=36,
                              bg_parent=BG_CARD, active=(algo == app.selected_algorithm.get()),
                              font_size=10, command=lambda a=algo: self._switch_algo(a))
            pill.grid(row=0, column=idx, padx=5)
            self.pop_pills[algo] = pill

        self.stats_lbl = tk.Label(top_bar, text="", bg="#161C3E", fg="#FFFFFF", padx=14, pady=8,
                                  font=("Segoe UI", 10, "bold"), highlightthickness=1,
                                  highlightbackground=BORDER_SUBTLE)
        self.stats_lbl.grid(row=0, column=2, sticky="e")

        table_card = tk.Frame(self, bg=BG_CARD, padx=16, pady=16, highlightthickness=1,
                              highlightbackground=BORDER_SUBTLE)
        table_card.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        table_card.grid_columnconfigure(0, weight=1)
        table_card.grid_rowconfigure(1, weight=1)

        self.header_canvas = tk.Canvas(table_card, height=44, bg=BG_CARD, highlightthickness=0)
        self.header_canvas.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.header_canvas.bind("<Configure>", lambda e: self.refresh())

        self.body_canvas = tk.Canvas(table_card, bg=BG_CARD_INNER, highlightthickness=0)
        self.body_canvas.grid(row=1, column=0, sticky="nsew")

        vscroll = tk.Scrollbar(table_card, orient="vertical", command=self.body_canvas.yview)
        vscroll.grid(row=1, column=1, sticky="ns")
        self.body_canvas.configure(yscrollcommand=vscroll.set)

        self.body_canvas.bind("<Configure>", lambda e: self.refresh())
        self.body_canvas.bind("<MouseWheel>", self._on_mousewheel)

        self.refresh()

    def _switch_algo(self, algo):
        self.app.select_algorithm(algo)
        self.refresh()

    def _on_mousewheel(self, event):
        self.body_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def refresh(self):
        if not self.winfo_exists():
            return
        algo = self.app.selected_algorithm.get()
        for name, pill in self.pop_pills.items():
            pill.set_active(name == algo)

        if algo not in self.app.results:
            return

        trace, hits, faults, hit_pct, fault_pct, final_frames = self.app.results[algo]
        frame_count = int(self.app.frames_var.get())
        final_str = ", ".join(str(x) for x in (final_frames + ["—"] * (frame_count - len(final_frames))))
        self.sub_lbl.configure(
            text=f"Algorithm: {algo}  •  Frames: {frame_count}  •  Final Frames: [{final_str}]"
        )
        self.stats_lbl.configure(
            text=f"Faults: {faults}  |  Hits: {hits}  |  Ratio: {hit_pct:.0f}% / {fault_pct:.0f}%"
        )

        w = self.body_canvas.winfo_width() or 1120
        render_trace_header(self.header_canvas, w, 44, frame_count, font_size=11)
        render_trace_rows(self.body_canvas, w, trace, frame_count, row_h=52, font_size=11)


# ==============================================================================
# MAIN APPLICATION
# ==============================================================================
class PageReplacementApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Page Replacement Simulator — FIFO, LRU, Optimal")
        self.root.geometry("1460x880")
        self.root.minsize(1220, 780)
        self.root.configure(bg=BG_MAIN)

        self.selected_algorithm = tk.StringVar(value="FIFO")
        self.pages_var = tk.StringVar(value="1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5")
        self.frames_var = tk.IntVar(value=3)
        self.results = {}
        self.popout_win = None

        self.algo_descriptions = {
            "FIFO": "Replace the page that has been in memory the longest.",
            "LRU": "Replace the page that has not been used for the longest period of time.",
            "Optimal": "Replace the page that will not be used for the longest period of time."
        }

        self.build_ui()
        self.run_simulation()

    def build_ui(self):
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        # ----------------------------------------------------------------------
        # LEFT SIDEBAR
        # ----------------------------------------------------------------------
        self.sidebar = tk.Canvas(self.root, width=230, bg=BG_SIDEBAR, highlightthickness=0)
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.bind("<Configure>", self._draw_sidebar_art)

        self.nav_sim = PillButton(self.sidebar, text="Simulator", icon="play", width=190, height=44,
                                  bg_parent=BG_SIDEBAR, active=True, command=self.show_simulator)
        self.sidebar.create_window(115, 295, window=self.nav_sim)

        self.about_btn = self._create_sidebar_link(350, "i", "About", self.show_about)
        self.help_btn = self._create_sidebar_link(396, "?", "Help", self.show_help)

        # ----------------------------------------------------------------------
        # MAIN CONTENT CANVAS
        # ----------------------------------------------------------------------
        self.bg_canvas = tk.Canvas(self.root, bg=BG_MAIN, highlightthickness=0)
        self.bg_canvas.grid(row=0, column=1, sticky="nsew")
        self.bg_canvas.bind("<Configure>", self._draw_main_background)

        self.workspace = tk.Frame(self.bg_canvas, bg=BG_MAIN)
        self.ws_window = self.bg_canvas.create_window((0, 0), window=self.workspace, anchor="nw")

        self.workspace.grid_columnconfigure(0, weight=62)
        self.workspace.grid_columnconfigure(1, weight=38)
        self.workspace.grid_rowconfigure(2, weight=1)

        # ----------------------------------------------------------------------
        # 1. HEADER BANNER
        # ----------------------------------------------------------------------
        header_row = tk.Frame(self.workspace, bg=BG_MAIN)
        header_row.grid(row=0, column=0, columnspan=2, sticky="ew", padx=28, pady=(22, 14))
        header_row.grid_columnconfigure(0, weight=1)

        title_box = tk.Canvas(header_row, height=84, bg=BG_MAIN, highlightthickness=0)
        title_box.grid(row=0, column=0, sticky="ew")
        title_box.create_text(2, 22, text="Page Replacement", anchor="w", fill="#FFFFFF",
                              font=("Segoe UI", 26, "bold"))
        title_box.create_text(2, 56, text="FIFO, LRU, Optimal", anchor="w", fill="#7366FF",
                              font=("Segoe UI", 18, "bold"))
        draw_gradient_pill(title_box, 2, 74, 110, 80, "#5046E5", "#7B8CFF")

        info_badge = tk.Canvas(header_row, width=290, height=66, bg=BG_MAIN, highlightthickness=0)
        info_badge.grid(row=0, column=1, sticky="e")
        draw_rounded_rect(info_badge, 2, 2, 288, 64, 16, fill="#161C3E", outline=BORDER_SUBTLE, width=1.2)
        draw_icon(info_badge, "laptop", 36, 33, size=24, color="#8377FF")
        info_badge.create_text(68, 24, text="Simulate and compare page", anchor="w",
                               fill=TEXT_SECONDARY, font=("Segoe UI", 9))
        info_badge.create_text(68, 42, text="replacement algorithms.", anchor="w",
                               fill=TEXT_SECONDARY, font=("Segoe UI", 9))

        # ----------------------------------------------------------------------
        # 2. TOP ROW: INPUT CARD & SELECT ALGORITHM CARD
        # ----------------------------------------------------------------------
        self.input_card = GlassCard(self.workspace, title="Input", icon="gear", tab_mode=True, height=225)
        self.input_card.grid(row=1, column=0, sticky="nsew", padx=(28, 12), pady=(0, 16))
        in_body = self.input_card.inner
        in_body.grid_columnconfigure(0, weight=3)
        in_body.grid_columnconfigure(1, weight=0)
        in_body.grid_columnconfigure(2, weight=2)

        left_in = tk.Frame(in_body, bg=BG_CARD)
        left_in.grid(row=0, column=0, sticky="nsew", padx=(4, 14))

        lbl_row1 = tk.Canvas(left_in, height=22, bg=BG_CARD, highlightthickness=0)
        lbl_row1.pack(fill="x")
        draw_icon(lbl_row1, "list", 10, 11, size=14, color="#A89BFF")
        lbl_row1.create_text(26, 11, text="Page Reference String:", anchor="w", fill="#FFFFFF",
                             font=("Segoe UI", 10, "bold"))

        entry_wrap = tk.Canvas(left_in, height=42, bg=BG_CARD, highlightthickness=0)
        entry_wrap.pack(fill="x", pady=(6, 4))
        entry_wrap.bind("<Configure>", lambda e: self._draw_input_box(entry_wrap, e.width, e.height))

        self.pages_entry = tk.Entry(entry_wrap, textvariable=self.pages_var, bg=BG_CARD_INNER, fg="#FFFFFF",
                                    insertbackground="#FFFFFF", relief="flat", font=("Segoe UI", 11))
        self.pages_entry.bind("<Return>", lambda e: self.run_simulation())
        entry_wrap.create_window(12, 21, window=self.pages_entry, anchor="w", width=270)

        tk.Label(left_in, text="Example: 1, 2, 3, 4, 1, 2, 5", bg=BG_CARD, fg=TEXT_MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w")

        tk.Frame(in_body, bg=BORDER_SUBTLE, width=1).grid(row=0, column=1, sticky="ns", pady=6)

        right_in = tk.Frame(in_body, bg=BG_CARD)
        right_in.grid(row=0, column=2, sticky="nsew", padx=(14, 4))

        lbl_row2 = tk.Canvas(right_in, height=22, bg=BG_CARD, highlightthickness=0)
        lbl_row2.pack(fill="x")
        draw_icon(lbl_row2, "layers", 10, 11, size=14, color="#A89BFF")
        lbl_row2.create_text(26, 11, text="Number of Frames:", anchor="w", fill="#FFFFFF",
                             font=("Segoe UI", 10, "bold"))

        spin_wrap = tk.Canvas(right_in, height=42, bg=BG_CARD, highlightthickness=0)
        spin_wrap.pack(fill="x", pady=(6, 4))
        spin_wrap.bind("<Configure>", lambda e: self._draw_stepper_box(spin_wrap, e.width, e.height))

        self.run_btn = PillButton(in_body, text="Run Simulation", icon="play", width=320, height=44,
                                  bg_parent=BG_CARD, active=True, command=self.run_simulation)
        self.run_btn.grid(row=1, column=0, columnspan=3, pady=(14, 0))

        self.algo_card = GlassCard(self.workspace, title="Select Algorithm", icon="chip", tab_mode=True, height=225)
        self.algo_card.grid(row=1, column=1, sticky="nsew", padx=(12, 28), pady=(0, 16))
        al_body = self.algo_card.inner
        al_body.grid_columnconfigure((0, 1, 2), weight=1)

        self.top_algo_tiles = {}
        algo_icons = {"FIFO": "db", "LRU": "clock", "Optimal": "star"}
        for idx, algo in enumerate(("FIFO", "LRU", "Optimal")):
            tile = AlgoTileButton(al_body, algo=algo, icon=algo_icons[algo], command=self.select_algorithm)
            tile.grid(row=0, column=idx, sticky="ew", padx=4)
            self.top_algo_tiles[algo] = tile

        self.desc_canvas = tk.Canvas(al_body, height=62, bg=BG_CARD, highlightthickness=0)
        self.desc_canvas.grid(row=1, column=0, columnspan=3, sticky="ew", padx=4, pady=(12, 0))
        self.desc_canvas.bind("<Configure>", lambda e: self._draw_desc_box())

        # ----------------------------------------------------------------------
        # 3. BOTTOM ROW: SIMULATION RESULT & SUMMARY CARD
        # ----------------------------------------------------------------------
        self.result_card = GlassCard(self.workspace, title="Simulation Result", icon="bars", tab_mode=False, height=430)
        self.result_card.grid(row=2, column=0, sticky="nsew", padx=(28, 12), pady=(0, 24))

        self.popout_btn = PillButton(
            self.result_card, text="Pop Out", icon="expand", width=116, height=30,
            bg_parent=BG_CARD, active=False, font_size=9, command=self.open_popout
        )
        self.result_card.bind("<Configure>", self._position_popout_btn, add="+")

        res_body = self.result_card.inner
        res_body.grid_columnconfigure((0, 1, 2), weight=1)
        res_body.grid_rowconfigure(1, weight=1)

        self.tab_pills = {}
        for idx, algo in enumerate(("FIFO", "LRU", "Optimal")):
            pill = PillButton(res_body, text=algo, icon=algo_icons[algo], width=180, height=36,
                              bg_parent=BG_CARD, active=(algo == "FIFO"),
                              command=lambda a=algo: self.select_algorithm(a))
            pill.grid(row=0, column=idx, sticky="ew", padx=4, pady=(0, 12))
            self.tab_pills[algo] = pill

        table_container = tk.Frame(res_body, bg=BG_CARD)
        table_container.grid(row=1, column=0, columnspan=3, sticky="nsew", padx=4)
        table_container.grid_columnconfigure(0, weight=1)
        table_container.grid_rowconfigure(1, weight=1)

        self.table_header = tk.Canvas(table_container, height=38, bg=BG_CARD, highlightthickness=0)
        self.table_header.grid(row=0, column=0, sticky="ew")
        self.table_header.bind("<Configure>", lambda e: self._draw_table_header())

        self.table_canvas = tk.Canvas(table_container, bg=BG_CARD_INNER, highlightthickness=0)
        self.table_canvas.grid(row=1, column=0, sticky="nsew")
        self.table_canvas.bind("<Configure>", lambda e: self._redraw_trace_rows())
        self.table_canvas.bind("<MouseWheel>", self._on_mousewheel)

        self.summary_card = GlassCard(self.workspace, title="Summary", icon="trophy", tab_mode=False, height=430)
        self.summary_card.grid(row=2, column=1, sticky="nsew", padx=(12, 28), pady=(0, 24))
        sum_body = self.summary_card.inner
        sum_body.grid_columnconfigure(0, weight=1)
        sum_body.grid_rowconfigure((0, 1, 2, 3), weight=1)

        self.summary_boxes = {}
        metrics_spec = [
            ("faults", "Page Faults", "!", STATUS_RED, "0"),
            ("hits", "Page Hits", "✓", STATUS_GREEN, "0"),
            ("ratio", "Hit / Fault Ratio", "bars", ACCENT_PURPLE_LIGHT, "0% / 100%"),
            ("final", "Final Frames", "layers", PILL_BLUE, "—"),
        ]
        for row_idx, (key, title, symbol, badge_color, default_val) in enumerate(metrics_spec):
            box = tk.Canvas(sum_body, height=76, bg=BG_CARD, highlightthickness=0)
            box.grid(row=row_idx, column=0, sticky="ew", padx=4, pady=4)
            self.summary_boxes[key] = {
                "canvas": box,
                "title": title,
                "symbol": symbol,
                "color": badge_color,
                "value": default_val
            }
            box.bind("<Configure>", lambda e, k=key: self._draw_metric_card(k))

        self._sync_algo_ui("FIFO")

    def _position_popout_btn(self, event):
        self.result_card.delete("popout_win")
        self.result_card.create_window(event.width - 22, 28, window=self.popout_btn, anchor="e", tags="popout_win")

    def open_popout(self):
        if self.popout_win and self.popout_win.winfo_exists():
            self.popout_win.lift()
            self.popout_win.focus_force()
            self.popout_win.refresh()
            return
        self.popout_win = SimulationPopoutWindow(self)

    # ==========================================================================
    # CUSTOM DRAWING ROUTINES
    # ==========================================================================
    def _create_sidebar_link(self, y_pos, badge_char, label, command):
        c = tk.Canvas(self.sidebar, width=190, height=36, bg=BG_SIDEBAR, highlightthickness=0, cursor="hand2")
        c.create_oval(14, 8, 34, 28, fill="#585499", outline="")
        c.create_text(24, 18, text=badge_char, fill="#FFFFFF", font=("Segoe UI", 10, "bold"))
        c.create_text(48, 18, text=label, anchor="w", fill=TEXT_SECONDARY, font=("Segoe UI", 11))
        c.bind("<Button-1>", lambda e: command())
        c.bind("<Enter>", lambda e: c.itemconfig(3, fill="#FFFFFF"))
        c.bind("<Leave>", lambda e: c.itemconfig(3, fill=TEXT_SECONDARY))
        self.sidebar.create_window(115, y_pos, window=c)
        return c

    def _draw_sidebar_art(self, event):
        c = self.sidebar
        w, h = event.width, event.height
        c.delete("art")

        c.create_oval(-60, -70, 140, 85, fill="#4A38B8", outline="", tags="art")
        c.create_oval(-80, -90, 110, 65, fill="#6C4CE6", outline="", tags="art")

        draw_icon(c, "chip", w / 2, 108, size=62, color="#9D94FF")
        c.create_text(w / 2, 168, text="Page", fill="#FFFFFF", font=("Segoe UI", 16, "bold"), tags="art")
        c.create_text(w / 2, 194, text="Replacement", fill="#FFFFFF", font=("Segoe UI", 16, "bold"), tags="art")
        c.create_text(w / 2, 220, text="Simulator", fill="#FFFFFF", font=("Segoe UI", 16, "bold"), tags="art")
        c.create_text(w / 2, 246, text="FIFO • LRU • Optimal", fill=TEXT_SECONDARY, font=("Segoe UI", 9), tags="art")
        c.create_line(35, 266, w - 35, 266, fill="#262B5C", width=1, tags="art")

        sy = h - 180
        c.create_polygon([w / 2, sy + 20, w / 2 + 78, sy + 64, w / 2, sy + 108, w / 2 - 78, sy + 64],
                         fill="#281F66", outline="#8B5CF6", width=2, tags="art")
        for tier in (0, -24):
            ty = sy + tier + 34
            c.create_polygon([w / 2, ty - 22, w / 2 + 54, ty + 6, w / 2, ty + 34, w / 2 - 54, ty + 6],
                             fill="#4A47A3", outline="#7C77E6", width=1.5, tags="art")
            c.create_polygon([w / 2 - 54, ty + 6, w / 2, ty + 34, w / 2, ty + 50, w / 2 - 54, ty + 22],
                             fill="#2D2B6E", outline="#5A55B8", width=1, tags="art")
            c.create_polygon([w / 2, ty + 34, w / 2 + 54, ty + 6, w / 2 + 54, ty + 22, w / 2, ty + 50],
                             fill="#1F1D52", outline="#464299", width=1, tags="art")
            for dot in (-36, -24, -12):
                c.create_oval(w / 2 + dot, ty + 22 + dot * 0.45, w / 2 + dot + 4, ty + 26 + dot * 0.45,
                              fill="#5CE1E6", outline="", tags="art")

        c.create_text(w / 2, h - 42, text="Python • OS Concepts", fill=TEXT_SECONDARY,
                      font=("Segoe UI", 9, "bold"), tags="art")
        c.create_text(w / 2, h - 24, text="Learn. Simulate. Understand.", fill=TEXT_MUTED,
                      font=("Segoe UI", 8, "italic"), tags="art")
        c.create_line(w - 1, 0, w - 1, h, fill="#222854", width=1, tags="art")

    def _draw_main_background(self, event):
        w, h = event.width, event.height
        c = self.bg_canvas
        c.delete("bg_decor")

        lines = [
            [(w * 0.48, 35), (w * 0.62, 35), (w * 0.66, 15), (w * 0.78, 15)],
            [(w * 0.54, 65), (w * 0.68, 65), (w * 0.72, 95), (w * 0.85, 95)],
            [(w * 0.60, 115), (w * 0.75, 115), (w * 0.80, 145), (w * 0.96, 145)],
        ]
        for pts in lines:
            flat = [coord for pt in pts for coord in pt]
            c.create_line(*flat, fill="#1D2554", width=2, tags="bg_decor")
            c.create_oval(pts[-1][0] - 3, pts[-1][1] - 3, pts[-1][0] + 3, pts[-1][1] + 3,
                          fill="#2D3A7A", outline="", tags="bg_decor")

        c.create_oval(w - 180, 140, w + 120, 460, fill="#1E286B", outline="", tags="bg_decor")
        c.create_oval(w - 220, h - 140, w + 80, h + 120, fill="#2A2270", outline="", tags="bg_decor")

        c.itemconfig(self.ws_window, width=w, height=h)
        c.tag_lower("bg_decor")

    def _draw_input_box(self, canvas, w, h):
        canvas.delete("box")
        draw_rounded_rect(canvas, 1, 1, w - 1, h - 1, 10, fill=BG_CARD_INNER,
                          outline="#4A4E8A", width=1.4, tags="box")
        canvas.tag_lower("box")

    def _draw_stepper_box(self, canvas, w, h):
        canvas.delete("all")
        draw_rounded_rect(canvas, 1, 1, w - 1, h - 1, 10, fill=BG_CARD_INNER,
                          outline="#4A4E8A", width=1.4)
        canvas.create_text(18, h / 2, text=str(self.frames_var.get()), anchor="w",
                           fill="#FFFFFF", font=("Segoe UI", 12, "bold"))

        ux, uy = w - 22, h * 0.34
        dx, dy = w - 22, h * 0.68
        up_id = canvas.create_text(ux, uy, text="⌃", fill="#A89BFF", font=("Segoe UI", 12, "bold"))
        dn_id = canvas.create_text(dx, dy, text="⌄", fill="#A89BFF", font=("Segoe UI", 12, "bold"))

        canvas.tag_bind(up_id, "<Button-1>", lambda e: self._step_frames(1, canvas, w, h))
        canvas.tag_bind(dn_id, "<Button-1>", lambda e: self._step_frames(-1, canvas, w, h))

    def _step_frames(self, delta, canvas, w, h):
        val = max(1, min(20, self.frames_var.get() + delta))
        self.frames_var.set(val)
        self._draw_stepper_box(canvas, w, h)
        self.run_simulation()

    def _draw_desc_box(self):
        c = self.desc_canvas
        w = c.winfo_width() or 340
        h = c.winfo_height() or 62
        c.delete("all")
        algo = self.selected_algorithm.get()

        draw_rounded_rect(c, 1, 1, w - 1, h - 1, 12, fill="#161C3E", outline=BORDER_SUBTLE, width=1.2)
        draw_icon(c, "bulb", 26, h / 2, size=22)
        c.create_text(50, 20, text=algo, anchor="w", fill="#FFFFFF", font=("Segoe UI", 10, "bold"))
        c.create_text(50, 41, text=self.algo_descriptions[algo], anchor="w",
                      fill=TEXT_SECONDARY, font=("Segoe UI", 9), width=w - 64)

    def _draw_metric_card(self, key):
        info = self.summary_boxes[key]
        c = info["canvas"]
        w = c.winfo_width() or 300
        h = c.winfo_height() or 76
        c.delete("all")

        draw_rounded_rect(c, 1, 1, w - 1, h - 1, 14, fill="#161C3E", outline=BORDER_SUBTLE, width=1.2)

        cx, cy, r = 40, h / 2, 19
        c.create_oval(cx - r, cy - r, cx + r, cy + r, fill=info["color"], outline="")
        if info["symbol"] in ("bars", "layers"):
            draw_icon(c, info["symbol"], cx, cy, size=16, color="#FFFFFF")
        else:
            c.create_text(cx, cy, text=info["symbol"], fill="#FFFFFF", font=("Segoe UI", 14, "bold"))

        c.create_text(74, h * 0.30, text=info["title"], anchor="w", fill=TEXT_SECONDARY, font=("Segoe UI", 9))
        val_font = 15 if key == "final" else 19
        c.create_text(74, h * 0.66, text=info["value"], anchor="w", fill="#FFFFFF",
                      font=("Segoe UI", val_font, "bold"))

    def _draw_table_header(self):
        w = self.table_header.winfo_width() or 640
        h = self.table_header.winfo_height() or 38
        render_trace_header(self.table_header, w, h, int(self.frames_var.get()), font_size=10)

    def _redraw_trace_rows(self):
        w = self.table_canvas.winfo_width() or 640
        algo = self.selected_algorithm.get()
        if algo not in self.results:
            return
        trace, _, _, _, _, _ = self.results[algo]
        render_trace_rows(self.table_canvas, w, trace, int(self.frames_var.get()), row_h=44, font_size=10)

    def _on_mousewheel(self, event):
        self.table_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ==========================================================================
    # INTERACTIVITY & SIMULATION CONTROLLER
    # ==========================================================================
    def _sync_algo_ui(self, algorithm):
        for algo, tile in self.top_algo_tiles.items():
            tile.set_selected(algo == algorithm)
        for algo, pill in self.tab_pills.items():
            pill.set_active(algo == algorithm)
        self._draw_desc_box()

    def select_algorithm(self, algorithm):
        self.selected_algorithm.set(algorithm)
        self._sync_algo_ui(algorithm)
        if self.results:
            self.display_result(algorithm)

    def run_simulation(self):
        try:
            pages = parse_reference_string(self.pages_var.get())
            frame_count = int(self.frames_var.get())
            if not 1 <= frame_count <= 20:
                raise ValueError("Number of frames must be between 1 and 20.")
        except (ValueError, tk.TclError) as exc:
            messagebox.showerror("Invalid Input", str(exc))
            return

        self.results = {}
        for algorithm in ("FIFO", "LRU", "Optimal"):
            self.results[algorithm] = simulate(pages, frame_count, algorithm)

        self.display_result(self.selected_algorithm.get())

    def display_result(self, algorithm):
        _, hits, faults, hit_pct, fault_pct, final_frames = self.results[algorithm]
        self._draw_table_header()
        self._redraw_trace_rows()

        frame_count = int(self.frames_var.get())
        padded_final = final_frames + ["—"] * (frame_count - len(final_frames))
        final_text = "[ " + "  |  ".join(str(x) for x in padded_final) + " ]"

        self.summary_boxes["faults"]["value"] = str(faults)
        self.summary_boxes["hits"]["value"] = str(hits)
        self.summary_boxes["ratio"]["value"] = f"{hit_pct:.0f}% / {fault_pct:.0f}%"
        self.summary_boxes["final"]["value"] = final_text

        for key in self.summary_boxes:
            self._draw_metric_card(key)

        if self.popout_win and self.popout_win.winfo_exists():
            self.popout_win.refresh()

    def show_simulator(self):
        pass

    def show_about(self):
        messagebox.showinfo(
            "About",
            "Page Replacement Simulator\n\n"
            "Demonstrates three operating-system page replacement algorithms:\n"
            "• FIFO — replaces the page that entered memory earliest.\n"
            "• LRU — replaces the page that was least recently used.\n"
            "• Optimal — replaces the page whose next use is farthest in the future."
        )

    def show_help(self):
        messagebox.showinfo(
            "Help",
            "How to use:\n"
            "1. Enter page numbers separated by commas or spaces.\n"
            "2. Choose the number of page frames (1–20) using the up/down arrows.\n"
            "3. Click Run Simulation (or press Enter).\n"
            "4. Switch between FIFO, LRU, and Optimal—or click Pop Out for an expanded view."
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = PageReplacementApp(root)
    root.mainloop()
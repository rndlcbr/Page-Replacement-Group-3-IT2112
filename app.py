"""
Main dashboard window and enlarged pop-out trace view.
"""

import tkinter as tk
from tkinter import messagebox
from theme import (
    BG_MAIN, BG_SIDEBAR, BG_CARD, BG_CARD_INNER, BORDER_SUBTLE,
    ACCENT_PURPLE_LIGHT, TEXT_SECONDARY, TEXT_MUTED,
    PILL_BLUE, STATUS_RED, STATUS_GREEN, ALGO_DESCRIPTIONS
)
from algorithms import parse_reference_string, simulate
from ui_components import (
    draw_rounded_rect, draw_gradient_pill, draw_icon,
    render_trace_header, render_trace_rows,
    PillButton, AlgoTileButton, GlassCard
)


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

        self.build_ui()
        self.run_simulation()

    def build_ui(self):
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        # LEFT SIDEBAR
        self.sidebar = tk.Canvas(self.root, width=230, bg=BG_SIDEBAR, highlightthickness=0)
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.bind("<Configure>", self._draw_sidebar_art)

        self.nav_sim = PillButton(self.sidebar, text="Simulator", icon="play", width=190, height=44,
                                  bg_parent=BG_SIDEBAR, active=True, command=self.show_simulator)
        self.sidebar.create_window(115, 295, window=self.nav_sim)

        self.about_btn = self._create_sidebar_link(350, "i", "About", self.show_about)
        self.help_btn = self._create_sidebar_link(396, "?", "Help", self.show_help)

        # MAIN CONTENT CANVAS
        self.bg_canvas = tk.Canvas(self.root, bg=BG_MAIN, highlightthickness=0)
        self.bg_canvas.grid(row=0, column=1, sticky="nsew")
        self.bg_canvas.bind("<Configure>", self._draw_main_background)

        self.workspace = tk.Frame(self.bg_canvas, bg=BG_MAIN)
        self.ws_window = self.bg_canvas.create_window((0, 0), window=self.workspace, anchor="nw")

        self.workspace.grid_columnconfigure(0, weight=62)
        self.workspace.grid_columnconfigure(1, weight=38)
        self.workspace.grid_rowconfigure(2, weight=1)

        # 1. HEADER BANNER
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

        # 2. TOP ROW: INPUT CARD & SELECT ALGORITHM CARD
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
        self.pages_entry.bind("<space>", self._on_reference_space)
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

        # 3. BOTTOM ROW: SIMULATION RESULT & SUMMARY CARD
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

    def _on_reference_space(self, event):
        """Automatically turn a space after a number into ', '."""
        entry = self.pages_entry
        if entry.selection_present():
            entry.delete("sel.first", "sel.last")

        cursor = entry.index(tk.INSERT)
        text = entry.get()
        before = text[:cursor]

        # Ignore space at the very beginning or if ", " is already right before cursor
        if not before.strip() or before.endswith(", "):
            return "break"

        # If user typed a comma without space, just add the space
        if before.endswith(","):
            entry.insert(cursor, " ")
            return "break"

        # If the character right before cursor is a digit, insert ", "
        if before[-1].isdigit():
            entry.insert(cursor, ", ")
            return "break"

        return "break"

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
        c.create_text(50, 41, text=ALGO_DESCRIPTIONS[algo], anchor="w",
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
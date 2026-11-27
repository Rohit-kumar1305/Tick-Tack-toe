"""
Tic-Tac-Toe Pro · Modern 3D Tactile Edition with Live Theme Switching
Features:
- Tactile 3D neumorphic buttons with anti-aliased PIL rendering
- Interactive "🌙 Dark Mode" / "☀️ Light Mode" live toggle button in top bar
- Seamless palette recalculation across board, side drawers, badges, and fonts
- Center layout accurately matching the modern mobile game aesthetic:
    * XO logo
    * Pill-shaped Turn badge
    * Refresh ↻ button
    * 3D tactile grid cells with extruded bottom shadows
    * Triple score cards: X (YOU), TIES, O (CPU)
- Fullscreen support with F11 / Esc toggle
- DSA Move Stack (LIFO) visualizer & Minimax AI engine
"""

import tkinter as tk
from tkinter import ttk
import random
from datetime import datetime
from PIL import Image, ImageTk, ImageDraw
from game_logic import TicTacToeBoard, get_best_move


class Themes:
    DARK = {
        "name": "dark",
        "bg_dark": "#1A2A33",
        "panel_bg": "#192A32",
        "tile_bg": "#1F3641",
        "tile_shadow": "#10212A",
        "tile_hover": "#264453",
        "teal": "#31C3BD",
        "teal_shadow": "#118C87",
        "orange": "#F2B137",
        "orange_shadow": "#CC8B13",
        "silver": "#A8BFC9",
        "silver_shadow": "#718E9B",
        "text_dark": "#1A2A33",
        "text_light": "#F0F4FC",
        "text_muted": "#A8BFC9",
        "border": "#283C47"
    }

    LIGHT = {
        "name": "light",
        "bg_dark": "#EBF2F7",
        "panel_bg": "#FFFFFF",
        "tile_bg": "#D6E4ED",
        "tile_shadow": "#B0C5D3",
        "tile_hover": "#C5D8E4",
        "teal": "#009E97",
        "teal_shadow": "#006C67",
        "orange": "#E68A00",
        "orange_shadow": "#B86E00",
        "silver": "#7E99A8",
        "silver_shadow": "#5D7684",
        "text_dark": "#1A2A33",
        "text_light": "#1A2A33",
        "text_muted": "#566C78",
        "border": "#D0DEE7"
    }


class NeumorphicButton(tk.Canvas):
    def __init__(self, parent, theme, width=120, height=120, radius=18, shadow_height=8, command=None, **kwargs):
        self.theme = theme
        super().__init__(parent, width=width, height=height, bg=self.theme["bg_dark"],
                         highlightthickness=0, bd=0, **kwargs)
        self.w = width
        self.h = height
        self.radius = radius
        self.shadow_height = shadow_height
        self.command = command

        self.current_symbol = None
        self.is_disabled = False
        self.is_hovered = False
        self.is_winning_tile = False
        self.custom_bg = None
        self.custom_shadow = None

        self.bind("<Button-1>", self._on_click)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

        self.draw()

    def set_theme(self, new_theme):
        self.theme = new_theme
        self.configure(bg=self.theme["bg_dark"])
        self.draw()

    def _on_enter(self, e):
        if not self.is_disabled and self.current_symbol is None:
            self.is_hovered = True
            self.draw()

    def _on_leave(self, e):
        if not self.is_disabled and self.current_symbol is None:
            self.is_hovered = False
            self.draw()

    def _on_click(self, e):
        if not self.is_disabled and self.command:
            self.command()

    def set_symbol(self, symbol):
        self.current_symbol = symbol
        self.is_disabled = True
        self.draw()

    def clear(self):
        self.current_symbol = None
        self.is_disabled = False
        self.is_hovered = False
        self.is_winning_tile = False
        self.custom_bg = None
        self.custom_shadow = None
        self.draw()

    def highlight_win(self, symbol):
        self.is_winning_tile = True
        if symbol == 'X':
            self.custom_bg = self.theme["teal"]
            self.custom_shadow = self.theme["teal_shadow"]
        else:
            self.custom_bg = self.theme["orange"]
            self.custom_shadow = self.theme["orange_shadow"]
        self.draw()

    def draw(self):
        scale = 2
        W = self.w * scale
        H = self.h * scale
        R = self.radius * scale
        SH = self.shadow_height * scale

        bg_color = self.custom_bg if self.custom_bg else (
            self.theme["tile_hover"] if (self.is_hovered and not self.is_disabled) else self.theme["tile_bg"]
        )
        shadow_color = self.custom_shadow if self.custom_shadow else self.theme["tile_shadow"]

        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Bottom 3D shadow layer
        draw.rounded_rectangle([0, SH, W, H], radius=R, fill=shadow_color)
        # Top Face layer
        draw.rounded_rectangle([0, 0, W, H - SH], radius=R, fill=bg_color)

        cx = W // 2
        cy = (H - SH) // 2
        size = int(W * 0.28)

        if self.current_symbol == 'X':
            color = "#FFFFFF" if self.is_winning_tile else self.theme["teal"]
            thickness = int(14 * scale)
            draw.line([(cx - size, cy - size), (cx + size, cy + size)], fill=color, width=thickness)
            draw.line([(cx + size, cy - size), (cx - size, cy + size)], fill=color, width=thickness)
            half = thickness // 2
            for x, y in [(cx - size, cy - size), (cx + size, cy + size), (cx + size, cy - size), (cx - size, cy + size)]:
                draw.ellipse([x - half, y - half, x + half, y + half], fill=color)

        elif self.current_symbol == 'O':
            color = "#FFFFFF" if self.is_winning_tile else self.theme["orange"]
            thickness = int(14 * scale)
            draw.ellipse([cx - size, cy - size, cx + size, cy + size], outline=color, width=thickness)

        img = img.resize((self.w, self.h), Image.Resampling.LANCZOS)
        self.tk_img = ImageTk.PhotoImage(img)
        self.delete("all")
        self.create_image(0, 0, image=self.tk_img, anchor="nw")


class TactileBadge(tk.Canvas):
    def __init__(self, parent, theme, width=120, height=65, bg_type="teal",
                 title="X (YOU)", value="0", text_color=None, radius=12, shadow_height=6,
                 command=None, **kwargs):
        self.w = width
        self.h = height
        self.theme = theme
        self.bg_type = bg_type  # 'teal', 'orange', 'silver', 'tile'
        self.title = title
        self.value = value
        self.text_color_override = text_color
        self.radius = radius
        self.shadow_height = shadow_height
        self.command = command

        super().__init__(parent, width=width, height=height, bg=self.theme["bg_dark"],
                         highlightthickness=0, bd=0, **kwargs)

        if command:
            self.bind("<Button-1>", lambda e: self.command())
            self.config(cursor="hand2")

        self.draw()

    def set_theme(self, new_theme):
        self.theme = new_theme
        self.configure(bg=self.theme["bg_dark"])
        self.draw()

    def update_data(self, title=None, value=None, bg_type=None):
        if title is not None:
            self.title = title
        if value is not None:
            self.value = value
        if bg_type is not None:
            self.bg_type = bg_type
        self.draw()

    def draw(self):
        scale = 2
        W = self.w * scale
        H = self.h * scale
        R = self.radius * scale
        SH = self.shadow_height * scale

        if self.bg_type == "teal":
            bg_col = self.theme["teal"]
            sh_col = self.theme["teal_shadow"]
            txt_col = "#FFFFFF" if self.theme["name"] == "light" else self.theme["text_dark"]
        elif self.bg_type == "orange":
            bg_col = self.theme["orange"]
            sh_col = self.theme["orange_shadow"]
            txt_col = "#FFFFFF" if self.theme["name"] == "light" else self.theme["text_dark"]
        elif self.bg_type == "silver":
            bg_col = self.theme["silver"]
            sh_col = self.theme["silver_shadow"]
            txt_col = "#FFFFFF" if self.theme["name"] == "light" else self.theme["text_dark"]
        else:  # 'tile'
            bg_col = self.theme["tile_bg"]
            sh_col = self.theme["tile_shadow"]
            txt_col = self.theme["text_light"]

        if self.text_color_override:
            txt_col = self.text_color_override

        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        draw.rounded_rectangle([0, SH, W, H], radius=R, fill=sh_col)
        draw.rounded_rectangle([0, 0, W, H - SH], radius=R, fill=bg_col)

        img = img.resize((self.w, self.h), Image.Resampling.LANCZOS)
        self.tk_img = ImageTk.PhotoImage(img)
        self.delete("all")
        self.create_image(0, 0, image=self.tk_img, anchor="nw")

        cy = (self.h - self.shadow_height) // 2
        if self.title and self.value:
            self.create_text(self.w // 2, cy - 10, text=self.title, fill=txt_col, font=("Segoe UI", 9, "bold"))
            self.create_text(self.w // 2, cy + 12, text=self.value, fill=txt_col, font=("Segoe UI", 16, "bold"))
        elif self.title:
            self.create_text(self.w // 2, cy, text=self.title, fill=txt_col, font=("Segoe UI", 11, "bold"))


class ModernTactileTicTacToe:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Tic-Tac-Toe Pro · Dynamic Theme Edition")

        # Theme Configuration
        self.theme = Themes.DARK
        self.is_dark = True
        self.is_fullscreen = False

        # Game Core
        self.board = TicTacToeBoard()
        self.vs_ai = True
        self.ai_difficulty = "Unbeatable (Minimax)"
        self.scores = {'X': 0, 'O': 0, 'Ties': 0}
        self.buttons = [[None for _ in range(3)] for _ in range(3)]

        # Window state
        try:
            self.root.state('zoomed')
        except Exception:
            self.root.attributes('-fullscreen', True)
            self.is_fullscreen = True

        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.bind("<Escape>", self.exit_fullscreen)

        self._build_ui()
        self._apply_theme()
        self._update_all()

    def toggle_fullscreen(self, event=None):
        self.is_fullscreen = not self.is_fullscreen
        self.root.attributes("-fullscreen", self.is_fullscreen)

    def exit_fullscreen(self, event=None):
        if self.is_fullscreen:
            self.is_fullscreen = False
            self.root.attributes("-fullscreen", False)
            self.root.state('zoomed')

    def toggle_theme(self):
        self.is_dark = not self.is_dark
        self.theme = Themes.DARK if self.is_dark else Themes.LIGHT
        self.theme_btn.config(text="🌙 Dark Mode" if self.is_dark else "☀️ Light Mode")
        self._apply_theme()
        mode_str = "Dark Mode" if self.is_dark else "Light Mode"
        self._append_log("THEME", f"Switched theme to {mode_str}")

    def _build_ui(self):
        self.root.configure(bg=self.theme["bg_dark"])

        # Top Bar with Title, Fullscreen Hint, and Live Theme Toggle Button
        self.top_bar = tk.Frame(self.root, height=60, padx=25, pady=8)
        self.top_bar.pack(fill=tk.X)

        self.title_lbl = tk.Label(self.top_bar, text="⚡ TIC-TAC-TOE PRO", font=("Segoe UI", 16, "bold"))
        self.title_lbl.pack(side=tk.LEFT)

        top_right = tk.Frame(self.top_bar)
        top_right.pack(side=tk.RIGHT)

        self.fs_hint = tk.Label(top_right, text="[F11] Fullscreen  •  [Esc] Exit", font=("Segoe UI", 9))
        self.fs_hint.pack(side=tk.LEFT, padx=(0, 15))

        self.theme_btn = tk.Button(
            top_right, text="🌙 Dark Mode", font=("Segoe UI", 10, "bold"),
            bd=0, padx=14, pady=6, cursor="hand2", command=self.toggle_theme
        )
        self.theme_btn.pack(side=tk.LEFT)

        # Content 3-column Layout
        self.main_box = tk.Frame(self.root, padx=25, pady=12)
        self.main_box.pack(fill=tk.BOTH, expand=True)

        # 1. Left Drawer (DSA Stack + Opponent settings)
        self.left_drawer = tk.Frame(self.main_box, padx=16, pady=16, bd=0)
        self.left_drawer.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 18))
        self._build_left_drawer()

        # 2. Center Arena (Matching reference image)
        self.center_arena = tk.Frame(self.main_box, width=440)
        self.center_arena.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=8)
        self._build_center_arena()

        # 3. Right Drawer (Quick Actions + Telemetry Log)
        self.right_drawer = tk.Frame(self.main_box, padx=16, pady=16, bd=0)
        self.right_drawer.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(18, 0))
        self._build_right_drawer()

    def _build_left_drawer(self):
        self.lbl_left_title = tk.Label(self.left_drawer, text="🧠 GAME & DSA ENGINE", font=("Segoe UI", 12, "bold"))
        self.lbl_left_title.pack(anchor="w", pady=(0, 12))

        self.grp_mode = tk.LabelFrame(self.left_drawer, text=" Opponent Mode ", font=("Segoe UI", 9, "bold"), padx=12, pady=10)
        self.grp_mode.pack(fill=tk.X, pady=(0, 12))

        self.mode_var = tk.StringVar(value="AI")
        self.r_ai = tk.Radiobutton(
            self.grp_mode, text="🤖 Single Player (vs CPU)", variable=self.mode_var, value="AI",
            command=self._on_mode_change, font=("Segoe UI", 10), cursor="hand2"
        )
        self.r_ai.pack(anchor="w", pady=2)

        self.r_2p = tk.Radiobutton(
            self.grp_mode, text="👥 Two Players (Pass & Play)", variable=self.mode_var, value="2P",
            command=self._on_mode_change, font=("Segoe UI", 10), cursor="hand2"
        )
        self.r_2p.pack(anchor="w", pady=2)

        self.diff_frame = tk.Frame(self.grp_mode)
        self.diff_frame.pack(fill=tk.X, pady=(6, 2))
        self.diff_lbl = tk.Label(self.diff_frame, text="AI Algorithm Level:", font=("Segoe UI", 9))
        self.diff_lbl.pack(anchor="w")

        self.diff_var = tk.StringVar(value=self.ai_difficulty)
        self.diff_combo = ttk.Combobox(
            self.diff_frame, textvariable=self.diff_var, state="readonly",
            values=["Unbeatable (Minimax)", "Medium (Smart Balanced)", "Easy (Random)"],
            font=("Segoe UI", 9)
        )
        self.diff_combo.pack(fill=tk.X, pady=3)
        self.diff_combo.bind("<<ComboboxSelected>>", self._on_diff_change)

        # DSA Move Stack (LIFO) Box
        self.grp_dsa = tk.LabelFrame(
            self.left_drawer, text=" Graph DSA & Stack (LIFO) ", font=("Segoe UI", 9, "bold"), padx=12, pady=10
        )
        self.grp_dsa.pack(fill=tk.BOTH, expand=True)

        self.graph_info_lbl = tk.Label(
            self.grp_dsa, text="Graph: 9 Nodes • 8 3-Cliques (BFS Active)", font=("Segoe UI", 8, "bold"),
            anchor="w"
        )
        self.graph_info_lbl.pack(fill=tk.X, pady=(0, 4))

        self.stack_depth_lbl = tk.Label(self.grp_dsa, text="Stack Depth: 0 / 9 Elements", font=("Segoe UI", 9, "bold"), anchor="w")
        self.stack_depth_lbl.pack(fill=tk.X, pady=(0, 5))

        self.stack_list = tk.Listbox(self.grp_dsa, font=("Consolas", 10), bd=0, highlightthickness=1)
        self.stack_list.pack(fill=tk.BOTH, expand=True, pady=4)

        self.stack_info = tk.Label(
            self.grp_dsa, text="O(1) Push on each move. Pop operation backtracks the board state.",
            font=("Segoe UI", 8, "italic"), wraplength=210, justify="left"
        )
        self.stack_info.pack(fill=tk.X, pady=(4, 0))

    def _build_center_arena(self):
        inner = tk.Frame(self.center_arena)
        inner.pack(expand=True)
        self.center_inner = inner

        # Top Bar: Logo, Turn Indicator, Restart
        header = tk.Frame(inner)
        header.pack(fill=tk.X, pady=(0, 14))
        self.center_header = header

        logo_frame = tk.Frame(header)
        logo_frame.pack(side=tk.LEFT)
        self.logo_frame = logo_frame
        self.logo_x = tk.Label(logo_frame, text="X", font=("Segoe UI", 28, "bold"))
        self.logo_x.pack(side=tk.LEFT)
        self.logo_o = tk.Label(logo_frame, text="O", font=("Segoe UI", 28, "bold"))
        self.logo_o.pack(side=tk.LEFT, padx=(2, 0))

        self.refresh_btn = TactileBadge(
            header, self.theme, width=46, height=46, bg_type="silver",
            title="↻", value=None, radius=10, shadow_height=5, command=self._handle_restart
        )
        self.refresh_btn.pack(side=tk.RIGHT)

        self.turn_badge = TactileBadge(
            header, self.theme, width=128, height=46, bg_type="tile",
            title="X   TURN", value=None, radius=10, shadow_height=5
        )
        self.turn_badge.pack(side=tk.RIGHT, padx=12)

        # 3x3 Tactile Board
        grid_frame = tk.Frame(inner)
        grid_frame.pack(pady=8)
        self.grid_frame = grid_frame

        tile_size = 118
        for r in range(3):
            for c in range(3):
                btn = NeumorphicButton(
                    grid_frame, self.theme, width=tile_size, height=tile_size,
                    radius=18, shadow_height=8,
                    command=lambda row=r, col=c: self._handle_cell_click(row, col)
                )
                btn.grid(row=r, column=c, padx=7, pady=7)
                self.buttons[r][c] = btn

        # Bottom 3 Score Cards (Matching reference image)
        scores_row = tk.Frame(inner)
        scores_row.pack(fill=tk.X, pady=(14, 0))
        self.scores_row = scores_row

        self.badge_x = TactileBadge(
            scores_row, self.theme, width=118, height=70, bg_type="teal",
            title="X (YOU)", value="0", radius=14, shadow_height=6
        )
        self.badge_x.pack(side=tk.LEFT, padx=4)

        self.badge_ties = TactileBadge(
            scores_row, self.theme, width=118, height=70, bg_type="silver",
            title="TIES", value="0", radius=14, shadow_height=6
        )
        self.badge_ties.pack(side=tk.LEFT, padx=4)

        self.badge_o = TactileBadge(
            scores_row, self.theme, width=118, height=70, bg_type="orange",
            title="O (CPU)", value="0", radius=14, shadow_height=6
        )
        self.badge_o.pack(side=tk.LEFT, padx=4)

    def _build_right_drawer(self):
        self.lbl_right_title = tk.Label(self.right_drawer, text="⚡ QUICK ACTIONS & LOGS", font=("Segoe UI", 12, "bold"))
        self.lbl_right_title.pack(anchor="w", pady=(0, 12))

        self.grp_actions = tk.LabelFrame(self.right_drawer, text=" Match Operations ", font=("Segoe UI", 9, "bold"), padx=12, pady=10)
        self.grp_actions.pack(fill=tk.X, pady=(0, 12))

        self.btn_undo = TactileBadge(
            self.grp_actions, self.theme, width=220, height=42, bg_type="tile",
            title="↶ Undo Move (Pop Stack)", value=None, radius=8, shadow_height=5, command=self._handle_undo
        )
        self.btn_undo.pack(fill=tk.X, pady=4)

        self.btn_hint = TactileBadge(
            self.grp_actions, self.theme, width=220, height=42, bg_type="orange",
            title="💡 Get Optimal Hint", value=None, radius=8, shadow_height=5, command=self._give_hint
        )
        self.btn_hint.pack(fill=tk.X, pady=4)

        self.btn_reset_scores = TactileBadge(
            self.grp_actions, self.theme, width=220, height=42, bg_type="tile",
            title="🗑️ Reset Scores", value=None, radius=8, shadow_height=5, command=self._reset_scores
        )
        self.btn_reset_scores.pack(fill=tk.X, pady=4)

        self.grp_logs = tk.LabelFrame(self.right_drawer, text=" Live Event Stream ", font=("Segoe UI", 9, "bold"), padx=12, pady=10)
        self.grp_logs.pack(fill=tk.BOTH, expand=True)

        self.log_text = tk.Text(self.grp_logs, font=("Consolas", 9), bd=0, highlightthickness=1, height=10, wrap="word")
        self.log_text.pack(fill=tk.BOTH, expand=True)

        self._append_log("START", "System ready. Click 🌙 Dark Mode / ☀️ Light Mode anytime.")

    def _apply_theme(self):
        T = self.theme

        # Backgrounds
        self.root.configure(bg=T["bg_dark"])
        self.top_bar.configure(bg=T["panel_bg"])
        self.title_lbl.configure(bg=T["panel_bg"], fg=T["teal"])
        self.top_bar.winfo_children()[1].configure(bg=T["panel_bg"])  # top_right
        self.fs_hint.configure(bg=T["panel_bg"], fg=T["text_muted"])
        self.theme_btn.configure(
            bg=T["tile_bg"], fg=T["text_light"],
            activebackground=T["tile_hover"], activeforeground=T["text_light"]
        )

        self.main_box.configure(bg=T["bg_dark"])

        # Panels
        for p in [self.left_drawer, self.right_drawer]:
            p.configure(bg=T["panel_bg"])

        self.lbl_left_title.configure(bg=T["panel_bg"], fg=T["teal"])
        self.lbl_right_title.configure(bg=T["panel_bg"], fg=T["teal"])

        # LabelFrames
        for g in [self.grp_mode, self.grp_dsa, self.grp_actions, self.grp_logs]:
            g.configure(bg=T["panel_bg"], fg=T["silver"])

        self.r_ai.configure(bg=T["panel_bg"], fg=T["text_light"], selectcolor=T["tile_bg"], activebackground=T["panel_bg"], activeforeground=T["text_light"])
        self.r_2p.configure(bg=T["panel_bg"], fg=T["text_light"], selectcolor=T["tile_bg"], activebackground=T["panel_bg"], activeforeground=T["text_light"])
        self.diff_frame.configure(bg=T["panel_bg"])
        self.diff_lbl.configure(bg=T["panel_bg"], fg=T["text_muted"])

        self.stack_depth_lbl.configure(bg=T["panel_bg"], fg=T["orange"])
        self.stack_list.configure(bg=T["tile_bg"], fg=T["text_light"], highlightbackground=T["border"])
        self.stack_info.configure(bg=T["panel_bg"], fg=T["text_muted"])

        self.log_text.configure(bg=T["tile_bg"], fg=T["text_light"], highlightbackground=T["border"])

        # Center Arena
        self.center_arena.configure(bg=T["bg_dark"])
        self.center_inner.configure(bg=T["bg_dark"])
        self.center_header.configure(bg=T["bg_dark"])
        self.logo_frame.configure(bg=T["bg_dark"])
        self.logo_x.configure(bg=T["bg_dark"], fg=T["teal"])
        self.logo_o.configure(bg=T["bg_dark"], fg=T["orange"])
        self.grid_frame.configure(bg=T["bg_dark"])
        self.scores_row.configure(bg=T["bg_dark"])

        # Badges and Buttons
        for row in range(3):
            for col in range(3):
                self.buttons[row][col].set_theme(T)

        for badge in [self.turn_badge, self.refresh_btn, self.badge_x, self.badge_ties, self.badge_o,
                      self.btn_undo, self.btn_hint, self.btn_reset_scores]:
            badge.set_theme(T)

        self._update_all()

    def _on_mode_change(self):
        self.vs_ai = (self.mode_var.get() == "AI")
        mode_str = "Single Player (vs CPU)" if self.vs_ai else "Two Players (Pass & Play)"
        self.badge_o.update_data(title="O (CPU)" if self.vs_ai else "O (PLAYER 2)")
        self._append_log("MODE", f"Switched to {mode_str}")
        self._handle_restart()

    def _on_diff_change(self, event=None):
        self.ai_difficulty = self.diff_var.get()
        self._append_log("AI_DIFF", f"Difficulty set to: {self.ai_difficulty}")

    def _handle_cell_click(self, row: int, col: int):
        if self.board.is_game_over() or not self.board.is_valid_move(row, col):
            return

        curr = self.board.current_player
        self.board.make_move(row, col)
        self.buttons[row][col].set_symbol(curr)
        self._append_log("MOVE", f"Player {curr} -> Cell ({row + 1}, {col + 1})")

        if self._evaluate_game_status():
            return

        self._update_all()

        if self.vs_ai and self.board.current_player == 'O':
            self.turn_badge.update_data(title="CPU THINKING...", bg_type="tile")
            self.root.after(260, self._ai_turn)

    def _ai_turn(self):
        if self.board.is_game_over():
            return

        move = self._get_ai_move()
        if move:
            r, c = move
            p = self.board.current_player
            self.board.make_move(r, c)
            self.buttons[r][c].set_symbol(p)
            self._append_log("CPU_MOVE", f"CPU ({p}) -> Cell ({r + 1}, {c + 1})")
            if not self._evaluate_game_status():
                self._update_all()

    def _get_ai_move(self):
        diff = self.ai_difficulty
        available = self.board.get_available_moves()
        if not available:
            return None

        if diff == "Easy (Random)":
            return random.choice(available)
        elif diff == "Medium (Smart Balanced)":
            if random.random() < 0.6:
                return get_best_move(self.board, 'O')
            return random.choice(available)
        else:
            return get_best_move(self.board, 'O')

    def _evaluate_game_status(self) -> bool:
        winner, win_cells = self.board.check_winner()

        if winner:
            self.scores[winner] += 1
            self._update_scoreboard()
            self._append_log("WIN", f"Player {winner} Won! Path: {win_cells}")

            win_bg = "teal" if winner == 'X' else "orange"
            self.turn_badge.update_data(title=f"{winner} WINS!", bg_type=win_bg)

            for r, c in win_cells:
                self.buttons[r][c].highlight_win(winner)

            self._update_stack_view()
            return True

        if self.board.is_draw():
            self.scores['Ties'] += 1
            self._update_scoreboard()
            self._append_log("TIE", "Match concluded with a Tie.")
            self.turn_badge.update_data(title="ROUND TIED", bg_type="silver")
            self._update_stack_view()
            return True

        return False

    def _handle_undo(self):
        if self.board.move_count == 0:
            self._append_log("STACK", "Undo rejected: Stack empty.")
            return

        if self.vs_ai:
            m1 = self.board.undo_move()
            m2 = self.board.undo_move()
            for m in [m1, m2]:
                if m:
                    r, c, p = m
                    self.buttons[r][c].clear()
                    self._append_log("UNDO", f"Reverted move P{p} at ({r + 1}, {c + 1})")
        else:
            m = self.board.undo_move()
            if m:
                r, c, p = m
                self.buttons[r][c].clear()
                self._append_log("UNDO", f"Reverted move P{p} at ({r + 1}, {c + 1})")

        self._enable_remaining_cells()
        self._update_all()

    def _enable_remaining_cells(self):
        for r in range(3):
            for c in range(3):
                if self.board.board[r][c] == self.board.EMPTY:
                    self.buttons[r][c].clear()

    def _give_hint(self):
        if self.board.is_game_over():
            return
        p = self.board.current_player
        best = get_best_move(self.board, p)
        if best:
            r, c = best
            self._append_log("HINT", f"Minimax suggests Cell ({r + 1}, {c + 1}) for Player {p}")
            self.buttons[r][c].custom_bg = self.theme["orange"] if p == 'O' else self.theme["teal"]
            self.buttons[r][c].draw()
            self.root.after(550, lambda: self._restore_cell(r, c))

    def _restore_cell(self, r, c):
        if self.board.board[r][c] == self.board.EMPTY:
            self.buttons[r][c].custom_bg = None
            self.buttons[r][c].draw()

    def _handle_restart(self):
        self.board.reset()
        for r in range(3):
            for c in range(3):
                self.buttons[r][c].clear()
        self._append_log("RESTART", "Board reset for new match.")
        self._update_all()

    def _reset_scores(self):
        self.scores = {'X': 0, 'O': 0, 'Ties': 0}
        self._update_scoreboard()
        self._append_log("SCORE_RESET", "Scores cleared.")

    def _update_scoreboard(self):
        self.badge_x.update_data(value=str(self.scores['X']))
        self.badge_ties.update_data(value=str(self.scores['Ties']))
        self.badge_o.update_data(value=str(self.scores['O']))

    def _update_turn_display(self):
        if self.board.is_game_over():
            return
        curr = self.board.current_player
        self.turn_badge.update_data(title=f"{curr}   TURN", bg_type="tile")

    def _update_stack_view(self):
        self.stack_list.delete(0, tk.END)
        moves = list(reversed(self.board.move_stack._stack))
        depth = len(moves)
        self.stack_depth_lbl.config(text=f"Stack Depth: {depth} / 9 Elements")

        if depth == 0:
            self.stack_list.insert(tk.END, "  [Stack Empty - Ready for Move 1]")
        else:
            for i, (r, c, p) in enumerate(moves):
                prefix = "▶ [TOP] " if i == 0 else f"  [{depth - i}]   "
                self.stack_list.insert(tk.END, f"{prefix}P{p} -> Cell({r + 1},{c + 1})")

    def _update_all(self):
        self._update_turn_display()
        self._update_stack_view()
        self._update_scoreboard()

    def _append_log(self, tag: str, msg: str):
        now = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{now}] [{tag}] {msg}\n")
        self.log_text.see(tk.END)


def main():
    root = tk.Tk()
    app = ModernTactileTicTacToe(root)
    root.mainloop()


if __name__ == "__main__":
    main()

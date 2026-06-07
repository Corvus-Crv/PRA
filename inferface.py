"""
俄罗斯方块 - 主界面模块
使用 tkinter 实现图形界面：
  - 左侧：游戏主框体（10x20 网格）
  - 右上：分数显示框
  - 右下：下一个图形预览框
"""

import tkinter as tk
from tkinter import messagebox
from game import (
    TetrisGame, BOARD_WIDTH, BOARD_HEIGHT,
    TETROMINO_COLORS, TETROMINOES
)


# ========== 界面常量 ==========
CELL_SIZE = 30              # 每个格子的像素大小
BOARD_PIXEL_W = BOARD_WIDTH * CELL_SIZE    # 300
BOARD_PIXEL_H = BOARD_HEIGHT * CELL_SIZE   # 600
SIDEBAR_WIDTH = 200         # 右侧信息栏宽度
PADDING = 20                # 内边距
PREVIEW_CELL_SIZE = 25      # 预览区格子大小
TICK_INTERVAL = 500         # 初始下落间隔（毫秒）

# 颜色常量
BG_COLOR = '#1A1A2E'        # 主背景深蓝黑
BOARD_BG = '#0F0F1A'        # 游戏面板背景
GRID_COLOR = '#2A2A4A'      # 网格线颜色
TEXT_COLOR = '#E0E0E0'      # 文字颜色
ACCENT_COLOR = '#E94560'    # 强调色（红）
PANEL_BG = '#16213E'        # 右侧面板背景
BORDER_COLOR = '#0F3460'    # 边框颜色
GHOST_COLOR = '#3A3A5A'     # 幽灵方块颜色


class TetrisInterface:
    """俄罗斯方块主界面类"""

    def __init__(self):
        self.game = TetrisGame()

        # 主窗口
        self.root = tk.Tk()
        self.root.title('俄罗斯方块 — Tetris')
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        # 让窗口居中显示
        total_w = BOARD_PIXEL_W + SIDEBAR_WIDTH + PADDING * 3
        total_h = BOARD_PIXEL_H + PADDING * 2
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w - total_w) // 2
        y = (screen_h - total_h) // 2
        self.root.geometry(f'{total_w}x{total_h}+{x}+{y}')

        # 绑定键盘事件
        self.root.bind('<KeyPress>', self._on_key_press)

        # 构建界面
        self._build_ui()

        # 启动游戏循环
        self._game_tick()

    def _build_ui(self) -> None:
        """构建完整界面布局"""
        # === 主容器 ===
        main_frame = tk.Frame(self.root, bg=BG_COLOR)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=PADDING, pady=PADDING)

        # === 左侧：游戏主框体 ===
        left_frame = tk.Frame(
            main_frame, bg=BOARD_BG,
            highlightbackground=BORDER_COLOR, highlightthickness=2,
        )
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH)

        # 游戏标题
        title_label = tk.Label(
            left_frame, text='俄 罗 斯 方 块', font=('Microsoft YaHei', 13, 'bold'),
            fg=ACCENT_COLOR, bg=BOARD_BG,
        )
        title_label.pack(pady=(6, 0))

        # 游戏画布
        self.canvas = tk.Canvas(
            left_frame, width=BOARD_PIXEL_W, height=BOARD_PIXEL_H,
            bg=BOARD_BG, highlightthickness=0,
        )
        self.canvas.pack(padx=PADDING, pady=(4, PADDING))

        # === 右侧：信息面板 ===
        right_frame = tk.Frame(main_frame, bg=BG_COLOR)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(PADDING, 0))

        # --- 分数显示框 ---
        score_frame = tk.Frame(
            right_frame, bg=PANEL_BG,
            highlightbackground=BORDER_COLOR, highlightthickness=2,
        )
        score_frame.pack(fill=tk.X, pady=(0, PADDING))

        tk.Label(
            score_frame, text='🏆 分  数', font=('Microsoft YaHei', 14, 'bold'),
            fg=TEXT_COLOR, bg=PANEL_BG,
        ).pack(pady=(14, 4))

        self.score_label = tk.Label(
            score_frame, text='0', font=('Consolas', 28, 'bold'),
            fg='#FFD700', bg=PANEL_BG,
        )
        self.score_label.pack(pady=(0, 4))

        tk.Label(
            score_frame, text='等  级', font=('Microsoft YaHei', 11),
            fg=TEXT_COLOR, bg=PANEL_BG,
        ).pack(pady=(8, 2))

        self.level_label = tk.Label(
            score_frame, text='1', font=('Consolas', 18, 'bold'),
            fg='#00E5FF', bg=PANEL_BG,
        )
        self.level_label.pack(pady=(0, 6))

        tk.Label(
            score_frame, text='消除行数', font=('Microsoft YaHei', 11),
            fg=TEXT_COLOR, bg=PANEL_BG,
        ).pack(pady=(4, 2))

        self.lines_label = tk.Label(
            score_frame, text='0', font=('Consolas', 18, 'bold'),
            fg='#76FF03', bg=PANEL_BG,
        )
        self.lines_label.pack(pady=(0, 14))

        # --- 下一个图形预览框 ---
        preview_frame = tk.Frame(
            right_frame, bg=PANEL_BG,
            highlightbackground=BORDER_COLOR, highlightthickness=2,
        )
        preview_frame.pack(fill=tk.X, pady=(0, PADDING))

        tk.Label(
            preview_frame, text='⬇ 下一个图形', font=('Microsoft YaHei', 13, 'bold'),
            fg=TEXT_COLOR, bg=PANEL_BG,
        ).pack(pady=(14, 8))

        self.preview_canvas = tk.Canvas(
            preview_frame, width=4 * PREVIEW_CELL_SIZE + 10,
            height=4 * PREVIEW_CELL_SIZE + 10,
            bg=PANEL_BG, highlightthickness=0,
        )
        self.preview_canvas.pack(pady=(0, 14))

        # --- 操作提示 ---
        help_frame = tk.Frame(
            right_frame, bg=PANEL_BG,
            highlightbackground=BORDER_COLOR, highlightthickness=2,
        )
        help_frame.pack(fill=tk.X)

        tk.Label(
            help_frame, text='🎮 操作说明', font=('Microsoft YaHei', 12, 'bold'),
            fg=TEXT_COLOR, bg=PANEL_BG,
        ).pack(pady=(12, 8))

        controls_text = (
            '← →   左右移动\n'
            '  ↓     加速下落\n'
            '  ↑     旋转方块\n'
            'Space  硬降到底\n'
            '  P     暂停 / 继续\n'
            '  R     重新开始'
        )
        tk.Label(
            help_frame, text=controls_text, font=('Microsoft YaHei', 10),
            fg='#9E9E9E', bg=PANEL_BG, justify=tk.LEFT,
        ).pack(pady=(0, 12))

        # --- 控制按钮 ---
        btn_frame = tk.Frame(right_frame, bg=BG_COLOR)
        btn_frame.pack(fill=tk.X, pady=(PADDING, 0))

        self.pause_btn = tk.Button(
            btn_frame, text='⏸ 暂停', font=('Microsoft YaHei', 11, 'bold'),
            fg='#FFFFFF', bg='#E94560', activebackground='#C73A50',
            activeforeground='#FFFFFF', relief=tk.FLAT, cursor='hand2',
            command=self._toggle_pause, bd=0, padx=10, pady=6,
        )
        self.pause_btn.pack(fill=tk.X, pady=(0, 6))

        self.restart_btn = tk.Button(
            btn_frame, text='🔄 重新开始', font=('Microsoft YaHei', 11),
            fg='#FFFFFF', bg='#0F3460', activebackground='#0A2540',
            activeforeground='#FFFFFF', relief=tk.FLAT, cursor='hand2',
            command=self._restart_game, bd=0, padx=10, pady=6,
        )
        self.restart_btn.pack(fill=tk.X)

    # ========== 键盘事件处理 ==========

    def _on_key_press(self, event: tk.Event) -> None:
        """处理键盘按下事件"""
        if self.game.game_over:
            if event.keysym in ('r', 'R'):
                self._restart_game()
            return

        key = event.keysym

        if key == 'p' or key == 'P':
            self._toggle_pause()
            return

        if self.game.is_paused:
            return

        if key == 'Left':
            self.game.move_left()
        elif key == 'Right':
            self.game.move_right()
        elif key == 'Down':
            self.game.move_down()
        elif key == 'Up':
            self.game.rotate()
        elif key == 'space':
            self.game.hard_drop()
        elif key == 'r' or key == 'R':
            self._restart_game()

        self._render()

    # ========== 游戏循环 ==========

    def _game_tick(self) -> None:
        """游戏主循环（定时下落）"""
        if not self.game.game_over and not self.game.is_paused:
            self.game.move_down()

        self._render()

        # 根据等级调整下落速度
        interval = max(50, TICK_INTERVAL - (self.game.level - 1) * 40)
        self.root.after(interval, self._game_tick)

    # ========== 渲染 ==========

    def _render(self) -> None:
        """渲染整个界面"""
        self._draw_board()
        self._draw_preview()
        self._update_info()

    def _draw_board(self) -> None:
        """绘制游戏主框体"""
        self.canvas.delete('all')

        state = self.game.get_board_state()

        for y in range(BOARD_HEIGHT):
            for x in range(BOARD_WIDTH):
                cell = state[y][x]
                x1 = x * CELL_SIZE
                y1 = y * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE

                if cell is None:
                    # 空格子：绘制网格线
                    self.canvas.create_rectangle(
                        x1, y1, x2, y2,
                        outline=GRID_COLOR, fill='',
                    )
                elif cell.startswith('ghost_'):
                    # 幽灵方块
                    piece_type = cell.replace('ghost_', '')
                    color = TETROMINO_COLORS.get(piece_type, GHOST_COLOR)
                    self.canvas.create_rectangle(
                        x1, y1, x2, y2,
                        outline=color, fill=GHOST_COLOR, width=1,
                        dash=(3, 3),
                    )
                else:
                    # 已锁定的方块或当前方块
                    color = TETROMINO_COLORS.get(cell, '#888888')
                    # 方块主体（内缩1px产生立体效果）
                    self.canvas.create_rectangle(
                        x1 + 1, y1 + 1, x2 - 1, y2 - 1,
                        fill=color, outline='', width=0,
                    )
                    # 高光边（左上）
                    self.canvas.create_line(
                        x1 + 1, y2 - 2, x1 + 1, y1 + 1, x2 - 2, y1 + 1,
                        fill='#FFFFFF', width=2,
                    )
                    # 阴影边（右下）
                    self.canvas.create_line(
                        x1 + 2, y2 - 2, x2 - 2, y2 - 2, x2 - 2, y1 + 2,
                        fill='#000000', width=2,
                    )

        # 游戏结束遮罩
        if self.game.game_over:
            self.canvas.create_rectangle(
                0, 0, BOARD_PIXEL_W, BOARD_PIXEL_H,
                fill='#000000', stipple='gray50',
            )
            self.canvas.create_text(
                BOARD_PIXEL_W // 2, BOARD_PIXEL_H // 2 - 12,
                text='游 戏 结 束', font=('Microsoft YaHei', 24, 'bold'),
                fill=ACCENT_COLOR,
            )
            self.canvas.create_text(
                BOARD_PIXEL_W // 2, BOARD_PIXEL_H // 2 + 24,
                text='按 R 键重新开始', font=('Microsoft YaHei', 13),
                fill=TEXT_COLOR,
            )

        # 暂停遮罩
        elif self.game.is_paused:
            self.canvas.create_rectangle(
                0, 0, BOARD_PIXEL_W, BOARD_PIXEL_H,
                fill='#000000', stipple='gray50',
            )
            self.canvas.create_text(
                BOARD_PIXEL_W // 2, BOARD_PIXEL_H // 2,
                text='⏸  暂  停', font=('Microsoft YaHei', 22, 'bold'),
                fill='#FFD700',
            )

    def _draw_preview(self) -> None:
        """绘制下一个方块预览"""
        self.preview_canvas.delete('all')

        blocks = self.game.get_next_piece_blocks()
        piece_type = self.game.next_piece_type
        color = TETROMINO_COLORS.get(piece_type, '#888888')

        # 计算居中偏移
        xs = [b[0] for b in blocks]
        ys = [b[1] for b in blocks]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        pw = (max_x - min_x + 1) * PREVIEW_CELL_SIZE
        ph = (max_y - min_y + 1) * PREVIEW_CELL_SIZE
        cw = 4 * PREVIEW_CELL_SIZE + 10
        ch = 4 * PREVIEW_CELL_SIZE + 10
        offset_x = (cw - pw) // 2 - min_x * PREVIEW_CELL_SIZE
        offset_y = (ch - ph) // 2 - min_y * PREVIEW_CELL_SIZE

        for bx, by in blocks:
            x1 = bx * PREVIEW_CELL_SIZE + offset_x
            y1 = by * PREVIEW_CELL_SIZE + offset_y
            x2 = x1 + PREVIEW_CELL_SIZE
            y2 = y1 + PREVIEW_CELL_SIZE

            self.preview_canvas.create_rectangle(
                x1 + 1, y1 + 1, x2 - 1, y2 - 1,
                fill=color, outline='', width=0,
            )
            self.preview_canvas.create_line(
                x1 + 1, y2 - 2, x1 + 1, y1 + 1, x2 - 2, y1 + 1,
                fill='#FFFFFF', width=1.5,
            )
            self.preview_canvas.create_line(
                x1 + 2, y2 - 2, x2 - 2, y2 - 2, x2 - 2, y1 + 2,
                fill='#000000', width=1.5,
            )

    def _update_info(self) -> None:
        """更新分数、等级、消除行数显示"""
        self.score_label.config(text=str(self.game.score))
        self.level_label.config(text=str(self.game.level))
        self.lines_label.config(text=str(self.game.lines_cleared))

    # ========== 控制方法 ==========

    def _toggle_pause(self) -> None:
        """切换暂停状态"""
        if self.game.game_over:
            return
        self.game.is_paused = not self.game.is_paused
        if self.game.is_paused:
            self.pause_btn.config(text='▶ 继续', bg='#4CAF50')
        else:
            self.pause_btn.config(text='⏸ 暂停', bg='#E94560')
        self._render()

    def _restart_game(self) -> None:
        """重新开始游戏"""
        self.game.restart()
        self.pause_btn.config(text='⏸ 暂停', bg='#E94560')
        self._render()

    def run(self) -> None:
        """启动主循环"""
        self._render()
        self.root.mainloop()


if __name__ == '__main__':
    app = TetrisInterface()
    app.run()
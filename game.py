"""
俄罗斯方块 - 核心游戏逻辑模块
Tetris game core logic
"""

import random
from typing import List, Tuple, Optional

# 游戏区域尺寸（宽度 x 高度，以格子为单位）
BOARD_WIDTH = 10
BOARD_HEIGHT = 20

# 七种标准俄罗斯方块形状定义
# 每个方块由4个旋转状态组成，每个状态是一个坐标偏移列表
TETROMINOES = {
    'I': [
        [(0, 0), (1, 0), (2, 0), (3, 0)],
        [(2, 0), (2, 1), (2, 2), (2, 3)],
        [(0, 3), (1, 3), (2, 3), (3, 3)],
        [(1, 0), (1, 1), (1, 2), (1, 3)],
    ],
    'O': [
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
    ],
    'T': [
        [(1, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (2, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (1, 2)],
        [(1, 0), (0, 1), (1, 1), (1, 2)],
    ],
    'S': [
        [(1, 0), (2, 0), (0, 1), (1, 1)],
        [(1, 0), (1, 1), (2, 1), (2, 2)],
        [(1, 2), (2, 2), (0, 1), (1, 1)],
        [(0, 0), (0, 1), (1, 1), (1, 2)],
    ],
    'Z': [
        [(0, 0), (1, 0), (1, 1), (2, 1)],
        [(2, 0), (1, 1), (2, 1), (1, 2)],
        [(0, 1), (1, 1), (1, 2), (2, 2)],
        [(1, 0), (0, 1), (1, 1), (0, 2)],
    ],
    'J': [
        [(0, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (2, 2)],
        [(1, 0), (1, 1), (0, 2), (1, 2)],
    ],
    'L': [
        [(2, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (1, 2), (2, 2)],
        [(0, 1), (1, 1), (2, 1), (0, 2)],
        [(0, 0), (1, 0), (1, 1), (1, 2)],
    ],
}

# 每种方块的颜色
TETROMINO_COLORS = {
    'I': '#00F0F0',  # 青色 Cyan
    'O': '#F0F000',  # 黄色 Yellow
    'T': '#A000F0',  # 紫色 Purple
    'S': '#00F000',  # 绿色 Green
    'Z': '#F00000',  # 红色 Red
    'J': '#0000F0',  # 蓝色 Blue
    'L': '#F0A000',  # 橙色 Orange
}

# 分数规则：消行数 -> 得分
SCORE_TABLE = {1: 100, 2: 300, 3: 500, 4: 800}


class TetrisGame:
    """俄罗斯方块游戏核心逻辑类"""

    def __init__(self):
        """初始化游戏状态"""
        self.board: List[List[Optional[str]]] = []
        self.current_piece: Optional[dict] = None
        self.next_piece_type: Optional[str] = None
        self.score: int = 0
        self.level: int = 1
        self.lines_cleared: int = 0
        self.game_over: bool = False
        self.is_paused: bool = False

        random.seed()
        self._reset_board()
        self._generate_next_piece()
        self._spawn_piece()

    def _reset_board(self) -> None:
        """重置游戏面板，所有格子为空"""
        self.board = [[None for _ in range(BOARD_WIDTH)] for _ in range(BOARD_HEIGHT)]

    def _generate_next_piece(self) -> None:
        """随机生成下一个方块类型"""
        self.next_piece_type = random.choice(list(TETROMINOES.keys()))

    def _spawn_piece(self) -> bool:
        """在面板顶部生成新方块，返回 True 表示成功"""
        if self.next_piece_type is None:
            self._generate_next_piece()

        piece_type = self.next_piece_type
        self._generate_next_piece()

        self.current_piece = {
            'type': piece_type,
            'rotation': 0,
            'x': BOARD_WIDTH // 2 - 2,
            'y': 0,
        }

        if not self._is_valid_position(
            self.current_piece['type'],
            self.current_piece['rotation'],
            self.current_piece['x'],
            self.current_piece['y'],
        ):
            self.game_over = True
            return False
        return True

    def _get_blocks(self, piece_type: str, rotation: int, dx: int, dy: int) -> List[Tuple[int, int]]:
        """获取方块在指定位置和旋转下占据的所有格子坐标"""
        offsets = TETROMINOES[piece_type][rotation]
        return [(x + dx, y + dy) for x, y in offsets]

    def _is_valid_position(self, piece_type: str, rotation: int, dx: int, dy: int) -> bool:
        """检查方块在指定位置和旋转是否合法"""
        for bx, by in self._get_blocks(piece_type, rotation, dx, dy):
            if bx < 0 or bx >= BOARD_WIDTH or by >= BOARD_HEIGHT:
                return False
            if by >= 0 and self.board[by][bx] is not None:
                return False
        return True

    def move_left(self) -> bool:
        """左移当前方块"""
        if self.current_piece is None or self.game_over:
            return False
        p = self.current_piece
        if self._is_valid_position(p['type'], p['rotation'], p['x'] - 1, p['y']):
            p['x'] -= 1
            return True
        return False

    def move_right(self) -> bool:
        """右移当前方块"""
        if self.current_piece is None or self.game_over:
            return False
        p = self.current_piece
        if self._is_valid_position(p['type'], p['rotation'], p['x'] + 1, p['y']):
            p['x'] += 1
            return True
        return False

    def move_down(self) -> bool:
        """下移当前方块，返回 False 表示已落定"""
        if self.current_piece is None or self.game_over:
            return False
        p = self.current_piece
        if self._is_valid_position(p['type'], p['rotation'], p['x'], p['y'] + 1):
            p['y'] += 1
            return True
        else:
            self._lock_piece()
            return False

    def hard_drop(self) -> None:
        """硬降：方块直接落到底部"""
        if self.current_piece is None or self.game_over:
            return
        p = self.current_piece
        drop_distance = 0
        while self._is_valid_position(p['type'], p['rotation'], p['x'], p['y'] + drop_distance + 1):
            drop_distance += 1
        self.score += drop_distance * 2
        p['y'] += drop_distance
        self._lock_piece()

    def rotate(self) -> bool:
        """顺时针旋转当前方块（含墙踢逻辑）"""
        if self.current_piece is None or self.game_over:
            return False
        p = self.current_piece
        new_rotation = (p['rotation'] + 1) % 4

        # 尝试原位置旋转
        if self._is_valid_position(p['type'], new_rotation, p['x'], p['y']):
            p['rotation'] = new_rotation
            return True
        # 墙踢：左1格
        if self._is_valid_position(p['type'], new_rotation, p['x'] - 1, p['y']):
            p['rotation'] = new_rotation
            p['x'] -= 1
            return True
        # 墙踢：右1格
        if self._is_valid_position(p['type'], new_rotation, p['x'] + 1, p['y']):
            p['rotation'] = new_rotation
            p['x'] += 1
            return True
        # I方块特殊：踢2格
        if p['type'] == 'I':
            if self._is_valid_position(p['type'], new_rotation, p['x'] - 2, p['y']):
                p['rotation'] = new_rotation
                p['x'] -= 2
                return True
            if self._is_valid_position(p['type'], new_rotation, p['x'] + 2, p['y']):
                p['rotation'] = new_rotation
                p['x'] += 2
                return True
        return False

    def _lock_piece(self) -> None:
        """将当前方块锁定到面板，消行并生成新方块"""
        if self.current_piece is None:
            return
        p = self.current_piece
        for bx, by in self._get_blocks(p['type'], p['rotation'], p['x'], p['y']):
            if 0 <= by < BOARD_HEIGHT and 0 <= bx < BOARD_WIDTH:
                self.board[by][bx] = p['type']
        self._clear_lines()
        self._spawn_piece()

    def _clear_lines(self) -> None:
        """消除已满行并更新分数"""
        lines_to_clear = []
        for y in range(BOARD_HEIGHT):
            if all(self.board[y][x] is not None for x in range(BOARD_WIDTH)):
                lines_to_clear.append(y)

        num_lines = len(lines_to_clear)
        if num_lines > 0:
            for y in sorted(lines_to_clear):
                del self.board[y]
                self.board.insert(0, [None for _ in range(BOARD_WIDTH)])
            self.score += SCORE_TABLE.get(num_lines, 0) * self.level
            self.lines_cleared += num_lines
            self.level = self.lines_cleared // 10 + 1

    def get_ghost_y(self) -> int:
        """获取幽灵方块的 y 坐标（影子预览）"""
        if self.current_piece is None or self.game_over:
            return 0
        p = self.current_piece
        ghost_y = p['y']
        while self._is_valid_position(p['type'], p['rotation'], p['x'], ghost_y + 1):
            ghost_y += 1
        return ghost_y

    def get_board_state(self) -> List[List[Optional[str]]]:
        """获取完整面板状态（含当前方块和幽灵）"""
        state = [row[:] for row in self.board]

        if self.current_piece is not None and not self.game_over:
            p = self.current_piece
            ghost_y = self.get_ghost_y()

            # 幽灵方块
            for bx, by in self._get_blocks(p['type'], p['rotation'], p['x'], ghost_y):
                if 0 <= by < BOARD_HEIGHT and 0 <= bx < BOARD_WIDTH:
                    if state[by][bx] is None:
                        state[by][bx] = f'ghost_{p["type"]}'

            # 当前方块
            for bx, by in self._get_blocks(p['type'], p['rotation'], p['x'], p['y']):
                if 0 <= by < BOARD_HEIGHT and 0 <= bx < BOARD_WIDTH:
                    state[by][bx] = p['type']

        return state

    def get_next_piece_blocks(self) -> List[Tuple[int, int]]:
        """获取下一个方块的形状块（用于预览）"""
        if self.next_piece_type is None:
            return []
        return TETROMINOES[self.next_piece_type][0]

    def restart(self) -> None:
        """重新开始游戏"""
        self._reset_board()
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.game_over = False
        self.is_paused = False
        self.current_piece = None
        self._generate_next_piece()
        self._spawn_piece()

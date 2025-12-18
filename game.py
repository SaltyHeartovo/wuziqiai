"""
五子棋游戏逻辑
"""
import config


class Board:
    """棋盘类，管理游戏状态"""
    
    def __init__(self):
        self.size = config.BOARD_SIZE
        self.board = [[config.EMPTY for _ in range(self.size)] for _ in range(self.size)]
        self.current_player = config.BLACK  # 黑棋先行
        self.last_move = None  # 最后一手的位置 (row, col)
        self.move_history = []  # 历史记录
        self.winner = None  # 获胜者
        
    def reset(self):
        """重置棋盘"""
        self.board = [[config.EMPTY for _ in range(self.size)] for _ in range(self.size)]
        self.current_player = config.BLACK
        self.last_move = None
        self.move_history = []
        self.winner = None
        
    def is_valid_move(self, row, col):
        """检查是否为合法着法"""
        if row < 0 or row >= self.size or col < 0 or col >= self.size:
            return False
        return self.board[row][col] == config.EMPTY
    
    def make_move(self, row, col):
        """落子"""
        if not self.is_valid_move(row, col):
            return False
        
        self.board[row][col] = self.current_player
        self.last_move = (row, col)
        self.move_history.append((row, col, self.current_player))
        
        # 检查是否获胜
        if self.check_winner(row, col):
            self.winner = self.current_player
        
        # 切换玩家
        self.current_player = config.WHITE if self.current_player == config.BLACK else config.BLACK
        return True
    
    def undo_move(self):
        """悔棋"""
        if not self.move_history:
            return False
        
        row, col, player = self.move_history.pop()
        self.board[row][col] = config.EMPTY
        self.current_player = player
        self.winner = None
        
        # 更新最后一手
        if self.move_history:
            self.last_move = (self.move_history[-1][0], self.move_history[-1][1])
        else:
            self.last_move = None
        
        return True
    
    def check_winner(self, row, col):
        """检查是否获胜（从指定位置开始检查四个方向）"""
        player = self.board[row][col]
        if player == config.EMPTY:
            return False
        
        # 四个方向：横、竖、左斜、右斜
        directions = [
            [(0, 1), (0, -1)],   # 横向
            [(1, 0), (-1, 0)],   # 竖向
            [(1, 1), (-1, -1)],  # 左上到右下
            [(1, -1), (-1, 1)]   # 右上到左下
        ]
        
        for direction in directions:
            count = 1  # 包含当前位置
            
            # 检查两个方向
            for dr, dc in direction:
                r, c = row + dr, col + dc
                while 0 <= r < self.size and 0 <= c < self.size and self.board[r][c] == player:
                    count += 1
                    r += dr
                    c += dc
            
            if count >= 5:
                return True
        
        return False
    
    def is_full(self):
        """检查棋盘是否已满"""
        for row in range(self.size):
            for col in range(self.size):
                if self.board[row][col] == config.EMPTY:
                    return False
        return True
    
    def is_game_over(self):
        """检查游戏是否结束"""
        return self.winner is not None or self.is_full()
    
    def get_empty_positions(self):
        """获取所有空位"""
        positions = []
        for row in range(self.size):
            for col in range(self.size):
                if self.board[row][col] == config.EMPTY:
                    positions.append((row, col))
        return positions
    
    def get_candidate_positions(self, search_range=2):
        """
        获取候选位置（已有棋子周围N格范围内的空位）
        这样可以大大减少搜索空间
        """
        if not self.move_history:
            # 如果是第一步，返回中心位置
            center = self.size // 2
            return [(center, center)]
        
        candidates = set()
        
        # 遍历所有已有棋子
        for row in range(self.size):
            for col in range(self.size):
                if self.board[row][col] != config.EMPTY:
                    # 检查周围search_range格范围内的空位
                    for dr in range(-search_range, search_range + 1):
                        for dc in range(-search_range, search_range + 1):
                            r, c = row + dr, col + dc
                            if (0 <= r < self.size and 0 <= c < self.size and 
                                self.board[r][c] == config.EMPTY):
                                candidates.add((r, c))
        
        return list(candidates)
    
    def copy(self):
        """复制棋盘"""
        new_board = Board()
        new_board.board = [row[:] for row in self.board]
        new_board.current_player = self.current_player
        new_board.last_move = self.last_move
        new_board.move_history = self.move_history[:]
        new_board.winner = self.winner
        return new_board


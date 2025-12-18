"""
五子棋评估函数
用于评估棋盘局面的优劣
"""
import config


class Evaluator:
    """评估器，用于评估棋盘局面"""
    
    def __init__(self):
        # 棋型评分表
        self.scores = {
            'FIVE': config.SCORE_FIVE,
            'LIVE_FOUR': config.SCORE_LIVE_FOUR,
            'RUSH_FOUR': config.SCORE_RUSH_FOUR,
            'LIVE_THREE': config.SCORE_LIVE_THREE,
            'SLEEP_THREE': config.SCORE_SLEEP_THREE,
            'LIVE_TWO': config.SCORE_LIVE_TWO,
            'SLEEP_TWO': config.SCORE_SLEEP_TWO,
        }
        
        # 威胁等级
        self.THREAT_NONE = 0
        self.THREAT_LIVE_THREE = 1
        self.THREAT_RUSH_FOUR = 2
        self.THREAT_LIVE_FOUR = 3
        self.THREAT_DOUBLE_LIVE_THREE = 4
        
    def evaluate(self, board, player):
        """
        评估棋盘局面
        返回一个分数，分数越高对player越有利
        """
        if board.winner == player:
            return self.scores['FIVE']
        elif board.winner is not None:
            return -self.scores['FIVE']
        
        my_score = self._evaluate_player(board, player)
        opponent = config.WHITE if player == config.BLACK else config.BLACK
        opponent_score = self._evaluate_player(board, opponent)
        
        # 综合评分：己方得分 - 对方得分
        # 防守权重稍高一些
        return my_score - opponent_score * 1.1
    
    def _evaluate_player(self, board, player):
        """评估某个玩家的局面分数（优化版：只评估有棋子的区域）"""
        score = 0
        
        # 四个方向：横、竖、左斜、右斜
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        
        # 收集有棋子的位置
        piece_positions = set()
        for row in range(board.size):
            for col in range(board.size):
                if board.board[row][col] != config.EMPTY:
                    piece_positions.add((row, col))
        
        # 只评估有棋子位置周围的区域（避免重复评估）
        evaluated_lines = set()
        
        for row, col in piece_positions:
            if board.board[row][col] == player:
                # 检查每个方向
                for dr, dc in directions:
                    # 使用线的起点作为标识，避免重复评估同一条线
                    line_key = self._get_line_key(row, col, dr, dc, board.size)
                    if line_key not in evaluated_lines:
                        evaluated_lines.add(line_key)
                        pattern_score = self._evaluate_direction(board, row, col, dr, dc, player)
                        score += pattern_score
        
        return score
    
    def _get_line_key(self, row, col, dr, dc, board_size=15):
        """获取线的唯一标识（使用线的最小起点）"""
        # 向反方向移动到边界，找到线的起点
        while 0 <= row - dr < board_size and 0 <= col - dc < board_size:
            row -= dr
            col -= dc
        return (row, col, dr, dc)
    
    def _evaluate_direction(self, board, row, col, dr, dc, player):
        """评估某个方向上的棋型"""
        # 提取该方向上的棋型（前后各4个位置，共9个位置）
        pattern = []
        positions = []
        
        for i in range(-4, 5):
            r, c = row + i * dr, col + i * dc
            if 0 <= r < board.size and 0 <= c < board.size:
                pattern.append(board.board[r][c])
                positions.append((r, c))
            else:
                pattern.append(-1)  # 边界外
                positions.append(None)
        
        # 分析棋型
        return self._analyze_pattern(pattern, player)
    
    def _analyze_pattern(self, pattern, player):
        """分析棋型并返回分数"""
        opponent = config.WHITE if player == config.BLACK else config.BLACK
        score = 0
        
        # 转换为字符串便于模式匹配
        # player用'X'表示，opponent用'O'表示，空位用'_'表示，边界用'#'表示
        pattern_str = ''
        for p in pattern:
            if p == player:
                pattern_str += 'X'
            elif p == opponent:
                pattern_str += 'O'
            elif p == config.EMPTY:
                pattern_str += '_'
            else:
                pattern_str += '#'
        
        # 检测各种棋型
        # 五连
        if 'XXXXX' in pattern_str:
            score += self.scores['FIVE']
        
        # 活四 _XXXX_
        if '_XXXX_' in pattern_str:
            score += self.scores['LIVE_FOUR']
        
        # 冲四 XXXX_ or _XXXX (一端被堵)
        if 'XXXX_' in pattern_str or '_XXXX' in pattern_str:
            score += self.scores['RUSH_FOUR']
        if '#XXXX_' in pattern_str or '_XXXX#' in pattern_str:
            score += self.scores['RUSH_FOUR']
        if 'OXXXX_' in pattern_str or '_XXXXO' in pattern_str:
            score += self.scores['RUSH_FOUR']
        
        # 活三 _XXX_ 或 _XX_X_ 或 _X_XX_
        if '_XXX_' in pattern_str:
            score += self.scores['LIVE_THREE']
        if '__XXX_' in pattern_str or '_XXX__' in pattern_str:
            score += self.scores['LIVE_THREE'] * 0.5
        if '_XX_X_' in pattern_str or '_X_XX_' in pattern_str:
            score += self.scores['LIVE_THREE'] * 0.8
        
        # 眠三
        if 'XXX_' in pattern_str or '_XXX' in pattern_str:
            score += self.scores['SLEEP_THREE']
        if '#XXX_' in pattern_str or '_XXX#' in pattern_str:
            score += self.scores['SLEEP_THREE']
        if 'OXXX_' in pattern_str or '_XXXO' in pattern_str:
            score += self.scores['SLEEP_THREE']
        
        # 活二 _XX_
        if '_XX__' in pattern_str or '__XX_' in pattern_str:
            score += self.scores['LIVE_TWO']
        if '_X_X_' in pattern_str:
            score += self.scores['LIVE_TWO']
        
        # 眠二
        if 'XX__' in pattern_str or '__XX' in pattern_str:
            score += self.scores['SLEEP_TWO']
        
        return score
    
    def evaluate_position(self, board, row, col, player):
        """
        评估某个位置的价值（快速评估）
        用于着法排序
        """
        # 临时落子
        original = board.board[row][col]
        board.board[row][col] = player
        
        # 评估
        score = 0
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        
        for dr, dc in directions:
            score += self._evaluate_direction(board, row, col, dr, dc, player)
        
        # 也考虑防守
        opponent = config.WHITE if player == config.BLACK else config.BLACK
        board.board[row][col] = opponent
        
        for dr, dc in directions:
            score += self._evaluate_direction(board, row, col, dr, dc, opponent) * 0.9
        
        # 恢复
        board.board[row][col] = original
        
        return score
    
    def detect_threat_level(self, board, player):
        """
        检测威胁等级
        返回威胁等级和威胁位置列表
        """
        live_four_positions = []
        rush_four_positions = []
        live_three_positions = []
        
        # 四个方向：横、竖、左斜、右斜
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        
        # 遍历棋盘
        for row in range(board.size):
            for col in range(board.size):
                if board.board[row][col] == player:
                    # 检查每个方向
                    for dr, dc in directions:
                        pattern = self._get_line_pattern(board, row, col, dr, dc, player)
                        
                        # 检测活四
                        if '_XXXX_' in pattern:
                            live_four_positions.append((row, col))
                        
                        # 检测冲四
                        elif ('XXXX_' in pattern or '_XXXX' in pattern or 
                              '#XXXX_' in pattern or '_XXXX#' in pattern or
                              'OXXXX_' in pattern or '_XXXXO' in pattern):
                            rush_four_positions.append((row, col))
                        
                        # 检测活三
                        elif ('_XXX_' in pattern or '_XX_X_' in pattern or '_X_XX_' in pattern):
                            live_three_positions.append((row, col))
        
        # 判断威胁等级
        if live_four_positions:
            return self.THREAT_LIVE_FOUR, live_four_positions
        
        if len(live_three_positions) >= 2:
            return self.THREAT_DOUBLE_LIVE_THREE, live_three_positions
        
        if rush_four_positions:
            return self.THREAT_RUSH_FOUR, rush_four_positions
        
        if live_three_positions:
            return self.THREAT_LIVE_THREE, live_three_positions
        
        return self.THREAT_NONE, []
    
    def _get_line_pattern(self, board, row, col, dr, dc, player):
        """获取一条线上的棋型模式"""
        opponent = config.WHITE if player == config.BLACK else config.BLACK
        pattern = []
        
        # 向两个方向延伸4格
        for i in range(-4, 5):
            r, c = row + i * dr, col + i * dc
            if 0 <= r < board.size and 0 <= c < board.size:
                if board.board[r][c] == player:
                    pattern.append('X')
                elif board.board[r][c] == opponent:
                    pattern.append('O')
                else:
                    pattern.append('_')
            else:
                pattern.append('#')
        
        return ''.join(pattern)
    
    def has_winning_threat(self, board, player):
        """
        检测玩家是否有必胜威胁（活四或双活三）
        """
        threat_level, _ = self.detect_threat_level(board, player)
        return threat_level >= self.THREAT_RUSH_FOUR
    
    def find_winning_moves(self, board, player):
        """
        找到所有可以获胜的着法
        """
        winning_moves = []
        candidates = board.get_candidate_positions(config.AI_SEARCH_RANGE)
        
        for row, col in candidates:
            # 尝试落子
            board.board[row][col] = player
            
            # 检查是否获胜
            if board.check_winner(row, col):
                winning_moves.append((row, col))
            
            # 恢复
            board.board[row][col] = config.EMPTY
        
        return winning_moves


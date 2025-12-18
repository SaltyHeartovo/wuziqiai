"""
五子棋AI算法
使用Minimax算法 + Alpha-Beta剪枝
"""
import config
from evaluator import Evaluator


class TranspositionTable:
    """置换表，用于缓存已搜索的局面"""
    
    def __init__(self, max_size=100000):
        self.table = {}
        self.max_size = max_size
        
    def _board_hash(self, board):
        """将棋盘转换为哈希值"""
        return tuple(tuple(row) for row in board.board)
    
    def get(self, board, depth):
        """查询缓存"""
        board_hash = self._board_hash(board)
        if board_hash in self.table:
            cached_depth, score, best_move = self.table[board_hash]
            # 只有缓存的搜索深度 >= 当前深度时才使用
            if cached_depth >= depth:
                return score, best_move
        return None, None
    
    def put(self, board, depth, score, best_move=None):
        """存入缓存"""
        # 如果缓存满了，清理一半
        if len(self.table) >= self.max_size:
            # 简单策略：随机清理一半
            keys_to_remove = list(self.table.keys())[:self.max_size // 2]
            for key in keys_to_remove:
                del self.table[key]
        
        board_hash = self._board_hash(board)
        self.table[board_hash] = (depth, score, best_move)
    
    def clear(self):
        """清空缓存"""
        self.table.clear()


class GomokuAI:
    """五子棋AI"""
    
    def __init__(self, max_depth=config.AI_SEARCH_DEPTH):
        self.max_depth = max_depth
        self.evaluator = Evaluator()
        self.nodes_searched = 0  # 统计搜索节点数
        self.transposition_table = TranspositionTable()  # 置换表
        self.cache_hits = 0  # 缓存命中次数
        self.history_table = {}  # 历史启发表：记录导致剪枝的着法
        self.search_trace = []  # 搜索痕迹：正在评估的候选位置
        self.top_moves = []  # 评分最高的几个位置
        
    def get_best_move(self, board, player):
        """
        获取最佳着法
        返回 (row, col) 或 None
        """
        self.nodes_searched = 0
        self.cache_hits = 0
        self.search_trace = []  # 清空搜索痕迹
        self.top_moves = []  # 清空高分位置
        
        # 如果是第一步，直接下中间
        if not board.move_history:
            center = board.size // 2
            return (center, center)
        
        # 获取候选位置
        candidates = board.get_candidate_positions(config.AI_SEARCH_RANGE)
        
        # 记录候选位置作为搜索痕迹
        self.search_trace = candidates[:]
        
        if not candidates:
            return None
        
        # 如果只有一个候选位置，直接返回
        if len(candidates) == 1:
            return candidates[0]
        
        # 检查是否有必胜着法
        winning_moves = self.evaluator.find_winning_moves(board, player)
        if winning_moves:
            return winning_moves[0]
        
        # 检查对手是否有必胜威胁，如果有必须防守
        opponent = config.WHITE if player == config.BLACK else config.BLACK
        opponent_winning_moves = self.evaluator.find_winning_moves(board, opponent)
        if opponent_winning_moves:
            # 如果对手有多个必胜点，则只能尝试进攻
            if len(opponent_winning_moves) == 1:
                return opponent_winning_moves[0]
        
        # 着法排序：优先搜索评分高的位置
        candidates = self._sort_moves(board, candidates, player)
        
        # 预先标记评分最高的前5个位置（快速评估）
        quick_scores = []
        for row, col in candidates[:min(20, len(candidates))]:  # 只评估前20个
            quick_score = self.evaluator.evaluate_position(board, row, col, player)
            quick_scores.append((quick_score, row, col))
        quick_scores.sort(reverse=True)
        self.top_moves = [(row, col) for _, row, col in quick_scores[:5]]
        
        # Minimax搜索
        best_score = float('-inf')
        best_move = candidates[0]
        alpha = float('-inf')
        beta = float('inf')
        
        # 记录每个候选位置的评分
        move_scores = []
        
        for row, col in candidates:
            # 尝试落子
            board.board[row][col] = player
            
            # 快速检查是否直接获胜
            if board.check_winner(row, col):
                board.board[row][col] = config.EMPTY
                return (row, col)
            
            # Minimax搜索（对手回合，所以是min）
            score = self._minimax(board, self.max_depth - 1, alpha, beta, False, player)
            
            # 恢复棋盘
            board.board[row][col] = config.EMPTY
            
            # 记录评分
            move_scores.append((score, row, col))
            
            if score > best_score:
                best_score = score
                best_move = (row, col)
            
            alpha = max(alpha, best_score)
        
        # 找出评分最高的前5个位置
        move_scores.sort(reverse=True)
        self.top_moves = [(row, col) for _, row, col in move_scores[:5]]
        
        return best_move
    
    def _minimax(self, board, depth, alpha, beta, is_maximizing, player):
        """
        Minimax算法 + Alpha-Beta剪枝 + 置换表
        
        Args:
            board: 棋盘对象
            depth: 剩余搜索深度
            alpha: alpha值
            beta: beta值
            is_maximizing: 是否是最大化玩家
            player: AI玩家
        
        Returns:
            评估分数
        """
        self.nodes_searched += 1
        
        # 查询置换表
        cached_score, _ = self.transposition_table.get(board, depth)
        if cached_score is not None:
            self.cache_hits += 1
            return cached_score
        
        # 终止条件
        if depth == 0 or board.is_game_over():
            score = self.evaluator.evaluate(board, player)
            self.transposition_table.put(board, depth, score)
            return score
        
        # 获取候选位置
        candidates = board.get_candidate_positions(config.AI_SEARCH_RANGE)
        
        if not candidates:
            return self.evaluator.evaluate(board, player)
        
        # 着法排序
        current_player = player if is_maximizing else (config.WHITE if player == config.BLACK else config.BLACK)
        candidates = self._sort_moves(board, candidates, current_player)
        
        if is_maximizing:
            # 最大化玩家（AI）
            max_eval = float('-inf')
            
            for row, col in candidates:
                board.board[row][col] = player
                
                # 检查是否获胜
                if board.check_winner(row, col):
                    board.board[row][col] = config.EMPTY
                    score = self.evaluator.scores['FIVE']
                    self.transposition_table.put(board, depth, score)
                    return score
                
                eval_score = self._minimax(board, depth - 1, alpha, beta, False, player)
                board.board[row][col] = config.EMPTY
                
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                
                # Beta剪枝
                if beta <= alpha:
                    # 更新历史启发表：这个着法导致了剪枝
                    if (row, col) not in self.history_table:
                        self.history_table[(row, col)] = 0
                    self.history_table[(row, col)] += depth * depth
                    break
            
            # 存入置换表
            self.transposition_table.put(board, depth, max_eval)
            return max_eval
        else:
            # 最小化玩家（对手）
            min_eval = float('inf')
            opponent = config.WHITE if player == config.BLACK else config.BLACK
            
            for row, col in candidates:
                board.board[row][col] = opponent
                
                # 检查对手是否获胜
                if board.check_winner(row, col):
                    board.board[row][col] = config.EMPTY
                    score = -self.evaluator.scores['FIVE']
                    self.transposition_table.put(board, depth, score)
                    return score
                
                eval_score = self._minimax(board, depth - 1, alpha, beta, True, player)
                board.board[row][col] = config.EMPTY
                
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                
                # Alpha剪枝
                if beta <= alpha:
                    # 更新历史启发表：这个着法导致了剪枝
                    if (row, col) not in self.history_table:
                        self.history_table[(row, col)] = 0
                    self.history_table[(row, col)] += depth * depth
                    break
            
            # 存入置换表
            self.transposition_table.put(board, depth, min_eval)
            return min_eval
    
    def _sort_moves(self, board, candidates, player):
        """
        着法排序（增强版）
        优先搜索评分高的位置，提高剪枝效率
        使用：位置评分 + 历史启发 + 威胁检测
        """
        move_scores = []
        opponent = config.WHITE if player == config.BLACK else config.BLACK
        
        for row, col in candidates:
            score = 0
            
            # 1. 位置评估分数
            position_score = self.evaluator.evaluate_position(board, row, col, player)
            score += position_score
            
            # 2. 历史启发分数
            if (row, col) in self.history_table:
                score += self.history_table[(row, col)] * 100
            
            # 3. 快速威胁检测
            board.board[row][col] = player
            if board.check_winner(row, col):
                # 必胜着法，最高优先级
                score += 1000000
            board.board[row][col] = config.EMPTY
            
            # 4. 防守分数：检测对手威胁
            board.board[row][col] = opponent
            if board.check_winner(row, col):
                # 防守对手必胜，次高优先级
                score += 500000
            board.board[row][col] = config.EMPTY
            
            # 5. 如果有最后一手，优先搜索其周围的位置
            if board.last_move:
                last_row, last_col = board.last_move
                distance = abs(row - last_row) + abs(col - last_col)
                if distance <= 2:
                    score += (3 - distance) * 50
            
            move_scores.append((score, row, col))
        
        # 按分数降序排序
        move_scores.sort(reverse=True)
        
        # 返回排序后的候选位置
        return [(row, col) for _, row, col in move_scores]
    
    def get_stats(self):
        """获取搜索统计信息"""
        return {
            'nodes_searched': self.nodes_searched,
            'max_depth': self.max_depth,
            'cache_hits': self.cache_hits,
            'cache_size': len(self.transposition_table.table)
        }


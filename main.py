"""
五子棋AI主程序
整合所有模块，提供人机对战和AI自我对弈功能
"""
import time
import threading
import config
from game import Board
from ai import GomokuAI
from ui import GomokuUI


class GomokuGame:
    """五子棋游戏主类"""
    
    def __init__(self):
        self.board = Board()
        self.ai = GomokuAI(config.AI_SEARCH_DEPTH)
        self.ui = GomokuUI()
        
        # 游戏状态
        self.is_ai_thinking = False
        self.ai_think_start_time = 0
        self.ai_move = None
        self.game_over_shown = False
        
        # 线程相关
        self.ai_thread = None
        self.ai_calculation_done = False
        
        # 游戏统计
        self.player_wins = 0
        self.ai_wins = 0
        self.draws = 0
        
        # 提示功能
        self.show_hint = False
        self.hint_position = None
        self.is_calculating_hint = False
        self.hint_thread = None
        
        # 难度等级
        self.difficulty = "中等"  # 简单/中等/困难/专家
        self.difficulty_depths = {"简单": 2, "中等": 3, "困难": 4, "专家": 5}
        
        # 创建按钮
        self.ui.create_buttons({
            'restart': self.restart_game,
            'undo': self.undo_move,
            'hint': self.toggle_hint,
            'sound': self.toggle_sound,
            'easy': lambda: self.set_difficulty("简单"),
            'medium': lambda: self.set_difficulty("中等"),
            'hard': lambda: self.set_difficulty("困难"),
            'expert': lambda: self.set_difficulty("专家"),
        })
    
    def restart_game(self):
        """重新开始游戏"""
        # 等待AI线程结束
        if self.ai_thread and self.ai_thread.is_alive():
            self.ai_thread.join(timeout=0.1)
        
        # 等待提示线程结束
        if self.hint_thread and self.hint_thread.is_alive():
            self.hint_thread.join(timeout=0.1)
        
        # 统计胜负（在重置前）
        if self.board.winner == config.BLACK:
            self.player_wins += 1
        elif self.board.winner == config.WHITE:
            self.ai_wins += 1
        elif self.board.is_full() and self.board.winner is None:
            self.draws += 1
        
        self.board.reset()
        self.is_ai_thinking = False
        self.ai_move = None
        self.game_over_shown = False
        self.ai_calculation_done = False
        self.show_hint = False
        self.hint_position = None
        self.is_calculating_hint = False
    
    def undo_move(self):
        """悔棋"""
        if self.is_ai_thinking or self.board.is_game_over():
            return
        
        # 清除提示
        self.show_hint = False
        self.hint_position = None
        self.is_calculating_hint = False
        
        # 悔棋两步（玩家+AI）
        self.board.undo_move()
        self.board.undo_move()
    
    def set_difficulty(self, difficulty):
        """设置难度"""
        self.difficulty = difficulty
        depth = self.difficulty_depths[difficulty]
        self.ai.max_depth = depth
        self.show_hint = False
        self.hint_position = None
    
    def toggle_hint(self):
        """切换提示功能"""
        if self.is_ai_thinking or self.board.is_game_over():
            return
        
        if self.board.current_player != config.BLACK:
            return  # 只在玩家回合显示提示
        
        if not self.show_hint and not self.is_calculating_hint:
            # 开始计算提示（使用后台线程）
            self.is_calculating_hint = True
            self.hint_thread = threading.Thread(target=self._calculate_hint)
            self.hint_thread.daemon = True
            self.hint_thread.start()
        else:
            # 隐藏提示
            self.show_hint = False
            self.hint_position = None
    
    def _calculate_hint(self):
        """在后台线程中计算提示"""
        try:
            # 复制棋盘状态
            board_copy = self.board.copy()
            # 计算最佳着法
            hint_pos = self.ai.get_best_move(board_copy, config.BLACK)
            # 保存结果
            self.hint_position = hint_pos
            self.show_hint = True
        finally:
            self.is_calculating_hint = False
    
    def toggle_sound(self):
        """切换音效"""
        self.ui.toggle_sound()
        # 重新创建按钮以更新音效图标
        self.ui.create_buttons({
            'restart': self.restart_game,
            'undo': self.undo_move,
            'hint': self.toggle_hint,
            'sound': self.toggle_sound,
            'easy': lambda: self.set_difficulty("简单"),
            'medium': lambda: self.set_difficulty("中等"),
            'hard': lambda: self.set_difficulty("困难"),
            'expert': lambda: self.set_difficulty("专家"),
        })
    
    def handle_player_move(self, row, col):
        """处理玩家落子"""
        if self.is_ai_thinking or self.board.is_game_over():
            return
        
        # 只有黑棋才能落子（玩家）
        if self.board.current_player == config.BLACK:
            if self.board.make_move(row, col):
                # 播放落子音效
                self.ui.play_place_sound()
                
                # 清除提示
                self.show_hint = False
                self.hint_position = None
                self.is_calculating_hint = False
                
                # 落子成功后，轮到AI
                if not self.board.is_game_over():
                    self.start_ai_thinking()
                else:
                    # 游戏结束，播放获胜音效
                    self.ui.play_win_sound()
    
    def _ai_calculate_move(self):
        """AI计算着法（在后台线程中运行）"""
        # 复制棋盘状态，避免线程安全问题
        board_copy = self.board.copy()
        player = board_copy.current_player
        
        # 计算最佳着法
        move = self.ai.get_best_move(board_copy, player)
        
        # 保存结果
        self.ai_move = move
        self.ai_calculation_done = True
    
    def get_search_trace(self):
        """获取AI搜索痕迹"""
        if self.is_ai_thinking:
            return self.ai.search_trace
        return []
    
    def get_top_moves(self):
        """获取评分最高的位置"""
        if self.is_ai_thinking:
            return self.ai.top_moves
        return []
    
    def start_ai_thinking(self):
        """开始AI思考"""
        self.is_ai_thinking = True
        self.ai_think_start_time = time.time()
        self.ai_move = None
        self.ai_calculation_done = False
        
        # 在后台线程中计算AI着法
        self.ai_thread = threading.Thread(target=self._ai_calculate_move)
        self.ai_thread.daemon = True
        self.ai_thread.start()
    
    def update_ai(self):
        """更新AI状态"""
        if not self.is_ai_thinking:
            return
        
        # 如果AI还没计算完成，继续等待
        if not self.ai_calculation_done:
            return
        
        # 等待一定延迟，让玩家看到AI在"思考"（可选的视觉效果）
        elapsed = (time.time() - self.ai_think_start_time) * 1000
        if elapsed < config.AI_THINK_DELAY:
            return
        
        # AI落子
        if self.ai_move:
            row, col = self.ai_move
            self.board.make_move(row, col)
            
            # 播放落子音效
            self.ui.play_place_sound()
            
            # 检查游戏是否结束
            if self.board.is_game_over():
                # 播放获胜音效
                self.ui.play_win_sound()
        
        self.is_ai_thinking = False
        self.ai_move = None
        self.ai_calculation_done = False
        
        # 清空搜索痕迹
        self.ai.search_trace = []
        self.ai.top_moves = []
    
    def get_info_text(self):
        """获取信息面板文本"""
        info = []
        
        # 难度
        info.append(f"难度: {self.difficulty}")
        
        # 当前玩家
        if self.board.is_game_over():
            info.append("游戏结束")
        else:
            current = "黑棋" if self.board.current_player == config.BLACK else "白棋"
            info.append(f"执棋: {current}")
        
        return info
    
    def run(self):
        """运行游戏主循环"""
        running = True
        
        while running:
            # 处理事件
            events = self.ui.handle_events()
            for event_type, data in events:
                if event_type == 'quit':
                    running = False
                elif event_type == 'click':
                    row, col = data
                    self.handle_player_move(row, col)
            
            # 更新AI
            self.update_ai()
            
            # 如果是白棋回合且游戏未结束，AI自动下棋
            if (self.board.current_player == config.WHITE and 
                not self.board.is_game_over() and 
                not self.is_ai_thinking):
                self.start_ai_thinking()
            
            # 绘制界面
            self.ui.draw_board(self.board)
            
            # 绘制AI搜索痕迹（在棋子之后，提示之前）
            if self.is_ai_thinking:
                search_trace = self.get_search_trace()
                top_moves = self.get_top_moves()
                self.ui.draw_search_trace(search_trace, top_moves)
            
            self.ui.draw_buttons()
            self.ui.draw_info(self.get_info_text())
            
            # 绘制提示
            if self.show_hint and self.hint_position:
                self.ui.draw_hint(self.hint_position)
            
            # 游戏结束提示
            if self.board.is_game_over():
                self.ui.draw_game_over(self.board.winner)
            
            self.ui.update()
        
        self.ui.quit()


def main():
    """主函数"""
    game = GomokuGame()
    game.run()


if __name__ == "__main__":
    main()


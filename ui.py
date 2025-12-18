"""
五子棋Pygame图形界面
"""
import pygame
import numpy as np
import config


class Button:
    """按钮类"""
    
    def __init__(self, x, y, width, height, text, callback):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        self.is_hovered = False
        
    def draw(self, screen, font):
        """绘制按钮（美化版）"""
        color = config.COLOR_BUTTON_HOVER if self.is_hovered else config.COLOR_BUTTON
        
        # 绘制阴影
        shadow_rect = self.rect.copy()
        shadow_rect.x += 2
        shadow_rect.y += 2
        pygame.draw.rect(screen, (50, 50, 50), shadow_rect, border_radius=8)
        
        # 绘制按钮主体
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        
        # 绘制高光效果
        if self.is_hovered:
            highlight_rect = pygame.Rect(self.rect.x, self.rect.y, 
                                        self.rect.width, self.rect.height // 3)
            highlight_surface = pygame.Surface((self.rect.width, self.rect.height // 3), pygame.SRCALPHA)
            pygame.draw.rect(highlight_surface, (255, 255, 255, 30), 
                           highlight_surface.get_rect(), border_radius=8)
            screen.blit(highlight_surface, highlight_rect)
        
        # 绘制边框
        border_color = config.COLOR_BUTTON_ACTIVE if self.is_hovered else (80, 50, 20)
        pygame.draw.rect(screen, border_color, self.rect, 2, border_radius=8)
        
        # 绘制文字
        text_surface = font.render(self.text, True, config.COLOR_TEXT)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
    
    def handle_event(self, event):
        """处理事件"""
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.is_hovered and event.button == 1:
                self.callback()
                return True
        return False


class GomokuUI:
    """五子棋UI"""
    
    def __init__(self):
        pygame.init()
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        self.screen = pygame.display.set_mode((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
        pygame.display.set_caption("五子棋 AI")
        self.clock = pygame.time.Clock()
        
        # 字体 - 使用系统中文字体
        try:
            # Windows 系统字体
            self.font = pygame.font.SysFont('microsoftyahei', config.FONT_SIZE)
            self.font_large = pygame.font.SysFont('microsoftyahei', config.FONT_SIZE_LARGE)
        except:
            try:
                # 备选方案：SimHei
                self.font = pygame.font.SysFont('simhei', config.FONT_SIZE)
                self.font_large = pygame.font.SysFont('simhei', config.FONT_SIZE_LARGE)
            except:
                # 最后的备选：使用任何可用的中文字体
                self.font = pygame.font.SysFont('arial', config.FONT_SIZE)
                self.font_large = pygame.font.SysFont('arial', config.FONT_SIZE_LARGE)
        
        # 生成音效
        self.sound_place = self._generate_place_sound()
        self.sound_win = self._generate_win_sound()
        self.sound_enabled = True  # 音效开关
        
        # 棋盘绘制区域
        self.board_left = config.BOARD_MARGIN
        self.board_top = config.BOARD_MARGIN
        self.board_right = self.board_left + (config.BOARD_SIZE - 1) * config.CELL_SIZE
        self.board_bottom = self.board_top + (config.BOARD_SIZE - 1) * config.CELL_SIZE
        
        # 控制面板区域
        self.panel_left = self.board_right + config.BOARD_MARGIN + 20
        self.panel_top = config.BOARD_MARGIN
        
        # 按钮
        self.buttons = []
    
    def _generate_place_sound(self):
        """生成落子音效 - 短促的"啪"声"""
        try:
            sample_rate = 22050
            duration = 0.08  # 80毫秒
            frequency = 800  # 主频率
            
            # 生成时间数组
            t = np.linspace(0, duration, int(sample_rate * duration))
            
            # 组合多个频率创造"啪"的声音
            wave = np.sin(2 * np.pi * frequency * t)
            wave += 0.5 * np.sin(2 * np.pi * frequency * 2 * t)
            
            # 添加噪声模拟木头撞击声
            noise = np.random.normal(0, 0.1, len(wave))
            wave = wave * 0.7 + noise * 0.3
            
            # 快速衰减包络（模拟撞击声）
            envelope = np.exp(-t * 20)
            wave = wave * envelope
            
            # 归一化
            wave = wave / np.max(np.abs(wave))
            wave = (wave * 32767).astype(np.int16)
            
            # 创建立体声
            stereo_wave = np.column_stack((wave, wave))
            
            return pygame.sndarray.make_sound(stereo_wave)
        except Exception as e:
            print(f"音效生成失败: {e}")
            return None
    
    def _generate_win_sound(self):
        """生成获胜音效 - 悦耳的"叮叮叮"声"""
        try:
            sample_rate = 22050
            duration = 0.6
            
            # 三个音符：Do Mi So (C E G)
            frequencies = [523, 659, 784]  # C5, E5, G5
            wave = np.zeros(int(sample_rate * duration))
            
            for i, freq in enumerate(frequencies):
                start = int(i * 0.2 * sample_rate)
                note_duration = 0.3
                t = np.linspace(0, note_duration, int(sample_rate * note_duration))
                
                # 生成谐波丰富的音符
                note = np.sin(2 * np.pi * freq * t)
                note += 0.3 * np.sin(2 * np.pi * freq * 2 * t)
                
                # 包络
                envelope = np.exp(-t * 3)
                note = note * envelope
                
                # 添加到波形
                end = min(start + len(note), len(wave))
                wave[start:end] += note[:end-start]
            
            # 归一化
            wave = wave / np.max(np.abs(wave))
            wave = (wave * 32767 * 0.5).astype(np.int16)
            
            # 创建立体声
            stereo_wave = np.column_stack((wave, wave))
            
            return pygame.sndarray.make_sound(stereo_wave)
        except Exception as e:
            print(f"音效生成失败: {e}")
            return None
    
    def play_place_sound(self):
        """播放落子音效"""
        if self.sound_enabled and self.sound_place:
            self.sound_place.play()
    
    def play_win_sound(self):
        """播放获胜音效"""
        if self.sound_enabled and self.sound_win:
            self.sound_win.play()
    
    def toggle_sound(self):
        """切换音效开关"""
        self.sound_enabled = not self.sound_enabled
        return self.sound_enabled
        
    def create_buttons(self, callbacks):
        """创建按钮"""
        self.buttons = []
        button_width = 150
        button_height = 35
        x = self.panel_left
        y = self.panel_top + 110  # 卡片下方，留出间距
        spacing = 45
        
        button_configs = [
            ("重新开始", callbacks.get('restart')),
            ("悔棋", callbacks.get('undo')),
            ("给我提示", callbacks.get('hint')),
            ("音效: 开" if self.sound_enabled else "音效: 关", callbacks.get('sound')),
            ("", None),  # 分隔
            ("简单", callbacks.get('easy')),
            ("中等", callbacks.get('medium')),
            ("困难", callbacks.get('hard')),
            ("专家", callbacks.get('expert')),
        ]
        
        for text, callback in button_configs:
            if callback:
                button = Button(x, y, button_width, button_height, text, callback)
                self.buttons.append(button)
            y += spacing
    
    def draw_board(self, board):
        """绘制棋盘（美化版）"""
        # 填充窗口背景
        self.screen.fill(config.COLOR_WINDOW_BG)
        
        # 绘制棋盘外框装饰
        board_outer_rect = pygame.Rect(
            self.board_left - 35,
            self.board_top - 35,
            self.board_right - self.board_left + 70,
            self.board_bottom - self.board_top + 70
        )
        # 外框阴影
        shadow_rect = board_outer_rect.copy()
        shadow_rect.x += 4
        shadow_rect.y += 4
        pygame.draw.rect(self.screen, (30, 20, 10), shadow_rect, border_radius=10)
        
        # 外框深色边框
        pygame.draw.rect(self.screen, (70, 45, 20), board_outer_rect, border_radius=10)
        
        # 内框（稍浅）
        board_inner_rect = pygame.Rect(
            self.board_left - 25,
            self.board_top - 25,
            self.board_right - self.board_left + 50,
            self.board_bottom - self.board_top + 50
        )
        pygame.draw.rect(self.screen, (90, 60, 30), board_inner_rect, border_radius=8)
        
        # 绘制棋盘主体（木质纹理效果）
        board_rect = pygame.Rect(
            self.board_left - 15,
            self.board_top - 15,
            self.board_right - self.board_left + 30,
            self.board_bottom - self.board_top + 30
        )
        pygame.draw.rect(self.screen, config.COLOR_BOARD_BG, board_rect)
        
        # 绘制网格线（更细腻）
        for i in range(config.BOARD_SIZE):
            # 横线
            start_pos = (self.board_left, self.board_top + i * config.CELL_SIZE)
            end_pos = (self.board_right, self.board_top + i * config.CELL_SIZE)
            line_width = 2 if i == 0 or i == config.BOARD_SIZE - 1 else 1
            pygame.draw.line(self.screen, config.COLOR_LINE, start_pos, end_pos, line_width)
            
            # 竖线
            start_pos = (self.board_left + i * config.CELL_SIZE, self.board_top)
            end_pos = (self.board_left + i * config.CELL_SIZE, self.board_bottom)
            line_width = 2 if i == 0 or i == config.BOARD_SIZE - 1 else 1
            pygame.draw.line(self.screen, config.COLOR_LINE, start_pos, end_pos, line_width)
        
        # 绘制星位（天元和四个星）- 使用更美观的实心圆
        star_positions = [
            (3, 3), (3, 11), (11, 3), (11, 11),  # 四个角的星
            (7, 7)  # 天元
        ]
        for row, col in star_positions:
            x = self.board_left + col * config.CELL_SIZE
            y = self.board_top + row * config.CELL_SIZE
            pygame.draw.circle(self.screen, config.COLOR_LINE, (x, y), 5)
            pygame.draw.circle(self.screen, config.COLOR_BOARD_BG, (x, y), 3)
        
        # 绘制棋子（立体效果）
        for row in range(board.size):
            for col in range(board.size):
                piece = board.board[row][col]
                if piece != config.EMPTY:
                    x = self.board_left + col * config.CELL_SIZE
                    y = self.board_top + row * config.CELL_SIZE
                    radius = config.CELL_SIZE // 2 - 3
                    
                    if piece == config.BLACK:
                        # 黑棋：深色带阴影
                        # 阴影
                        shadow_surface = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
                        pygame.draw.circle(shadow_surface, (0, 0, 0, 100), 
                                         (radius + 2, radius + 2), radius + 1)
                        self.screen.blit(shadow_surface, (x - radius - 2, y - radius - 2))
                        
                        # 主体
                        pygame.draw.circle(self.screen, config.COLOR_BLACK, (x, y), radius)
                        
                        # 渐变效果（左上高光）
                        highlight_pos = (x - radius // 3, y - radius // 3)
                        for r in range(radius // 2, 0, -1):
                            alpha = int(80 * (1 - r / (radius // 2)))
                            surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                            pygame.draw.circle(surf, (255, 255, 255, alpha), (r, r), r)
                            self.screen.blit(surf, (highlight_pos[0] - r, highlight_pos[1] - r))
                        
                        # 边缘
                        pygame.draw.circle(self.screen, (10, 10, 10), (x, y), radius, 1)
                        
                    else:  # WHITE
                        # 白棋：浅色带阴影
                        # 阴影
                        shadow_surface = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
                        pygame.draw.circle(shadow_surface, (0, 0, 0, 100), 
                                         (radius + 2, radius + 2), radius + 1)
                        self.screen.blit(shadow_surface, (x - radius - 2, y - radius - 2))
                        
                        # 主体
                        pygame.draw.circle(self.screen, config.COLOR_WHITE, (x, y), radius)
                        
                        # 渐变效果（左上高光）
                        highlight_pos = (x - radius // 3, y - radius // 3)
                        for r in range(radius // 2, 0, -1):
                            alpha = int(120 * (1 - r / (radius // 2)))
                            surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                            pygame.draw.circle(surf, (255, 255, 255, alpha), (r, r), r)
                            self.screen.blit(surf, (highlight_pos[0] - r, highlight_pos[1] - r))
                        
                        # 边缘
                        pygame.draw.circle(self.screen, (200, 200, 200), (x, y), radius, 1)
                    
                    # 标记最后几步
                    move_index = -1
                    for i, (h_row, h_col, _) in enumerate(board.move_history):
                        if (h_row, h_col) == (row, col):
                            move_index = i
                    
                    # 最后一手用红点标记
                    if board.last_move and (row, col) == board.last_move:
                        pygame.draw.circle(self.screen, config.COLOR_LAST_MOVE, (x, y), 7)
                        pygame.draw.circle(self.screen, (255, 255, 255), (x, y), 4)
                    # 倒数第2-3手用较小的标记
                    elif move_index >= len(board.move_history) - 3 and move_index >= 0:
                        pygame.draw.circle(self.screen, config.COLOR_LAST_MOVE, (x, y), 4)
        
    def draw_info(self, info_text):
        """绘制信息卡片（右上角小卡片）"""
        if not info_text:
            return
        
        # 卡片位置和尺寸
        card_width = 160
        card_height = 80
        card_x = self.panel_left - 5
        card_y = self.panel_top
        
        # 绘制卡片阴影
        shadow_rect = pygame.Rect(card_x + 3, card_y + 3, card_width, card_height)
        pygame.draw.rect(self.screen, (30, 20, 10), shadow_rect, border_radius=12)
        
        # 绘制卡片背景
        card_rect = pygame.Rect(card_x, card_y, card_width, card_height)
        pygame.draw.rect(self.screen, config.COLOR_PANEL, card_rect, border_radius=12)
        
        # 绘制卡片边框（棕色）
        pygame.draw.rect(self.screen, config.COLOR_BUTTON, card_rect, 3, border_radius=12)
        
        # 绘制顶部装饰条
        top_bar = pygame.Rect(card_x, card_y, card_width, 8)
        pygame.draw.rect(self.screen, config.COLOR_BUTTON, top_bar, border_top_left_radius=12, border_top_right_radius=12)
        
        # 绘制文字
        y_offset = card_y + 25
        for text in info_text:
            if text:
                text_surface = self.font.render(text, True, config.COLOR_TEXT_DARK)
                text_rect = text_surface.get_rect()
                text_rect.centerx = card_x + card_width // 2
                text_rect.y = y_offset
                self.screen.blit(text_surface, text_rect)
                y_offset += 28
    
    def draw_buttons(self):
        """绘制按钮"""
        for button in self.buttons:
            button.draw(self.screen, self.font)
    
    def draw_search_trace(self, search_positions, top_moves=None):
        """绘制AI搜索痕迹（蓝色普通候选，红色高分候选）"""
        if not search_positions:
            return
        
        if top_moves is None:
            top_moves = []
        
        import time
        # 脉动效果
        pulse = abs((time.time() * 3) % 2 - 1)  # 0-1之间脉动
        
        for row, col in search_positions:
            x = self.board_left + col * config.CELL_SIZE
            y = self.board_top + row * config.CELL_SIZE
            
            # 判断是否是高分位置
            is_top_move = (row, col) in top_moves
            
            if is_top_move:
                # 高分位置：红色，更大更亮
                radius = int(6 + pulse * 3)  # 6-9像素
                alpha = int(120 + pulse * 80)  # 120-200透明度
                color = (255, 80, 80)  # 红色
                
                # 绘制搜索痕迹点（红色光晕）
                trace_surface = pygame.Surface((radius * 2 + 8, radius * 2 + 8), pygame.SRCALPHA)
                pygame.draw.circle(trace_surface, (*color, alpha), 
                                 (radius + 4, radius + 4), radius)
                self.screen.blit(trace_surface, (x - radius - 4, y - radius - 4))
                
                # 外圈（红色）
                pygame.draw.circle(self.screen, (*color, alpha), (x, y), radius, 2)
                
                # 内圈点（更亮）
                pygame.draw.circle(self.screen, (255, 150, 150, alpha), (x, y), radius // 2)
            else:
                # 普通位置：蓝色，较小
                radius = int(4 + pulse * 2)  # 4-6像素
                alpha = int(60 + pulse * 40)  # 60-100透明度
                color = (100, 150, 255)  # 蓝色
                
                # 绘制搜索痕迹点
                trace_surface = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
                pygame.draw.circle(trace_surface, (*color, alpha), 
                                 (radius + 2, radius + 2), radius)
                self.screen.blit(trace_surface, (x - radius - 2, y - radius - 2))
                
                # 外圈
                pygame.draw.circle(self.screen, (*color, alpha), (x, y), radius, 1)
    
    def draw_hint(self, hint_position):
        """绘制提示（美化版）"""
        if hint_position:
            row, col = hint_position
            x = self.board_left + col * config.CELL_SIZE
            y = self.board_top + row * config.CELL_SIZE
            radius = config.CELL_SIZE // 2 - 3
            
            # 绘制闪烁的提示圆圈（使用时间戳实现闪烁效果）
            import time
            alpha = int(100 + 80 * abs((time.time() * 2) % 2 - 1))  # 100-180之间闪烁
            
            # 半透明填充
            hint_surface = pygame.Surface((radius * 2 + 10, radius * 2 + 10), pygame.SRCALPHA)
            pygame.draw.circle(hint_surface, (*config.COLOR_HINT, alpha), 
                             (radius + 5, radius + 5), radius)
            self.screen.blit(hint_surface, (x - radius - 5, y - radius - 5))
            
            # 外圈光晕效果
            for i in range(3):
                glow_alpha = max(0, alpha - i * 40)
                glow_radius = radius + i * 3
                pygame.draw.circle(self.screen, (*config.COLOR_HINT, glow_alpha), 
                                 (x, y), glow_radius, 2)
    
    def draw_game_over(self, winner):
        """绘制游戏结束提示（美化版）"""
        if winner == config.BLACK:
            text = "🎉 黑棋获胜！"
            color = (50, 50, 50)
        elif winner == config.WHITE:
            text = "🎉 白棋获胜！"
            color = (245, 245, 245)
        else:
            text = "平局！"
            color = (150, 150, 150)
        
        # 绘制半透明背景
        overlay = pygame.Surface((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((20, 15, 10))
        self.screen.blit(overlay, (0, 0))
        
        # 绘制对话框
        dialog_width = 400
        dialog_height = 180
        dialog_x = (config.WINDOW_WIDTH - dialog_width) // 2
        dialog_y = (config.WINDOW_HEIGHT - dialog_height) // 2
        
        # 对话框阴影
        shadow_rect = pygame.Rect(dialog_x + 6, dialog_y + 6, dialog_width, dialog_height)
        pygame.draw.rect(self.screen, (0, 0, 0), shadow_rect, border_radius=15)
        
        # 对话框背景
        dialog_rect = pygame.Rect(dialog_x, dialog_y, dialog_width, dialog_height)
        pygame.draw.rect(self.screen, config.COLOR_PANEL, dialog_rect, border_radius=15)
        
        # 对话框边框（金色）
        pygame.draw.rect(self.screen, (218, 165, 32), dialog_rect, 4, border_radius=15)
        
        # 内层装饰边框
        inner_rect = dialog_rect.inflate(-20, -20)
        pygame.draw.rect(self.screen, (218, 165, 32), inner_rect, 2, border_radius=10)
        
        # 绘制胜利文字
        text_surface = self.font_large.render(text, True, color)
        text_rect = text_surface.get_rect(center=(config.WINDOW_WIDTH // 2, 
                                                   config.WINDOW_HEIGHT // 2 - 20))
        self.screen.blit(text_surface, text_rect)
        
        # 提示文字
        hint_text = "点击 [重新开始] 继续游戏"
        hint_surface = self.font.render(hint_text, True, config.COLOR_TEXT_DARK)
        hint_rect = hint_surface.get_rect(center=(config.WINDOW_WIDTH // 2, 
                                                  config.WINDOW_HEIGHT // 2 + 30))
        self.screen.blit(hint_surface, hint_rect)
    
    def get_board_position(self, mouse_pos):
        """将鼠标位置转换为棋盘坐标"""
        x, y = mouse_pos
        
        # 计算最近的交叉点
        col = round((x - self.board_left) / config.CELL_SIZE)
        row = round((y - self.board_top) / config.CELL_SIZE)
        
        # 检查是否在有效范围内
        if 0 <= row < config.BOARD_SIZE and 0 <= col < config.BOARD_SIZE:
            # 检查鼠标是否足够接近交叉点
            actual_x = self.board_left + col * config.CELL_SIZE
            actual_y = self.board_top + row * config.CELL_SIZE
            distance = ((x - actual_x) ** 2 + (y - actual_y) ** 2) ** 0.5
            
            if distance < config.CELL_SIZE // 2:
                return (row, col)
        
        return None
    
    def handle_events(self):
        """处理事件"""
        events = []
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                events.append(('quit', None))
            elif event.type == pygame.MOUSEBUTTONDOWN:
                # 检查按钮
                button_clicked = False
                for button in self.buttons:
                    if button.handle_event(event):
                        button_clicked = True
                        break
                
                # 如果没有点击按钮，检查是否点击棋盘
                if not button_clicked and event.button == 1:
                    pos = self.get_board_position(event.pos)
                    if pos:
                        events.append(('click', pos))
            else:
                # 让按钮处理鼠标移动事件（用于悬停效果）
                for button in self.buttons:
                    button.handle_event(event)
        
        return events
    
    def update(self):
        """更新显示"""
        pygame.display.flip()
        self.clock.tick(config.FPS)
    
    def quit(self):
        """退出"""
        pygame.quit()


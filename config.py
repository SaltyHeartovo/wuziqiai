"""
五子棋游戏配置文件
"""

# 棋盘配置
BOARD_SIZE = 15  # 棋盘大小 15x15
CELL_SIZE = 45   # 每个格子的像素大小（加大以获得更好视觉效果）
BOARD_MARGIN = 60  # 棋盘边距（加大边距）

# 窗口配置
WINDOW_WIDTH = BOARD_SIZE * CELL_SIZE + 2 * BOARD_MARGIN + 200  # 额外200像素用于控制面板
WINDOW_HEIGHT = BOARD_SIZE * CELL_SIZE + 2 * BOARD_MARGIN
FPS = 60

# 颜色配置 (R, G, B) - 专业五子棋配色
COLOR_WOOD_LIGHT = (222, 184, 135)      # 木质棋盘浅色
COLOR_WOOD_DARK = (205, 170, 125)       # 木质棋盘深色
COLOR_BOARD_BG = (210, 180, 140)        # 棋盘背景色（tan）
COLOR_LINE = (139, 90, 43)              # 棋盘线条颜色（深棕色）
COLOR_BLACK = (20, 20, 20)              # 黑棋颜色（深灰黑）
COLOR_WHITE = (245, 245, 245)           # 白棋颜色（象牙白）
COLOR_LAST_MOVE = (220, 20, 60)         # 最后一手标记颜色（深红）
COLOR_HINT = (50, 205, 50)              # 提示颜色（绿色）
COLOR_BUTTON = (101, 67, 33)            # 按钮颜色（深棕）
COLOR_BUTTON_HOVER = (139, 90, 43)      # 按钮悬停颜色（棕色）
COLOR_BUTTON_ACTIVE = (160, 110, 60)    # 按钮激活颜色
COLOR_TEXT = (255, 248, 220)            # 文字颜色（浅黄）
COLOR_TEXT_DARK = (101, 67, 33)         # 深色文字
COLOR_PANEL = (244, 234, 213)           # 控制面板背景色（米黄）
COLOR_SHADOW = (0, 0, 0, 80)            # 阴影颜色（半透明黑）
COLOR_HIGHLIGHT = (255, 255, 255, 150)  # 高光颜色（半透明白）
COLOR_WINDOW_BG = (101, 67, 33)         # 窗口背景色（深棕）

# 游戏配置
EMPTY = 0       # 空位
BLACK = 1       # 黑棋
WHITE = 2       # 白棋

# AI配置
AI_SEARCH_DEPTH = 4  # AI搜索深度
AI_SEARCH_RANGE = 2  # 候选位置搜索范围（已有棋子周围N格）
AI_THINK_DELAY = 0  # AI思考延迟（毫秒），用于可视化。设为0表示计算完立即落子

# 评分配置
SCORE_FIVE = 100000      # 五连
SCORE_LIVE_FOUR = 10000  # 活四
SCORE_RUSH_FOUR = 1000   # 冲四
SCORE_LIVE_THREE = 100   # 活三
SCORE_SLEEP_THREE = 10   # 眠三
SCORE_LIVE_TWO = 10      # 活二
SCORE_SLEEP_TWO = 1      # 眠二

# 字体配置
FONT_SIZE = 20
FONT_SIZE_LARGE = 28


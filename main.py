import asyncio
import pygame  # 导入pygame库函数
from display import ShakeSprite, load_history_images
from display import (load_bj, load_gz, load_chip_images, load_plate, load_dice_images, 
load_help_image, load_rule_image, load_setting_image, load_info_image, load_other_image)  # 导入display中的函数
from button import Button, TransparentEllipseButton  # 导入button文件夹，导入Button按钮类, 导入TransparentCircleButton透明按键
from countdown import Countdown  # 导入倒计时模块
from clickable_rect import ClickableRect  # 导入矩形边框/点击生肖边框
from clickable_circle import ClickableEllipse  # 导入圆形可点击类
from chip import Chip  # 导入筹码类
from chip_manager import ChipManager  # 筹码位置管理
from dice_logic import DiceLogic  # 导入骰子逻辑
from dice_history import DiceHistoryVertical  # 骰子记录历史滚动
from sound_manager import SoundManager  # 导入声音管理器
from avatar_display import AvatarManager  # 导入头像管理


# ========================== 配置区 =============================
# ---------------- 调试配置 (开发者调整) ----------------
DEBUG_RECT = False  # 打开调试工具True,关闭用False（方形测量）← 调试开关
DEBUG_ELLIPSE = True  # 打开调试工具True,关闭用False（圆形测量）← 调试开关

# --------------- 设置窗口大小 (开发者调整) --------------
screen_width = 400   # 设置游戏窗口宽度 ← 调整窗口尺寸
screen_height = 680  # 设置游戏窗口高度 ← 调整窗口尺寸


def main():  # 游戏主函数  
    pygame.init()  # 初始化pygame库
    pygame.mixer.init()  # 初始化音频系统
    
    # 创建游戏窗口
    screen = pygame.display.set_mode((screen_width, screen_height))
    # 调用pygame.display.set_mode创建窗口（传入宽度和高度）
    pygame.display.set_caption("潮汕摇葫芦")  # 设置窗口标题
    
    # ================ 加载所有资源 ======================
    
    # ----------------- 加载声音 --------------------
    sound_manager = SoundManager()  # 创建声音管理器
    sound_manager.load_shake_sound("ceshi/assets/sound/shake_sound.flac")  # 加载摇晃声音
    
    # ----------------- 加载图片 --------------------
    chip_20_img, chip_50_img, chip_100_img = load_chip_images()  # 加载筹码图片
    bj = load_bj(screen_width, screen_height)  # 加载背景图，传入窗口尺寸进行缩放
    
    # =================== 加载坐下/下注按钮图片 =======================
    try:
        # 加载坐下状态图片
        sit_normal_img = pygame.image.load("ceshi/assets/img/dicea_1.png")
        # 加载下注状态图片（点击后）
        sit_clicked_img = pygame.image.load("ceshi/assets/img/dicea_1.png")
        # 调整图片大小到按钮尺寸
        BUTTON_SIZE = (128, 46)  # 按钮尺寸
        sit_normal_img = pygame.transform.scale(sit_normal_img, BUTTON_SIZE)
        sit_clicked_img = pygame.transform.scale(sit_clicked_img, BUTTON_SIZE)
        print("坐下/下注按钮图片加载并调整大小成功")
    except Exception as e:
        print(f"坐下/下注按钮图片加载失败: {e}，将使用文字按钮")
        sit_normal_img = None
        sit_clicked_img = None
    # ----------------- 头像点击回调函数 ----------------
    def on_avatar_click():
        """头像被点击时的回调函数"""
        print("头像被点击了！")
        # 这里可以触发微信登录或头像选择（后续扩展功能）
        
    # ----------------- 创建头像显示 -------------------
    avatar_manager = AvatarManager()  # 创建头像显示对象
    
    
    #测试金额
    avatar_manager.amount_interface.update_amount("avatar_20",10000)

    # ----------------- 加载盘子和盖子 -----------------
    # 注意：这些参数可以调整盘子和盖子的大小和位置
    plate, plate_rect = load_plate(width=126, height=106, position=(138,124))  # 加载盘子 ← 调整大小和位置
    gz, gz_rect = load_gz(new_width=120, new_height=100, position=(141,124))  # 加载盖子 ← 调整大小和位置
    
    # ---------------- 加载骰子图片/逻辑 ------------------
    dice_images = load_dice_images()  # 加载骰子图片
    history_images = load_history_images()  # 加载历史记录专用图
    
    # 创建骰子逻辑对象
    dice_logic = DiceLogic(dice_images, gz_rect)
    
    # ----------------------- 创建骰子历史记录显示区域 -----------------------------
    # 注意：以下参数可以调整历史记录的位置和显示方式
    history_x = 0.5  # x坐标 ← 调整位置
    history_y = 3    # y坐标 ← 调整位置
    
    dice_history = DiceHistoryVertical(
        history_images, 
        history_x, 
        history_y, 
        columns=12,          # 列数 ← 调整显示数量
        dice_width=20,       # 设置骰子宽度为20像素 ← 调整大小
        dice_height=18       # 设置骰子高度为18像素 ← 调整大小
    )

    # 调整间距 ← 这些参数可以调整历史记录的布局
    dice_history.set_spacing(
        dice_spacing=1,     # 同一列内骰子间距（垂直方向）← 调整间距
        column_spacing=14.8  # 列与列间距（水平方向）← 调整间距
    )
    
    # ================ 创建透明按键(背景最下方) =========================
    # 加载5个不同的图片
    help_image = load_help_image()      # 客服图片
    rule_image = load_rule_image()      # 消息图片
    setting_image = load_setting_image()  # 充值图片
    info_image = load_info_image()      # 规则图片
    other_image = load_other_image()    # 声音图片
    other_image = pygame.transform.scale(other_image, (36, 33))  # 调整图片大小

    # 创建5个透明按钮/并调整按钮的位置大小（前面两个调位置，后面两个调大小）
    # 注意：以下参数可以调整按钮的位置和大小
    help_button = TransparentEllipseButton(20, 652, 18, 17)     # 按钮1: 最左边 ← 调整位置和大小
    setting_button = TransparentEllipseButton(67, 652, 18, 17)  # 按钮2: 左中 ← 调整位置和大小
    info_button = TransparentEllipseButton(113, 652, 18, 17)    # 按钮3: 中间 ← 调整位置和大小
    other_button = TransparentEllipseButton(331, 652, 18, 17)   # 按钮4: 右中 ← 调整位置和大小
    rule_button = TransparentEllipseButton(380, 652, 18, 17)    # 按钮5: 最右边 ← 调整位置和大小

    # 设置弹窗图片
    help_button.set_popup_image(help_image)
    setting_button.set_popup_image(setting_image)
    info_button.set_popup_image(info_image)
    other_button.set_popup_image(other_image)
    rule_button.set_popup_image(rule_image)

    # 设置弹窗显示位置（避免重叠）← 这些参数可以调整弹窗的位置
    help_button.popup_position = (89, 231)     # 客服弹窗显示位置 ← 调整位置
    setting_button.popup_position = (89, 231)  # 充值弹窗显示位置 ← 调整位置
    info_button.popup_position = (89, 231)    # 规则弹窗显示位置 ← 调整位置
    other_button.popup_position = (312, 635)   # 声音弹窗显示位置 ← 调整位置
    rule_button.popup_position = (89, 231)     # 消息弹窗显示位置 ← 调整位置
    
    # 初始状态下所有弹窗都隐藏
    help_button.hide_popup()
    setting_button.hide_popup()
    info_button.hide_popup()
    other_button.hide_popup()
    rule_button.hide_popup()
    
    # ================ 配置骰子显示范围和参数 (开发者调整) ======================
    # 注意：以下参数可以控制骰子的显示效果
    
    # 1. 设置骰子显示区域（相对于盘子的比例，0.0-1.0）
    dice_logic.set_area_limits(top=0.0, bottom=1.0, left=0.0, right=1.0)
    
    # 2. 设置骰子间距 ← 调整骰子之间的距离
    dice_logic.set_dice_spacing(5)  # 骰子之间5像素间距
    
    # 3. 设置分布模式（可选：random, uniform, triangular, line, circle）← 调整骰子分布方式
    dice_logic.set_position_mode("random")  # 随机分布
    
    # 4. 开启自动缩放True关闭False ← 控制是否自动缩放骰子大小
    dice_logic.set_auto_scale(False)
    
    # 5. 设置缩放限制 ← 调整骰子显示大小
    dice_logic.set_fixed_scale(0.9)  # 0.9表示原始大小的90%
    
    # 记录盖子的原始位置（在创建摇晃对象之前）
    gz_orig_x = gz_rect.x
    
    # ----------------------- 创建坐下按钮 -----------------------
# 创建开始按钮 ← 调整按钮位置和大小
    if sit_normal_img is not None and sit_clicked_img is not None:
        # 使用图片按钮
        start_button = Button(
            139, 542, 128, 46, 
            "坐下", "下注",  # 文字参数（后备使用）
            normal_image=sit_normal_img,  # 正常状态图片
            clicked_image=sit_clicked_img  # 点击状态图片
        )
        print("创建图片按钮成功")
    else:
        # 图片加载失败，使用文字按钮
        start_button = Button(139, 542, 128, 46, "坐下", "下注")
        print("创建文字按钮成功")
    
    # ---------------------- 游戏变量 -----------------------
    gz_open = False           # 盖子是否已打开
    gz_moving = False         # 盖子是否正在移动
    gz_open_distance = 150    # 盖子打开移动的距离 ← 调整动画距离
    gz_open_speed = 8         # 盖子打开速度 ← 调整动画速度
    has_shaked = False        # 是否已经晃动过
    gz_shake_finished = False  # 盖子晃动是否结束（用于触发骰子显示）
    
    # --------------- 储存筹码列表 --------------------
    chips = []
    # 记录当前激活的方形边框（用于确定筹码移动目标）
    current_active_rect = None
    
    # =================== 椭圆形边框对应的面值 =======================
    ellipse_values = {
        0: 20,   # 椭圆形1 -> 20元
        1: 50,   # 椭圆形2 -> 50元
        2: 100   # 椭圆形3 -> 100元
    }
    
    # ------------- 多个生肖边框 (调整位置和大小) -----------------------
    clickable_areas = [
        # 加载点击边框（生肖）(x, y, 宽度, 高度, 值)
        ClickableRect(66, 232, 90, 81, value=1),    # 虎 == 1 ← 调整位置和大小
        ClickableRect(156, 232, 90, 81, value=2),   # 葫芦 == 2 ← 调整位置和大小
        ClickableRect(246, 232, 90, 81, value=3),   # 鸡 == 3 ← 调整位置和大小
        ClickableRect(65, 314, 90, 81, value=4),    # 蟹 == 4 ← 调整位置和大小
        ClickableRect(156, 314, 90, 81, value=5),   # 鱼 == 5 ← 调整位置和大小
        ClickableRect(246, 314, 90, 81, value=6)    # 虾 == 6 ← 调整位置和大小
    ]
    
    # --------------- 初始化筹码位置管理器 -----------------------
    chip_manager = ChipManager(clickable_areas,
                               chip_width=30,   # 固定筹码宽度30 ← 调整筹码大小
                               chip_height=30)  # 固定筹码高度30 ← 调整筹码大小
    
    # --------------- 三个圆形边框 (调整位置和大小) -------------------------------
    ellipse_borders = [
        # ClickableEllipse(x, y, 水平半径, 垂直半径, (颜色), 宽度)
        ClickableEllipse(109, 510, 23, 19, (255, 255, 0), 2),  # 椭圆1 ← 调整位置和大小
        ClickableEllipse(198, 510, 23, 20, (255, 255, 0), 2),  # 椭圆2 ← 调整位置和大小
        ClickableEllipse(285, 510, 23, 21, (255, 255, 0), 2)   # 椭圆3 ← 调整位置和大小
    ]
    
    # ---------------------- 定义数字1-6对应显示哪个椭圆关系 ---------------
    number_to_ellipses = {
        1: [0, 1, 2],  # 数字1 -> 显示椭圆1,2,3
        2: [0, 1, 2],  # 数字2 -> 显示椭圆1,2,3
        3: [0, 1, 2],  # 数字3 -> 显示椭圆1,2,3
        4: [0, 1, 2],  # 数字4 -> 显示椭圆1,2,3
        5: [0, 1, 2],  # 数字5 -> 显示椭圆1,2,3
        6: [0, 1, 2],  # 数字6 -> 显示椭圆1,2,3
    }
    
    # ================= 创建摇晃对象（传入声音）========================
    gz_shake = ShakeSprite(gz, gz_rect,
                           shake_amp=20,           # 摇晃幅度 ← 调整摇晃强度
                           shake_duration=5000,    # 摇晃时长 ← 调整摇晃时间
                           sound_manager=sound_manager)  # 传入声音管理器
    
    # 关联盘子一起晃动
    gz_shake.link_image(plate, plate_rect)
    
    # ================ 倒计时模块 (调整位置和时间) ==============================
    countdown = Countdown(190, 445, duration=59)  # (X, Y, 时长=59秒) ← 调整位置和时长
    
    # ================ 调试工具 ===========================
    if DEBUG_RECT:  # 判断DEBUG_RECT是否为True，是就执行
        from tiaoshi.debug_rect import run as debug_rect  # 引入调试工具并命名debug_rect
        rect = debug_rect(screen, bj)
        if rect:
            print("调好的矩形:", rect)
      
    if DEBUG_ELLIPSE:
        from tiaoshi.debug_rect import run_ellipse_measure as debug_ellipse
        ellipse_params = debug_ellipse()
        if ellipse_params:
            print("调好的椭圆形参数：", ellipse_params)
    
    # ======================================= 游戏主循环 ===========================================
    running = True
    clock = pygame.time.Clock()  # 创建时钟对象，用于控制游戏帧率
    
    while running:  # 循环，持续更新画面
        dt = clock.tick(60)  # 控制游戏帧率为60帧每秒，并获取时间差（毫秒）
        
        # ----------------- 处理事件 -------------------------------
        for event in pygame.event.get():  # 处理所有游戏事件
            if event.type == pygame.QUIT:  # 如果事件类型是窗口关闭事件
                running = False  # 设置running为False，退出游戏            
            
            # ==================== 透明圆形按钮事件处理（始终可点击） =======================
            # 这些按钮应该在所有其他事件之前处理，确保始终可点击
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # 处理透明按钮点击
                if help_button.handle_event(event):
                    print("帮助按钮被点击了")
                    # 功能：点击帮助按钮时，只显示帮助弹窗，隐藏其他弹窗
                    setting_button.hide_popup()
                    info_button.hide_popup()
                    other_button.hide_popup()
                    rule_button.hide_popup()
                    # 切换当前按钮的弹窗显示状态
                    if help_button.popup_visible:
                        help_button.hide_popup()
                    else:
                        help_button.show_popup()
                
                elif setting_button.handle_event(event):
                    print("设置按钮被点击了")
                    # 功能：点击设置按钮时，只显示设置弹窗，隐藏其他弹窗
                    help_button.hide_popup()
                    info_button.hide_popup()
                    other_button.hide_popup()
                    rule_button.hide_popup()
                    # 切换当前按钮的弹窗显示状态
                    if setting_button.popup_visible:
                        setting_button.hide_popup()
                    else:
                        setting_button.show_popup()
                
                elif info_button.handle_event(event):
                    print("信息按钮被点击了")
                    # 功能：点击信息按钮时，只显示信息弹窗，隐藏其他弹窗
                    help_button.hide_popup()
                    setting_button.hide_popup()
                    other_button.hide_popup()
                    rule_button.hide_popup()
                    # 切换当前按钮的弹窗显示状态
                    if info_button.popup_visible:
                        info_button.hide_popup()
                    else:
                        info_button.show_popup()
                        
                elif other_button.handle_event(event):
                    print("声音被点击了")
                    # 切换静音状态
                    is_muted = sound_manager.toggle_mute()
                    # 功能：点击其他按钮时，只显示其他弹窗，隐藏其他弹窗
                    help_button.hide_popup()
                    setting_button.hide_popup()
                    info_button.hide_popup()
                    rule_button.hide_popup()
                    # 切换当前按钮的弹窗显示状态
                    if other_button.popup_visible:
                        other_button.hide_popup()
                    else:
                        other_button.show_popup()
                        
                elif rule_button.handle_event(event):
                    print("规则按钮被点击了")
                    # 功能：点击规则按钮时，只显示规则弹窗，隐藏其他弹窗
                    help_button.hide_popup()
                    setting_button.hide_popup()
                    info_button.hide_popup()
                    other_button.hide_popup()
                    # 切换当前按钮的弹窗显示状态
                    if rule_button.popup_visible:
                        rule_button.hide_popup()
                    else:
                        rule_button.show_popup()
            
            # ==================== 头像点击事件处理（也需要始终可点击） =======================
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                avatar_manager.handle_event(event)  # 头像点击处理
            
            # ==================== 处理键盘事件（重置游戏） =======================
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:  # 按R键重置游戏
                    print("=== 按R键重置游戏 ===")
                    
                    # 重置盖子状态
                    gz_open = False
                    gz_moving = False
                    has_shaked = False
                    gz_shake_finished = False
                    gz_rect.x = gz_orig_x  # 恢复盖子原始位置
                    
                    # 隐藏骰子
                    dice_logic.hide_dice()
                    
                    # 清空筹码
                    chips.clear()
                    
                    # 重置选择
                    current_active_rect = None
                    for area in clickable_areas:
                        area.reset()
                    for ellipse in ellipse_borders:
                        ellipse.reset()
                    
                    # 重置倒计时
                    countdown.reset()
                    
                    # 重置按钮
                    start_button.reset()  #使用reset方法重置
                    
                    # 重置骰子区域
                    dice_logic.set_area_limits(top=0.0, bottom=1.0, left=0.0, right=1.0)
                    
                    print("游戏状态已重置！")
            
            # ==================== 其他元素点击事件处理（受条件限制） =======================
            # 这里添加一个条件判断，例如当倒计时到某个时间时屏蔽这些元素
            # 你可以根据需要设置一个条件变量，例如 block_clicks = countdown.current_time <= 10
            block_other_clicks = False  # 默认不屏蔽
            
            # 示例：倒计时小于30秒时屏蔽其他点击
            if countdown.active and countdown.remaining_time <= 30:
                block_other_clicks = True
            
            # 只有在不被屏蔽的情况下才处理其他元素的点击
            if not block_other_clicks:
                # ==================== 检查是否是点击鼠标左键（处理其他元素） ========================
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # 注意：这里我们已经处理过透明按钮和头像，所以不会再重复处理
                    
                    # 检查是否点击了椭圆（筹码区域）
                    ellipse_clicked = False  # 创建标志变量，记录是否点击了椭圆
                    
                    for i, ellipse in enumerate(ellipse_borders):
                        # 检查鼠标点击位置是否在椭圆范围内
                        if ellipse.is_visible and ellipse.collidepoint(event.pos[0], event.pos[1]):
                            ellipse_clicked = True  # 标记椭圆被点击了
                            print(f"点击了椭圆边框{i+1}(下注金额：{ellipse_values[i]}元)")
                            
                            # 检查是否有激活的生肖边框（current_active_rect不为None）
                            # 如果没有激活的生肖边框，不能下注
                            if current_active_rect is not None:
                                # 找到当前的边框索引
                                active_rect_index = None
                                for idx, area in enumerate(clickable_areas):
                                    if area.is_visible:
                                        active_rect_index = idx
                                        break
                                
                                if active_rect_index is not None:
                                    # 检查是否已满
                                    if chip_manager.is_full(active_rect_index):
                                        print(f"边框{active_rect_index}已满！")
                                        break
                                    
                                    # 根据面值选择对应的图片
                                    chip_value = ellipse_values[i]
                                    
                                    # 根据面值选择对应的图片
                                    if chip_value == 20:
                                        current_chip_image = chip_20_img
                                    elif chip_value == 50:
                                        current_chip_image = chip_50_img
                                    else:
                                        current_chip_image = chip_100_img
                                    
                                    # 计算筹码起始位置
                                    start_pos = [
                                        ellipse.center_x - current_chip_image.get_width() // 2,
                                        ellipse.center_y - current_chip_image.get_height() // 2
                                    ]
                                    
                                    # 获取目标位置
                                    target_pos = chip_manager.get_random_position(active_rect_index)
                                    
                                    # 创建筹码对象
                                    new_chip = Chip(current_chip_image, start_pos, target_pos, chip_value)
                                    new_chip.start_move()
                                    
                                    # 添加到筹码列表
                                    chips.append(new_chip)
                                    
                                    # 记录这个位置
                                    chip_manager.add_chip_position(active_rect_index, target_pos)
                                    
                                    print(f"添加{chip_value}元筹码到边框{active_rect_index}")
                                    print(f"当前位置：{target_pos}")
                            
                            break  # 找到一个就停止
                    
                    # ========================= 如果没有点击椭圆，再检查生肖边框点击 ========================
                    if not ellipse_clicked:  # 只有椭圆没被点击时，才检查生肖边框
                        clicked_number = None
                        
                        # 先重置所有生肖边框状态(取消之前的选择)
                        for area in clickable_areas:
                            area.reset()  # 重置边框显示状态
                            
                        # 重置所有椭圆边框状态（隐藏所有椭圆）
                        for ellipse in ellipse_borders:
                            ellipse.reset()
                            
                        # 检查点击了哪个生肖边框
                        for area in clickable_areas:
                            # 调用handle_event方法检查鼠标点击
                            value = area.handle_event(event)
                            
                            if value is not None:  # 如果返回了有效值（1-6）
                                # 直接设置边框为可见状态（显示被选中的边框）
                                area.is_visible = True
                                clicked_number = value  # 记录点击的生肖编号（1-6）
                                
                                # 记录当前激活的方形边框的中心位置
                                # 这个位置将作为筹码移动的目标位置
                                current_active_rect = area.rect.center
                                
                                print(f"点击了生肖{clicked_number}")
                                print(f"当前激活的边框位置：{current_active_rect}")
                                
                                # 根据点击的数字显示对应的椭圆边框（下注金额选项）
                                # number_to_ellipses字典定义了每个生肖对应的椭圆
                                if clicked_number in number_to_ellipses:
                                    # 获取该生肖对应的椭圆编号列表
                                    ellipse_indices = number_to_ellipses[clicked_number]
                                    
                                    # 遍历椭圆编号列表，显示对应的椭圆
                                    for index in ellipse_indices:
                                        ellipse_borders[index].set_visible(True)
                                        
                                    print(f"显示椭圆边框：{ellipse_indices}")
                                else:
                                    print(f"生肖{clicked_number}没有对应的椭圆边框设置")
                                break  # 找到一个就停止
                            
                        # 如果点击了生肖边框以外的区域，取消所有选择
                        if clicked_number is None:
                            current_active_rect = None  # 清除激活的边框
                            print("点击了其它区域，取消所有选择")
                    
                    # ------------------- 处理盖子点击 -----------------------------
                    if (gz_rect.collidepoint(event.pos) or plate_rect.collidepoint(event.pos)):
                        if not gz_open and not gz_moving:
                            if not has_shaked:  # 添加一个标记是否已经晃动过
                                # 如果没有在移动也没有在摇晃，开始晃动                                
                                gz_shake.start_shake()  # 这里自动播放声音
                                has_shaked = True
                                gz_shake_finished = False
                                print("盖子开始晃动")
                            
                            elif has_shaked and not gz_shake.is_shaking:
                                # 摇晃结束，开始打开盖子
                                gz_moving = True
                                print("开始打开盖子")
                    
                    # -------------------- 处理开始按钮点击 ------------------------------
                    if start_button.handle_event(event):
                        print("按钮被点击了")
                        if not countdown.active:  # 检查倒计时是否不在活动状态
                            countdown.start()  # 如果倒计时不在活动状态，调用countdown.start()开始倒计时
        
        # ================== 更新状态 ======================
        gz_shake.update(dt)  # 盖子晃动更新
        
        # ==== 更新历史记录动画 ====
        dice_history.update()
        
        # 检测摇晃结束，触发骰子显示
        if has_shaked and not gz_shake.is_shaking and not gz_shake_finished:
            # 摇晃结束，显示骰子结果
            dice_logic.set_random_area_limits()
            dice_logic.roll_dice()
            gz_shake_finished = True
            print("摇晃结束，显示骰子结果")
            
            # =========== 骰子历史记录 ==============
            dice_history.add_animated(dice_logic.dice_results)  # 动画版
        
        # 更新盖子打开移动
        if gz_moving and not gz_shake.is_shaking:
            # 向右移动盖子
            gz_rect.x += gz_open_speed
            # 检查是否到达目标位置
            if gz_rect.x >= gz_orig_x + gz_open_distance:
                gz_moving = False
                gz_open = True
                print("盖子已打开")
                
        start_button.update()  # 调用/更新按钮状态
        
        # 更新所有筹码的位置
        for chip in chips:
            chip.update()
        
        # 可选：绘制调试信息
        # chip_manager.debug_draw(screen)
        
        countdown_finished = countdown.update()  # 调用/更新计时状态
        if countdown_finished:  # 检查倒计时是否结束
            print("倒计时结束")
            start_button.reset()  # 调用/重置按钮状态
        
        # ------------- 更新透明圆形按钮（背景最下方） ----------------------
        help_button.update()
        setting_button.update()
        info_button.update()
        other_button.update()
        rule_button.update()
        
        # ================== 绘制背景图 ========================
        screen.blit(bj, (0, 0))  # 将背景图绘制到屏幕上，坐标0，0表示左上角
        
        # -------------- 绘制盘子 --------------------------
        screen.blit(plate, plate_rect.topleft)
        
        # 绘制骰子结果（如果有）
        dice_logic.draw(screen)
        
        # -------------- 绘制所有可点击边框 --------------------
        for area in clickable_areas:
            area.draw(screen)
        
        # -------------- 绘制所有圆形边框 --------------------------
        for ellipse in ellipse_borders:
            ellipse.draw(screen)
                
        countdown.draw(screen)  # 调用/绘制倒计时
        screen.blit(gz, gz_shake.rect.topleft)  # 绘制盖子的位置
        start_button.draw(screen)  # 绘制按钮
        
        # ---------------- 绘制头像（应该在顶层，不被其他元素遮挡） ----------------
        avatar_manager.draw(screen)
        
        # ------------- 绘制筹码 --------------------------------
        for chip in chips:
            chip.draw(screen)
        
        # ---------------- 绘制5个圆形透明按钮（背景最下方） ----------------
        help_button.draw(screen)
        setting_button.draw(screen)
        info_button.draw(screen)
        other_button.draw(screen)
        rule_button.draw(screen)
        
        dice_history.draw(screen)  # 使用基础版，绘制骰子历史记录
        # dice_history.draw_enhanced(screen)  # 使用增强版，（把#号去掉就好）
                
        pygame.display.flip()  # 更新屏幕
        
    pygame.quit()  # 退出pygame（所有资源）


if __name__ == "__main__":
 asyncio.run(  main())     
    
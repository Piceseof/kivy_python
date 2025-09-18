from kivy.config import Config
Config.set('graphics', 'resizable', '0')
Config.set('graphics', 'width', '402')
Config.set('graphics', 'height', '650')
import random
import math
from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.spinner import Spinner
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.animation import Animation
from kivy.metrics import dp
from kivy.core.audio import SoundLoader
import os
import sys
def resource_path(relative_path):
    """获取资源文件的绝对路径（适用于打包后的 .exe 文件）"""
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)
# 图片路径列表
IMAGE_PATHS = [
    'D:/PythonAPP/one.png',
    'D:/PythonAPP/two.png',
    'D:/PythonAPP/three.png',
    'D:/PythonAPP/four.png',
    'D:/PythonAPP/five.png',
    'D:/PythonAPP/six.png'
]

class Block(Button):
    def __init__(self, image_path, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.image_path = image_path
        self.background_normal = image_path
        self.background_down = image_path  # 按下状态的图片
        self.size_hint = (None, None)
        # 根据模式设置方块大小
        if self.app.mode == "Easy":
            self.size = (dp(31), dp(31))  # Easy模式: 25x25
        else:
            self.size = (dp(35), dp(35))  # Hard/God模式: 35x35
        self.bind(on_release=self.on_click)
        self.clickable = True

    def set_random_image(self):
        current_image = self.image_path
        new_image = random.choice(IMAGE_PATHS)
        while new_image == current_image:
            new_image = random.choice(IMAGE_PATHS)
        self.image_path = new_image
        self.background_normal = new_image
        self.background_down = new_image

    def on_click(self, instance):
        if not self.clickable:
            return
        connected_blocks = self.app.find_connected_blocks(self)
        if len(connected_blocks) < 3:
            if self.app.hint_displaying:
                return
            self.set_random_image()
            anim = Animation(opacity=0.5, duration=0.1) + Animation(opacity=1, duration=0.1)
            anim.start(self)
            self.app.show_hint("Need at least 3 adjacent blocks!", (1, 0, 0, 1))
        else:
            self.app.remove_connected_blocks(self, connected_blocks)

class GameApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.blocks = []
        self.score = 0
        self.mode_settings = {
            "Easy": {
                "cols": 8, "rows": 8,
                "time": 60,
                "music_speed": 1.0,
                "bg_color": (1, 1, 1, 1),
                "text_color": (0, 0, 0, 1),
                "always_shake": False,
            },
            "Hard": {
                "cols": 6, "rows": 6,
                "time": 45,
                "music_speed": 1.2,
                "bg_color": (0.3, 0.3, 0.3, 1),
                "text_color": (1, 1, 1, 1),
                "always_shake": False
            },
            "God": {
                "cols": 4, "rows": 4,
                "time": 45,
                "music_speed": 1.0,
                "bg_color": (1, 0.75, 0.8, 1),
                "text_color": (0.5, 0, 0.5, 1),
                "always_shake": True
            }
        }
        self.mode = "Easy"  # 默认模式
        self.initial_time = self.mode_settings[self.mode]["time"]
        self.time_left = self.initial_time
        self.game_over = False
        self.hint_displaying = False
        self.window_shaking = False
        self.sound = None
        self.is_playing = False
        self.music_position = 0.0

        # 加载音乐文件
        music_path = resource_path('background_music.mp3')
        self.sound = SoundLoader.load(music_path)
        if self.sound:
            self.sound.loop = True
            self.sound.play()
            self.is_playing = True
    def build(self):
        # 设置窗口背景色及图标
        Window.clearcolor = self.mode_settings[self.mode]["bg_color"]
        Window.set_icon('icon.png')
        self.title = "King-Game"
        # 自动播放音乐
        if self.sound:
            try:
                self.sound.pitch = self.mode_settings[self.mode]["music_speed"]
            except Exception:
                pass
            self.sound.play()
            self.is_playing = True

        self.main_layout = BoxLayout(
            orientation='vertical',
            spacing=dp(10),
            padding=dp(15),
            size_hint=(None, None),
            size=Window.size,
            pos_hint={'center_x': 0.5, 'center_y': 0.5}
        )

        # 添加较小的下拉列表（Spinner），去掉按钮样式
        mode_spinner = Spinner(
            text=self.mode,
            values=("Easy", "Hard", "God"),
            size_hint=(None, None),
            size=(dp(80), dp(30)),
            background_normal='',
            background_color=(0, 0, 0, 0),
            pos_hint={'top': 1, 'x': 0},
            color=(0, 1, 0, 1)  # 默认绿色(easy模式)
        )
        mode_spinner.bind(text=self.change_mode)
        self.main_layout.add_widget(mode_spinner)

        # Top info bar
        top_info = BoxLayout(size_hint=(1, None), height=dp(50), orientation='horizontal')
        # 使用 mode_settings 中的 text_color
        self.score_label = Label(
            text=f"Score: {self.score}",
            halign='left',
            valign='center',
            font_size=dp(16),
            size_hint_x=0.5,
            color=(0.5, 0, 0.5, 1)  # 紫色
        )
        self.time_label = Label(
            text=f"Time: {self.time_left}s",
            halign='right',
            valign='center',
            font_size=dp(16),
            size_hint_x=0.5,
            color=self.mode_settings[self.mode]["text_color"]  # 动态设置颜色
        )
        top_info.add_widget(self.score_label)
        top_info.add_widget(self.time_label)
        self.main_layout.add_widget(top_info)

        # Game hint label
        self.hint_label = Label(
            text="Click adjacent same-image blocks!",
            size_hint=(1, None),
            height=dp(25),
            font_size=dp(14),
            color=self.mode_settings[self.mode]["text_color"]  # 动态设置颜色
        )
        self.main_layout.add_widget(self.hint_label)

        # Game area container
        self.game_container = BoxLayout(
            orientation='vertical',
            size_hint=(1, 0.7),
            padding=(
                dp(40),  # 左右 padding 保持不变
                dp(50) if self.mode == "Easy" else dp(90)  # Easy模式增加底部 padding
            )
        )
        # 根据当前模式创建游戏网格，并居中显示
        self.grid = GridLayout(
            cols=self.mode_settings[self.mode]["cols"],
            rows=self.mode_settings[self.mode]["rows"],
            size_hint=(None, None),
            spacing=dp(2),
        )
        # 关键修改：设置Easy模式的固定位置（水平左移，垂直居中）
        if self.mode == "Easy":
            self.grid.pos_hint = {'x': 0.05, 'center_y': 0.5}  # 水平左移10%，垂直居中
        else:
            self.grid.pos_hint = {'center_x': 0.5, 'center_y': 0.5}  # 其他模式正常居中

        self.game_container.add_widget(self.grid)
        if self.game_container.parent:
            self.game_container.parent.remove_widget(self.game_container)
        self.main_layout.add_widget(self.game_container)

        # Bottom area（游戏结束信息和音乐控制）
        self.bottom_area = BoxLayout(
            size_hint=(1, 0.3),
            orientation='vertical',
            padding=(dp(5), dp(5)),
            spacing=dp(10)
        )
        # 音乐控制按钮
        music_controls = BoxLayout(
            size_hint=(1, None),
            height=dp(40),
            pos_hint={'y': 0}
        )
        self.play_button = Button(
            text="Play Music",
            size_hint=(0.5, 1),
            background_color=(0.3, 30, 100, 1),
            font_size=dp(16),
            color=(0,0,0,1)
        )
        self.pause_button = Button(
            text="Pause Music",
            size_hint=(0.5, 1),
            background_color=(100, 3, 0.3, 1),
            font_size=dp(16),
            color=(0,0,0,1)
        )
        self.play_button.bind(on_release=self.play_music)
        self.pause_button.bind(on_release=self.pause_music)
        music_controls.add_widget(self.play_button)
        music_controls.add_widget(self.pause_button)
        self.bottom_area.add_widget(music_controls)
        self.main_layout.add_widget(self.bottom_area)

        # 生成方块
        self.generate_blocks()
        # Timer
        self.timer = Clock.schedule_interval(self.update_time, 1)
        return self.main_layout

    def change_mode(self, spinner, text):
        mode_colors = {
            "Easy": (0, 1, 0, 1),  # 绿色
            "Hard": (1, 1, 0, 1),  # 黄色
            "God": (1, 0, 0, 1)  # 红色
        }
        self.mode = text
        settings = self.mode_settings[text]
        spinner.color = mode_colors[text]
        # 移除旧的 grid 并创建新的 grid
        if self.game_container and self.grid:
            self.game_container.remove_widget(self.grid)
        self.grid = GridLayout(
            cols=settings["cols"],
            rows=settings["rows"],
            size_hint=(None, None),
            spacing=dp(2),
            pos_hint={'center_x': 0.5}
        )
        # 重新计算 grid 大小
        block_size = dp(35)
        spacing = dp(2)
        new_width = settings["cols"] * block_size + (settings["cols"] - 1) * spacing
        new_height = settings["rows"] * block_size + (settings["rows"] - 1) * spacing
        self.grid.size = (new_width, new_height)
        self.game_container.add_widget(self.grid)
        self.generate_blocks()
        # 更新时间、背景色等设置
        self.initial_time = settings["time"]
        self.time_left = settings["time"]
        Window.clearcolor = settings["bg_color"]
        # 更新音乐播放
        if self.sound:
            self.sound.stop()
            self.sound.unload()
        music_path = resource_path('background_music.mp3')
        self.sound = SoundLoader.load(music_path)
        if self.sound:
            self.sound.loop = True
            # 移除pitch设置以避免兼容性问题
            # self.sound.pitch = settings["music_speed"]
            if self.is_playing:
                self.sound.play()

        self.restart_game(None)

    def play_music(self, instance):
        if self.sound and not self.is_playing:
            self.sound.play()
            self.is_playing = True

    def pause_music(self, instance):
        if self.sound and self.is_playing:
            self.sound.stop()
            self.is_playing = False

    def generate_blocks(self):
        self.grid.clear_widgets()
        self.blocks = []

        # 计算方块大小和网格尺寸（Easy: 25x25, Hard/God: 35x35）
        block_size = dp(31) if self.mode == "Easy" else dp(35)
        spacing = dp(2)
        cols = self.mode_settings[self.mode]["cols"]
        rows = self.mode_settings[self.mode]["rows"]
        grid_width = cols * block_size + (cols - 1) * spacing
        grid_height = rows * block_size + (rows - 1) * spacing

        # 设置网格尺寸
        self.grid.size = (grid_width, grid_height)

        # 生成方块
        for _ in range(cols * rows):
            image_path = random.choice(IMAGE_PATHS)
            block = Block(image_path, self)
            block.clickable = True
            self.blocks.append(block)
            self.grid.add_widget(block)

    def explode_animation(self, block, center_x, center_y):
        angle = random.uniform(0, 2 * math.pi)
        distance = random.uniform(200, 300)
        target_x = center_x + distance * math.cos(angle)
        target_y = center_y + distance * math.sin(angle)
        anim = Animation(
            x=target_x,
            y=target_y,
            opacity=0,
            duration=0.2,
            t='out_quad'
        )
        anim.bind(on_complete=lambda anim, widget: self.grid.remove_widget(widget))
        anim.start(block)

    def remove_connected_blocks(self, clicked_block, connected_blocks):
        center_x = clicked_block.center_x
        center_y = clicked_block.center_y
        block_positions = []
        for block in connected_blocks:
            if block in self.blocks:
                index = self.blocks.index(block)
                row, col = divmod(index, self.grid.cols)
                block_positions.append((row, col))
                self.explode_animation(block, center_x, center_y)
        Clock.schedule_once(lambda dt: self.fill_new_blocks(block_positions), 0.4)

    def fill_new_blocks(self, block_positions):
        self.blocks = [b for b in self.blocks if b is not None]
        score_increase = len(block_positions) * 10
        self.score += score_increase
        self.score_label.text = f"Score: {self.score}"
        self.score_label.color = (0.5, 0, 0.5, 1)  # 确保分数保持紫色
        self.animate_score_increase()  # 调用分数动画效果
        self.show_hint(f"Cleared {len(block_positions)} blocks! +{score_increase}pts", (0, 0.5, 0, 1))

        for block in self.blocks:
            block.set_random_image()
        for row, col in block_positions:
            image_path = random.choice(IMAGE_PATHS)
            new_block = Block(image_path, self)
            new_block.clickable = True
            self.grid.add_widget(new_block)
            self.blocks.append(new_block)

    def animate_score_increase(self):
        """分数数字放大动画"""
        original_size = self.score_label.font_size
        # 先放大再缩小，带有弹性效果
        anim = (
                Animation(font_size=original_size + dp(10), duration=0.15, t='out_quad')
                + Animation(font_size=original_size, duration=0.15, t='in_quad')
        )
        anim.start(self.score_label)

    def randomize_block_images(self):
        for block in self.blocks:
            if block:
                block.set_random_image()

    def find_connected_blocks(self, clicked_block):
        connected_blocks = []
        visited = set()
        queue = [clicked_block]
        visited.add(clicked_block)
        while queue:
            current_block = queue.pop(0)
            connected_blocks.append(current_block)
            index = self.grid.children.index(current_block)
            row, col = divmod(index, self.grid.cols)
            directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
            for dr, dc in directions:
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < self.grid.rows and 0 <= new_col < self.grid.cols:
                    neighbor_index = new_row * self.grid.cols + new_col
                    if 0 <= neighbor_index < len(self.grid.children):
                        neighbor = self.grid.children[neighbor_index]
                        if neighbor not in visited and neighbor.image_path == clicked_block.image_path:
                            queue.append(neighbor)
                            visited.add(neighbor)
        return connected_blocks

    def shake_animation(self, up_down=False):
        if up_down:
            anim = Animation(y=self.time_label.y + 5, duration=0.05, t='in_out_quad') + \
                   Animation(y=self.time_label.y - 5, duration=0.05, t='in_out_quad')
            anim.repeat = True
            anim.start(self.time_label)

    def fade_in_out_effect(self):
        fade_out = Animation(opacity=0, duration=0.5)
        fade_in = Animation(opacity=1, duration=0.5)
        fade_out.start(self.time_label)
        fade_in.start(self.time_label)

    def window_shake(self):
        if not self.window_shaking:
            self.window_shaking = True
            Clock.schedule_interval(self._shake_window, 0.1)

    def _shake_window(self, dt):
        original_left = Window.left
        original_top = Window.top
        shake_distance = 5
        shake_direction = random.choice([-shake_distance, shake_distance])
        Window.left = original_left + shake_direction
        Window.top = original_top + shake_direction

    def show_game_over(self):
        self.bottom_area.clear_widgets()
        game_over_layout = BoxLayout(
            orientation='vertical',
            spacing=dp(25),
            padding=(dp(10), dp(10)),
            size_hint=(1, 0.7)
        )
        game_over_label = Label(
            text="Game Over!",
            font_size=dp(24),
            bold=True,
            halign='center',
            valign='middle',
            color=(1, 0, 0, 1),
        )
        final_score_label = Label(
            text=f"Final Score: {self.score}",
            font_size=dp(20),
            bold=True,
            halign='center',
            valign='middle',
            color=(1, 0.843, 0, 1),
        )
        restart_button = Button(
            text="Play Again",
            size_hint=(None, None),
            size=(dp(150), dp(40)),
            pos_hint={'center_x': 0.5},
            background_color=(0.2, 0.6, 1, 1),
            color=(1, 1, 1, 1),
            font_size=dp(16),
            bold=True
        )
        restart_button.bind(on_release=self.restart_game)
        score_messages = [
            "Cai jiu duo lian(bushi)",
            "Ao yo,have a little dong xi",
            "So diao?",
            "kai gua le?",
            "You are my God!!! I encourage you tonight~",
            "Forever Love"
        ]
        message_label = Label(
            text=score_messages[min(self.score // 500, len(score_messages) - 1)],
            font_size=dp(16),
            halign='center',
            valign='middle',
            color=(0, 0.5, 0.5, 1),
        )
        game_over_layout.add_widget(game_over_label)
        game_over_layout.add_widget(final_score_label)
        game_over_layout.add_widget(message_label)
        game_over_layout.add_widget(restart_button)
        self.bottom_area.add_widget(game_over_layout)
        # 添加音乐控制按钮
        music_controls = BoxLayout(
            size_hint=(1, None),
            height=dp(40),
            pos_hint={'y': 0}
        )
        self.play_button = Button(
            text="Play Music",
            size_hint=(0.5, 1),
            background_color=(0.3, 30, 100, 1),
            font_size=dp(16),
            color=(0, 0, 0, 1)
        )
        self.pause_button = Button(
            text="Pause Music",
            size_hint=(0.5, 1),
            background_color=(100, 3, 0.3, 1),
            font_size=dp(16),
            color=(0, 0, 0, 1)
        )
        self.play_button.bind(on_release=self.play_music)
        self.pause_button.bind(on_release=self.pause_music)
        music_controls.add_widget(self.play_button)
        music_controls.add_widget(self.pause_button)
        self.bottom_area.add_widget(music_controls)

    def add_music_controls(self):
        music_controls = BoxLayout(
            size_hint=(1, None),
            height=dp(40),
            pos_hint={'y': 0}
        )
        self.play_button = Button(
            text="Play Music",
            size_hint=(0.5, 1),
            background_color=(0.3, 30, 100, 1),
            font_size=dp(16),
            color=(0, 0, 0, 1)
        )
        self.pause_button = Button(
            text="Pause Music",
            size_hint=(0.5, 1),
            background_color=(100, 3, 0.3, 1),
            font_size=dp(16),
            color=(0, 0, 0, 1)
        )
        self.play_button.bind(on_release=self.play_music)
        self.pause_button.bind(on_release=self.pause_music)
        music_controls.add_widget(self.play_button)
        music_controls.add_widget(self.pause_button)
        self.bottom_area.add_widget(music_controls)

    def restart_game(self, instance):
        self.stop_all_animations()
        if self.timer:
            Clock.unschedule(self.timer)

        # 重置游戏状态
        self.game_over = False
        self.score = 0
        self.time_left = self.initial_time
        self.score_label.text = f"Score: {self.score}"
        self.time_label.text = f"Time: {self.time_left}s"
        self.time_label.font_size = dp(16)
        self.time_label.color = (0, 1, 0, 1)
        self.hint_label.text = "Click adjacent same-image blocks!"
        self.hint_label.color = (0, 0, 0, 1)
        self.hint_displaying = False
        self.bottom_area.clear_widgets()
        self.add_music_controls()

        # 关键修改：移除位置调整代码，仅保留生成方块
        self.generate_blocks()
        for block in self.blocks:
            block.clickable = True

        # 重启计时器
        self.timer = Clock.schedule_interval(self.update_time, 1)
    def update_time(self, dt):
        if self.game_over:
            return
        self.time_left -= 1
        self.time_label.text = f"Time: {self.time_left}s"

        # 根据剩余时间调整字体大小和颜色（非炼狱模式）
        if self.time_left > 30:
            self.time_label.font_size = dp(16)
            self.time_label.color = (0, 1, 0, 1)
        elif 10 <= self.time_left <= 30:
            self.time_label.font_size = dp(20)
            self.time_label.color = (0.8, 0.8, 0, 1)
        elif self.time_left < 10 and self.time_left > 3:
            self.time_label.font_size = dp(24)
            self.time_label.color = (1, 0, 0, 1)
            if not self.game_over and not self.mode_settings[self.mode]["always_shake"]:
                self.shake_animation(up_down=True)
        elif self.time_left == 3:
            self.time_label.font_size = dp(30)
            self.time_label.color = (1, 0, 0, 1)
            if not self.game_over and not self.mode_settings[self.mode]["always_shake"]:
                self.fade_in_out_effect()
                self.window_shake()

        # 如果当前模式为“炼狱模式”，则全程抖动窗体
        if self.mode_settings[self.mode]["always_shake"]:
            self.window_shake()

        if self.time_left <= 0:
            self.game_over = True
            self.show_game_over()
            for block in self.blocks:
                block.clickable = False
            self.stop_all_animations()

    def stop_all_animations(self):
        self.window_shaking = False
        Clock.unschedule(self._shake_window)
        Animation.cancel_all(self.time_label)

    def show_hint(self, text, color):
        if self.hint_displaying:
            return
        self.hint_displaying = True
        self.hint_label.text = text
        self.hint_label.color = color
        self.hint_label.font_size = dp(18)
        self.hint_label.y -= dp(30)
        Clock.schedule_once(self.reset_hint, 1)

    def reset_hint(self, dt):
        self.hint_label.text = "Click adjacent same-image blocks!"
        self.hint_label.color = (0, 0, 0, 1)
        self.hint_label.font_size = dp(14)
        self.hint_label.y += dp(30)
        self.hint_displaying = False

    def on_stop(self):
        if self.sound:
            self.sound.stop()

if __name__ == "__main__":
    GameApp().run()

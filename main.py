"""
大会抽奖程序 - 主程序 (修正版)
"""

import sys
import random
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QFileDialog, QMessageBox,
    QStackedWidget, QGridLayout, QFrame, QTextEdit
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QRegularExpression
from PyQt6.QtGui import QFont, QKeyEvent, QRegularExpressionValidator, QPixmap

# 全局背景图片路径
BACKGROUND_IMAGE_PATH = None


def get_font(size, bold=False):
    """获取微软雅黑字体"""
    font = QFont("Microsoft YaHei", size)
    font.setBold(bold)
    return font


# 样式表
STYLESHEET = """
QMainWindow {
    background-color: #0a0a1a;
}
QWidget {
    background-color: #0a0a1a;
    color: #ffffff;
    font-family: "Microsoft YaHei", "SimHei", sans-serif;
}
QLabel {
    color: #ffffff;
    font-family: "Microsoft YaHei", "SimHei", sans-serif;
}
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00d4ff, stop:1 #7b2cbf);
    border: 2px solid #00d4ff;
    border-radius: 10px;
    color: white;
    padding: 15px 40px;
    font-size: 18px;
    font-weight: bold;
    font-family: "Microsoft YaHei", "SimHei", sans-serif;
}
QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00ffff, stop:1 #9d4edd);
    border: 2px solid #00ffff;
}
QLineEdit {
    background-color: #1a1a2e;
    border: 2px solid #00d4ff;
    border-radius: 8px;
    padding: 10px;
    color: #00d4ff;
    font-size: 16px;
    font-family: "Microsoft YaHei", "SimHei", sans-serif;
}
QTextEdit {
    background-color: #1a1a2e;
    border: 2px solid #00d4ff;
    border-radius: 8px;
    color: #ffffff;
    font-size: 14px;
    font-family: "Microsoft YaHei", "SimHei", sans-serif;
}
"""


class BackgroundWidget(QWidget):
    """带背景图片的控件基类"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.background_label = None
    
    def showEvent(self, event):
        """显示时加载背景"""
        super().showEvent(event)
        self.load_background()
    
    def load_background(self):
        """加载背景图片"""
        global BACKGROUND_IMAGE_PATH
        if self.background_label is None and BACKGROUND_IMAGE_PATH and os.path.exists(BACKGROUND_IMAGE_PATH):
            self.background_label = QLabel(self)
            pixmap = QPixmap(BACKGROUND_IMAGE_PATH)
            if not pixmap.isNull():
                self.background_label.setPixmap(pixmap)
                self.background_label.setScaledContents(True)
        if self.background_label:
            self.background_label.setGeometry(self.rect())
            self.background_label.lower()
    
    def resizeEvent(self, event):
        """调整大小时更新背景"""
        super().resizeEvent(event)
        if self.background_label:
            self.background_label.setGeometry(self.rect())


class ImportPage(QWidget):
    """导入页面 - 字体缩小50%"""
    file_imported = pyqtSignal(list)
    
    def __init__(self):
        super().__init__()
        self.numbers = []
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)
        
        title = QLabel("🎲 大会抽奖系统")
        title.setFont(get_font(36, True))  # 原来是72
        title.setStyleSheet("color: #00d4ff;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        subtitle = QLabel("请先导入抽奖号码文件和背景图片")
        subtitle.setFont(get_font(12))  # 原来是24
        subtitle.setStyleSheet("color: #888888;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)
        
        layout.addSpacing(30)
        
        # 号码文件选择
        numbers_frame = QFrame()
        numbers_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(0, 212, 255, 0.08);
                border: 2px solid #00d4ff;
                border-radius: 15px;
                padding: 15px;
            }
        """)
        numbers_layout = QVBoxLayout(numbers_frame)
        
        numbers_title = QLabel("📋 抽奖号码文件")
        numbers_title.setFont(get_font(10, True))  # 原来是20
        numbers_title.setStyleSheet("color: #00d4ff;")
        numbers_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        numbers_layout.addWidget(numbers_title)
        
        self.file_label = QLabel("未选择文件")
        self.file_label.setFont(get_font(8))  # 原来是16
        self.file_label.setStyleSheet("color: #aaaaaa;")
        self.file_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        numbers_layout.addWidget(self.file_label)
        
        self.select_btn = QPushButton("📁 选择号码文件")
        self.select_btn.setFont(get_font(8))  # 原来是16
        self.select_btn.setMinimumWidth(180)
        self.select_btn.clicked.connect(self.select_file)
        numbers_layout.addWidget(self.select_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        self.count_label = QLabel("")
        self.count_label.setFont(get_font(8))  # 原来是16
        self.count_label.setStyleSheet("color: #00ff88;")
        self.count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        numbers_layout.addWidget(self.count_label)
        
        layout.addWidget(numbers_frame, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(20)
        
        # 背景图片选择
        bg_frame = QFrame()
        bg_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(123, 44, 191, 0.08);
                border: 2px solid #7b2cbf;
                border-radius: 15px;
                padding: 15px;
            }
        """)
        bg_layout = QVBoxLayout(bg_frame)
        
        bg_title = QLabel("🖼️ 背景图片（可选）")
        bg_title.setFont(get_font(10, True))  # 原来是20
        bg_title.setStyleSheet("color: #9d4edd;")
        bg_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bg_layout.addWidget(bg_title)
        
        self.bg_label = QLabel("使用默认黑色背景")
        self.bg_label.setFont(get_font(8))  # 原来是16
        self.bg_label.setStyleSheet("color: #aaaaaa;")
        self.bg_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bg_layout.addWidget(self.bg_label)
        
        self.select_bg_btn = QPushButton("🖼️ 选择背景图片")
        self.select_bg_btn.setFont(get_font(8))  # 原来是16
        self.select_bg_btn.setMinimumWidth(180)
        self.select_bg_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #7b2cbf, stop:1 #9d4edd);
                border: 2px solid #9d4edd;
                border-radius: 10px;
                color: white;
                padding: 10px 30px;
                font-size: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #9d4edd, stop:1 #c77dff);
                border: 2px solid #c77dff;
            }
        """)
        self.select_bg_btn.clicked.connect(self.select_background)
        bg_layout.addWidget(self.select_bg_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(bg_frame, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(30)
        
        self.continue_btn = QPushButton("下一步 →")
        self.continue_btn.setFont(get_font(9, True))  # 原来是18
        self.continue_btn.setMinimumWidth(180)
        self.continue_btn.setMinimumHeight(40)
        self.continue_btn.setEnabled(False)
        self.continue_btn.clicked.connect(self.go_next)
        layout.addWidget(self.continue_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        help_text = QLabel("💡 提示：每行一个号码，背景图建议1920x1080深色")
        help_text.setFont(get_font(6))  # 原来是12
        help_text.setStyleSheet("color: #666666;")
        help_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(help_text)
        
        layout.addStretch()
    
    def select_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择号码文件", "", "文本文件 (*.txt)"
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                self.numbers = list(set([line.strip() for line in lines if line.strip()]))
                if len(self.numbers) == 0:
                    QMessageBox.warning(self, "错误", "文件为空或格式不正确！")
                    return
                self.file_label.setText(f"✅ {os.path.basename(file_path)}")
                self.file_label.setStyleSheet("color: #00ff88;")
                self.count_label.setText(f"已导入 {len(self.numbers)} 个号码")
                self.continue_btn.setEnabled(True)
            except Exception as e:
                QMessageBox.critical(self, "错误", f"读取文件失败：{str(e)}")
    
    def select_background(self):
        global BACKGROUND_IMAGE_PATH
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择背景图片", "", "图片文件 (*.jpg *.jpeg *.png *.bmp *.gif)"
        )
        if file_path:
            BACKGROUND_IMAGE_PATH = file_path
            self.bg_label.setText(f"✅ {os.path.basename(file_path)}")
            self.bg_label.setStyleSheet("color: #00ff88;")
    
    def go_next(self):
        self.file_imported.emit(self.numbers)


class SettingsPage(QWidget):
    """设置页面 - 字体缩小50%"""
    settings_confirmed = pyqtSignal(dict, list)
    
    def __init__(self):
        super().__init__()
        self.numbers = []
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)
        
        title = QLabel("⚙️ 奖项设置")
        title.setFont(get_font(28, True))  # 原来是56
        title.setStyleSheet("color: #00d4ff;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        self.count_label = QLabel("")
        self.count_label.setFont(get_font(10))  # 原来是20
        self.count_label.setStyleSheet("color: #888888;")
        self.count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.count_label)
        
        layout.addSpacing(20)
        
        settings_frame = QFrame()
        settings_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(0, 212, 255, 0.05);
                border: 2px solid #00d4ff;
                border-radius: 15px;
                padding: 20px;
            }
        """)
        settings_layout = QGridLayout(settings_frame)
        settings_layout.setSpacing(15)
        
        self.award_inputs = {}
        awards = [
            ("一等奖", "first"),
            ("二等奖", "second"),
            ("三等奖", "third"),
            ("阳光普照奖", "sunshine")
        ]
        
        for i, (name, key) in enumerate(awards):
            label = QLabel(f"{name}：")
            label.setFont(get_font(14))  # 原来是28
            label.setStyleSheet("color: #00d4ff;")
            
            input_field = QLineEdit()
            input_field.setFont(get_font(14))  # 原来是28
            input_field.setPlaceholderText("0")
            input_field.setMaximumWidth(120)
            input_field.setMinimumHeight(30)
            input_field.setAlignment(Qt.AlignmentFlag.AlignCenter)
            input_field.setValidator(
                QRegularExpressionValidator(QRegularExpression("^[0-9]*$"))
            )
            
            unit_label = QLabel("个名额")
            unit_label.setFont(get_font(10))  # 原来是20
            unit_label.setStyleSheet("color: #888888;")
            
            settings_layout.addWidget(label, i, 0)
            settings_layout.addWidget(input_field, i, 1)
            settings_layout.addWidget(unit_label, i, 2)
            self.award_inputs[key] = input_field
        
        layout.addWidget(settings_frame, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(30)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(20)
        
        self.back_btn = QPushButton("← 返回")
        self.back_btn.setFont(get_font(9, True))  # 原来是18
        self.back_btn.setMinimumWidth(120)
        self.back_btn.setMinimumHeight(35)
        self.back_btn.clicked.connect(self.go_back)
        btn_layout.addWidget(self.back_btn)
        
        self.start_btn = QPushButton("🎯 开始抽奖")
        self.start_btn.setFont(get_font(11, True))  # 原来是22
        self.start_btn.setMinimumWidth(160)
        self.start_btn.setMinimumHeight(40)
        self.start_btn.clicked.connect(self.start_draw)
        btn_layout.addWidget(self.start_btn)
        
        layout.addLayout(btn_layout)
        layout.addStretch()
    
    def set_numbers(self, numbers):
        self.numbers = numbers
        self.count_label.setText(f"当前号码池：{len(numbers)} 个号码")
    
    def go_back(self):
        main_window = self.window()
        if hasattr(main_window, 'stack'):
            main_window.stack.setCurrentIndex(0)
    
    def start_draw(self):
        settings = {}
        total = 0
        award_names = {
            'first': '一等奖',
            'second': '二等奖',
            'third': '三等奖',
            'sunshine': '阳光普照奖'
        }
        for key, input_field in self.award_inputs.items():
            value = input_field.text().strip()
            count = int(value) if value else 0
            settings[award_names[key]] = count
            total += count
        if total == 0:
            QMessageBox.warning(self, "提示", "请至少设置一个奖项名额！")
            return
        if total > len(self.numbers):
            QMessageBox.warning(
                self, "错误",
                f"号码池数量不足！\n需要 {total} 个号码，但只有 {len(self.numbers)} 个。"
            )
            return
        self.settings_confirmed.emit(settings, self.numbers.copy())


class DrawPage(BackgroundWidget):
    """抽奖主页面 - 继承BackgroundWidget支持背景图片"""
    draw_finished = pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
        self.numbers = []
        self.settings = {}
        self.current_award_index = 0
        self.award_order = []
        self.winners = {}
        self.is_rolling = False
        self.roll_timer = None
        self.init_ui()
    
    def init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(40)
        main_layout.setContentsMargins(40, 40, 40, 40)
        
        # 左侧中奖名单
        left_panel = QFrame()
        left_panel.setMaximumWidth(450)
        left_panel.setStyleSheet("QFrame { background-color: rgba(0, 0, 0, 0.6); border: 3px solid #00d4ff; border-radius: 15px; }")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(20, 20, 20, 20)
        
        winners_title = QLabel("🏆 中奖名单")
        winners_title.setFont(get_font(32, True))
        winners_title.setStyleSheet("color: #00d4ff;")
        winners_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(winners_title)
        
        self.winners_text = QTextEdit()
        self.winners_text.setReadOnly(True)
        self.winners_text.setFont(get_font(18))
        self.winners_text.setStyleSheet("QTextEdit { background-color: rgba(0, 0, 0, 0.4); border: none; color: #ffffff; }")
        left_layout.addWidget(self.winners_text)
        main_layout.addWidget(left_panel)
        
        # 中间抽奖区域
        center_panel = QFrame()
        center_panel.setStyleSheet("background-color: transparent;")
        center_layout = QVBoxLayout(center_panel)
        center_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.theme_label = QLabel("大会抽奖")
        self.theme_label.setFont(get_font(96, True))
        self.theme_label.setStyleSheet("color: #ffffff; background-color: rgba(0, 0, 0, 0.5); padding: 20px 60px; border-radius: 20px;")
        self.theme_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(self.theme_label)
        
        center_layout.addSpacing(60)
        
        self.award_label = QLabel("准备开始")
        self.award_label.setFont(get_font(64, True))
        self.award_label.setStyleSheet("color: #ffd700; background-color: rgba(0, 0, 0, 0.5); padding: 15px 50px; border-radius: 15px;")
        self.award_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(self.award_label)
        
        center_layout.addSpacing(80)
        
        self.number_label = QLabel("***")
        self.number_label.setFont(get_font(180, True))
        self.number_label.setStyleSheet("color: #00ffff; background-color: rgba(0, 212, 255, 0.15); border: 4px solid #00d4ff; border-radius: 30px; padding: 40px 80px;")
        self.number_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.number_label.setMinimumWidth(600)
        center_layout.addWidget(self.number_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
        center_layout.addSpacing(60)
        
        self.progress_label = QLabel("")
        self.progress_label.setFont(get_font(28))
        self.progress_label.setStyleSheet("color: #ffffff; background-color: rgba(0, 0, 0, 0.5); padding: 10px 30px; border-radius: 10px;")
        self.progress_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(self.progress_label)
        
        center_layout.addSpacing(50)
        
        self.draw_btn = QPushButton("开始抽奖")
        self.draw_btn.setFont(get_font(42, True))
        self.draw_btn.setMinimumSize(400, 100)
        self.draw_btn.clicked.connect(self.toggle_draw)
        center_layout.addWidget(self.draw_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        hint = QLabel("按 空格键 开始/停止")
        hint.setFont(get_font(24))
        hint.setStyleSheet("color: #aaaaaa; background-color: rgba(0, 0, 0, 0.5); padding: 8px 20px; border-radius: 8px;")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(hint)
        
        main_layout.addWidget(center_panel, stretch=1)
        
        # 右侧奖项进度
        right_panel = QFrame()
        right_panel.setMaximumWidth(400)
        right_panel.setStyleSheet("QFrame { background-color: rgba(0, 0, 0, 0.6); border: 3px solid #00d4ff; border-radius: 15px; }")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(20, 20, 20, 20)
        
        progress_title = QLabel("📋 奖项进度")
        progress_title.setFont(get_font(32, True))
        progress_title.setStyleSheet("color: #00d4ff;")
        progress_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(progress_title)
        
        self.progress_text = QTextEdit()
        self.progress_text.setReadOnly(True)
        self.progress_text.setFont(get_font(20))
        self.progress_text.setStyleSheet("QTextEdit { background-color: rgba(0, 0, 0, 0.4); border: none; color: #ffffff; }")
        right_layout.addWidget(self.progress_text)
        main_layout.addWidget(right_panel)
        
        self.roll_timer = QTimer(self)
        self.roll_timer.timeout.connect(self.update_roll)
    
    def setup_draw(self, settings, numbers):
        self.settings = settings
        self.numbers = numbers
        self.winners = {award: [] for award in settings.keys()}
        award_priority = ["一等奖", "二等奖", "三等奖", "阳光普照奖"]
        self.award_order = [a for a in award_priority if a in settings and settings[a] > 0]
        self.current_award_index = 0
        self.update_award_display()
        self.update_progress_display()
        self.update_winners_display()
    
    def update_award_display(self):
        if self.current_award_index < len(self.award_order):
            current_award = self.award_order[self.current_award_index]
            self.award_label.setText(current_award)
            current_count = len(self.winners[current_award])
            total_count = self.settings[current_award]
            self.progress_label.setText(f"当前进度：{current_count}/{total_count}")
        else:
            self.finish_draw()
    
    def update_progress_display(self):
        text = ""
        for award in self.award_order:
            count = len(self.winners[award])
            total = self.settings[award]
            status = "✅" if count >= total else "⏳"
            text += f"{status} {award}\n   {count}/{total}\n\n"
        self.progress_text.setText(text)
    
    def update_winners_display(self):
        text = ""
        for award in self.award_order:
            if self.winners[award]:
                text += f"\n【{award}】\n"
                for i, winner in enumerate(self.winners[award], 1):
                    text += f"  {i}. {winner}\n"
        self.winners_text.setText(text)
    
    def toggle_draw(self):
        if self.current_award_index >= len(self.award_order):
            return
        if not self.is_rolling:
            self.start_roll()
        else:
            self.stop_roll()
    
    def start_roll(self):
        self.is_rolling = True
        self.draw_btn.setText("停")
        self.roll_timer.start(50)
    
    def stop_roll(self):
        self.is_rolling = False
        self.roll_timer.stop()
        if self.numbers:
            winner = random.choice(self.numbers)
            self.numbers.remove(winner)
            current_award = self.award_order[self.current_award_index]
            self.winners[current_award].append(winner)
            self.number_label.setText(winner)
            self.number_label.setStyleSheet("color: #ffd700; background-color: rgba(255, 215, 0, 0.25); border: 4px solid #ffd700; border-radius: 30px; padding: 40px 80px;")
            self.draw_btn.setText("开始抽奖")
            self.update_winners_display()
            self.update_progress_display()
            current_award = self.award_order[self.current_award_index]
            if len(self.winners[current_award]) >= self.settings[current_award]:
                self.current_award_index += 1
                QTimer.singleShot(2000, self.next_award)
            else:
                QTimer.singleShot(2000, self.reset_number_style)
        if self.current_award_index >= len(self.award_order):
            QTimer.singleShot(3000, self.finish_draw)
    
    def next_award(self):
        self.reset_number_style()
        self.update_award_display()
    
    def reset_number_style(self):
        self.number_label.setText("***")
        self.number_label.setStyleSheet("color: #00ffff; background-color: rgba(0, 212, 255, 0.15); border: 4px solid #00d4ff; border-radius: 30px; padding: 40px 80px;")
    
    def update_roll(self):
        if self.numbers:
            fake_number = random.choice(self.numbers)
            if len(fake_number) > 3:
                display = "*" * (len(fake_number) - 3) + fake_number[-3:]
            else:
                display = fake_number
            self.number_label.setText(display)
    
    def finish_draw(self):
        self.draw_finished.emit(self.winners)
    
    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key.Key_Space:
            self.toggle_draw()
        elif event.key() == Qt.Key.Key_Escape:
            self.window().showNormal()


class ResultPage(BackgroundWidget):
    """结果汇总页面 - 继承BackgroundWidget支持背景图片"""
    restart_requested = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.winners = {}
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(40)
        layout.setContentsMargins(60, 60, 60, 60)
        
        title = QLabel("🎉 抽奖结果汇总")
        title.setFont(get_font(72, True))
        title.setStyleSheet("color: #00d4ff; background-color: rgba(0, 0, 0, 0.6); padding: 20px 60px; border-radius: 20px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        layout.addSpacing(30)
        
        result_frame = QFrame()
        result_frame.setStyleSheet("QFrame { background-color: rgba(0, 0, 0, 0.6); border: 3px solid #00d4ff; border-radius: 20px; padding: 30px; }")
        result_layout = QVBoxLayout(result_frame)
        
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setFont(get_font(28))
        self.result_text.setStyleSheet("QTextEdit { background-color: rgba(0, 0, 0, 0.4); border: none; color: #ffffff; }")
        self.result_text.setMinimumHeight(500)
        self.result_text.setMinimumWidth(800)
        result_layout.addWidget(self.result_text)
        
        layout.addWidget(result_frame, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(40)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(40)
        
        self.export_btn = QPushButton("💾 导出结果")
        self.export_btn.setFont(get_font(24, True))
        self.export_btn.setMinimumWidth(250)
        self.export_btn.setMinimumHeight(70)
        self.export_btn.clicked.connect(self.export_results)
        btn_layout.addWidget(self.export_btn)
        
        self.restart_btn = QPushButton("🔄 返回首页")
        self.restart_btn.setFont(get_font(24, True))
        self.restart_btn.setMinimumWidth(250)
        self.restart_btn.setMinimumHeight(70)
        self.restart_btn.clicked.connect(self.restart)
        btn_layout.addWidget(self.restart_btn)
        
        layout.addLayout(btn_layout)
        layout.addStretch()
    
    def set_results(self, winners):
        self.winners = winners
        text = ""
        award_priority = ["一等奖", "二等奖", "三等奖", "阳光普照奖"]
        for award in award_priority:
            if award in winners and winners[award]:
                text += f"\n{'='*40}\n【{award}】\n{'='*40}\n"
                for i, winner in enumerate(winners[award], 1):
                    text += f"  {i}. {winner}\n"
        self.result_text.setText(text)
    
    def export_results(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "保存结果", "抽奖结果.txt", "文本文件 (*.txt)")
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write("大会抽奖结果\n")
                    f.write("="*40 + "\n")
                    f.write(self.result_text.toPlainText())
                QMessageBox.information(self, "成功", f"结果已保存到：\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"保存失败：{str(e)}")
    
    def restart(self):
        self.restart_requested.emit()


class LuckyDrawApp(QMainWindow):
    """主应用程序"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("大会抽奖系统")
        self.setMinimumSize(1200, 800)
        self.setStyleSheet(STYLESHEET)
        
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        
        self.import_page = ImportPage()
        self.settings_page = SettingsPage()
        self.draw_page = DrawPage()
        self.result_page = ResultPage()
        
        self.stack.addWidget(self.import_page)
        self.stack.addWidget(self.settings_page)
        self.stack.addWidget(self.draw_page)
        self.stack.addWidget(self.result_page)
        
        self.import_page.file_imported.connect(self.on_file_imported)
        self.settings_page.settings_confirmed.connect(self.on_settings_confirmed)
        self.draw_page.draw_finished.connect(self.on_draw_finished)
        self.result_page.restart_requested.connect(self.on_restart)
        
        self.showFullScreen()
    
    def on_file_imported(self, numbers):
        self.settings_page.set_numbers(numbers)
        self.stack.setCurrentIndex(1)
    
    def on_settings_confirmed(self, settings, numbers):
        self.draw_page.setup_draw(settings, numbers)
        self.stack.setCurrentIndex(2)
    
    def on_draw_finished(self, winners):
        self.result_page.set_results(winners)
        self.stack.setCurrentIndex(3)
    
    def on_restart(self):
        global BACKGROUND_IMAGE_PATH
        BACKGROUND_IMAGE_PATH = None
        self.stack.setCurrentIndex(0)


def main():
    app = QApplication(sys.argv)
    font = QFont("Microsoft YaHei", 12)
    app.setFont(font)
    window = LuckyDrawApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()


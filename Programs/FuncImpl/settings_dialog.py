from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QCheckBox, QPushButton, QStyleFactory
)
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtGui import QFontDatabase

class SettingsDialog(QDialog):
    applied = pyqtSignal(str, str, str, int, bool, bool, bool, bool, bool)  # 9个参数

    def __init__(self, current_style, current_ui_lang, available_langs,
                 use_default, fine_grain, show_nav, current_font, current_font_size,
                 current_dark_mode, current_clean_backup, tr=None):
        super().__init__()
        if tr is None:
            tr = {}
        self.tr = tr
        self.setWindowTitle(tr.get('settings_title', 'Program Settings'))
        self.resize(400, 480)
        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        # 界面样式
        self.style_label = QLabel(tr.get('settings_style_label', 'Interface Style:'))
        layout.addWidget(self.style_label)
        self.style_combo = QComboBox()
        styles = QStyleFactory.keys()
        self.style_combo.addItems(styles)
        if current_style in styles:
            self.style_combo.setCurrentText(current_style)
        layout.addWidget(self.style_combo)

        # 界面语言
        self.lang_label = QLabel(tr.get('settings_lang_label', 'Interface Language:'))
        layout.addWidget(self.lang_label)
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(available_langs)
        if current_ui_lang in available_langs:
            self.lang_combo.setCurrentText(current_ui_lang)
        layout.addWidget(self.lang_combo)

        # 界面字体
        self.font_label = QLabel(tr.get('settings_font_label', 'Interface Font:'))
        layout.addWidget(self.font_label)
        self.font_combo = QComboBox()
        font_db = QFontDatabase()
        fonts = font_db.families()
        self.font_combo.addItems(fonts)
        if current_font in fonts:
            self.font_combo.setCurrentText(current_font)
        layout.addWidget(self.font_combo)

        # 字体大小
        self.font_size_label = QLabel(tr.get('settings_font_size_label', 'Font Size:'))
        layout.addWidget(self.font_size_label)
        self.font_size_combo = QComboBox()
        font_sizes = [str(i) for i in [8, 9, 10, 11, 12, 14, 16, 18, 20, 22, 24]]
        self.font_size_combo.addItems(font_sizes)
        current_size_str = str(current_font_size)
        if current_size_str in font_sizes:
            self.font_size_combo.setCurrentText(current_size_str)
        layout.addWidget(self.font_size_combo)

        # 暗色模式
        self.dark_check = QCheckBox(tr.get('settings_dark_mode', 'Dark Mode'))
        self.dark_check.setChecked(current_dark_mode)
        layout.addWidget(self.dark_check)

        # 使用默认语言库
        self.default_check = QCheckBox(tr.get('settings_use_default_lib', 'Use default library'))
        self.default_check.setChecked(use_default)
        layout.addWidget(self.default_check)

        # 细粒度替换
        self.fine_check = QCheckBox(tr.get('settings_fine_grained', 'Fine-grained replace'))
        self.fine_check.setChecked(fine_grain)
        layout.addWidget(self.fine_check)

        # 显示导航面板
        self.nav_check = QCheckBox(tr.get('settings_show_nav', 'Show navigation panel'))
        self.nav_check.setChecked(show_nav)
        layout.addWidget(self.nav_check)

        # 退出时清理备份
        self.backup_check = QCheckBox(tr.get('settings_clean_backup', 'Clean backups on exit'))
        self.backup_check.setChecked(current_clean_backup)
        layout.addWidget(self.backup_check)

        # 按钮
        btn_layout = QHBoxLayout()
        self.apply_btn = QPushButton(tr.get('settings_apply_btn', 'Apply'))
        self.close_btn = QPushButton(tr.get('settings_close_btn', 'Close'))
        btn_layout.addStretch()
        btn_layout.addWidget(self.apply_btn)
        btn_layout.addWidget(self.close_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)
        self.apply_btn.clicked.connect(self.on_apply)
        self.close_btn.clicked.connect(self.reject)

    def retranslate(self, tr):
        self.tr = tr
        self.setWindowTitle(tr.get('settings_title', 'Program Settings'))
        self.style_label.setText(tr.get('settings_style_label', 'Interface Style:'))
        self.lang_label.setText(tr.get('settings_lang_label', 'Interface Language:'))
        self.font_label.setText(tr.get('settings_font_label', 'Interface Font:'))
        self.font_size_label.setText(tr.get('settings_font_size_label', 'Font Size:'))
        self.dark_check.setText(tr.get('settings_dark_mode', 'Dark Mode'))
        self.default_check.setText(tr.get('settings_use_default_lib', 'Use default library'))
        self.fine_check.setText(tr.get('settings_fine_grained', 'Fine-grained replace'))
        self.nav_check.setText(tr.get('settings_show_nav', 'Show navigation panel'))
        self.backup_check.setText(tr.get('settings_clean_backup', 'Clean backups on exit'))
        self.apply_btn.setText(tr.get('settings_apply_btn', 'Apply'))
        self.close_btn.setText(tr.get('settings_close_btn', 'Close'))

    def on_apply(self):
        self.applied.emit(
            self.style_combo.currentText(),
            self.lang_combo.currentText(),
            self.font_combo.currentText(),
            int(self.font_size_combo.currentText()),
            self.default_check.isChecked(),
            self.fine_check.isChecked(),
            self.nav_check.isChecked(),
            self.dark_check.isChecked(),
            self.backup_check.isChecked()
        )
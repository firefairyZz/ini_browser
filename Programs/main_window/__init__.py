import os
from PyQt5.QtWidgets import (
    QMainWindow, QApplication, QStyleFactory, QMessageBox
)
from PyQt5.QtGui import QFont
from .base import BaseBrowser
from .ui import UIBuilder
from .file_ops import FileOps
from .bookmarks import BookmarksManager
from .plugins_manager import PluginsManager
from .theme import ThemeManager
from .events import EventHandlers

class IniBrowser(QMainWindow, BaseBrowser, UIBuilder, FileOps,
                 BookmarksManager, PluginsManager, ThemeManager, EventHandlers):
    def __init__(self, initial_file=None):
        QMainWindow.__init__(self)
        BaseBrowser.__init__(self)
        self.load_plugins()
        self.init_ui()

        self.apply_saved_settings()

        self.tab_widget.currentChanged.connect(self.on_tab_changed)
        self.refresh_file_list()
        self.update_recent_menu()
        self.update_bookmarks_menu()
        self.editor.populate_tree = self.populate_tree

        # 处理命令行传入的文件
        if initial_file:
            if os.path.isfile(initial_file):
                self.file_mgr.open_file(initial_file)
            else:
                QMessageBox.warning(
                    self, "File Not Found",
                    f"The specified file does not exist:\n{initial_file}"
                )

    def apply_saved_settings(self):
        """应用所有从配置文件读取的用户偏好"""
        # 1. 样式
        if self.current_style in QStyleFactory.keys():
            QApplication.instance().setStyle(self.current_style)
        # 2. 字体
        QApplication.instance().setFont(QFont(self.current_font, self.current_font_size))
        # 3. 暗色/亮色主题（包括标题栏、工具栏样式）
        self.update_theme()
        # 4. 语言
        self.apply_ui_language(self.current_ui_lang)
        self.keyword_dict = self.load_keyword_dict()
        # 5. 字典替换开关
        self.dict_checkbox.setChecked(self.enable_replace)
        # 6. 导航面板可见性
        self.file_list.setVisible(self.show_nav)
        self.path_label.setVisible(self.show_nav)
        self.refresh_nav_btn.setVisible(self.show_nav)
        self.hide_nav_btn.setChecked(not self.show_nav)
        self.action_nav.setChecked(self.show_nav)
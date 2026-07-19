import os
import json
import configparser
import importlib
import sys
import ctypes
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QTreeWidget, QTreeWidgetItem,
    QSplitter, QAction, QMenu, QToolBar, QStatusBar, QLabel, QLineEdit,
    QCheckBox, QPushButton, QHeaderView, QStyleFactory, QMessageBox,
    QApplication, QDialog, QListWidget, QListWidgetItem, QVBoxLayout,
    QFileDialog, QFrame
)
from PyQt5.QtCore import QDir, Qt, QFileSystemWatcher
from PyQt5.QtGui import (
    QPixmap, QIcon, QFont, QKeySequence, QColor, QPalette
)

from Programs.settings_manager import (
    load_app_settings, save_app_settings, load_bookmarks, save_bookmarks,
    load_plugins_state, save_plugins_state
)
from Programs.file_manager import FileManager
from Programs.editor_actions import EditorActions
from Programs.tab_widget import FileTabWidget
from Programs.readonly_delegate import ReadOnlyColumnDelegate
from Programs.utils import (
    load_ui_translations, load_keyword_dict, get_available_languages,
    get_display_text as core_get_display_text
)
from Programs.settings_dialog import SettingsDialog
from Programs.about_dialog import AboutDialog
from Programs import generate_default_libs

# ──────────────── Windows 11 标题栏暗色适配 ────────────────
DWMWA_USE_IMMERSIVE_DARK_MODE = 20
DWMWA_CAPTION_COLOR = 35

def set_dark_title_bar(window, dark=True):
    """设置 Windows 10/11 标题栏的暗色模式"""
    try:
        hwnd = int(window.winId())
        value = ctypes.c_int(dark)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE,
            ctypes.byref(value), ctypes.sizeof(value)
        )
        if dark:
            caption_color = 0x002b2b2b
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, DWMWA_CAPTION_COLOR,
                ctypes.byref(ctypes.c_int(caption_color)),
                ctypes.sizeof(ctypes.c_int)
            )
    except Exception:
        pass

# ──────────────── 常量 ────────────────
APP_ICON = "ini.png"
DARK_QSS = """
QWidget { background-color: #2b2b2b; color: #dcdcdc; }
QMainWindow { background-color: #2b2b2b; }
QMenuBar { background-color: #2b2b2b; color: #dcdcdc; }
QMenuBar::item:selected { background: #3c3c3c; }
QMenu { background-color: #2b2b2b; color: #dcdcdc; }
QMenu::item:selected { background-color: #3c3c3c; }
QToolBar { background-color: #2b2b2b; border: none; min-height: 40px; spacing: 8px; }
QTreeWidget { background-color: #3c3c3c; alternate-background-color: #454545; color: #dcdcdc; }
QHeaderView::section { background-color: #444; color: #dcdcdc; }
QPushButton { background-color: #555; color: white; border: 1px solid #666; border-radius: 4px; padding: 4px 12px; }
QPushButton:hover { background-color: #666; }
QPushButton:pressed { background-color: #777; }
QLineEdit, QComboBox { background-color: #3c3c3c; color: #dcdcdc; border: 1px solid #555; }
QLabel { color: #dcdcdc; }
QCheckBox { color: #dcdcdc; }
QStatusBar { background-color: #222; color: #aaa; }
QLabel#pathLabel { background-color: #3c3c3c; padding: 2px 6px; border: 1px solid #555; border-radius: 4px; color: #dcdcdc; }
QTabWidget::pane { border: 1px solid #555; }
QTabBar::tab { background-color: #3c3c3c; color: #dcdcdc; border: 1px solid #555; padding: 4px 10px; margin-right: 2px; }
QTabBar::tab:selected { background-color: #2b2b2b; border-bottom-color: #2b2b2b; }
QTabBar::tab:hover { background-color: #444; }
QScrollBar:vertical { background: #2b2b2b; width: 10px; }
QScrollBar::handle:vertical { background: #555; border-radius: 5px; }
QScrollBar::handle:vertical:hover { background: #777; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
"""

SETTINGS_FILE = os.path.join("ini", "app_settings.ini")
BACKUP_DIR = "bak"
PLUGINS_DIR = os.path.join("Users", "Plugins")

def ensure_directories_and_defaults():
    os.makedirs("ini", exist_ok=True)
    os.makedirs("lib", exist_ok=True)
    os.makedirs(BACKUP_DIR, exist_ok=True)
    os.makedirs(PLUGINS_DIR, exist_ok=True)

    default_ini = os.path.join("ini", "~.ini")
    if not os.path.exists(default_ini):
        config = configparser.ConfigParser()
        config['Settings'] = {'language': 'zh_CN', 'auto_save': 'true', 'max_retries': '3'}
        config['Paths'] = {'data_dir': './data', 'output_dir': './output'}
        with open(default_ini, 'w', encoding='utf-8') as f:
            config.write(f)

    en_lib = os.path.join("lib", "en.lib")
    if not os.path.exists(en_lib):
        with open(en_lib, 'w', encoding='utf-8') as f:
            pass

    zh_lib = os.path.join("lib", "zh_CN.lib")
    if not os.path.exists(zh_lib):
        zh_content = (
            "# 界面翻译\n"
            "ui.menu_file = 文件\n"
            "ui.action_open = 打开...\n"
            "ui.menu_recent = 最近文件\n"
            "ui.action_save = 保存\n"
            "ui.action_exit = 退出\n"
            "ui.action_export_json = 导出为JSON...\n"
            "ui.action_import_json = 从JSON导入...\n"
            "ui.menu_edit = 编辑\n"
            "ui.action_undo = 撤销\n"
            "ui.action_redo = 重做\n"
            "ui.menu_view = 查看\n"
            "ui.action_dark = 暗色模式\n"
            "ui.action_nav = 导航面板\n"
            "ui.action_enable_plugins = 启用插件\n"
            "ui.action_manage_plugins = 管理插件...\n"
            "ui.menu_help = 帮助\n"
            "ui.action_about = 关于\n"
            "ui.menu_bookmarks = 书签\n"
            "ui.action_add_bookmark = 添加当前文件夹\n"
            "ui.manage_bookmarks = 管理书签...\n"
            "ui.manage_bookmarks_title = 管理书签\n"
            "ui.manage_bookmarks_remove = 删除选中\n"
            "ui.manage_plugins_title = 管理插件\n"
            "ui.apply = 应用\n"
            "ui.search_label = 搜索：\n"
            "ui.case_check = 区分大小写\n"
            "ui.regex_check = 正则\n"
            "ui.undo_btn = 撤销\n"
            "ui.redo_btn = 重做\n"
            "ui.search_placeholder = 搜索键/值...\n"
            "ui.refresh = 刷新\n"
            "ui.hide_panel = 隐藏面板\n"
            "ui.enable_dict = 启用字典替换\n"
            "ui.save = 保存\n"
            "ui.settings = 设置\n"
            "ui.about = 关于\n"
            "ui.about_title = 关于 Ini Browser\n"
            "ui.about_text = Ini Browser\\n\\n版本 1.2.10.1458\\n\\nFirefairy ©2026 th\\n\\nGitHub: <a href=\"https://github.com/firefairyZz\">firefairyZz</a>\n"
            "ui.status_not_selected = -未选择-\n"
            "ui.key_header = 键\n"
            "ui.value_header = 值\n"
            "ui.settings_title = 程序设置\n"
            "ui.settings_style_label = 界面样式：\n"
            "ui.settings_lang_label = 界面语言：\n"
            "ui.settings_font_label = 界面字体：\n"
            "ui.settings_font_size_label = 字体大小：\n"
            "ui.settings_dark_mode = 暗色模式\n"
            "ui.settings_clean_backup = 退出时清理备份\n"
            "ui.settings_apply_btn = 应用\n"
            "ui.settings_close_btn = 关闭\n"
            "ui.settings_use_default_lib = 使用默认语言库\n"
            "ui.settings_fine_grained = 细粒度替换\n"
            "ui.settings_show_nav = 显示导航面板\n"
            "ui.confirm_save_title = 确认保存\n"
            "ui.confirm_save_message = 是否将修改保存到文件？\n"
            "ui.save_success_title = 保存成功\n"
            "ui.save_success_message = 配置已保存。\n"
            "ui.file_modified_title = 文件已被修改\n"
            "ui.file_modified_message = 文件 {name} 已在外部被修改。\\n您有未保存的修改，是否放弃这些修改并重新加载文件？\n"
            "ui.non_standard_title = 提示\n"
            "ui.non_standard_message = 该文件不是标准 INI 格式，将以纯文本方式显示，不可编辑。\n"
            "ui.unsaved_changes_title = 未保存的修改\n"
            "ui.unsaved_changes_message = 关闭前是否保存？\n"
            "ui.save_btn_text = 保存\n"
            "ui.discard_btn_text = 不保存\n"
            "ui.cancel_btn_text = 取消\n"
            "ui.no_changes = 没有需要保存的修改。\n"
            "\n"
            "# 关键词翻译\n"
            "Settings = 设置\n"
            "Paths = 路径\n"
            "language = 语言\n"
            "auto_save = 自动保存\n"
            "max_retries = 最大重试次数\n"
            "data_dir = 数据目录\n"
            "output_dir = 输出目录\n"
        )
        with open(zh_lib, 'w', encoding='utf-8') as f:
            f.write(zh_content)

    generate_default_libs.generate_default_lib("zh_CN")


class IniBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        ensure_directories_and_defaults()
        self.settings = load_app_settings()
        self.current_style = self.settings['style']
        self.current_ui_lang = self.settings['ui_lang']
        self.current_font = self.settings['font_family']
        self.current_font_size = self.settings['font_size']
        self.use_default_lib = self.settings['use_default_lib']
        self.fine_grained_replace = self.settings['fine_grained']
        self.show_nav = self.settings['show_nav']
        self.dark_mode = self.settings['dark_mode']
        self.clean_backup = self.settings['clean_backup']
        self.enable_plugins = self.settings.get('enable_plugins', False)
        self.recent_files = self.settings.get('recent_files', [])

        self.enable_replace = False
        self.ui_trans = {}
        self.keyword_dict = {}
        self.plugins = []

        if self.current_style in QStyleFactory.keys():
            QApplication.instance().setStyle(self.current_style)

        self.file_watcher = QFileSystemWatcher()
        if os.path.exists(SETTINGS_FILE):
            self.file_watcher.addPath(SETTINGS_FILE)
        self.file_watcher.fileChanged.connect(self._on_file_watcher)

        self.file_mgr = FileManager(self)
        self.editor = EditorActions(self)

        self.bookmarks = load_bookmarks()
        self.load_plugins()

        self.init_ui()
        self.update_theme()
        self.apply_ui_language(self.current_ui_lang)
        self.keyword_dict = load_keyword_dict(self.current_ui_lang)

        self.tab_widget.currentChanged.connect(self.on_tab_changed)
        self.refresh_file_list()
        self.update_recent_menu()
        self.update_bookmarks_menu()

        self.editor.populate_tree = self.populate_tree

    def load_plugins(self):
        self.plugins = []
        if not os.path.isdir(PLUGINS_DIR):
            return
        if PLUGINS_DIR not in sys.path:
            sys.path.insert(0, PLUGINS_DIR)
        state = load_plugins_state()
        for filename in sorted(os.listdir(PLUGINS_DIR)):
            if filename.endswith('.py') and filename != '__init__.py':
                module_name = filename[:-3]
                enabled = state.get(module_name, True)
                try:
                    module = importlib.import_module(module_name)
                    if hasattr(module, 'translate'):
                        self.plugins.append({
                            'name': module_name,
                            'func': module.translate,
                            'enabled': enabled
                        })
                except Exception as e:
                    print(f"Failed to load plugin {filename}: {e}")

    def init_ui(self):
        self.setWindowTitle("Ini Browser")
        self.resize(1000, 600)
        self.setWindowIcon(QIcon(APP_ICON))
        self.current_dir = os.getcwd()

        menubar = self.menuBar()
        self.menu_file = menubar.addMenu("File")
        self.action_open = QAction("Open...", self)
        self.action_open.setShortcut(QKeySequence.Open)
        self.action_open.triggered.connect(self.file_mgr.browse_file)
        self.menu_file.addAction(self.action_open)

        self.menu_recent = self.menu_file.addMenu("Recent Files")
        self.menu_file.addSeparator()

        self.action_save = QAction("Save", self)
        self.action_save.setShortcut(QKeySequence.Save)
        self.action_save.triggered.connect(self.file_mgr.save_changes)
        self.menu_file.addAction(self.action_save)

        self.action_export_json = QAction("Export as JSON...", self)
        self.action_export_json.triggered.connect(self.export_to_json)
        self.menu_file.addAction(self.action_export_json)

        self.action_import_json = QAction("Import from JSON...", self)
        self.action_import_json.triggered.connect(self.import_from_json)
        self.menu_file.addAction(self.action_import_json)

        self.menu_file.addSeparator()
        self.action_exit = QAction("Exit", self)
        self.action_exit.setShortcut(QKeySequence("Ctrl+Q"))
        self.action_exit.triggered.connect(self.close)
        self.menu_file.addAction(self.action_exit)

        self.menu_edit = menubar.addMenu("Edit")
        self.action_undo = QAction("Undo", self)
        self.action_undo.setShortcut(QKeySequence.Undo)
        self.action_undo.triggered.connect(self.editor.undo)
        self.menu_edit.addAction(self.action_undo)

        self.action_redo = QAction("Redo", self)
        self.action_redo.setShortcut(QKeySequence.Redo)
        self.action_redo.triggered.connect(self.editor.redo)
        self.menu_edit.addAction(self.action_redo)

        self.menu_view = menubar.addMenu("View")
        self.action_dark = QAction("Dark Mode", self, checkable=True)
        self.action_dark.setChecked(self.dark_mode)
        self.action_dark.toggled.connect(self.toggle_dark_mode)
        self.menu_view.addAction(self.action_dark)

        self.action_nav = QAction("Navigation Panel", self, checkable=True)
        self.action_nav.setChecked(self.show_nav)
        self.action_nav.toggled.connect(self.toggle_nav_panel)
        self.menu_view.addAction(self.action_nav)

        self.action_enable_plugins = QAction("Enable Plugins", self, checkable=True)
        self.action_enable_plugins.setChecked(self.enable_plugins)
        self.action_enable_plugins.toggled.connect(self.toggle_plugins)
        self.menu_view.addAction(self.action_enable_plugins)

        self.action_manage_plugins = QAction("Manage Plugins...", self)
        self.action_manage_plugins.triggered.connect(self.manage_plugins)
        self.menu_view.addAction(self.action_manage_plugins)

        self.menu_bookmarks = menubar.addMenu("Bookmarks")
        self.action_add_bookmark = QAction("Add Current Folder", self)
        self.action_add_bookmark.triggered.connect(self.add_bookmark)
        self.menu_bookmarks.addAction(self.action_add_bookmark)
        self.menu_bookmarks.addSeparator()
        self.manage_bookmarks_action = None

        self.menu_help = menubar.addMenu("Help")
        self.action_about = QAction("About", self)
        self.action_about.triggered.connect(self.show_about)
        self.menu_help.addAction(self.action_about)

        self.toolbar = QToolBar("Main Toolbar")
        self.addToolBar(self.toolbar)

        self.search_label = QLabel("Search:")
        self.toolbar.addWidget(self.search_label)
        self.search_box = QLineEdit()
        self.search_box.setMaximumWidth(200)
        self.search_box.setPlaceholderText("Search keys/values...")
        self.search_box.textChanged.connect(self.editor.on_search)
        self.toolbar.addWidget(self.search_box)

        self.case_check = QCheckBox("Case")
        self.case_check.toggled.connect(self.editor.on_search)
        self.toolbar.addWidget(self.case_check)
        self.regex_check = QCheckBox("Regex")
        self.regex_check.toggled.connect(self.editor.on_search)
        self.toolbar.addWidget(self.regex_check)

        self.toolbar.addSeparator()

        self.undo_btn = QPushButton("Undo")
        self.undo_btn.clicked.connect(self.editor.undo)
        self.toolbar.addWidget(self.undo_btn)
        self.redo_btn = QPushButton("Redo")
        self.redo_btn.clicked.connect(self.editor.redo)
        self.toolbar.addWidget(self.redo_btn)

        self.toolbar.addSeparator()
        self.refresh_nav_btn = QPushButton("Refresh")
        self.refresh_nav_btn.clicked.connect(self.refresh_file_list)
        self.toolbar.addWidget(self.refresh_nav_btn)
        self.hide_nav_btn = QCheckBox("Hide Panel")
        self.hide_nav_btn.setChecked(not self.show_nav)
        self.hide_nav_btn.toggled.connect(self.toggle_nav_panel)
        self.toolbar.addWidget(self.hide_nav_btn)

        self.toolbar.addSeparator()
        self.settings_btn = QPushButton("Settings")
        self.settings_btn.clicked.connect(self.open_settings)
        self.toolbar.addWidget(self.settings_btn)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)

        self.splitter = QSplitter(Qt.Horizontal)
        self.file_list = QTreeWidget()
        self.file_list.setColumnCount(2)
        self.file_list.setHeaderLabels(["Name", "Type"])
        self.file_list.setRootIsDecorated(False)
        self.file_list.setSortingEnabled(True)
        self.file_list.sortByColumn(0, Qt.AscendingOrder)
        self.file_list.setTextElideMode(Qt.ElideRight)
        self.file_list.itemDoubleClicked.connect(self.on_file_list_double_clicked)

        self.tab_widget = FileTabWidget()
        self.tab_widget.tab_close_requested.connect(self.close_tab)

        self.splitter.addWidget(self.file_list)
        self.splitter.addWidget(self.tab_widget)
        self.splitter.setStretchFactor(0, 0)
        self.splitter.setStretchFactor(1, 1)
        main_layout.addWidget(self.splitter)

        # 创建地址标签（放在状态栏之前）
        self.path_label = QLabel(self.current_dir)
        self.path_label.setObjectName("pathLabel")
        self.path_label.setFrameStyle(QLabel.Sunken | QLabel.Panel)

        # 状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_label = QLabel("- No file selected -")
        self.status_bar.addPermanentWidget(self.status_label)

        self.dict_checkbox = QCheckBox("Enable Dictionary")
        self.dict_checkbox.setChecked(False)
        self.dict_checkbox.clicked.connect(self.on_dict_toggle)
        self.status_bar.addPermanentWidget(self.dict_checkbox)

        # 地址标签放在 dict_checkbox 右侧
        self.status_bar.addPermanentWidget(self.path_label)

        self.retranslate_ui()

    def retranslate_ui(self):
        tr = self.ui_trans
        self.menu_file.setTitle(tr.get('menu_file', 'File'))
        self.action_open.setText(tr.get('action_open', 'Open...'))
        self.menu_recent.setTitle(tr.get('menu_recent', 'Recent Files'))
        self.action_save.setText(tr.get('action_save', 'Save'))
        self.action_export_json.setText(tr.get('action_export_json', 'Export as JSON...'))
        self.action_import_json.setText(tr.get('action_import_json', 'Import from JSON...'))
        self.action_exit.setText(tr.get('action_exit', 'Exit'))
        self.menu_edit.setTitle(tr.get('menu_edit', 'Edit'))
        self.action_undo.setText(tr.get('action_undo', 'Undo'))
        self.action_redo.setText(tr.get('action_redo', 'Redo'))
        self.menu_view.setTitle(tr.get('menu_view', 'View'))
        self.action_dark.setText(tr.get('action_dark', 'Dark Mode'))
        self.action_nav.setText(tr.get('action_nav', 'Navigation Panel'))
        self.action_enable_plugins.setText(tr.get('action_enable_plugins', 'Enable Plugins'))
        self.action_manage_plugins.setText(tr.get('action_manage_plugins', 'Manage Plugins...'))
        self.menu_help.setTitle(tr.get('menu_help', 'Help'))
        self.action_about.setText(tr.get('action_about', 'About'))
        self.menu_bookmarks.setTitle(tr.get('menu_bookmarks', 'Bookmarks'))
        self.action_add_bookmark.setText(tr.get('action_add_bookmark', 'Add Current Folder'))
        if self.manage_bookmarks_action:
            self.manage_bookmarks_action.setText(tr.get('manage_bookmarks', 'Manage Bookmarks...'))
        self.search_label.setText(tr.get('search_label', 'Search:'))
        self.case_check.setText(tr.get('case_check', 'Case'))
        self.regex_check.setText(tr.get('regex_check', 'Regex'))
        self.undo_btn.setText(tr.get('undo_btn', 'Undo'))
        self.redo_btn.setText(tr.get('redo_btn', 'Redo'))
        self.refresh_nav_btn.setText(tr.get('refresh', 'Refresh'))
        self.hide_nav_btn.setText(tr.get('hide_panel', 'Hide Panel'))
        self.settings_btn.setText(tr.get('settings', 'Settings'))
        self.dict_checkbox.setText(tr.get('enable_dict', 'Enable Dictionary'))
        self.search_box.setPlaceholderText(tr.get('search_placeholder', 'Search keys/values...'))
        self.file_list.setHeaderLabels([tr.get('name', 'Name'), tr.get('type', 'Type')])
        tree = self.tab_widget.currentWidget()
        if tree and tree.property("file_path"):
            self.status_label.setText(f"{tr.get('current_selection', 'Current selection')}: {tree.property('file_path')}")
        else:
            self.status_label.setText(tr.get('status_not_selected', '- Not selected -'))

    def apply_ui_language(self, lang):
        self.ui_trans = load_ui_translations(lang)
        self.retranslate_ui()

    def refresh_file_list(self):
        self.file_list.clear()
        if not os.path.exists(self.current_dir):
            return
        folder_type = self.ui_trans.get('folder_type', 'Folder')
        ini_type = self.ui_trans.get('ini_file_type', 'Config File')

        item_ = QTreeWidgetItem()
        item_.setText(0, "..")
        item_.setText(1, folder_type)
        self.file_list.addTopLevelItem(item_)

        for f in sorted(os.listdir(self.current_dir)):
            full = os.path.join(self.current_dir, f)
            if os.path.isdir(full):
                item = QTreeWidgetItem()
                item.setText(0, f)
                item.setText(1, folder_type)
                self.file_list.addTopLevelItem(item)

        for f in sorted(os.listdir(self.current_dir)):
            full = os.path.join(self.current_dir, f)
            if os.path.isfile(full) and f.lower().endswith('.ini'):
                item = QTreeWidgetItem()
                item.setText(0, f)
                item.setText(1, ini_type)
                self.file_list.addTopLevelItem(item)

    def on_file_list_double_clicked(self, item):
        text = item.text(0)
        item_type = item.text(1)
        if text == "..":
            parent_dir = os.path.dirname(self.current_dir)
            if parent_dir and parent_dir != self.current_dir:
                self.current_dir = parent_dir
                self.path_label.setText(self.current_dir)
                self.refresh_file_list()
        elif item_type == self.ui_trans.get('folder_type', 'Folder'):
            new_dir = os.path.join(self.current_dir, text)
            if os.path.isdir(new_dir):
                self.current_dir = new_dir
                self.path_label.setText(self.current_dir)
                self.refresh_file_list()
        else:
            full_path = os.path.join(self.current_dir, text)
            self.file_mgr.open_file(full_path)

    def toggle_dark_mode(self, checked):
        self.dark_mode = checked
        self.update_theme()
        self._save_current_settings()

    def toggle_nav_panel(self, checked):
        if self.sender() == self.hide_nav_btn:
            self.show_nav = not checked
        elif self.sender() == self.action_nav:
            self.show_nav = checked
        self.file_list.setVisible(self.show_nav)
        self.path_label.setVisible(self.show_nav)
        self.refresh_nav_btn.setVisible(self.show_nav)
        self.hide_nav_btn.blockSignals(True)
        self.hide_nav_btn.setChecked(not self.show_nav)
        self.hide_nav_btn.blockSignals(False)
        self.action_nav.blockSignals(True)
        self.action_nav.setChecked(self.show_nav)
        self.action_nav.blockSignals(False)
        self._save_current_settings()

    def toggle_plugins(self, checked):
        self.enable_plugins = checked
        self._save_current_settings()
        tree = self.tab_widget.currentWidget()
        if tree and not tree.property("is_raw"):
            self.editor.populate_tree(tree, tree.property("config"), True)

    def update_theme(self):
        if self.dark_mode:
            dark_palette = QPalette()
            dark_palette.setColor(QPalette.Window, QColor(43, 43, 43))
            dark_palette.setColor(QPalette.WindowText, QColor(220, 220, 220))
            dark_palette.setColor(QPalette.Base, QColor(60, 60, 60))
            dark_palette.setColor(QPalette.AlternateBase, QColor(45, 45, 45))
            dark_palette.setColor(QPalette.ToolTipBase, QColor(43, 43, 43))
            dark_palette.setColor(QPalette.ToolTipText, QColor(220, 220, 220))
            dark_palette.setColor(QPalette.Text, QColor(220, 220, 220))
            dark_palette.setColor(QPalette.Button, QColor(60, 60, 60))
            dark_palette.setColor(QPalette.ButtonText, QColor(220, 220, 220))
            dark_palette.setColor(QPalette.BrightText, QColor(255, 0, 0))
            dark_palette.setColor(QPalette.Highlight, QColor(42, 130, 218))
            dark_palette.setColor(QPalette.HighlightedText, QColor(0, 0, 0))
            QApplication.instance().setPalette(dark_palette)
            QApplication.instance().setStyleSheet(DARK_QSS)
            set_dark_title_bar(self, True)
        else:
            QApplication.instance().setPalette(QApplication.style().standardPalette())
            QApplication.instance().setStyleSheet("")
            self.toolbar.setStyleSheet("QToolBar { min-height: 40px; spacing: 8px; }")
            set_dark_title_bar(self, False)

    def add_recent_file(self, path):
        if path in self.recent_files:
            self.recent_files.remove(path)
        self.recent_files.insert(0, path)
        self.recent_files = self.recent_files[:5]
        self._save_current_settings()
        self.update_recent_menu()

    def update_recent_menu(self):
        self.menu_recent.clear()
        for f in self.recent_files:
            action = QAction(f, self)
            action.triggered.connect(lambda checked, p=f: self.file_mgr.open_file(p))
            self.menu_recent.addAction(action)
        if not self.recent_files:
            self.menu_recent.addAction("(Empty)").setEnabled(False)

    def open_settings(self):
        dlg = SettingsDialog(
            self.current_style, self.current_ui_lang, get_available_languages(),
            self.use_default_lib, self.fine_grained_replace, self.show_nav,
            self.current_font, self.current_font_size,
            self.dark_mode, self.clean_backup, tr=self.ui_trans
        )
        dlg.setWindowIcon(QIcon(APP_ICON))
        if self.dark_mode:
            set_dark_title_bar(dlg, True)

        def on_apply(style, lang, font, size, use_def, fine, nav, dark, clean):
            if style in QStyleFactory.keys():
                QApplication.instance().setStyle(style)
                self.current_style = style
            self.current_ui_lang = lang
            self.current_font = font
            self.current_font_size = size
            self.use_default_lib = use_def
            self.fine_grained_replace = fine
            self.show_nav = nav
            self.dark_mode = dark
            self.clean_backup = clean

            self.apply_ui_language(lang)
            self.keyword_dict = load_keyword_dict(lang)

            QApplication.instance().setFont(QFont(font, size))
            self.update_theme()
            self.file_list.setVisible(nav)
            self.path_label.setVisible(nav)
            self.refresh_nav_btn.setVisible(nav)
            self.hide_nav_btn.setChecked(not nav)
            self.action_nav.setChecked(nav)

            self._save_current_settings()
            for idx in range(self.tab_widget.count()):
                tree = self.tab_widget.widget(idx)
                if tree and not tree.property("is_raw"):
                    self.editor.populate_tree(tree, tree.property("config"), True)

        dlg.applied.connect(on_apply)
        dlg.exec_()

    def show_about(self):
        dlg = AboutDialog(tr=self.ui_trans)
        dlg.setWindowIcon(QIcon(APP_ICON))
        if self.dark_mode:
            set_dark_title_bar(dlg, True)
        dlg.exec_()

    def on_dict_toggle(self):
        self.enable_replace = self.dict_checkbox.isChecked()
        for idx in range(self.tab_widget.count()):
            tree = self.tab_widget.widget(idx)
            if tree and not tree.property("is_raw"):
                self.editor.populate_tree(tree, tree.property("config"), True)
        current_tree = self.tab_widget.currentWidget()
        if current_tree and not current_tree.property("is_raw"):
            self.editor.populate_tree(current_tree, current_tree.property("config"), True)

    def on_tab_changed(self, idx):
        if idx < 0:
            return
        tree = self.tab_widget.widget(idx)
        if tree:
            file_path = tree.property("file_path")
            if file_path:
                self.status_label.setText(f"{self.ui_trans.get('current_selection', 'Current selection')}: {file_path}")
            else:
                self.status_label.setText(self.ui_trans.get('status_not_selected', '- Not selected -'))

    def close_tab(self, idx):
        tree = self.tab_widget.widget(idx)
        if tree.property("unsaved"):
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Warning)
            msg.setWindowTitle(self.ui_trans.get('unsaved_changes_title', 'Unsaved Changes'))
            msg.setText(self.ui_trans.get('unsaved_changes_message', 'Save before closing?'))
            save_btn = msg.addButton(self.ui_trans.get('save_btn_text', 'Save'), QMessageBox.YesRole)
            discard_btn = msg.addButton(self.ui_trans.get('discard_btn_text', 'Discard'), QMessageBox.NoRole)
            cancel_btn = msg.addButton(self.ui_trans.get('cancel_btn_text', 'Cancel'), QMessageBox.RejectRole)
            msg.setDefaultButton(save_btn)
            msg.exec_()
            clicked = msg.clickedButton()
            if clicked == save_btn:
                self.file_mgr.save_changes()
            elif clicked == cancel_btn:
                return
        file_path = tree.property("file_path")
        if file_path and file_path in self.file_watcher.files():
            self.file_watcher.removePath(file_path)
        self.tab_widget.removeTab(idx)

    def _on_file_watcher(self, path):
        if path == SETTINGS_FILE:
            self._reload_settings()
        else:
            self.file_mgr.on_file_changed_externally(path)

    def _reload_settings(self):
        new_settings = load_app_settings()
        self.current_style = new_settings['style']
        self.current_ui_lang = new_settings['ui_lang']
        self.current_font = new_settings['font_family']
        self.current_font_size = new_settings['font_size']
        self.use_default_lib = new_settings['use_default_lib']
        self.fine_grained_replace = new_settings['fine_grained']
        self.show_nav = new_settings['show_nav']
        self.dark_mode = new_settings['dark_mode']
        self.clean_backup = new_settings['clean_backup']
        self.enable_plugins = new_settings.get('enable_plugins', False)
        self.action_enable_plugins.setChecked(self.enable_plugins)
        self.recent_files = new_settings.get('recent_files', [])

        self.update_theme()
        QApplication.instance().setFont(QFont(self.current_font, self.current_font_size))
        self.apply_ui_language(self.current_ui_lang)
        self.keyword_dict = load_keyword_dict(self.current_ui_lang)
        self.file_list.setVisible(self.show_nav)
        self.hide_nav_btn.setChecked(not self.show_nav)
        self.action_nav.setChecked(self.show_nav)
        tree = self.tab_widget.currentWidget()
        if tree and not tree.property("is_raw"):
            self.editor.populate_tree(tree, tree.property("config"), True)
        self.update_recent_menu()
        self.update_bookmarks_menu()

    def _save_current_settings(self):
        settings = {
            'style': self.current_style,
            'ui_lang': self.current_ui_lang,
            'font_family': self.current_font,
            'font_size': self.current_font_size,
            'use_default_lib': self.use_default_lib,
            'fine_grained': self.fine_grained_replace,
            'show_nav': self.show_nav,
            'dark_mode': self.dark_mode,
            'clean_backup': self.clean_backup,
            'enable_plugins': self.enable_plugins,
            'recent_files': self.recent_files
        }
        save_app_settings(settings, self.file_watcher)

    # ---------- 书签功能 ----------
    def add_bookmark(self):
        current = self.current_dir
        if current in self.bookmarks:
            return
        self.bookmarks.append(current)
        save_bookmarks(self.bookmarks, self.file_watcher)
        self.update_bookmarks_menu()

    def remove_bookmark(self, path):
        if path in self.bookmarks:
            self.bookmarks.remove(path)
            save_bookmarks(self.bookmarks, self.file_watcher)
            self.update_bookmarks_menu()

    def goto_bookmark(self, path):
        if os.path.isdir(path):
            self.current_dir = path
            self.path_label.setText(self.current_dir)
            self.refresh_file_list()

    def update_bookmarks_menu(self):
        self.menu_bookmarks.clear()
        self.menu_bookmarks.addAction(self.action_add_bookmark)
        self.menu_bookmarks.addSeparator()
        for path in self.bookmarks:
            action = QAction(path, self)
            action.triggered.connect(lambda checked, p=path: self.goto_bookmark(p))
            self.menu_bookmarks.addAction(action)
        if self.bookmarks:
            self.menu_bookmarks.addSeparator()
            self.manage_bookmarks_action = QAction(
                self.ui_trans.get('manage_bookmarks', 'Manage Bookmarks...'), self
            )
            self.manage_bookmarks_action.triggered.connect(self.manage_bookmarks)
            self.menu_bookmarks.addAction(self.manage_bookmarks_action)

    def manage_bookmarks(self):
        tr = self.ui_trans
        dlg = QDialog(self)
        dlg.setWindowTitle(tr.get('manage_bookmarks_title', 'Manage Bookmarks'))
        dlg.setWindowIcon(QIcon(APP_ICON))
        if self.dark_mode:
            set_dark_title_bar(dlg, True)
        layout = QVBoxLayout(dlg)
        list_widget = QListWidget()
        for path in self.bookmarks:
            list_widget.addItem(path)
        layout.addWidget(list_widget)
        btn_remove = QPushButton(tr.get('manage_bookmarks_remove', 'Remove Selected'))
        layout.addWidget(btn_remove)
        def remove():
            selected = list_widget.currentItem()
            if selected:
                self.remove_bookmark(selected.text())
                list_widget.takeItem(list_widget.currentRow())
        btn_remove.clicked.connect(remove)
        dlg.exec_()
    # -------------------------

    # ---------- 导入/导出 ----------
    def export_to_json(self):
        tree = self.tab_widget.currentWidget()
        if not tree or tree.property("is_raw"):
            QMessageBox.warning(self, "Warning", "No valid INI data to export.")
            return
        config = tree.property("config")
        data = {}
        for section in config.sections():
            data[section] = dict(config.items(section))
        file_path, _ = QFileDialog.getSaveFileName(self, "Export JSON", "", "JSON Files (*.json)")
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                QMessageBox.information(self, "Success", "Exported successfully.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export: {e}")

    def import_from_json(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Import JSON", "", "JSON Files (*.json)")
        if not file_path:
            return
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to read JSON: {e}")
            return

        config = configparser.ConfigParser(interpolation=None)
        for section, items in data.items():
            config.add_section(section)
            for key, value in items.items():
                config.set(section, key, str(value))

        tree = QTreeWidget()
        tree.setColumnCount(2)
        tree.setHeaderLabels([self.ui_trans.get('key_header', 'Key'), self.ui_trans.get('value_header', 'Value')])
        tree.setRootIsDecorated(True)
        tree.setAlternatingRowColors(True)
        tree.header().setSectionResizeMode(0, QHeaderView.Stretch)
        tree.setItemDelegateForColumn(0, ReadOnlyColumnDelegate(tree))
        tree.itemChanged.connect(lambda item, col, t=tree: self.editor.on_item_changed(item, col, t))

        tree.setProperty("config", config)
        tree.setProperty("parsed", True)
        tree.setProperty("raw_text", "")
        tree.setProperty("file_path", None)
        tree.setProperty("unsaved", False)

        self.editor.populate_tree(tree, config, True)

        idx = self.tab_widget.add_file_tab(tree, None, config)
        self.tab_widget.setTabText(idx, os.path.basename(file_path))
        self.tab_widget.setCurrentIndex(idx)
    # -----------------------------

    # ---------- 插件系统 ----------
    def _apply_plugins_on_key(self, key, section, value):
        base = core_get_display_text(key, self.enable_replace, self.use_default_lib,
                                     self.fine_grained_replace, self.current_ui_lang,
                                     self.keyword_dict)
        if not self.enable_plugins:
            return base
        for p in self.plugins:
            if p['enabled']:
                try:
                    new_key = p['func'](key, value, section)
                    if new_key and isinstance(new_key, str):
                        return new_key
                except Exception:
                    pass
        return base

    def populate_tree(self, tree, config, parsed):
        tree.blockSignals(True)
        tree.clear()
        if not parsed or not config.sections():
            ph = QTreeWidgetItem(tree)
            ph.setText(0, "- 空 -")
            ph.setFlags(Qt.NoItemFlags)
            ph.setForeground(0, QColor("gray"))
            tree.setProperty("is_raw", True)
            raw_text = tree.property("raw_text")
            if raw_text:
                tree.clear()
                for line in raw_text.splitlines():
                    item = QTreeWidgetItem(tree)
                    item.setText(0, line)
                    item.setFlags(Qt.NoItemFlags)
        else:
            tree.setProperty("is_raw", False)
            tree.setColumnCount(2)
            tree.setHeaderLabels([self.ui_trans.get('key_header', 'Key'), self.ui_trans.get('value_header', 'Value')])
            for sec in config.sections():
                sec_item = QTreeWidgetItem(tree)
                sec_item.setData(0, Qt.UserRole, sec)
                display_sec = self._apply_plugins_on_key(sec, sec, "")
                sec_item.setText(0, f"[{display_sec}]")
                sec_item.setFlags(sec_item.flags() & ~Qt.ItemIsEditable)
                font = sec_item.font(0)
                font.setBold(True)
                sec_item.setFont(0, font)
                for k, v in config.items(sec):
                    child = QTreeWidgetItem(sec_item)
                    child.setData(0, Qt.UserRole, k)
                    display_key = self._apply_plugins_on_key(k, sec, v)
                    child.setText(0, display_key)
                    child.setText(1, v)
                    child.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsEditable)
        tree.blockSignals(False)
        tree.expandAll()

    def manage_plugins(self):
        tr = self.ui_trans
        dlg = QDialog(self)
        dlg.setWindowTitle(tr.get('manage_plugins_title', 'Manage Plugins'))
        dlg.setWindowIcon(QIcon(APP_ICON))
        if self.dark_mode:
            set_dark_title_bar(dlg, True)
        layout = QVBoxLayout(dlg)
        list_widget = QListWidget()
        for p in self.plugins:
            item = QListWidgetItem(p['name'])
            item.setCheckState(Qt.Checked if p['enabled'] else Qt.Unchecked)
            list_widget.addItem(item)
        layout.addWidget(list_widget)
        btn_apply = QPushButton(tr.get('apply', 'Apply'))
        layout.addWidget(btn_apply)
        def apply():
            for i in range(list_widget.count()):
                item = list_widget.item(i)
                self.plugins[i]['enabled'] = (item.checkState() == Qt.Checked)
            state = {}
            for p in self.plugins:
                state[p['name']] = p['enabled']
            save_plugins_state(state, self.file_watcher)
            tree = self.tab_widget.currentWidget()
            if tree and not tree.property("is_raw"):
                self.editor.populate_tree(tree, tree.property("config"), True)
            dlg.accept()
        btn_apply.clicked.connect(apply)
        dlg.exec_()
    # -----------------------------

    def closeEvent(self, event):
        if self.clean_backup and os.path.exists(BACKUP_DIR):
            for f in os.listdir(BACKUP_DIR):
                try:
                    os.remove(os.path.join(BACKUP_DIR, f))
                except Exception:
                    pass
        for idx in range(self.tab_widget.count()):
            tree = self.tab_widget.widget(idx)
            if tree.property("unsaved"):
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Warning)
                msg.setWindowTitle(self.ui_trans.get('unsaved_changes_title', 'Unsaved Changes'))
                msg.setText(self.ui_trans.get('unsaved_changes_message', 'Some files have unsaved changes. Save before exit?'))
                save_btn = msg.addButton(self.ui_trans.get('save_btn_text', 'Save'), QMessageBox.YesRole)
                discard_btn = msg.addButton(self.ui_trans.get('discard_btn_text', 'Discard'), QMessageBox.NoRole)
                cancel_btn = msg.addButton(self.ui_trans.get('cancel_btn_text', 'Cancel'), QMessageBox.RejectRole)
                msg.setDefaultButton(save_btn)
                msg.exec_()
                clicked = msg.clickedButton()
                if clicked == save_btn:
                    self.file_mgr.save_changes()
                elif clicked == cancel_btn:
                    event.ignore()
                    return
        event.accept()
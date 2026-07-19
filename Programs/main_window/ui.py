import os
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QTreeWidget, QTreeWidgetItem,
    QSplitter, QAction, QMenu, QToolBar, QStatusBar, QLabel, QLineEdit,
    QCheckBox, QPushButton, QHeaderView, QApplication, QComboBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QPixmap
from Programs.FuncImpl.tab_widget import FileTabWidget
from Programs.FuncImpl.utils import load_ui_translations

APP_ICON = "ini.png"

class UIBuilder:
    def init_ui(self):
        self.setWindowTitle("Ini Browser")
        self.resize(1000, 600)
        self.setWindowIcon(QIcon(APP_ICON))
        self.current_dir = os.getcwd() #os.path.join("Users", "ini") 
        os.makedirs(self.current_dir, exist_ok=True)

        # 菜单栏
        menubar = self.menuBar()
        self.menu_file = menubar.addMenu("File")
        self.action_open = QAction("Open...", self)
        self.action_open.setShortcut("Ctrl+O")
        self.action_open.triggered.connect(self.file_mgr.browse_file)
        self.menu_file.addAction(self.action_open)

        self.menu_recent = self.menu_file.addMenu("Recent Files")
        self.menu_file.addSeparator()

        self.action_save = QAction("Save", self)
        self.action_save.setShortcut("Ctrl+S")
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
        self.action_exit.setShortcut("Ctrl+Q")
        self.action_exit.triggered.connect(self.close)
        self.menu_file.addAction(self.action_exit)

        self.menu_edit = menubar.addMenu("Edit")
        self.action_undo = QAction("Undo", self)
        self.action_undo.setShortcut("Ctrl+Z")
        self.action_undo.triggered.connect(self.editor.undo)
        self.menu_edit.addAction(self.action_undo)

        self.action_redo = QAction("Redo", self)
        self.action_redo.setShortcut("Ctrl+Y")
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

        # 工具栏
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

        self.drive_label = QLabel("Drive:")
        self.toolbar.addWidget(self.drive_label)
        self.drive_combo = QComboBox()
        self.drive_combo.currentTextChanged.connect(self.on_drive_changed)
        self.toolbar.addWidget(self.drive_combo)
        self.toolbar.addSeparator()

        self.toolbar.addSeparator()
        self.settings_btn = QPushButton("Settings")
        self.settings_btn.clicked.connect(self.open_settings)
        self.toolbar.addWidget(self.settings_btn)

        # 中央区域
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

        # 地址标签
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
        self.status_bar.addPermanentWidget(self.path_label)

        self.retranslate_ui()
        self.update_tooltips()   # 设置初始工具提示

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
        self.drive_label.setText(tr.get('drive_label', 'Drive:'))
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
        self.update_tooltips()   # 刷新所有工具提示

    def update_tooltips(self):
        """为所有控件设置或刷新工具提示（支持多语言）"""
        tr = self.ui_trans
        if not tr:
            return
        # 菜单项
        self.action_open.setToolTip(tr.get('tooltip_open', 'Open an INI file'))
        self.action_save.setToolTip(tr.get('tooltip_save', 'Save current file'))
        self.action_export_json.setToolTip(tr.get('tooltip_export_json', 'Export current configuration to JSON'))
        self.action_import_json.setToolTip(tr.get('tooltip_import_json', 'Import configuration from a JSON file'))
        self.action_exit.setToolTip(tr.get('tooltip_exit', 'Exit the application'))
        self.action_undo.setToolTip(tr.get('tooltip_undo', 'Undo last change'))
        self.action_redo.setToolTip(tr.get('tooltip_redo', 'Redo last undone change'))
        self.action_dark.setToolTip(tr.get('tooltip_dark', 'Toggle dark mode'))
        self.action_nav.setToolTip(tr.get('tooltip_nav', 'Show or hide the navigation panel'))
        self.action_enable_plugins.setToolTip(tr.get('tooltip_enable_plugins', 'Enable or disable all plugins'))
        self.action_manage_plugins.setToolTip(tr.get('tooltip_manage_plugins', 'Configure individual plugins'))
        self.action_add_bookmark.setToolTip(tr.get('tooltip_add_bookmark', 'Bookmark the current folder'))
        self.action_about.setToolTip(tr.get('tooltip_about', 'About Ini Browser'))

        # 工具栏
        self.search_box.setToolTip(tr.get('tooltip_search', 'Type to search keys or values'))
        self.case_check.setToolTip(tr.get('tooltip_case', 'Match case when searching'))
        self.regex_check.setToolTip(tr.get('tooltip_regex', 'Use regular expression for search'))
        self.undo_btn.setToolTip(tr.get('tooltip_undo', 'Undo last change'))
        self.redo_btn.setToolTip(tr.get('tooltip_redo', 'Redo last undone change'))
        self.refresh_nav_btn.setToolTip(tr.get('tooltip_refresh', 'Refresh the file list'))
        self.hide_nav_btn.setToolTip(tr.get('tooltip_hide_nav', 'Hide or show the navigation panel'))
        self.settings_btn.setToolTip(tr.get('tooltip_settings', 'Open program settings'))
        self.drive_combo.setToolTip(tr.get('tooltip_drive', 'Select a disk drive'))

        # 状态栏
        self.dict_checkbox.setToolTip(tr.get('tooltip_dict', 'Enable dictionary translation for keys'))
        self.path_label.setToolTip(tr.get('tooltip_current_dir', 'Current folder path'))

        # 文件列表（由 file_ops.py 设置，此处可补充列标题提示）
        self.file_list.headerItem().setToolTip(0, tr.get('tooltip_file_name', 'Name'))
        self.file_list.headerItem().setToolTip(1, tr.get('tooltip_file_type', 'Type'))

    def apply_ui_language(self, lang):
        self.ui_trans = load_ui_translations(lang)
        self.retranslate_ui()

    def update_recent_menu(self):
        self.menu_recent.clear()
        for f in self.recent_files:
            action = QAction(f, self)
            action.triggered.connect(lambda checked, p=f: self.file_mgr.open_file(p))
            self.menu_recent.addAction(action)
        if not self.recent_files:
            self.menu_recent.addAction("(Empty)").setEnabled(False)

    def add_recent_file(self, path):
        if path in self.recent_files:
            self.recent_files.remove(path)
        self.recent_files.insert(0, path)
        self.recent_files = self.recent_files[:5]
        self._save_current_settings()
        self.update_recent_menu()

    def on_drive_changed(self, drive):
      if drive:
            new_dir = drive + "\\"
            if os.path.exists(new_dir):
                self.current_dir = new_dir
                self.path_label.setText(self.current_dir)
                self.refresh_file_list()

    def update_drive_list(self):
        self.drive_combo.blockSignals(True)
        self.drive_combo.clear()
        drives = []
        for drive in range(65, 91):   # A-Z
            letter = chr(drive) + ":\\"
            if os.path.exists(letter):
                drives.append(chr(drive) + ":")
        self.drive_combo.addItems(drives)
        # 设置当前驱动器为选中项
        current_drive = os.path.splitdrive(self.current_dir)[0]
        if current_drive in drives:
            self.drive_combo.setCurrentText(current_drive)
        self.drive_combo.blockSignals(False)
import os
import configparser
import shutil
from datetime import datetime
from PyQt5.QtWidgets import QTreeWidget, QTreeWidgetItem, QHeaderView, QMessageBox, QFileDialog
from PyQt5.QtCore import Qt
from Programs.FuncImpl.inline_buttons_delegate import InlineButtonsDelegate

BACKUP_DIR = os.path.join("Users", "bak")

class FileManager:
    def __init__(self, browser):
        self.browser = browser

    def browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self.browser, "Open INI File", "", "INI Files (*.ini)")
        if file_path:
            self.open_file(file_path)

    def open_file(self, file_path):
        for idx in range(self.browser.tab_widget.count()):
            widget = self.browser.tab_widget.widget(idx)
            if widget.property("file_path") == file_path:
                self.browser.tab_widget.setCurrentIndex(idx)
                return

        raw_text, config_obj, parsed = self._load_ini_data(file_path)
        tree = self._create_tree_widget()
        tree.setProperty("config", config_obj)
        tree.setProperty("parsed", parsed)
        tree.setProperty("raw_text", raw_text)
        tree.setProperty("file_path", file_path)
        tree.setProperty("unsaved", False)

        self.browser.editor.populate_tree(tree, config_obj, parsed)

        idx = self.browser.tab_widget.add_file_tab(tree, file_path, config_obj)
        self.browser.tab_widget.setCurrentIndex(idx)
        self.browser.add_recent_file(file_path)
        if file_path not in self.browser.file_watcher.files():
            self.browser.file_watcher.addPath(file_path)

    def _load_ini_data(self, file_path):
        raw_text = ""
        try:
            with open(file_path, 'rb') as f:
                raw = f.read()
                if raw.startswith(b'\xff\xfe'):
                    raw_text = raw.decode('utf-16-le', errors='replace')
                elif raw.startswith(b'\xfe\xff'):
                    raw_text = raw.decode('utf-16-be', errors='replace')
                else:
                    raw_text = raw.decode('utf-8', errors='replace')
        except Exception:
            raw_text = "[无法读取文件原始内容]"

        config = configparser.ConfigParser(interpolation=None)
        parsed = False
        for enc in ['utf-8', 'utf-16', 'gbk', 'latin-1']:
            try:
                config.read(file_path, encoding=enc)
                if config.sections():
                    parsed = True
                    break
            except Exception:
                continue
        return raw_text, config, parsed

    def _create_tree_widget(self):
        tree = QTreeWidget()
        tree.setColumnCount(2)
        tree.setHeaderLabels([self.browser.ui_trans.get('key_header', 'Key'),
                              self.browser.ui_trans.get('value_header', 'Value')])
        tree.setRootIsDecorated(True)
        tree.setAlternatingRowColors(True)
        tree.header().setSectionResizeMode(0, QHeaderView.Stretch)
        tree.header().setSectionResizeMode(1, QHeaderView.Stretch) 

        # 安装自定义委托（悬停按钮：↓ ↑ − +）
        delegate = InlineButtonsDelegate(tree)
        tree.setItemDelegate(delegate)

        # 连接信号
        delegate.add_key_clicked.connect(self.browser.on_inline_add_key)
        delegate.add_section_clicked.connect(self.browser.on_inline_add_section)
        delegate.delete_item_clicked.connect(self.browser.on_inline_delete_item)
        delegate.move_up_clicked.connect(self.browser.on_inline_move_up)
        delegate.move_down_clicked.connect(self.browser.on_inline_move_down)

        tree.itemChanged.connect(lambda item, col, t=tree: self.browser.editor.on_item_changed(item, col, t))
        tree.setContextMenuPolicy(Qt.CustomContextMenu)
        tree.customContextMenuRequested.connect(self.browser.on_tree_context_menu)
        tree.setMouseTracking(True)
        return tree

    def save_changes(self):
        tree = self.browser.tab_widget.currentWidget()
        if not tree or not tree.property("unsaved"):
            QMessageBox.information(self.browser, self.browser.ui_trans.get('save_success_title', 'Save'),
                                    self.browser.ui_trans.get('no_changes', 'No changes to save.'))
            return
        file_path = tree.property("file_path")
        config = tree.property("config")
        if not file_path or not config:
            return
        reply = QMessageBox.question(self.browser, self.browser.ui_trans.get('confirm_save_title', 'Confirm Save'),
                                     self.browser.ui_trans.get('confirm_save_message', 'Save changes to file?'),
                                     QMessageBox.Yes | QMessageBox.No)
        if reply != QMessageBox.Yes:
            return
        if os.path.exists(file_path):
            os.makedirs(BACKUP_DIR, exist_ok=True)
            bak_name = os.path.join(BACKUP_DIR, os.path.basename(file_path) + "." + datetime.now().strftime("%Y%m%d%H%M%S"))
            shutil.copy2(file_path, bak_name)
        if file_path in self.browser.file_watcher.files():
            self.browser.file_watcher.removePath(file_path)
        with open(file_path, 'w', encoding='utf-8') as f:
            config.write(f)
        if file_path not in self.browser.file_watcher.files():
            self.browser.file_watcher.addPath(file_path)
        tree.setProperty("unsaved", False)
        self.browser.status_label.setText(self.browser.ui_trans.get('save_success_message', 'Configuration saved.'))

    def on_file_changed_externally(self, path):
        if path == os.path.join("Users", "ini", "app_settings.ini"):
            self.browser._reload_settings()
            return
        for idx in range(self.browser.tab_widget.count()):
            tree = self.browser.tab_widget.widget(idx)
            if tree and tree.property("file_path") == path:
                if tree.property("unsaved"):
                    reply = QMessageBox.question(self.browser, self.browser.ui_trans.get('file_modified_title', 'File Modified'),
                                                 self.browser.ui_trans.get('file_modified_message', 'File modified externally. Reload?').replace('{name}', os.path.basename(path)),
                                                 QMessageBox.Yes | QMessageBox.No)
                    if reply != QMessageBox.Yes:
                        return
                raw_text, config, parsed = self._load_ini_data(path)
                tree.setProperty("config", config)
                tree.setProperty("raw_text", raw_text)
                tree.setProperty("parsed", parsed)
                self.browser.editor.populate_tree(tree, config, parsed)
                tree.setProperty("unsaved", False)
                break
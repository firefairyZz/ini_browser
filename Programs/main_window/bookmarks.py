import os
from PyQt5.QtWidgets import QAction, QDialog, QVBoxLayout, QListWidget, QPushButton
from PyQt5.QtGui import QIcon
from Programs.FuncImpl.settings_manager import save_bookmarks

APP_ICON = "ini.png"

class BookmarksManager:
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
            from .theme import set_dark_title_bar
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
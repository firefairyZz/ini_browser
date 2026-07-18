import os
from PyQt5.QtWidgets import (
    QAction, QMessageBox, QApplication, QStyleFactory
)
from PyQt5.QtGui import QFont, QIcon
from Programs.FuncImpl.settings_dialog import SettingsDialog
from Programs.FuncImpl.about_dialog import AboutDialog
from Programs.FuncImpl.utils import get_available_languages, load_keyword_dict
from .theme import set_dark_title_bar

APP_ICON = "ini.png"

class EventHandlers:
    """集中处理所有用户交互事件"""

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
            self.populate_tree(tree, tree.property("config"), True)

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

            # 应用语言，刷新界面
            self.apply_ui_language(lang)
            self.keyword_dict = load_keyword_dict(lang)

            QApplication.instance().setFont(QFont(font, size))
            self.update_theme()

            # 立即刷新设置对话框自身的语言
            dlg.retranslate(self.ui_trans)
            # 立即更新设置对话框标题栏
            set_dark_title_bar(dlg, self.dark_mode)
            QApplication.processEvents()

            self.file_list.setVisible(nav)
            self.path_label.setVisible(nav)
            self.refresh_nav_btn.setVisible(nav)
            self.hide_nav_btn.setChecked(not nav)
            self.action_nav.setChecked(nav)

            self._save_current_settings()
            for idx in range(self.tab_widget.count()):
                tree = self.tab_widget.widget(idx)
                if tree and not tree.property("is_raw"):
                    self.populate_tree(tree, tree.property("config"), True)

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
                self.populate_tree(tree, tree.property("config"), True)
        current_tree = self.tab_widget.currentWidget()
        if current_tree and not current_tree.property("is_raw"):
            self.populate_tree(current_tree, current_tree.property("config"), True)

    def on_tab_changed(self, idx):
        if idx < 0:
            return
        tree = self.tab_widget.widget(idx)
        if tree:
            file_path = tree.property("file_path")
            if file_path:
                self.status_label.setText(
                    f"{self.ui_trans.get('current_selection', 'Current selection')}: {file_path}")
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

    def closeEvent(self, event):
        if self.clean_backup and os.path.exists("bak"):
            for f in os.listdir("bak"):
                try:
                    os.remove(os.path.join("bak", f))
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
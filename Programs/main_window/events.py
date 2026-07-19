import os
import io
import sip
from PyQt5.QtWidgets import (
    QAction, QMessageBox, QApplication, QStyleFactory,
    QMenu, QInputDialog, QTreeWidget, QTreeWidgetItemIterator
)
from PyQt5.QtGui import QFont, QIcon, QColor
from PyQt5.QtCore import Qt, QTimer
from Programs.FuncImpl.settings_dialog import SettingsDialog
from Programs.FuncImpl.about_dialog import AboutDialog
from Programs.FuncImpl.utils import get_available_languages, load_keyword_dict
from .theme import set_dark_title_bar

APP_ICON = "ini.png"

class EventHandlers:
    # ================== 主题/面板/设置 ==================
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

            self.apply_ui_language(lang)
            self.keyword_dict = load_keyword_dict(lang)

            QApplication.instance().setFont(QFont(font, size))
            self.update_theme()

            dlg.retranslate(self.ui_trans)
            set_dark_title_bar(dlg, self.dark_mode)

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
        if self.clean_backup and os.path.exists("Users/bak"):
            for f in os.listdir("Users/bak"):
                try:
                    os.remove(os.path.join("Users/bak", f))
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

    # ================== 右键菜单编辑功能 ==================
    def on_tree_context_menu(self, point):
        tree = self.tab_widget.currentWidget()
        if not tree or tree.property("is_raw"):
            return
        item = tree.itemAt(point)
        menu = QMenu()

        if item is None:
            action_add_section = menu.addAction(self.ui_trans.get('add_section', 'Add Section'))
            action_add_section.triggered.connect(self.add_section)
        else:
            parent = item.parent()
            is_section = (parent is None)
            if is_section:
                section_name = item.data(0, Qt.UserRole) or item.text(0).strip('[]')
                action_rename = menu.addAction(self.ui_trans.get('rename_section', 'Rename Section'))
                action_delete = menu.addAction(self.ui_trans.get('delete_section', 'Delete Section'))
                menu.addSeparator()
                action_add_key = menu.addAction(self.ui_trans.get('add_key', 'Add Key'))
                menu.addSeparator()
                action_insert_after = menu.addAction(self.ui_trans.get('insert_section_after', 'Insert Section After'))
                action_add_section = menu.addAction(self.ui_trans.get('add_section', 'Add Section (end)'))
                action_rename.triggered.connect(lambda: self.rename_section(item))
                action_delete.triggered.connect(lambda: self.delete_section(item))
                action_add_key.triggered.connect(lambda: self.add_key(item))
                action_insert_after.triggered.connect(lambda sec=section_name: self.add_section(insert_after=sec))
                action_add_section.triggered.connect(self.add_section)
            else:
                action_rename = menu.addAction(self.ui_trans.get('rename_key', 'Rename Key'))
                action_delete = menu.addAction(self.ui_trans.get('delete_key', 'Delete Key'))
                action_rename.triggered.connect(lambda: self.rename_key(item))
                action_delete.triggered.connect(lambda: self.delete_key(item))

        menu.exec_(tree.viewport().mapToGlobal(point))

    def add_section(self, insert_after=None):
        tree = self.tab_widget.currentWidget()
        config = tree.property("config")
        if not config:
            return
        while True:
            text, ok = QInputDialog.getText(self, self.ui_trans.get('add_section', 'Add Section'),
                                            self.ui_trans.get('enter_section_name', 'Section name:'))
            if not ok:
                return
            if not text:
                continue
            if config.has_section(text):
                QMessageBox.warning(self, self.ui_trans.get('duplicate_section_title', 'Duplicate Section'),
                                    self.ui_trans.get('duplicate_section_message', 'Section already exists. Please enter a different name.'))
                continue
            if insert_after:
                self._insert_section_after(config, insert_after, text)
            else:
                config.add_section(text)
            tree.setProperty("unsaved", True)
            self.populate_tree(tree, config, True)
            self._push_undo(tree, config)
            break

    def _insert_section_after(self, config, after_section, new_section):
        sections = config.sections()
        if after_section not in sections:
            config.add_section(new_section)
            return
        data = []
        for sec in sections:
            items = list(config.items(sec))
            data.append((sec, items))
        config.clear()
        for sec, items in data:
            config.add_section(sec)
            for k, v in items:
                config.set(sec, k, v)
            if sec == after_section:
                config.add_section(new_section)

    def rename_section(self, item):
        old_name = item.data(0, Qt.UserRole) or item.text(0).strip('[]')
        text, ok = QInputDialog.getText(self, self.ui_trans.get('rename_section', 'Rename Section'),
                                        self.ui_trans.get('enter_new_name', 'New name:'), text=old_name)
        if ok and text:
            tree = self.tab_widget.currentWidget()
            config = tree.property("config")
            if config and config.has_section(old_name):
                sections_data = []
                for sec in config.sections():
                    items = list(config.items(sec))
                    sections_data.append((sec, items))
                new_sections_data = []
                for sec, items in sections_data:
                    if sec == old_name:
                        new_sections_data.append((text, items))
                    else:
                        new_sections_data.append((sec, items))
                config.clear()
                for sec, items in new_sections_data:
                    config.add_section(sec)
                    for k, v in items:
                        config.set(sec, k, v)
                tree.setProperty("unsaved", True)
                self.populate_tree(tree, config, True)
                self._push_undo(tree, config)

    def delete_section(self, item):
        old_name = item.data(0, Qt.UserRole) or item.text(0).strip('[]')
        reply = QMessageBox.question(self, self.ui_trans.get('confirm_delete', 'Confirm Delete'),
                                     self.ui_trans.get('confirm_delete_section', 'Delete this section and all its keys?'),
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            tree = self.tab_widget.currentWidget()
            config = tree.property("config")
            if config and config.has_section(old_name):
                config.remove_section(old_name)
                tree.setProperty("unsaved", True)
                self.populate_tree(tree, config, True)
                self._push_undo(tree, config)

    def add_key(self, section_item):
        section = section_item.data(0, Qt.UserRole) or section_item.text(0).strip('[]')
        key, ok1 = QInputDialog.getText(self, self.ui_trans.get('add_key', 'Add Key'),
                                        self.ui_trans.get('enter_key_name', 'Key name:'))
        if ok1 and key:
            value, ok2 = QInputDialog.getText(self, self.ui_trans.get('add_key', 'Add Key'),
                                              self.ui_trans.get('enter_value', 'Value:'))
            if ok2:
                tree = self.tab_widget.currentWidget()
                config = tree.property("config")
                if config and config.has_section(section):
                    config.set(section, key, value)
                    tree.setProperty("unsaved", True)
                    self.populate_tree(tree, config, True)
                    self._push_undo(tree, config)

    def rename_key(self, item):
        old_key = item.data(0, Qt.UserRole) or item.text(0)
        section_item = item.parent()
        section = section_item.data(0, Qt.UserRole) or section_item.text(0).strip('[]')
        text, ok = QInputDialog.getText(self, self.ui_trans.get('rename_key', 'Rename Key'),
                                        self.ui_trans.get('enter_new_key', 'New key:'), text=old_key)
        if ok and text:
            tree = self.tab_widget.currentWidget()
            config = tree.property("config")
            if config and config.has_section(section):
                value = config.get(section, old_key)
                config.remove_option(section, old_key)
                config.set(section, text, value)
                tree.setProperty("unsaved", True)
                self.populate_tree(tree, config, True)
                self._push_undo(tree, config)

    def delete_key(self, item):
        section_item = item.parent()
        section = section_item.data(0, Qt.UserRole) or section_item.text(0).strip('[]')
        key = item.data(0, Qt.UserRole) or item.text(0)
        reply = QMessageBox.question(self, self.ui_trans.get('confirm_delete', 'Confirm Delete'),
                                     self.ui_trans.get('confirm_delete_key', 'Delete this key?'),
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            tree = self.tab_widget.currentWidget()
            config = tree.property("config")
            if config and config.has_section(section) and config.has_option(section, key):
                config.remove_option(section, key)
                tree.setProperty("unsaved", True)
                self.populate_tree(tree, config, True)
                self._push_undo(tree, config)

    def _push_undo(self, tree, config):
        output = io.StringIO()
        config.write(output)
        self.tab_widget.push_state(self.tab_widget.currentIndex(), output.getvalue())

    # ================== 行内按钮回调 ==================
    def on_inline_add_key(self, section):
        tree = self.tab_widget.currentWidget()
        config = tree.property("config")
        if not config or not config.has_section(section):
            return
        key, ok1 = QInputDialog.getText(self, self.ui_trans.get('add_key', 'Add Key'),
                                        self.ui_trans.get('enter_key_name', 'Key name:'))
        if ok1 and key:
            value, ok2 = QInputDialog.getText(self, self.ui_trans.get('add_key', 'Add Key'),
                                              self.ui_trans.get('enter_value', 'Value:'))
            if ok2:
                config.set(section, key, value)
                tree.setProperty("unsaved", True)
                self.populate_tree(tree, config, True)
                self._push_undo(tree, config)

    def on_inline_add_section(self):
        self.add_section()

    def on_inline_add_section_after(self, section_name):
        self.add_section(insert_after=section_name)

    def on_inline_delete_item(self, model_index):
        tree = self.tab_widget.currentWidget()
        item = tree.itemFromIndex(model_index)
        if not item:
            return
        parent = item.parent()
        if parent is None:
            self.delete_section(item)
        else:
            self.delete_key(item)

    # ---------- 移动节/键（整行橙色渐变+滚动）----------
    def _swap_sections(self, config, section1, section2):
        ordered_data = []
        for sec in config.sections():
            ordered_data.append((sec, list(config.items(sec))))
        idx1 = next(i for i, (s, _) in enumerate(ordered_data) if s == section1)
        idx2 = next(i for i, (s, _) in enumerate(ordered_data) if s == section2)
        ordered_data[idx1], ordered_data[idx2] = ordered_data[idx2], ordered_data[idx1]
        config.clear()
        for sec, items in ordered_data:
            config.add_section(sec)
            for k, v in items:
                config.set(sec, k, v)

    def _swap_keys(self, config, section, key1, key2):
        sections_data = []
        for sec in config.sections():
            items = list(config.items(sec))
            if sec == section:
                idx1 = next(i for i, (k, _) in enumerate(items) if k == key1)
                idx2 = next(i for i, (k, _) in enumerate(items) if k == key2)
                items[idx1], items[idx2] = items[idx2], items[idx1]
            sections_data.append((sec, items))
        config.clear()
        for sec, items in sections_data:
            config.add_section(sec)
            for k, v in items:
                config.set(sec, k, v)

    def _animate_highlight(self, item, count=10):
        """橙色交替高亮，不渐变到白色"""
        if not item or sip.isdeleted(item):
            return
        if count <= 0:
            # 动画结束，恢复透明
            for col in range(item.columnCount()):
                item.setBackground(col, QColor(Qt.transparent))
            return
        # 偶数时高亮橙色，奇数时透明
        if count % 2 == 0:
            for col in range(item.columnCount()):
                item.setBackground(col, QColor(255, 180, 0))
        else:
            for col in range(item.columnCount()):
                item.setBackground(col, QColor(Qt.transparent))
        QTimer.singleShot(80, lambda: self._animate_highlight(item, count - 1))

    def _flash_and_scroll_to(self, tree, section_name, key_name=None):
        target = None
        iterator = QTreeWidgetItemIterator(tree)
        while iterator.value():
            item = iterator.value()
            if key_name is None:
                if item.parent() is None and (item.data(0, Qt.UserRole) or item.text(0).strip('[]')) == section_name:
                    target = item
                    break
            else:
                if item.parent() is not None:
                    sec = item.parent().data(0, Qt.UserRole) or item.parent().text(0).strip('[]')
                    k = item.data(0, Qt.UserRole) or item.text(0)
                    if sec == section_name and k == key_name:
                        target = item
                        break
            iterator += 1

        if not target:
            return

        tree.scrollToItem(target, QTreeWidget.PositionAtCenter)
        self._animate_highlight(target, count=4)

    def on_inline_move_up(self, model_index):
        tree = self.tab_widget.currentWidget()
        item = tree.itemFromIndex(model_index)
        if not item:
            return
        config = tree.property("config")
        if not config:
            return

        parent = item.parent()
        if parent is None:
            section = item.data(0, Qt.UserRole) or item.text(0).strip('[]')
            sections = config.sections()
            if section in sections and sections.index(section) > 0:
                prev = sections[sections.index(section) - 1]
                self._swap_sections(config, section, prev)
                tree.setProperty("unsaved", True)
                self.populate_tree(tree, config, True)
                self._push_undo(tree, config)
                self._flash_and_scroll_to(tree, section)
        else:
            section = parent.data(0, Qt.UserRole) or parent.text(0).strip('[]')
            key = item.data(0, Qt.UserRole) or item.text(0)
            if config.has_section(section):
                keys = [k for k, _ in config.items(section)]
                if key in keys and keys.index(key) > 0:
                    prev_key = keys[keys.index(key) - 1]
                    self._swap_keys(config, section, key, prev_key)
                    tree.setProperty("unsaved", True)
                    self.populate_tree(tree, config, True)
                    self._push_undo(tree, config)
                    self._flash_and_scroll_to(tree, section, key)

    def on_inline_move_down(self, model_index):
        tree = self.tab_widget.currentWidget()
        item = tree.itemFromIndex(model_index)
        if not item:
            return
        config = tree.property("config")
        if not config:
            return

        parent = item.parent()
        if parent is None:
            section = item.data(0, Qt.UserRole) or item.text(0).strip('[]')
            sections = config.sections()
            if section in sections and sections.index(section) < len(sections) - 1:
                nxt = sections[sections.index(section) + 1]
                self._swap_sections(config, section, nxt)
                tree.setProperty("unsaved", True)
                self.populate_tree(tree, config, True)
                self._push_undo(tree, config)
                self._flash_and_scroll_to(tree, section)
        else:
            section = parent.data(0, Qt.UserRole) or parent.text(0).strip('[]')
            key = item.data(0, Qt.UserRole) or item.text(0)
            if config.has_section(section):
                keys = [k for k, _ in config.items(section)]
                if key in keys and keys.index(key) < len(keys) - 1:
                    next_key = keys[keys.index(key) + 1]
                    self._swap_keys(config, section, key, next_key)
                    tree.setProperty("unsaved", True)
                    self.populate_tree(tree, config, True)
                    self._push_undo(tree, config)
                    self._flash_and_scroll_to(tree, section, key)
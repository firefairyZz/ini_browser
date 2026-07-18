import configparser
import io
from PyQt5.QtWidgets import QTreeWidgetItem
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
from Programs.FuncImpl.utils import get_display_text, search_and_highlight

class EditorActions:
    def __init__(self, browser):
        self.browser = browser

    def populate_tree(self, tree, config, parsed):
        tree.blockSignals(True)
        tree.clear()
        tree.setColumnCount(2)
        tree.setHeaderLabels([self.browser.ui_trans.get('key_header', 'Key'),
                          self.browser.ui_trans.get('value_header', 'Value')])
        tree.setProperty("is_raw", False)

        if not parsed or not config.sections():
            # 显示原始文本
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
            tree.setHeaderLabels([self.browser.ui_trans.get('key_header', 'Key'),
                                  self.browser.ui_trans.get('value_header', 'Value')])
            for sec in config.sections():
                sec_item = QTreeWidgetItem(tree)
                sec_item.setData(0, Qt.UserRole, sec)
                display_sec = get_display_text(sec, self.browser.enable_replace,
                                               self.browser.use_default_lib,
                                               self.browser.fine_grained_replace,
                                               self.browser.current_ui_lang,
                                               self.browser.keyword_dict)
                sec_item.setText(0, f"[{display_sec}]")
                sec_item.setFlags(sec_item.flags() & ~Qt.ItemIsEditable)
                font = sec_item.font(0)
                font.setBold(True)
                sec_item.setFont(0, font)
                for k, v in config.items(sec):
                    child = QTreeWidgetItem(sec_item)
                    child.setData(0, Qt.UserRole, k)
                    display_key = get_display_text(k, self.browser.enable_replace,
                                                   self.browser.use_default_lib,
                                                   self.browser.fine_grained_replace,
                                                   self.browser.current_ui_lang,
                                                   self.browser.keyword_dict)
                    child.setText(0, display_key)
                    child.setText(1, v)
                    child.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsEditable)
        tree.blockSignals(False)
        tree.expandAll()

    def on_item_changed(self, item, column, tree):
        config = tree.property("config")
        if not config or tree.property("is_raw"):
            return
        parent = item.parent()
        if not parent:
            return
        section = parent.data(0, Qt.UserRole) or parent.text(0).strip('[]')
        key = item.data(0, Qt.UserRole) or item.text(0)
        value = item.text(1)
        if config.has_section(section):
            config.set(section, key, value)
            tree.setProperty("unsaved", True)
            self.browser.tab_widget.push_state(self.browser.tab_widget.currentIndex(), self._get_state(config))

    def _get_state(self, config):
        output = io.StringIO()
        config.write(output)
        return output.getvalue()

    def _apply_state(self, tree, state):
        config = configparser.ConfigParser(interpolation=None)
        config.read_string(state)
        tree.setProperty("config", config)
        self.populate_tree(tree, config, True)

    def undo(self):
        idx = self.browser.tab_widget.currentIndex()
        state = self.browser.tab_widget.undo(idx)
        if state:
            tree = self.browser.tab_widget.widget(idx)
            self._apply_state(tree, state)
            tree.setProperty("unsaved", True)

    def redo(self):
        idx = self.browser.tab_widget.currentIndex()
        state = self.browser.tab_widget.redo(idx)
        if state:
            tree = self.browser.tab_widget.widget(idx)
            self._apply_state(tree, state)
            tree.setProperty("unsaved", True)

    def on_search(self):
        query = self.browser.search_box.text()
        case = self.browser.case_check.isChecked()
        regex = self.browser.regex_check.isChecked()
        tree = self.browser.tab_widget.currentWidget()
        if tree:
            search_and_highlight(tree, query, case, regex)
            if not query:  # 搜索框为空时重绘树，清除高亮
                config = tree.property("config")
                if config:
                    parsed = tree.property("parsed")
                    if parsed is None:
                        parsed = True
                    self.populate_tree(tree, config, parsed)
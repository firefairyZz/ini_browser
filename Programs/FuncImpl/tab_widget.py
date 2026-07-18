import os
from collections import deque
from PyQt5.QtWidgets import QTabWidget
from PyQt5.QtCore import pyqtSignal

class FileTabWidget(QTabWidget):
    tab_close_requested = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.setTabsClosable(True)
        self.setMovable(True)
        self.tabCloseRequested.connect(self._on_close_request)
        self.histories = {}
        self.max_history = 50
        self.tabBar().setVisible(False)  # 初始隐藏（单标签时自动隐藏）
        self.currentChanged.connect(self._update_tab_bar_visibility)

    def add_file_tab(self, tree_widget, file_path, config_obj):
        title = os.path.basename(file_path) if file_path else "New"
        idx = self.addTab(tree_widget, title)
        self.histories[idx] = (deque(maxlen=self.max_history), deque())
        self.setCurrentIndex(idx)
        self._update_tab_bar_visibility()
        return idx

    def removeTab(self, idx):
        super().removeTab(idx)
        if idx in self.histories:
            del self.histories[idx]
        self._update_tab_bar_visibility()

    def _on_close_request(self, idx):
        self.tab_close_requested.emit(idx)

    def _update_tab_bar_visibility(self):
        self.tabBar().setVisible(self.count() > 1)

    def push_state(self, tab_idx, state):
        if tab_idx not in self.histories:
            return
        undo_stack, redo_stack = self.histories[tab_idx]
        undo_stack.append(state)
        redo_stack.clear()

    def undo(self, tab_idx):
        if tab_idx not in self.histories:
            return None
        undo_stack, redo_stack = self.histories[tab_idx]
        if not undo_stack:
            return None
        state = undo_stack.pop()
        redo_stack.append(state)
        return state

    def redo(self, tab_idx):
        if tab_idx not in self.histories:
            return None
        undo_stack, redo_stack = self.histories[tab_idx]
        if not redo_stack:
            return None
        state = redo_stack.pop()
        undo_stack.append(state)
        return state

    def clear_history(self, tab_idx):
        if tab_idx in self.histories:
            del self.histories[tab_idx]
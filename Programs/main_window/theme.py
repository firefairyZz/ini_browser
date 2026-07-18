import ctypes
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPalette, QColor

# ──────────────── 暗色主题样式表 ────────────────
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

# ──────────────── Windows 11 标题栏暗色适配 ────────────────
DWMWA_USE_IMMERSIVE_DARK_MODE = 20
DWMWA_CAPTION_COLOR = 35
SWP_NOMOVE = 0x0002
SWP_NOSIZE = 0x0001
SWP_FRAMECHANGED = 0x0020

def set_dark_title_bar(window, dark=True):
    """设置标题栏暗色模式，并安全刷新（不影响窗口位置和大小）"""
    try:
        hwnd = int(window.winId())
        if dark:
            value = ctypes.c_int(1)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE,
                ctypes.byref(value), ctypes.sizeof(value)
            )
            # 设置深色标题栏颜色
            caption_color = 0x002b2b2b
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, DWMWA_CAPTION_COLOR,
                ctypes.byref(ctypes.c_int(caption_color)),
                ctypes.sizeof(ctypes.c_int)
            )
        else:
            value = ctypes.c_int(0)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE,
                ctypes.byref(value), ctypes.sizeof(value)
            )
            # 重置为系统默认标题栏颜色（亮色模式）
            default_color = 0xFFFFFFFF
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, DWMWA_CAPTION_COLOR,
                ctypes.byref(ctypes.c_int(default_color)),
                ctypes.sizeof(ctypes.c_int)
            )

        # 通知系统更新框架，但不移动/缩放窗口
        flags = SWP_FRAMECHANGED | SWP_NOMOVE | SWP_NOSIZE
        ctypes.windll.user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, flags)
    except Exception:
        pass

class ThemeManager:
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
        else:
            QApplication.instance().setPalette(QApplication.style().standardPalette())
            QApplication.instance().setStyleSheet("")
            self.toolbar.setStyleSheet("QToolBar { min-height: 40px; spacing: 8px; }")

        # 应用标题栏设置并立即刷新
        set_dark_title_bar(self, self.dark_mode)
        self.repaint()
        QApplication.processEvents()
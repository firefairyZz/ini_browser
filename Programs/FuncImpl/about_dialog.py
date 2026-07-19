from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, QFrame
from PyQt5.QtCore import Qt

MIT_LICENSE = """MIT License

Copyright (c) 2026 Firefairy

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

class AboutDialog(QDialog):
    def __init__(self, tr=None):
        super().__init__()
        if tr is None:
            tr = {}
        self.setWindowTitle(tr.get('about_title', 'About Ini Browser'))
        self.resize(550, 340)

        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(16, 16, 16, 8)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(16)

        # 左侧程序信息
        info_layout = QVBoxLayout()
        default_text = (
            "Ini Browser<br><br>"
            "版本 1.5.10.0038<br><br>"
            "Firefairy ©2026 th<br><br>"
            'GitHub: <a href="https://github.com/firefairyZz">firefairyZz</a>'
        )
        info_label = QLabel(tr.get('about_text', default_text))
        info_label.setOpenExternalLinks(True)
        info_label.setWordWrap(True)
        info_label.setAlignment(Qt.AlignTop)
        info_layout.addWidget(info_label)
        info_layout.addStretch()

        # 右侧许可证
        license_layout = QVBoxLayout()
        license_title = QLabel(tr.get('about_license_title', 'License:'))
        license_title.setStyleSheet("font-weight: bold;")
        license_layout.addWidget(license_title)

        license_view = QTextEdit()
        license_view.setReadOnly(True)
        license_view.setPlainText(tr.get('about_license_text', MIT_LICENSE))
        license_layout.addWidget(license_view)

        content_layout.addLayout(info_layout, 2)

        # 竖线分隔
        line = QFrame()
        line.setFrameShape(QFrame.VLine)
        line.setFrameShadow(QFrame.Sunken)
        content_layout.addWidget(line)

        content_layout.addLayout(license_layout, 3)

        main_layout.addLayout(content_layout)

        # 关闭按钮在左下角
        bottom_layout = QHBoxLayout()
        close_btn = QPushButton(tr.get('settings_close_btn', 'Close'))
        close_btn.clicked.connect(self.close)
        bottom_layout.addWidget(close_btn)
        bottom_layout.addStretch()
        main_layout.addLayout(bottom_layout)

        self.setLayout(main_layout)
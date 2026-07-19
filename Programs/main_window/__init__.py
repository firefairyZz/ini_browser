import os
import configparser
from PyQt5.QtWidgets import (
    QMainWindow, QApplication, QStyleFactory, QMessageBox
)
from PyQt5.QtGui import QFont
from .base import BaseBrowser
from .ui import UIBuilder
from .file_ops import FileOps
from .bookmarks import BookmarksManager
from .plugins_manager import PluginsManager
from .theme import ThemeManager
from .events import EventHandlers
from Programs.FuncImpl import generate_default_libs

def ensure_directories_and_defaults():
    """创建所有必需的目录和默认文件（如果不存在）"""
    os.makedirs("Users/ini", exist_ok=True)
    os.makedirs("Users/lib", exist_ok=True)
    os.makedirs("Users/bak", exist_ok=True)
    os.makedirs("Users/Plugins", exist_ok=True)

    # 默认 INI 示例文件
    default_ini = os.path.join("Users", "ini", "~.ini")
    if not os.path.exists(default_ini):
        config = configparser.ConfigParser()
        config['Settings'] = {'language': 'zh_CN', 'auto_save': 'true', 'max_retries': '3'}
        config['Paths'] = {'data_dir': './data', 'output_dir': './output'}
        with open(default_ini, 'w', encoding='utf-8') as f:
            config.write(f)

    # 英文语言文件（空）
    en_lib = os.path.join("Users", "lib", "en.lib")
    if not os.path.exists(en_lib):
        with open(en_lib, 'w', encoding='utf-8') as f:
            pass

    # 中文语言文件（包含所有 UI 翻译及关键词）
    zh_lib = os.path.join("Users", "lib", "zh_CN.lib")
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
            # 新增：节/键编辑
            "ui.add_section = 添加节\n"
            "ui.rename_section = 重命名节\n"
            "ui.delete_section = 删除节\n"
            "ui.add_key = 添加键\n"
            "ui.rename_key = 重命名键\n"
            "ui.delete_key = 删除键\n"
            "ui.confirm_delete_section = 确定要删除该节及其所有键吗？\n"
            "ui.confirm_delete_key = 确定要删除该键吗？\n"
            "ui.enter_section_name = 请输入节名：\n"
            "ui.enter_key_name = 请输入键名：\n"
            "ui.enter_value = 请输入值：\n"
            "ui.enter_new_name = 请输入新名称：\n"
            "ui.enter_new_key = 请输入新键名：\n"
            "ui.confirm_delete = 确认删除\n"
            "ui.insert_section_after = 在此节之后插入\n"
            "ui.duplicate_section_title = 重复的节\n"
            "ui.duplicate_section_message = 该节已存在，请输入其他名称。\n"
            # 工具提示
            "ui.section_tooltip = 节: {0}\n"
            "ui.key_tooltip = 键: {0}\n"
            "ui.tooltip_open = 打开一个 INI 文件\n"
            "ui.tooltip_save = 保存当前文件\n"
            "ui.tooltip_export_json = 将当前配置导出为 JSON\n"
            "ui.tooltip_import_json = 从 JSON 文件导入配置\n"
            "ui.tooltip_exit = 退出程序\n"
            "ui.tooltip_undo = 撤销上一步操作\n"
            "ui.tooltip_redo = 重做被撤销的操作\n"
            "ui.tooltip_dark = 切换暗色/亮色模式\n"
            "ui.tooltip_nav = 显示或隐藏导航面板\n"
            "ui.tooltip_enable_plugins = 启用或禁用所有插件\n"
            "ui.tooltip_manage_plugins = 管理插件的启用状态\n"
            "ui.tooltip_add_bookmark = 将当前文件夹添加到书签\n"
            "ui.tooltip_about = 关于 Ini Browser\n"
            "ui.tooltip_search = 输入关键字搜索键或值\n"
            "ui.tooltip_case = 搜索时区分大小写\n"
            "ui.tooltip_regex = 使用正则表达式搜索\n"
            "ui.tooltip_refresh = 刷新文件列表\n"
            "ui.tooltip_hide_nav = 隐藏或显示导航面板\n"
            "ui.tooltip_settings = 打开程序设置\n"
            "ui.tooltip_dict = 启用/禁用字典翻译功能\n"
            "ui.tooltip_current_dir = 当前浏览的文件夹路径\n"
            "ui.tooltip_file_name = 名称\n"
            "ui.tooltip_file_type = 类型\n"
            # 文件类型翻译
            "ui.folder_type = 文件夹\n"
            "ui.ini_file_type = 配置文件\n"
            # 其他界面元素
            "ui.name = 名称\n"
            "ui.type = 类型\n"
            "ui.current_selection = 当前选择\n"
            "ui.drive_label = 驱动器：\n"
            # 原有界面翻译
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

    # 生成默认词库
    generate_default_libs.generate_default_lib("zh_CN")


class IniBrowser(QMainWindow, BaseBrowser, UIBuilder, FileOps,
                 BookmarksManager, PluginsManager, ThemeManager, EventHandlers):
    def __init__(self, initial_file=None):
        ensure_directories_and_defaults()
        QMainWindow.__init__(self)
        BaseBrowser.__init__(self)
        self.load_plugins()
        self.init_ui()

        self.apply_saved_settings()

        self.tab_widget.currentChanged.connect(self.on_tab_changed)
        self.refresh_file_list()
        self.update_recent_menu()
        self.update_bookmarks_menu()
        self.editor.populate_tree = self.populate_tree

        if initial_file:
            if os.path.isfile(initial_file):
                self.file_mgr.open_file(initial_file)
            else:
                QMessageBox.warning(
                    self, "File Not Found",
                    f"The specified file does not exist:\n{initial_file}"
                )

    def apply_saved_settings(self):
        """应用所有从配置文件读取的用户偏好"""
        if self.current_style in QStyleFactory.keys():
            QApplication.instance().setStyle(self.current_style)
        QApplication.instance().setFont(QFont(self.current_font, self.current_font_size))
        self.update_theme()
        self.apply_ui_language(self.current_ui_lang)
        self.keyword_dict = self.load_keyword_dict()
        self.dict_checkbox.setChecked(self.enable_replace)
        self.file_list.setVisible(self.show_nav)
        self.path_label.setVisible(self.show_nav)
        self.refresh_nav_btn.setVisible(self.show_nav)
        self.hide_nav_btn.setChecked(not self.show_nav)
        self.action_nav.setChecked(self.show_nav)
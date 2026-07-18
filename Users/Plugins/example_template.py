# 这是一个插件模板，你可以自由修改 translate 函数。
# 函数参数：
#   key      – 原始键名（字符串）
#   value    – 原始值（字符串）
#   section  – 所属节名（字符串）
# 返回值：
#   返回一个新的字符串，用来替代树中显示的键名。
#   如果返回空字符串或原 key，则不进行替换。
def translate(key, value, section):
    # 在此处编写你的自定义逻辑
    # 例如：只在某个特定节下生效
    # if section == "Settings":
    #     return f"[Settings] {key}"
    return key  # 默认不做修改

#English

# This is a plugin template, you can freely modify the translate function.
# Function parameters:
#   key      – original key name (string)
#   value    – original value (string)
#   section  – name of the section it belongs to (string)
# Return value:
#   Return a new string to replace the key name displayed in the tree.
#   If an empty string or the original key is returned, no replacement will occur.
def translate(key, value, section):
    # Write your custom logic here
    # For example: only take effect under a specific section
    # if section == "Settings":
    #     return f"[Settings] {key}"
    return key    # Default is no modification
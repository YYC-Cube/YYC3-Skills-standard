"""校验器 v3 - 锚点解析模块

依据：compliance/audit-skills-v3-spec-2026-08-21.md 第 3.1 节
作者：外部工程师
版本：v1.0.0
创建：2026-08-21

功能：实现 section_v3(text, anchor_name) 函数
策略：HTML 注释锚点优先 + 标题正则兜底
"""
import re

# 标准锚点名称（7 个，对齐规范附录 F）
STANDARD_ANCHORS = [
    "input-definition",
    "processing-logic",
    "output-spec",
    "exception-handling",
    "evaluation-metrics",
    "maintenance",
    "usage-examples",
]

# 锚点 -> 标题变体映射（兜底方案）
TITLE_MAP = {
    "input-definition": [
        "模块一：输入定义",
        "模块一:输入定义",
        "模块一 - 输入定义",
        "模块一：输入定义",
        "Module 1: Input Definition",
    ],
    "processing-logic": [
        "模块二：处理逻辑",
        "模块二:处理逻辑",
        "模块二 - 处理逻辑",
        "模块二：处理逻辑",
        "Module 2: Processing Logic",
    ],
    "output-spec": [
        "模块三：输出规范",
        "模块三:输出规范",
        "模块三 - 输出规范",
        "模块三：输出规范",
        "Module 3: Output Specification",
    ],
    "exception-handling": [
        "模块四：异常处理",
        "模块四:异常处理",
        "模块四 - 异常处理",
        "模块四：异常处理",
        "Module 4: Exception Handling",
    ],
    "evaluation-metrics": [
        "评测指标",
        "评估指标",
        "Evaluation Metrics",
    ],
    "maintenance": [
        "维护说明",
        "Maintenance",
    ],
    "usage-examples": [
        "使用示例",
        "Usage Examples",
    ],
}


def section_v3(text, anchor_name):
    """v3 分节解析：锚点优先，标题正则兜底

    依据：compliance/audit-skills-v3-spec-2026-08-21.md 第 3.1.2 节

    策略：
    1. 优先方案：HTML 注释锚点 <!-- SECTION:xxx -->
    2. 兜底方案：标题正则（对齐 v2 section() 函数）

    Args:
        text: SKILL.md 全文
        anchor_name: 锚点名称（如 "input-definition"）

    Returns:
        str: 解析到的章节内容（不含锚点注释，含标题行）
        None: 未找到对应章节
    """
    if not text or not anchor_name:
        return None

    # 优先方案：HTML 注释锚点
    # 模式：<!-- SECTION:xxx -->\\s*\\n(.*?)(?=<!--\\s*SECTION:|\\Z)
    # 使用非贪婪匹配 + 向前查找下一个锚点或文档结尾
    pattern = rf"<!--\s*SECTION:{re.escape(anchor_name)}\s*-->\s*\n(.*?)(?=<!--\s*SECTION:|\Z)"
    match = re.search(pattern, text, re.S)
    if match:
        return match.group(1).rstrip()

    # 兜底方案：标题正则
    # 对齐 v2 section() 函数，支持多种标题变体
    for title in TITLE_MAP.get(anchor_name, []):
        # 匹配 ## 或 ### 开头的标题行（兼容不同级别）
        # 正则 ^#{2,3}\s*title：2-3 个 # 后跟空格和标题文本
        title_pattern = rf"^#{{2,3}}\s*{re.escape(title)}[^\n]*$"
        match = re.search(title_pattern, text, re.M)
        if match:
            # 截取到下一个同级或更高级标题前
            start = match.start()
            rest = text[match.end():]
            # 查找下一个 ## 开头的标题（不匹配 ###）
            next_heading = re.search(r"^##\s", rest, re.M)
            if next_heading:
                return text[start:match.end() + next_heading.start()].rstrip()
            else:
                return text[start:].rstrip()

    return None


def extract_all_anchors(text):
    """提取文本中所有锚点声明

    Args:
        text: SKILL.md 全文

    Returns:
        list: 找到的锚点名称列表，按出现顺序
    """
    if not text:
        return []
    pattern = r"<!--\s*SECTION:(\S+?)\s*-->"
    return re.findall(pattern, text)


def validate_anchors(text):
    """校验锚点完整性

    Args:
        text: SKILL.md 全文

    Returns:
        dict: {
            "found": [...],       # 找到的锚点
            "missing": [...],     # 缺失的标准锚点
            "unknown": [...],     # 未知锚点（非标准）
            "ok": bool,           # 7 个标准锚点全齐
        }
    """
    found = extract_all_anchors(text)
    found_set = set(found)
    standard_set = set(STANDARD_ANCHORS)
    missing = sorted(standard_set - found_set)
    unknown = sorted(found_set - standard_set)
    return {
        "found": found,
        "missing": missing,
        "unknown": unknown,
        "ok": len(missing) == 0 and len(unknown) == 0,
    }


def insert_anchor(text, anchor_name, before_line=None):
    """在指定位置插入锚点（辅助迁移工具）

    Args:
        text: SKILL.md 全文
        anchor_name: 锚点名称
        before_line: 插入到某行之前（None 表示末尾）

    Returns:
        str: 插入后的文本
    """
    anchor_comment = f"<!-- SECTION:{anchor_name} -->\n"
    if before_line is None:
        return text + "\n" + anchor_comment
    lines = text.split("\n")
    lines.insert(before_line, anchor_comment.rstrip())
    return "\n".join(lines)

"""校验器 v3 - 锚点解析模块单元测试

依据：audit-skills-v3-development-plan-2026-08-21.md 第 2.2 节
作者：外部工程师
版本：v1.0.0
创建：2026-08-21

测试覆盖：
1. 有锚点场景：锚点解析正确
2. 无锚点场景：标题兜底解析
3. 锚点错误场景：未知锚点/格式错误
4. 混合场景：部分锚点 + 部分兜底
5. v1.0.0 现有 24 件 SKILL.md 兼容性验证
"""
import os
import sys
import unittest

# 添加 compliance/audit_v3/ 到 sys.path，便于直接导入 section_v3
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from section_v3 import (
    section_v3, extract_all_anchors, validate_anchors, STANDARD_ANCHORS
)

# 项目根目录（向上 3 级：tests/ -> audit_v3/ -> compliance/ -> 项目根）
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SKILLS_DIR = os.path.join(BASE_DIR, "skills")


class TestAnchorParsing(unittest.TestCase):
    """1. 有锚点场景测试"""

    def test_single_anchor_basic(self):
        """单个锚点基本解析"""
        text = """# Skill 标题

<!-- SECTION:input-definition -->
## 模块一：输入定义
- 字段1: 值1
- 字段2: 值2

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑
处理步骤
"""
        result = section_v3(text, "input-definition")
        assert result is not None
        self.assertIn("模块一：输入定义", result)
        self.assertIn("字段1: 值1", result)
        self.assertNotIn("<!-- SECTION", result)

    def test_multiple_anchors_sequential(self):
        """多个锚点顺序解析"""
        text = """# Skill

<!-- SECTION:input-definition -->
## 模块一：输入定义
内容1

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑
内容2

<!-- SECTION:output-spec -->
## 模块三：输出规范
内容3
"""
        for anchor, expected in [
            ("input-definition", "内容1"),
            ("processing-logic", "内容2"),
            ("output-spec", "内容3"),
        ]:
            result = section_v3(text, anchor)
            assert result is not None, f"锚点 {anchor} 应解析到内容"
            self.assertIn(expected, result)

    def test_anchor_at_end_of_document(self):
        """锚点位于文档末尾"""
        text = """# Skill

<!-- SECTION:input-definition -->
## 模块一：输入定义
末尾内容
"""
        result = section_v3(text, "input-definition")
        assert result is not None
        self.assertIn("末尾内容", result)

    def test_anchor_with_multiline_content(self):
        """锚点含多行内容"""
        text = """# Skill

<!-- SECTION:input-definition -->
## 模块一：输入定义
- 字段1: 值1
- 字段2: 值2
- 字段3: 值3

```python
def func():
    pass
```
"""
        result = section_v3(text, "input-definition")
        assert result is not None
        self.assertIn("字段1: 值1", result)
        self.assertIn("```python", result)
        self.assertIn("def func():", result)


class TestTitleFallback(unittest.TestCase):
    """2. 无锚点场景测试"""

    def test_title_fallback_basic(self):
        """标题兜底基本解析"""
        text = """# Skill 标题

## 模块一：输入定义
- 字段1: 值1

## 模块二：处理逻辑
处理步骤
"""
        result = section_v3(text, "input-definition")
        assert result is not None
        self.assertIn("模块一：输入定义", result)
        self.assertIn("字段1: 值1", result)
        self.assertNotIn("模块二", result)

    def test_title_fallback_colon_variant(self):
        """半角冒号标题变体"""
        text = """# Skill

## 模块一:输入定义
内容
"""
        result = section_v3(text, "input-definition")
        assert result is not None
        self.assertIn("内容", result)

    def test_title_fallback_dash_variant(self):
        """短横线标题变体"""
        text = """# Skill

## 模块一 - 输入定义
内容
"""
        result = section_v3(text, "input-definition")
        assert result is not None
        self.assertIn("内容", result)

    def test_title_fallback_english(self):
        """英文标题变体"""
        text = """# Skill

## Module 1: Input Definition
content
"""
        result = section_v3(text, "input-definition")
        assert result is not None
        self.assertIn("content", result)

    def test_title_with_suffix(self):
        """标题带括号后缀"""
        text = """# Skill

## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）
- 场景1
- 场景2
"""
        result = section_v3(text, "exception-handling")
        assert result is not None
        self.assertIn("场景1", result)


class TestErrorScenarios(unittest.TestCase):
    """3. 锚点错误场景测试"""

    def test_unknown_anchor_name(self):
        """未知锚点名称"""
        text = """# Skill

<!-- SECTION:unknown-anchor -->
内容
"""
        result = section_v3(text, "unknown-anchor")
        # 未知锚点也能解析，但不在 STANDARD_ANCHORS 中
        assert result is not None
        self.assertIn("内容", result)

    def test_malformed_anchor_format(self):
        """格式错误的锚点"""
        text = """# Skill

<!-- SECTION input-definition -->
内容
"""
        result = section_v3(text, "input-definition")
        # 格式错误（缺冒号）应走兜底方案
        self.assertIsNone(result)

    def test_empty_anchor_name(self):
        """空锚点名称"""
        text = "<!-- SECTION: -->\n内容"
        result = section_v3(text, "")
        self.assertIsNone(result)

    def test_none_input(self):
        """None 输入"""
        self.assertIsNone(section_v3(None, "input-definition"))
        self.assertIsNone(section_v3("text", None))
        self.assertIsNone(section_v3("", "input-definition"))


class TestMixedScenarios(unittest.TestCase):
    """4. 混合场景测试"""

    def test_partial_anchors_partial_fallback(self):
        """部分锚点 + 部分兜底"""
        text = """# Skill

<!-- SECTION:input-definition -->
## 模块一：输入定义
锚点内容

## 模块二：处理逻辑
兜底内容
"""
        # input-definition 走锚点
        r1 = section_v3(text, "input-definition")
        assert r1 is not None
        self.assertIn("锚点内容", r1)

        # processing-logic 走兜底
        r2 = section_v3(text, "processing-logic")
        assert r2 is not None
        self.assertIn("兜底内容", r2)

    def test_anchor_overrides_title(self):
        """锚点优先于标题"""
        text = """# Skill

<!-- SECTION:input-definition -->
## 模块一：输入定义
锚点内容

## 模块二：处理逻辑
模块二内容
"""
        result = section_v3(text, "input-definition")
        assert result is not None
        # 锚点内容应包含到下一个锚点/文档结尾
        # 此处下一个锚点不存在，应截取到文档结尾
        self.assertIn("锚点内容", result)


class TestExtractAllAnchors(unittest.TestCase):
    """extract_all_anchors 函数测试"""

    def test_extract_multiple_anchors(self):
        """提取多个锚点"""
        text = """# Skill

<!-- SECTION:input-definition -->
内容1

<!-- SECTION:processing-logic -->
内容2

<!-- SECTION:output-spec -->
内容3
"""
        anchors = extract_all_anchors(text)
        self.assertEqual(anchors, ["input-definition", "processing-logic", "output-spec"])

    def test_extract_no_anchors(self):
        """无锚点"""
        text = "# Skill\n\n## 模块一：输入定义\n内容"
        anchors = extract_all_anchors(text)
        self.assertEqual(anchors, [])

    def test_extract_empty_input(self):
        """空输入"""
        self.assertEqual(extract_all_anchors(None), [])
        self.assertEqual(extract_all_anchors(""), [])


class TestValidateAnchors(unittest.TestCase):
    """validate_anchors 函数测试"""

    def test_all_standard_anchors_present(self):
        """7 个标准锚点全齐"""
        text = "# Skill\n"
        for anchor in STANDARD_ANCHORS:
            text += f"\n<!-- SECTION:{anchor} -->\n内容\n"
        result = validate_anchors(text)
        self.assertTrue(result["ok"])
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["unknown"], [])

    def test_missing_some_anchors(self):
        """缺少部分锚点"""
        text = """# Skill

<!-- SECTION:input-definition -->
内容1

<!-- SECTION:processing-logic -->
内容2
"""
        result = validate_anchors(text)
        self.assertFalse(result["ok"])
        self.assertIn("output-spec", result["missing"])
        self.assertIn("exception-handling", result["missing"])

    def test_unknown_anchor(self):
        """未知锚点"""
        text = """# Skill

<!-- SECTION:input-definition -->
内容1

<!-- SECTION:unknown-anchor -->
内容2
"""
        result = validate_anchors(text)
        self.assertFalse(result["ok"])
        self.assertIn("unknown-anchor", result["unknown"])


class TestV1Compatibility(unittest.TestCase):
    """5. v1.0.0 现有 35 件 SKILL.md 兼容性验证"""

    @classmethod
    def setUpClass(cls):
        """加载所有 v1.0.0 Skill（过滤 v1.1.0）"""
        cls.skills = {}
        if os.path.isdir(SKILLS_DIR):
            for d in os.listdir(SKILLS_DIR):
                skill_path = os.path.join(SKILLS_DIR, d, "SKILL.md")
                if os.path.isfile(skill_path):
                    with open(skill_path, "r", encoding="utf-8") as f:
                        text = f.read()
                    if "yyc3-skill/v1.1" not in text[:500]:
                        cls.skills[d] = text

    def test_all_v1_skills_loaded(self):
        """35 件 v1.0.0 Skill 全部加载"""
        self.assertEqual(len(self.skills), 35, f"期望 35 件，实际 {len(self.skills)}")

    def test_v1_skills_have_standard_anchors(self):
        """v1.0.0 Skill 锚点迁移后应有 7 个标准锚点"""
        for skill_id, text in self.skills.items():
            anchors = extract_all_anchors(text)
            self.assertEqual(len(anchors), 7, f"{skill_id} 应有 7 个锚点，实际 {len(anchors)}: {anchors}")

    def test_v1_skills_input_definition_parseable(self):
        """所有 v1.0.0 Skill 的 input-definition 可解析"""
        for skill_id, text in self.skills.items():
            result = section_v3(text, "input-definition")
            assert result is not None, f"{skill_id} 的 input-definition 无法解析"

    def test_v1_skills_processing_logic_parseable(self):
        """所有 v1.0.0 Skill 的 processing-logic 可解析"""
        for skill_id, text in self.skills.items():
            result = section_v3(text, "processing-logic")
            assert result is not None, f"{skill_id} 的 processing-logic 无法解析"

    def test_v1_skills_output_spec_parseable(self):
        """所有 v1.0.0 Skill 的 output-spec 可解析"""
        for skill_id, text in self.skills.items():
            result = section_v3(text, "output-spec")
            assert result is not None, f"{skill_id} 的 output-spec 无法解析"

    def test_v1_skills_exception_handling_parseable(self):
        """所有 v1.0.0 Skill 的 exception-handling 可解析"""
        for skill_id, text in self.skills.items():
            result = section_v3(text, "exception-handling")
            assert result is not None, f"{skill_id} 的 exception-handling 无法解析"


def run_v1_compat_report():
    """生成 v1.0.0 兼容性报告（非 unittest，手动调用）"""
    if not os.path.isdir(SKILLS_DIR):
        print("skills/ 目录不存在")
        return

    skills = {}
    for d in sorted(os.listdir(SKILLS_DIR)):
        skill_path = os.path.join(SKILLS_DIR, d, "SKILL.md")
        if os.path.isfile(skill_path):
            with open(skill_path, "r", encoding="utf-8") as f:
                skills[d] = f.read()

    report = {
        "total_skills": len(skills),
        "anchors_found": {},
        "section_parse_results": {},
        "ok": True,
    }

    for skill_id, text in skills.items():
        anchors = extract_all_anchors(text)
        report["anchors_found"][skill_id] = anchors

        parse_results = {}
        for anchor in STANDARD_ANCHORS:
            result = section_v3(text, anchor)
            parse_results[anchor] = "ok" if result else "fail"
            if not result:
                report["ok"] = False
        report["section_parse_results"][skill_id] = parse_results

    print(f"兼容性报告：{len(skills)} 件 Skill")
    print(f"整体结果：{'PASS' if report['ok'] else 'FAIL'}")
    for skill_id, results in report["section_parse_results"].items():
        status = "PASS" if all(v == "ok" for v in results.values()) else "FAIL"
        print(f"  {skill_id}: {status}")

    return report


if __name__ == "__main__":
    # 运行单元测试
    unittest.main(argv=["", "TestAnchorParsing", "TestTitleFallback",
                        "TestErrorScenarios", "TestMixedScenarios",
                        "TestExtractAllAnchors", "TestValidateAnchors"], exit=False)

    # 运行 v1.0.0 兼容性验证
    print("\n=== v1.0.0 兼容性验证 ===")
    run_v1_compat_report()

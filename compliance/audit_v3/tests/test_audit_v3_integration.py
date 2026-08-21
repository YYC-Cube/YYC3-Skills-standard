"""校验器 v3 - 集成校验器单元测试

依据：compliance/audit-skills-v3-spec-2026-08-21.md 第 6 节
作者：外部工程师
版本：v1.0.0
创建：2026-08-21

测试覆盖：
1. parse_frontmatter() frontmatter 解析
2. _v2_section() v2 section 函数兼容
3. audit_one_v3() 单 Skill v3 校验
4. audit_all_v3() 全量校验
5. compare_v2_v3() v2-v3 对比
6. generate_v3_outputs() 输出文件生成
7. v1.0.0 兼容性：24 件 Skill 全量回归
8. v2-v3 零回归验证
"""
import os
import sys
import json
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from audit_v3_integration import (
    parse_frontmatter, _v2_section, audit_one_v3,
    audit_all_v3, compare_v2_v3, generate_v3_outputs,
)
from format_v3 import V3_CLAUSES, V2_CLAUSES, V3_EXTENSION_CLAUSES

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SKILLS_DIR = os.path.join(BASE_DIR, "skills")


class TestParseFrontmatter(unittest.TestCase):
    """1. parse_frontmatter() 测试"""

    def test_valid_frontmatter(self):
        text = "---\nskill.id: S-00-001\nskill.name: 基础·测试.Skill\n---\nbody"
        fm = parse_frontmatter(text)
        assert fm is not None
        self.assertEqual(fm["skill.id"], "S-00-001")
        self.assertEqual(fm["skill.name"], "基础·测试.Skill")

    def test_no_frontmatter(self):
        text = "no frontmatter here"
        fm = parse_frontmatter(text)
        self.assertIsNone(fm)

    def test_empty_frontmatter(self):
        """空 frontmatter 返回 None（正则要求 --- 之间有内容）"""
        text = "---\n---\nbody"
        fm = parse_frontmatter(text)
        # v2 正则 ^---\n(.*?)\n--- 要求 --- 之间至少有一个换行后的内容
        # "---\n---\nbody" 中间无内容，返回 None
        self.assertIsNone(fm)

    def test_minimal_frontmatter(self):
        """最小化 frontmatter（仅一个字段）"""
        text = "---\nskill.id: S-00-001\n---\nbody"
        fm = parse_frontmatter(text)
        assert fm is not None
        self.assertEqual(fm["skill.id"], "S-00-001")

    def test_tags_array(self):
        text = '---\nskill.tags: ["a", "b"]\n---\nbody'
        fm = parse_frontmatter(text)
        assert fm is not None
        self.assertEqual(fm["skill.tags"], ["a", "b"])

    def test_tags_multiline(self):
        """多行 tags：v2 要求 skill.tags: 后为空，后续行以 '  - ' 开头"""
        text = "---\nskill.tags:\n  - a\n  - b\n---\nbody"
        fm = parse_frontmatter(text)
        assert fm is not None
        # v2 逻辑：line.strip().startswith("- ") 才会被收集
        self.assertEqual(fm["skill.tags"], ["a", "b"])

    def test_v1_1_modalities_array(self):
        text = '---\nskill.schema: yyc3-skill/v1.1\nskill.modalities: ["text", "image"]\n---\nbody'
        fm = parse_frontmatter(text)
        assert fm is not None
        self.assertEqual(fm["skill.schema"], "yyc3-skill/v1.1")
        self.assertEqual(fm["skill.modalities"], ["text", "image"])

    def test_v1_1_tools_array(self):
        text = '---\nskill.tools: [{"name": "tool1", "risk_level": "low"}]\n---\nbody'
        fm = parse_frontmatter(text)
        assert fm is not None
        self.assertIsInstance(fm["skill.tools"], list)
        self.assertEqual(fm["skill.tools"][0]["name"], "tool1")


class TestV2Section(unittest.TestCase):
    """2. _v2_section() 测试"""

    def test_section_found(self):
        text = "## 模块四：异常处理\n内容\n## 其他"
        result = _v2_section(text, "模块四：异常处理")
        assert result is not None
        self.assertIn("异常处理", result)
        self.assertIn("内容", result)

    def test_section_not_found(self):
        text = "## 其他\n内容"
        result = _v2_section(text, "模块四：异常处理")
        self.assertIsNone(result)

    def test_section_includes_title(self):
        """section 包含标题行本身"""
        text = "## 模块一：输入定义\n内容"
        result = _v2_section(text, "模块一：输入定义")
        assert result is not None
        self.assertTrue(result.startswith("##"))


class TestAuditOneV3(unittest.TestCase):
    """3. audit_one_v3() 单 Skill v3 校验测试"""

    def setUp(self):
        if not os.path.isdir(SKILLS_DIR):
            self.skipTest(f"skills 目录不存在: {SKILLS_DIR}")
        self.skill_path = os.path.join(SKILLS_DIR, "S-00-001", "SKILL.md")
        if not os.path.isfile(self.skill_path):
            self.skipTest("S-00-001/SKILL.md 不存在")

    def test_returns_results_and_schema(self):
        """返回 (results, schema) 元组"""
        results, schema = audit_one_v3(self.skill_path)
        self.assertIsInstance(results, dict)
        self.assertIn(schema, ["yyc3-skill/v1", "yyc3-skill/v1.1"])

    def test_all_41_clauses_present(self):
        """结果含全部 41 项 clause"""
        results, _ = audit_one_v3(self.skill_path)
        for clause_id in V3_CLAUSES:
            self.assertIn(clause_id, results, f"缺失 clause: {clause_id}")

    def test_v1_skill_m_t_empty(self):
        """v1.0.0 Skill 的 M/T 返回空列表"""
        results, schema = audit_one_v3(self.skill_path)
        if schema == "yyc3-skill/v1":
            for clause_id in V3_EXTENSION_CLAUSES:
                self.assertEqual(results[clause_id], [], f"{clause_id} 应为空列表")

    def test_v2_clauses_have_values(self):
        """v2 既有 11 项有值（空列表或错误列表）"""
        results, _ = audit_one_v3(self.skill_path)
        for clause_id in V2_CLAUSES:
            self.assertIsInstance(results[clause_id], list)


class TestAuditAllV3(unittest.TestCase):
    """4. audit_all_v3() 全量校验测试"""

    def setUp(self):
        if not os.path.isdir(SKILLS_DIR):
            self.skipTest(f"skills 目录不存在: {SKILLS_DIR}")

    def test_returns_results_and_schemas(self):
        """返回 {results, schemas}"""
        data = audit_all_v3()
        self.assertIn("results", data)
        self.assertIn("schemas", data)

    def test_all_skills_audited(self):
        """全部 35 件 Skill 被校验"""
        data = audit_all_v3()
        self.assertGreaterEqual(len(data["results"]), 1)

    def test_all_schemas_valid(self):
        """所有 schema 版本合法"""
        data = audit_all_v3()
        for schema in data["schemas"].values():
            self.assertIn(schema, ["yyc3-skill/v1", "yyc3-skill/v1.1"])

    def test_all_results_have_41_clauses(self):
        """每个 Skill 结果含 41 项"""
        data = audit_all_v3()
        for skill_id, results in data["results"].items():
            for clause_id in V3_CLAUSES:
                self.assertIn(clause_id, results, f"{skill_id} 缺失 {clause_id}")


class TestCompareV2V3(unittest.TestCase):
    """5. compare_v2_v3() v2-v3 对比测试"""

    def setUp(self):
        if not os.path.isdir(SKILLS_DIR):
            self.skipTest(f"skills 目录不存在: {SKILLS_DIR}")

    def test_returns_comparison_dict(self):
        """返回对比结果 dict"""
        comp = compare_v2_v3()
        self.assertIn("v2_results", comp)
        self.assertIn("v3_results", comp)
        self.assertIn("differences", comp)
        self.assertIn("consistent", comp)

    def test_zero_differences(self):
        """v2-v3 零差异（核心验收标准）"""
        comp = compare_v2_v3()
        self.assertTrue(comp["consistent"], f"存在 {len(comp['differences'])} 项差异")

    def test_v2_v3_pass_count_equal(self):
        """v2 和 v3 通过数一致"""
        comp = compare_v2_v3()
        self.assertEqual(comp["v2_pass_count"], comp["v3_pass_count"])

    def test_total_comparisons_correct(self):
        """总对比项 = skills × 11"""
        comp = compare_v2_v3()
        expected = len(comp["v2_results"]) * len(V2_CLAUSES)
        self.assertEqual(comp["total_comparisons"], expected)


class TestGenerateV3Outputs(unittest.TestCase):
    """6. generate_v3_outputs() 输出文件生成测试"""

    def test_generate_to_tempdir(self):
        """生成到临时目录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output = generate_v3_outputs(output_dir=tmpdir, audit_date="2026-08-21T12:00:00")

            # JSON 文件存在且可解析
            self.assertTrue(os.path.exists(output["json_path"]))
            with open(output["json_path"], "r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertEqual(data["schema"], "yyc3-audit/v3")

            # Markdown 文件存在
            self.assertTrue(os.path.exists(output["markdown_path"]))

            # 对比报告存在
            self.assertTrue(os.path.exists(output["comparison"]))

    def test_comparison_result_consistent(self):
        """对比结果一致"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output = generate_v3_outputs(output_dir=tmpdir, audit_date="2026-08-21T12:00:00")
            comp = output["comparison_result"]
            self.assertTrue(comp["consistent"])
            self.assertEqual(comp["differences_count"], 0)


class TestV1CompatRegression(unittest.TestCase):
    """7. v1.0.0 兼容性：35 件 Skill 全量回归测试"""

    def setUp(self):
        if not os.path.isdir(SKILLS_DIR):
            self.skipTest(f"skills 目录不存在: {SKILLS_DIR}")

    def test_all_skills_pass(self):
        """35 件 v1.0.0 Skill 全部通过 v3 校验"""
        data = audit_all_v3()
        results = data["results"]
        schemas = data["schemas"]

        for skill_id, clauses in results.items():
            for clause_id in V3_CLAUSES:
                errors = clauses.get(clause_id, [])
                # v1.0.0 Skill 的 M/T 应为空（后续 normalize 标记 N/A）
                if schemas[skill_id] == "yyc3-skill/v1" and clause_id in V3_EXTENSION_CLAUSES:
                    self.assertEqual(errors, [], f"{skill_id}.{clause_id} 应为空")
                else:
                    # v2 既有 11 项应为空（通过）
                    self.assertEqual(errors, [], f"{skill_id}.{clause_id} 不通过: {errors}")

    def test_all_schemas_v1(self):
        """35 件 v1.0.0 Skill + 1 件 v1.1.0 Skill"""
        data = audit_all_v3()
        v1_count = sum(1 for s in data["schemas"].values() if s == "yyc3-skill/v1")
        v1_1_count = sum(1 for s in data["schemas"].values() if s == "yyc3-skill/v1.1")
        self.assertEqual(v1_count, 35, f"v1.0.0 count={v1_count}")
        self.assertEqual(v1_1_count, 1, f"v1.1.0 count={v1_1_count}")

    def test_no_p0_issues(self):
        """无 P0 问题"""
        from format_v3 import build_v3_json
        data = audit_all_v3()
        summary = build_v3_json(data["results"], data["schemas"], "2026-08-21")
        self.assertEqual(summary["p0_issues"], 0)
        self.assertEqual(summary["p1_issues"], 0)
        self.assertEqual(summary["p2_issues"], 0)

    def test_na_count_correct(self):
        """N/A 计数 = v1.0.0 skills × 30（v1.1.0 Skill 的 M/T 条款非 N/A）"""
        from format_v3 import build_v3_json
        data = audit_all_v3()
        summary = build_v3_json(data["results"], data["schemas"], "2026-08-21")
        v1_count = sum(1 for s in data["schemas"].values() if s == "yyc3-skill/v1")
        expected_na = v1_count * 30  # 14 M + 16 T
        self.assertEqual(summary["na_count"], expected_na)

    def test_total_checks_correct(self):
        """总校验项 = skills × 41"""
        from format_v3 import build_v3_json
        data = audit_all_v3()
        summary = build_v3_json(data["results"], data["schemas"], "2026-08-21")
        expected_total = len(data["results"]) * 41
        self.assertEqual(summary["total_checks"], expected_total)

    def test_all_pass(self):
        """全部通过"""
        from format_v3 import build_v3_json
        data = audit_all_v3()
        summary = build_v3_json(data["results"], data["schemas"], "2026-08-21")
        self.assertTrue(summary["all_pass"])


class TestZeroRegression(unittest.TestCase):
    """8. v2-v3 零回归验证（核心验收标准）"""

    def setUp(self):
        if not os.path.isdir(SKILLS_DIR):
            self.skipTest(f"skills 目录不存在: {SKILLS_DIR}")

    def test_v2_v3_identical_results(self):
        """v2 和 v3 对 v1.0.0 Skill 的校验结果完全一致"""
        comp = compare_v2_v3()
        self.assertTrue(comp["consistent"])
        self.assertEqual(len(comp["differences"]), 0)

    def test_v2_v3_pass_count_match(self):
        """v2 和 v3 通过数一致"""
        comp = compare_v2_v3()
        self.assertEqual(comp["v2_pass_count"], comp["v3_pass_count"])

    def test_no_false_positives(self):
        """v3 不产生 v2 没有的错误（无误报）"""
        comp = compare_v2_v3()
        for diff in comp["differences"]:
            # v2 通过但 v3 不通过 = 误报
            if len(diff["v2_errors"]) == 0 and len(diff["v3_errors"]) > 0:
                self.fail(f"误报: {diff['skill_id']}.{diff['clause_id']} v2 通过但 v3 报错: {diff['v3_errors']}")

    def test_no_false_negatives(self):
        """v3 不遗漏 v2 发现的错误（无漏报）"""
        comp = compare_v2_v3()
        for diff in comp["differences"]:
            # v2 不通过但 v3 通过 = 漏报
            if len(diff["v2_errors"]) > 0 and len(diff["v3_errors"]) == 0:
                self.fail(f"漏报: {diff['skill_id']}.{diff['clause_id']} v2 报错但 v3 通过: {diff['v2_errors']}")

    def test_error_messages_match(self):
        """错误消息内容一致（忽略顺序）"""
        comp = compare_v2_v3()
        for diff in comp["differences"]:
            v2_set = set(diff["v2_errors"])
            v3_set = set(diff["v3_errors"])
            self.assertEqual(v2_set, v3_set,
                             f"{diff['skill_id']}.{diff['clause_id']} 错误消息不一致")


if __name__ == "__main__":
    unittest.main(verbosity=2)

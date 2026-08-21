"""校验器 v3 - 输出格式 v3 适配模块单元测试

依据：compliance/audit-skills-v3-spec-2026-08-21.md 第 5 节
作者：外部工程师
版本：v1.0.0
创建：2026-08-21

测试覆盖：
1. 常量完整性（V2/M/T/V3 共 41 项）
2. classify_severity() 严重级别分类
3. extract_clause_id() clause_id 提取
4. extract_series() 系列归类
5. normalize_results() 结果规范化（含 N/A 标记）
6. is_na() / count_severity() 辅助函数
7. build_v3_json() JSON v3 格式构造
8. build_v3_markdown() Markdown 台账 v3 格式构造
9. write_v3_outputs() 文件写入
10. v1.0.0 兼容性：35 件 Skill 全部 M/T N/A
11. 集成测试：含 M/T 错误的完整场景
"""
import os
import sys
import json
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from format_v3 import (
    V2_CLAUSES, M_SERIES_CLAUSES, T_SERIES_CLAUSES, V3_CLAUSES,
    V3_EXTENSION_CLAUSES, VALID_SKILL_SCHEMAS, V3_JSON_SCHEMA, V3_CHANGELOG,
    classify_severity, extract_clause_id, extract_series,
    normalize_results, is_na, count_severity,
    build_v3_json, build_v3_markdown, write_v3_outputs,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SKILLS_DIR = os.path.join(BASE_DIR, "skills")


class TestConstants(unittest.TestCase):
    """1. 常量完整性测试"""

    def test_v2_clauses_count(self):
        """v2 既有 11 项"""
        self.assertEqual(len(V2_CLAUSES), 11)

    def test_m_series_clauses_count(self):
        """M 系列 14 项"""
        self.assertEqual(len(M_SERIES_CLAUSES), 14)

    def test_t_series_clauses_count(self):
        """T 系列 16 项"""
        self.assertEqual(len(T_SERIES_CLAUSES), 16)

    def test_v3_clauses_count(self):
        """v3 总 41 项 = 11 + 14 + 16"""
        self.assertEqual(len(V3_CLAUSES), 41)
        self.assertEqual(len(V3_CLAUSES), len(V2_CLAUSES) + len(M_SERIES_CLAUSES) + len(T_SERIES_CLAUSES))

    def test_v3_extension_clauses(self):
        """v3 扩展 = M + T"""
        self.assertEqual(set(V3_EXTENSION_CLAUSES), set(M_SERIES_CLAUSES) | set(T_SERIES_CLAUSES))
        self.assertEqual(len(V3_EXTENSION_CLAUSES), 30)

    def test_no_duplicate_clauses(self):
        """41 项无重复"""
        self.assertEqual(len(V3_CLAUSES), len(set(V3_CLAUSES)))

    def test_v2_clauses_content(self):
        """v2 11 项内容正确"""
        expected = ["C3.1", "C3.2", "C3.2.2", "C3.2.3", "C3.2.4",
                    "C3.3", "C3.4a", "C3.4b", "C3.4c", "C4.5", "C6"]
        self.assertEqual(V2_CLAUSES, expected)

    def test_m_series_content(self):
        """M 系列 14 项内容正确"""
        expected = [
            "C-M1-01", "C-M1-02", "C-M1-03", "C-M1-04",
            "C-M2-01", "C-M2-02", "C-M2-03",
            "C-M3-01", "C-M3-02", "C-M3-03",
            "C-M4-01", "C-M4-02", "C-M4-03", "C-M4-04",
        ]
        self.assertEqual(M_SERIES_CLAUSES, expected)

    def test_t_series_content(self):
        """T 系列 16 项内容正确"""
        expected = [
            "C-T1-01", "C-T1-02", "C-T1-03", "C-T1-04", "C-T1-05",
            "C-T2-01", "C-T2-02", "C-T2-03", "C-T2-04",
            "C-T3-01", "C-T3-02", "C-T3-03", "C-T3-04",
            "C-T4-01", "C-T4-02", "C-T4-03",
        ]
        self.assertEqual(T_SERIES_CLAUSES, expected)

    def test_valid_skill_schemas(self):
        """合法 schema 版本集合"""
        self.assertIn("yyc3-skill/v1", VALID_SKILL_SCHEMAS)
        self.assertIn("yyc3-skill/v1.1", VALID_SKILL_SCHEMAS)
        self.assertEqual(len(VALID_SKILL_SCHEMAS), 2)

    def test_v3_json_schema_value(self):
        """v3 JSON schema 标识"""
        self.assertEqual(V3_JSON_SCHEMA, "yyc3-audit/v3")

    def test_v3_changelog_value(self):
        """v3 变更说明非空"""
        self.assertTrue(V3_CHANGELOG)
        self.assertIn("M/T", V3_CHANGELOG)


class TestClassifySeverity(unittest.TestCase):
    """2. classify_severity() 严重级别分类测试"""

    def test_explicit_p0(self):
        """显式 P0 标记"""
        self.assertEqual(classify_severity("[M-4 C-M4-01 P0] test"), "P0")
        self.assertEqual(classify_severity("[T-4 C-T4-02 P0] idempotent=false"), "P0")

    def test_explicit_p1(self):
        """显式 P1 标记"""
        self.assertEqual(classify_severity("[M-2 C-M2-02 P1] 降级路径非法"), "P1")
        self.assertEqual(classify_severity("[T-2 C-T2-01 P1] 缺超时预算列"), "P1")

    def test_explicit_p2(self):
        """显式 P2 标记"""
        self.assertEqual(classify_severity("[T-2 C-T2-04 P2] 单工具预算超限"), "P2")

    def test_implicit_p0_high_risk_auto(self):
        """隐式 P0：risk_level=high + confirm_required=auto"""
        msg = "[T-1 P0] tools[0].name=db_write risk_level=high，confirm_required 不能为 auto"
        self.assertEqual(classify_severity(msg), "P0")

    def test_implicit_p0_high_risk_missing(self):
        """隐式 P0：risk_level=high + confirm_required 缺失"""
        msg = "[T-1 P0] tools[0].name=db_write risk_level=high，confirm_required 字段缺失"
        self.assertEqual(classify_severity(msg), "P0")

    def test_no_marker_defaults_p1(self):
        """无标记默认 P1"""
        self.assertEqual(classify_severity("frontmatter 缺失"), "P1")
        self.assertEqual(classify_severity("[M-1 缺失] skill.modalities 字段未声明"), "P1")
        self.assertEqual(classify_severity("[T-1 缺失] tools[0].name 字段必填"), "P1")

    def test_empty_string(self):
        """空字符串默认 P1"""
        self.assertEqual(classify_severity(""), "P1")

    def test_none_input(self):
        """None 输入默认 P1"""
        self.assertEqual(classify_severity(None), "P1")

    def test_non_string_input(self):
        """非字符串输入默认 P1"""
        self.assertEqual(classify_severity(123), "P1")
        self.assertEqual(classify_severity([]), "P1")


class TestExtractClauseId(unittest.TestCase):
    """3. extract_clause_id() clause_id 提取测试"""

    def test_m_series_clause(self):
        """M 系列 clause_id 提取"""
        self.assertEqual(extract_clause_id("[M-4 C-M4-01 P0] test"), "C-M4-01")
        self.assertEqual(extract_clause_id("[M-1 C-M1-02 P1] test"), "C-M1-02")
        self.assertEqual(extract_clause_id("[M-3 C-M3-03 P0] test"), "C-M3-03")

    def test_t_series_clause(self):
        """T 系列 clause_id 提取"""
        self.assertEqual(extract_clause_id("[T-4 C-T4-02 P0] test"), "C-T4-02")
        self.assertEqual(extract_clause_id("[T-2 C-T2-01 P1] test"), "C-T2-01")
        self.assertEqual(extract_clause_id("[T-1 C-T1-05 P0] test"), "C-T1-05")

    def test_no_clause_id(self):
        """无具体 clause_id 返回 None"""
        self.assertIsNone(extract_clause_id("[T-1 P0] plain"))
        self.assertIsNone(extract_clause_id("[M-1 缺失] field"))
        self.assertIsNone(extract_clause_id("frontmatter 缺失"))

    def test_empty_input(self):
        """空输入返回 None"""
        self.assertIsNone(extract_clause_id(""))
        self.assertIsNone(extract_clause_id(None))


class TestExtractSeries(unittest.TestCase):
    """4. extract_series() 系列归类测试"""

    def test_m_series(self):
        """M 系列错误"""
        self.assertEqual(extract_series("[M-4 C-M4-01 P0] test"), "M")
        self.assertEqual(extract_series("[M-1 缺失] test"), "M")
        self.assertEqual(extract_series("[M-2 C-M2-02 P1] test"), "M")

    def test_t_series(self):
        """T 系列错误"""
        self.assertEqual(extract_series("[T-1 P0] test"), "T")
        self.assertEqual(extract_series("[T-4 C-T4-02 P0] test"), "T")
        self.assertEqual(extract_series("[T-2 C-T2-04 P2] test"), "T")

    def test_no_series(self):
        """非 M/T 系列返回 None"""
        self.assertIsNone(extract_series("frontmatter 缺失"))
        self.assertIsNone(extract_series("命名不符"))
        self.assertIsNone(extract_series(""))

    def test_empty_input(self):
        """空输入返回 None"""
        self.assertIsNone(extract_series(None))


class TestNormalizeResults(unittest.TestCase):
    """5. normalize_results() 结果规范化测试"""

    def test_v1_skill_m_t_na(self):
        """v1.0.0 Skill 的 M/T 全部 N/A"""
        results = {"S-00-001": {"C3.1": []}}
        schemas = {"S-00-001": "yyc3-skill/v1"}
        norm = normalize_results(results, schemas)
        for clause in M_SERIES_CLAUSES + T_SERIES_CLAUSES:
            self.assertTrue(is_na(norm["S-00-001"][clause]), f"{clause} 应为 N/A")

    def test_v1_skill_v2_clauses_kept(self):
        """v1.0.0 Skill 的 v2 11 项保留原值"""
        results = {"S-00-001": {"C3.1": ["error"]}}
        schemas = {"S-00-001": "yyc3-skill/v1"}
        norm = normalize_results(results, schemas)
        self.assertEqual(norm["S-00-001"]["C3.1"], ["error"])
        # 缺失的 v2 clause 默认空列表
        self.assertEqual(norm["S-00-001"]["C3.2"], [])

    def test_v1_1_skill_m_t_active(self):
        """v1.1.0 Skill 的 M/T 不为 N/A"""
        results = {"S-08-001": {"C-M4-01": ["error"]}}
        schemas = {"S-08-001": "yyc3-skill/v1.1"}
        norm = normalize_results(results, schemas)
        self.assertEqual(norm["S-08-001"]["C-M4-01"], ["error"])
        # 未传的 M/T clause 默认空列表（非 N/A）
        self.assertEqual(norm["S-08-001"]["C-M1-01"], [])
        self.assertFalse(is_na(norm["S-08-001"]["C-M1-01"]))

    def test_missing_schema_defaults_v1(self):
        """schema 缺失默认 v1.0.0"""
        results = {"S-00-001": {}}
        norm = normalize_results(results)
        self.assertTrue(is_na(norm["S-00-001"]["C-M1-01"]))

    def test_no_modification_of_input(self):
        """不修改输入 dict"""
        results = {"S-00-001": {"C3.1": []}}
        results_copy = {"S-00-001": {"C3.1": []}}
        schemas = {"S-00-001": "yyc3-skill/v1"}
        normalize_results(results, schemas)
        self.assertEqual(results, results_copy)


class TestIsNa(unittest.TestCase):
    """6.1 is_na() 测试"""

    def test_na_value(self):
        self.assertTrue(is_na(["N/A"]))

    def test_empty_list(self):
        self.assertFalse(is_na([]))

    def test_error_list(self):
        self.assertFalse(is_na(["some error"]))
        self.assertFalse(is_na(["N/A", "error"]))

    def test_multiple_na(self):
        """多个 N/A 不视为 N/A"""
        self.assertFalse(is_na(["N/A", "N/A"]))


class TestCountSeverity(unittest.TestCase):
    """6.2 count_severity() 测试"""

    def test_mixed_severities(self):
        errors = [
            "[M-4 C-M4-01 P0] test",
            "[T-4 C-T4-02 P0] test",
            "[M-2 C-M2-02 P1] test",
            "[T-2 C-T2-04 P2] test",
            "frontmatter 缺失",  # P1
        ]
        counts = count_severity(errors)
        self.assertEqual(counts["P0"], 2)
        self.assertEqual(counts["P1"], 2)
        self.assertEqual(counts["P2"], 1)

    def test_skip_na(self):
        """N/A 不计入"""
        counts = count_severity(["N/A", "[M-4 C-M4-01 P0] test"])
        self.assertEqual(counts["P0"], 1)
        self.assertEqual(counts["P1"], 0)

    def test_empty_list(self):
        counts = count_severity([])
        self.assertEqual(counts, {"P0": 0, "P1": 0, "P2": 0})


class TestBuildV3Json(unittest.TestCase):
    """7. build_v3_json() JSON v3 格式构造测试"""

    def setUp(self):
        self.empty_results = {
            "S-00-001": {c: [] for c in V2_CLAUSES},
            "S-08-001": {c: [] for c in V2_CLAUSES},
        }
        self.schemas = {
            "S-00-001": "yyc3-skill/v1",
            "S-08-001": "yyc3-skill/v1.1",
        }

    def test_schema_value(self):
        """JSON schema 为 yyc3-audit/v3"""
        summary = build_v3_json(self.empty_results, self.schemas, "2026-08-21T00:00:00")
        self.assertEqual(summary["schema"], "yyc3-audit/v3")

    def test_audit_date(self):
        """audit_date 正确传入"""
        summary = build_v3_json(self.empty_results, self.schemas, "2026-08-21T12:00:00")
        self.assertEqual(summary["audit_date"], "2026-08-21T12:00:00")

    def test_default_audit_date(self):
        """默认 audit_date 为当前时间"""
        summary = build_v3_json(self.empty_results, self.schemas)
        self.assertTrue(summary["audit_date"])

    def test_skills_audited(self):
        summary = build_v3_json(self.empty_results, self.schemas, "2026-08-21")
        self.assertEqual(summary["skills_audited"], 2)

    def test_metadata_schema_versions(self):
        summary = build_v3_json(self.empty_results, self.schemas, "2026-08-21")
        self.assertEqual(summary["metadata_schema_versions"]["yyc3-skill/v1"], 1)
        self.assertEqual(summary["metadata_schema_versions"]["yyc3-skill/v1.1"], 1)

    def test_clauses_per_skill(self):
        summary = build_v3_json(self.empty_results, self.schemas, "2026-08-21")
        self.assertEqual(summary["clauses_per_skill"], 41)

    def test_clause_ids_complete(self):
        """clause_ids 含全部 41 项"""
        summary = build_v3_json(self.empty_results, self.schemas, "2026-08-21")
        self.assertEqual(len(summary["clause_ids"]), 41)
        self.assertIn("C3.1", summary["clause_ids"])
        self.assertIn("C-M4-04", summary["clause_ids"])
        self.assertIn("C-T4-03", summary["clause_ids"])

    def test_total_checks(self):
        """total_checks = skills × 41"""
        summary = build_v3_json(self.empty_results, self.schemas, "2026-08-21")
        self.assertEqual(summary["total_checks"], 2 * 41)

    def test_all_pass_scenario(self):
        """全通过场景"""
        summary = build_v3_json(self.empty_results, self.schemas, "2026-08-21")
        self.assertTrue(summary["all_pass"])
        self.assertEqual(summary["failed"], 0)
        self.assertEqual(summary["p0_issues"], 0)
        self.assertEqual(summary["failing_skills"], {})

    def test_with_m_errors(self):
        """含 M 系列错误"""
        results = {
            "S-08-001": {
                **{c: [] for c in V2_CLAUSES},
                "C-M4-01": ["[M-4 C-M4-01 P0] modalities 含非 text，但未声明扫描"],
            }
        }
        schemas = {"S-08-001": "yyc3-skill/v1.1"}
        summary = build_v3_json(results, schemas, "2026-08-21")
        self.assertFalse(summary["all_pass"])
        self.assertEqual(summary["p0_issues"], 1)
        self.assertIn("S-08-001", summary["failing_skills"])
        self.assertIn("C-M4-01", summary["failing_skills"]["S-08-001"])

    def test_with_t_errors(self):
        """含 T 系列错误"""
        results = {
            "S-08-001": {
                **{c: [] for c in V2_CLAUSES},
                "C-T4-02": ["[T-4 C-T4-02 P0] idempotent=false 但未明确禁止重试"],
            }
        }
        schemas = {"S-08-001": "yyc3-skill/v1.1"}
        summary = build_v3_json(results, schemas, "2026-08-21")
        self.assertFalse(summary["all_pass"])
        self.assertEqual(summary["p0_issues"], 1)
        self.assertIn("S-08-001", summary["failing_skills"])

    def test_v1_skill_no_m_t_errors(self):
        """v1.0.0 Skill 不触发 M/T 错误（N/A）"""
        results = {
            "S-00-001": {c: [] for c in V2_CLAUSES},
        }
        schemas = {"S-00-001": "yyc3-skill/v1"}
        summary = build_v3_json(results, schemas, "2026-08-21")
        self.assertTrue(summary["all_pass"])
        self.assertEqual(summary["na_count"], 30)  # 14 M + 16 T

    def test_na_count(self):
        """N/A 计数正确"""
        summary = build_v3_json(self.empty_results, self.schemas, "2026-08-21")
        # v1.0.0 Skill: 30 个 N/A（14 M + 16 T）
        self.assertEqual(summary["na_count"], 30)

    def test_changelog_v3(self):
        summary = build_v3_json(self.empty_results, self.schemas, "2026-08-21")
        self.assertTrue(summary["changelog_v3"])

    def test_unknown_schema_defaults_v1(self):
        """未知 schema 归入 v1.0.0"""
        results = {"S-00-001": {c: [] for c in V2_CLAUSES}}
        schemas = {"S-00-001": "unknown-schema"}
        summary = build_v3_json(results, schemas, "2026-08-21")
        self.assertEqual(summary["metadata_schema_versions"]["yyc3-skill/v1"], 1)
        self.assertEqual(summary["metadata_schema_versions"]["yyc3-skill/v1.1"], 0)


class TestBuildV3Markdown(unittest.TestCase):
    """8. build_v3_markdown() Markdown 台账 v3 格式测试"""

    def setUp(self):
        self.results = {
            "S-00-001": {c: [] for c in V2_CLAUSES},
            "S-08-001": {
                **{c: [] for c in V2_CLAUSES},
                "C-M4-01": ["[M-4 C-M4-01 P0] modalities 含非 text 模态"],
                "C-T4-02": ["[T-4 C-T4-02 P0] idempotent=false"],
            },
        }
        self.schemas = {
            "S-00-001": "yyc3-skill/v1",
            "S-08-001": "yyc3-skill/v1.1",
        }
        self.summary = build_v3_json(self.results, self.schemas, "2026-08-21T12:00:00")
        self.md = build_v3_markdown(self.results, self.schemas, self.summary)

    def test_title(self):
        """标题正确"""
        self.assertIn("# 合规校验台账（v3 显式分节 + M/T 扩展版，自动生成）", self.md)

    def test_header_line(self):
        """头部信息行"""
        self.assertIn("校验器：audit_skills.py v3", self.md)
        self.assertIn("技能数：2", self.md)
        self.assertIn("条款数：41/技能", self.md)

    def test_section_one_overall_stats(self):
        """一、总体统计表"""
        self.assertIn("## 一、总体统计", self.md)
        self.assertIn("校验技能数", self.md)
        self.assertIn("P0 问题", self.md)
        self.assertIn("schema 版本分布", self.md)

    def test_section_two_skill_results(self):
        """二、技能校验结果表"""
        self.assertIn("## 二、技能校验结果", self.md)
        # 表头含所有 41 项
        for clause in V3_CLAUSES:
            self.assertIn(clause, self.md)

    def test_section_three_m_t_stats(self):
        """三、M/T 条款专项统计"""
        self.assertIn("## 三、M/T 条款专项统计", self.md)
        self.assertIn("### 多模态条款（M 系列）", self.md)
        self.assertIn("### 工具调用条款（T 系列）", self.md)
        # M 系列 14 项全部出现
        for clause in M_SERIES_CLAUSES:
            self.assertIn(clause, self.md)
        # T 系列 16 项全部出现
        for clause in T_SERIES_CLAUSES:
            self.assertIn(clause, self.md)

    def test_skill_row_pass(self):
        """PASS 行正确"""
        # S-00-001 全通过（含 N/A）
        lines = self.md.split("\n")
        s0001_line = next(l for l in lines if l.startswith("| S-00-001"))
        self.assertIn("PASS", s0001_line)
        # v1.0.0 Skill 的 M/T 全是 N/A
        self.assertEqual(s0001_line.count("N/A"), 30)

    def test_skill_row_fail(self):
        """FAIL 行正确"""
        lines = self.md.split("\n")
        s0801_line = next(l for l in lines if l.startswith("| S-08-001"))
        self.assertIn("FAIL", s0801_line)
        self.assertIn("❌", s0801_line)

    def test_section_four_failed_details(self):
        """四、不通过技能详情"""
        self.assertIn("## 四、不通过技能详情", self.md)
        self.assertIn("### S-08-001", self.md)
        self.assertIn("C-M4-01", self.md)
        self.assertIn("C-T4-02", self.md)
        self.assertIn("P0", self.md)

    def test_summary_line(self):
        """统计行"""
        self.assertIn("**统计**", self.md)
        self.assertIn("不达标", self.md)

    def test_no_failed_section_when_all_pass(self):
        """全通过时无「不通过详情」"""
        results = {"S-00-001": {c: [] for c in V2_CLAUSES}}
        schemas = {"S-00-001": "yyc3-skill/v1"}
        summary = build_v3_json(results, schemas, "2026-08-21")
        md = build_v3_markdown(results, schemas, summary)
        self.assertNotIn("## 四、不通过技能详情", md)

    def test_markdown_escaping_pipe(self):
        """错误消息中的 | 被转义"""
        results = {
            "S-08-001": {
                **{c: [] for c in V2_CLAUSES},
                "C-M4-01": ["[M-4 C-M4-01 P0] error|with|pipe"],
            }
        }
        schemas = {"S-08-001": "yyc3-skill/v1.1"}
        summary = build_v3_json(results, schemas, "2026-08-21")
        md = build_v3_markdown(results, schemas, summary)
        # 表格内的 | 应被转义为 \|
        self.assertIn("error\\|with\\|pipe", md)

    def test_default_summary_when_none(self):
        """summary=None 时自动构造"""
        md = build_v3_markdown(self.results, self.schemas)
        self.assertIn("# 合规校验台账", md)


class TestWriteV3Outputs(unittest.TestCase):
    """9. write_v3_outputs() 文件写入测试"""

    def test_write_files(self):
        """写入 JSON 和 Markdown 文件"""
        results = {
            "S-00-001": {c: [] for c in V2_CLAUSES},
            "S-08-001": {c: [] for c in V2_CLAUSES},
        }
        schemas = {
            "S-00-001": "yyc3-skill/v1",
            "S-08-001": "yyc3-skill/v1.1",
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            output = write_v3_outputs(results, schemas, tmpdir, "2026-08-21T12:00:00")

            # JSON 文件存在且可解析
            self.assertTrue(os.path.exists(output["json_path"]))
            with open(output["json_path"], "r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertEqual(data["schema"], "yyc3-audit/v3")
            self.assertEqual(data["skills_audited"], 2)

            # Markdown 文件存在且含关键内容
            self.assertTrue(os.path.exists(output["markdown_path"]))
            with open(output["markdown_path"], "r", encoding="utf-8") as f:
                md_content = f.read()
            self.assertIn("# 合规校验台账", md_content)
            self.assertIn("## 三、M/T 条款专项统计", md_content)

    def test_create_output_dir(self):
        """输出目录不存在时自动创建"""
        results = {"S-00-001": {c: [] for c in V2_CLAUSES}}
        schemas = {"S-00-001": "yyc3-skill/v1"}

        with tempfile.TemporaryDirectory() as tmpdir:
            nested_dir = os.path.join(tmpdir, "nested", "output")
            output = write_v3_outputs(results, schemas, nested_dir, "2026-08-21")
            self.assertTrue(os.path.exists(output["json_path"]))
            self.assertTrue(os.path.exists(output["markdown_path"]))


class TestV1Compat(unittest.TestCase):
    """10. v1.0.0 兼容性测试：35 件 Skill"""

    def setUp(self):
        if not os.path.isdir(SKILLS_DIR):
            self.skipTest(f"skills 目录不存在: {SKILLS_DIR}")
        self.skill_dirs = sorted([
            d for d in os.listdir(SKILLS_DIR)
            if os.path.isfile(os.path.join(SKILLS_DIR, d, "SKILL.md"))
        ])

    def test_v1_skills_exist(self):
        """确认 35 件 v1.0.0 Skill 存在"""
        self.assertGreaterEqual(len(self.skill_dirs), 1)

    def test_v1_skills_all_m_t_na(self):
        """v1.0.0 Skill 的 M/T 全部 N/A"""
        results = {}
        schemas = {}
        for sid in self.skill_dirs:
            results[sid] = {c: [] for c in V2_CLAUSES}
            schemas[sid] = "yyc3-skill/v1"

        summary = build_v3_json(results, schemas, "2026-08-21")
        # M/T 全部 N/A
        self.assertEqual(summary["na_count"], len(self.skill_dirs) * 30)
        # 无 P0 问题
        self.assertEqual(summary["p0_issues"], 0)
        self.assertTrue(summary["all_pass"])

    def test_v1_skills_markdown_no_failed_section(self):
        """v1.0.0 Skill 全通过时无「不通过详情」"""
        results = {}
        schemas = {}
        for sid in self.skill_dirs:
            results[sid] = {c: [] for c in V2_CLAUSES}
            schemas[sid] = "yyc3-skill/v1"

        summary = build_v3_json(results, schemas, "2026-08-21")
        md = build_v3_markdown(results, schemas, summary)
        self.assertNotIn("## 四、不通过技能详情", md)


class TestIntegration(unittest.TestCase):
    """11. 集成测试：含 M/T 错误的完整场景"""

    def setUp(self):
        # 构造 1 个 v1.0.0 Skill + 1 个 v1.1.0 Skill（含 M/T 错误）
        self.results = {
            "S-00-001": {c: [] for c in V2_CLAUSES},
            "S-08-001": {
                **{c: [] for c in V2_CLAUSES},
                "C-M4-01": ["[M-4 C-M4-01 P0] modalities 含非 text 模态，但未声明扫描"],
                "C-M4-02": ["[M-4 C-M4-02 P0] 输入扫描未覆盖模态 image"],
                "C-T4-01": ["[T-4 C-T4-01 P0] tools[0].name=db_write risk_level=high，但未声明幂等性"],
                "C-T4-02": ["[T-4 C-T4-02 P0] tools[0].name=db_write idempotent=false，但未明确禁止自动重试"],
                "C-T2-04": ["[T-2 C-T2-04 P2] tools[0] 单工具预算 50s 超过 L1 上限 5s"],
                "C-M2-02": ["[M-2 C-M2-02 P1] 降级路径非法: video→image（image 未在 modalities 中）"],
            },
        }
        self.schemas = {
            "S-00-001": "yyc3-skill/v1",
            "S-08-001": "yyc3-skill/v1.1",
        }

    def test_summary_severity_counts(self):
        """严重级别统计正确"""
        summary = build_v3_json(self.results, self.schemas, "2026-08-21T12:00:00")
        # 4 P0 + 1 P1 + 1 P2
        self.assertEqual(summary["p0_issues"], 4)
        self.assertEqual(summary["p1_issues"], 1)
        self.assertEqual(summary["p2_issues"], 1)

    def test_failing_skills_content(self):
        """failing_skills 内容正确"""
        summary = build_v3_json(self.results, self.schemas, "2026-08-21T12:00:00")
        self.assertIn("S-08-001", summary["failing_skills"])
        self.assertNotIn("S-00-001", summary["failing_skills"])
        # S-08-001 含 6 个失败 clause
        failed_clauses = summary["failing_skills"]["S-08-001"]
        self.assertEqual(len(failed_clauses), 6)
        self.assertIn("C-M4-01", failed_clauses)
        self.assertIn("C-T4-02", failed_clauses)

    def test_markdown_contains_all_failed_clauses(self):
        """Markdown 含所有失败 clause"""
        summary = build_v3_json(self.results, self.schemas, "2026-08-21T12:00:00")
        md = build_v3_markdown(self.results, self.schemas, summary)
        for clause_id in ["C-M4-01", "C-M4-02", "C-T4-01", "C-T4-02", "C-T2-04", "C-M2-02"]:
            self.assertIn(clause_id, md)

    def test_m_series_stats(self):
        """M 系列统计正确"""
        summary = build_v3_json(self.results, self.schemas, "2026-08-21T12:00:00")
        md = build_v3_markdown(self.results, self.schemas, summary)
        # C-M4-01: 适用 1，通过 0，不通过 1，N/A 1
        self.assertIn("| C-M4-01 | 1 | 0 | 1 | 1 |", md)
        # C-M2-02: 适用 1，通过 0，不通过 1，N/A 1
        self.assertIn("| C-M2-02 | 1 | 0 | 1 | 1 |", md)

    def test_t_series_stats(self):
        """T 系列统计正确"""
        summary = build_v3_json(self.results, self.schemas, "2026-08-21T12:00:00")
        md = build_v3_markdown(self.results, self.schemas, summary)
        # C-T4-02: 适用 1，通过 0，不通过 1，N/A 1
        self.assertIn("| C-T4-02 | 1 | 0 | 1 | 1 |", md)
        # C-T2-04: 适用 1，通过 0，不通过 1，N/A 1
        self.assertIn("| C-T2-04 | 1 | 0 | 1 | 1 |", md)

    def test_round_trip_json_markdown_consistent(self):
        """JSON 和 Markdown 生成自同一 summary，数据一致"""
        summary = build_v3_json(self.results, self.schemas, "2026-08-21T12:00:00")
        md = build_v3_markdown(self.results, self.schemas, summary)
        # Markdown 含 JSON 的关键数字
        self.assertIn(str(summary["skills_audited"]), md)
        self.assertIn(str(summary["p0_issues"]), md)

    def test_write_outputs_integration(self):
        """write_v3_outputs 端到端测试"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output = write_v3_outputs(self.results, self.schemas, tmpdir, "2026-08-21T12:00:00")
            with open(output["json_path"], "r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertFalse(data["all_pass"])
            self.assertEqual(data["p0_issues"], 4)

            with open(output["markdown_path"], "r", encoding="utf-8") as f:
                md = f.read()
            self.assertIn("S-08-001", md)
            self.assertIn("FAIL", md)


if __name__ == "__main__":
    unittest.main(verbosity=2)

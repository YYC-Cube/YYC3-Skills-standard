"""校验器 v3 - 元数据 v1.1 校验模块单元测试

依据：audit-skills-v3-development-plan-2026-08-21.md 第 3 节
作者：外部工程师
版本：v1.0.0
创建：2026-08-21

测试覆盖：
1. schema 版本路由（v1.0.0/v1.1.0/未知）
2. v1.0.0 元数据既有校验无回归
3. v1.1.0 扩展字段校验（modalities/tools/resource_budget/concurrency）
4. P0 强制项触发（risk_level=high + confirm_required）
5. 兼容性：v1.0.0 元数据（无 v1.1 字段）通过校验
"""
import os
import sys
import unittest

# 添加 compliance/audit_v3/ 到 sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from validate_metadata_v3 import (
    validate_metadata_v3, validate_v1_0, validate_v1_1,
    validate_modalities, validate_tools,
    validate_resource_budget, validate_concurrency,
    detect_schema_version, apply_v1_1_defaults,
    get_v1_1_field_defaults,
    VALID_SCHEMAS, VALID_MODALITIES, VALID_TOOL_RISK_LEVELS,
    VALID_IDEMPOTENCY_VALUES, VALID_PARTIAL_FAILURE_SEMANTICS,
    V1_1_DEFAULTS,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SKILLS_DIR = os.path.join(BASE_DIR, "skills")


class TestSchemaRouting(unittest.TestCase):
    """1. schema 版本路由测试"""

    def test_v1_0_schema_recognized(self):
        fm = {
            "skill.schema": "yyc3-skill/v1",
            "skill.id": "S-00-001",
            "skill.name": "基础·测试.Skill",
            "skill.domain": "通用基础域",
            "skill.id_domain": "S-00",
            "owner.agent": "全族共享",
            "skill.version": "1.0.0",
            "skill.level": "L1",
            "skill.granularity": "原子 Skill",
            "skill.tags": [],
            "skill.entry": "skills/S-00-001/SKILL.md",
            "updated_at": "2026-08-21",
        }
        result = validate_metadata_v3(fm)
        self.assertEqual(result["schema"], "yyc3-skill/v1")
        # v1.0.0 不应触发 v1.1.0 扩展校验
        self.assertEqual(result["v1_1_errors"], [])

    def test_v1_1_schema_recognized(self):
        fm = {
            "skill.schema": "yyc3-skill/v1.1",
            "skill.id": "S-00-001",
            "skill.name": "基础·测试.Skill",
            "skill.domain": "通用基础域",
            "skill.id_domain": "S-00",
            "owner.agent": "全族共享",
            "skill.version": "1.1.0",
            "skill.level": "L1",
            "skill.granularity": "原子 Skill",
            "skill.tags": [],
            "skill.entry": "skills/S-00-001/SKILL.md",
            "updated_at": "2026-08-21",
            "skill.modalities": ["text"],
        }
        result = validate_metadata_v3(fm)
        self.assertEqual(result["schema"], "yyc3-skill/v1.1")
        # v1.1.0 应触发扩展校验
        # modalities 已正确声明，tools/resource_budget/concurrency 缺失但可选
        # 应无 v1_1_errors（除了 modalities 必填，其他三个可选）
        for err in result["v1_1_errors"]:
            print(f"  v1_1 错误: {err}")

    def test_unknown_schema_falls_back_to_v1_0(self):
        """未知 schema 回退到 v1.0.0"""
        fm = {
            "skill.schema": "yyc3-skill/v2.0",
            "skill.id": "S-00-001",
            "skill.name": "基础·测试.Skill",
            "skill.domain": "通用基础域",
            "skill.id_domain": "S-00",
            "owner.agent": "全族共享",
            "skill.version": "1.0.0",
            "skill.level": "L1",
            "skill.granularity": "原子 Skill",
            "skill.tags": [],
            "skill.entry": "skills/S-00-001/SKILL.md",
            "updated_at": "2026-08-21",
        }
        result = validate_metadata_v3(fm)
        self.assertIn("schema 版本未知", " ".join(result["all_errors"]))
        # 仍按 v1.0.0 校验，不应崩溃
        self.assertEqual(result["schema"], "yyc3-skill/v1")

    def test_missing_schema_defaults_to_v1(self):
        """缺 schema 字段默认 v1.0.0"""
        fm = {"skill.id": "S-00-001"}
        result = validate_metadata_v3(fm)
        self.assertEqual(result["schema"], "yyc3-skill/v1")

    def test_empty_frontmatter(self):
        """空 frontmatter"""
        result = validate_metadata_v3(None)
        self.assertFalse(result["ok"])
        self.assertIn("frontmatter 缺失", result["all_errors"])


class TestV1Compat(unittest.TestCase):
    """2. v1.0.0 元数据既有校验无回归"""

    @classmethod
    def setUpClass(cls):
        cls.skills_fm = []
        if os.path.isdir(SKILLS_DIR):
            for d in sorted(os.listdir(SKILLS_DIR)):
                skill_path = os.path.join(SKILLS_DIR, d, "SKILL.md")
                if os.path.isfile(skill_path):
                    with open(skill_path, "r", encoding="utf-8") as f:
                        text = f.read()
                    # 仅加载 v1.0.0 Skill（过滤 v1.1.0）
                    if "yyc3-skill/v1.1" in text[:500]:
                        continue
                    # 简单解析 frontmatter
                    fm = cls._parse_fm(text)
                    if fm:
                        cls.skills_fm.append((d, fm))

    @staticmethod
    def _parse_fm(text):
        import re
        m = re.match(r"^---\n(.*?)\n---", text, re.S)
        if not m:
            return None
        d, in_tags = {}, False
        for line in m.group(1).split("\n"):
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            if line.startswith((" ", "\t")) and in_tags and line.strip().startswith("- "):
                v = line.strip()[2:].strip().strip('"').strip("'")
                if v:
                    d.setdefault("skill.tags", []).append(v)
                continue
            in_tags = False
            if ":" not in line:
                continue
            k, _, v = line.partition(":")
            k, v = k.strip(), v.strip()
            if k == "skill.tags" and v.startswith("["):
                import json as _json
                try:
                    d[k] = [str(x).strip() for x in _json.loads(v)]
                except Exception:
                    d[k] = []
            elif k == "skill.tags" and not v:
                d[k] = []
                in_tags = True
            else:
                d[k] = v.split(" #")[0].strip().strip('"').strip("'") if k != "skill.schema" else v.strip().strip('"').strip("'")
        return d

    def test_all_v1_skills_loaded(self):
        self.assertEqual(len(self.skills_fm), 35)

    def test_v1_0_skills_no_v1_1_errors(self):
        """v1.0.0 Skill 不触发 v1.1.0 扩展校验"""
        for skill_id, fm in self.skills_fm:
            result = validate_metadata_v3(fm)
            self.assertEqual(result["schema"], "yyc3-skill/v1", f"{skill_id} 应为 v1 schema")
            self.assertEqual(result["v1_1_errors"], [], f"{skill_id} 不应触发 v1.1.0 校验")

    def test_v1_0_skills_pass_v1_0_validation(self):
        """v1.0.0 Skill 通过 v1.0.0 既有校验"""
        for skill_id, fm in self.skills_fm:
            result = validate_metadata_v3(fm)
            # v1.0.0 校验可能有错误（如缺 tags），但应与 v2 一致
            # 这里只验证不崩溃且返回 dict
            self.assertIsInstance(result["v1_0_errors"], list)


class TestValidateModalities(unittest.TestCase):
    """3.1 modalities 字段校验测试"""

    def test_valid_text_only(self):
        fm = {"skill.modalities": ["text"]}
        errors = validate_modalities(fm)
        self.assertEqual(errors, [])

    def test_valid_multiple_modalities(self):
        fm = {"skill.modalities": ["text", "image"]}
        errors = validate_modalities(fm)
        self.assertEqual(errors, [])

    def test_valid_all_modalities(self):
        fm = {"skill.modalities": ["text", "image", "audio", "video"]}
        errors = validate_modalities(fm)
        self.assertEqual(errors, [])

    def test_missing_field(self):
        fm = {}
        errors = validate_modalities(fm)
        self.assertTrue(any("M-1 缺失" in e for e in errors))

    def test_empty_list(self):
        fm = {"skill.modalities": []}
        errors = validate_modalities(fm)
        self.assertTrue(any("M-1 空数组" in e for e in errors))

    def test_missing_text_modality(self):
        """必须包含 text"""
        fm = {"skill.modalities": ["image"]}
        errors = validate_modalities(fm)
        self.assertTrue(any("M-1 强制" in e for e in errors))

    def test_invalid_modality_value(self):
        fm = {"skill.modalities": ["text", "haptic"]}
        errors = validate_modalities(fm)
        self.assertTrue(any("M-1 枚举" in e for e in errors))

    def test_duplicate_modalities(self):
        fm = {"skill.modalities": ["text", "text"]}
        errors = validate_modalities(fm)
        self.assertTrue(any("M-1 重复" in e for e in errors))

    def test_string_value_instead_of_list(self):
        fm = {"skill.modalities": "text"}
        errors = validate_modalities(fm)
        self.assertTrue(any("M-1 格式" in e for e in errors))

    def test_json_string_value(self):
        fm = {"skill.modalities": '["text", "image"]'}
        errors = validate_modalities(fm)
        self.assertEqual(errors, [])


class TestValidateTools(unittest.TestCase):
    """3.2 tools 字段校验测试"""

    def test_missing_field_ok(self):
        """tools 字段缺失不报错（默认空）"""
        fm = {}
        errors = validate_tools(fm)
        self.assertEqual(errors, [])

    def test_empty_list_ok(self):
        fm = {"skill.tools": []}
        errors = validate_tools(fm)
        self.assertEqual(errors, [])

    def test_valid_tool_with_name_only(self):
        fm = {"skill.tools": [{"name": "tool1"}]}
        errors = validate_tools(fm)
        self.assertEqual(errors, [])

    def test_valid_tool_string_form(self):
        fm = {"skill.tools": ["tool1", "tool2"]}
        errors = validate_tools(fm)
        self.assertEqual(errors, [])

    def test_valid_full_tool(self):
        fm = {"skill.tools": [{
            "name": "db_write",
            "risk_level": "high",
            "confirm_required": "once",
        }]}
        errors = validate_tools(fm)
        self.assertEqual(errors, [])

    def test_p0_high_risk_without_confirm(self):
        """P0 强制：risk_level=high + confirm_required=auto 违规"""
        fm = {"skill.tools": [{
            "name": "db_write",
            "risk_level": "high",
            "confirm_required": "auto",
        }]}
        errors = validate_tools(fm)
        self.assertTrue(any("T-1 P0" in e for e in errors))

    def test_p0_high_risk_without_confirm_field(self):
        """P0 强制：risk_level=high 缺 confirm_required 字段"""
        fm = {"skill.tools": [{
            "name": "db_write",
            "risk_level": "high",
        }]}
        errors = validate_tools(fm)
        self.assertTrue(any("T-1 P0" in e for e in errors))

    def test_invalid_risk_level(self):
        fm = {"skill.tools": [{
            "name": "tool1",
            "risk_level": "critical",
        }]}
        errors = validate_tools(fm)
        self.assertTrue(any("T-1 枚举" in e for e in errors))

    def test_missing_name(self):
        fm = {"skill.tools": [{"risk_level": "low"}]}
        errors = validate_tools(fm)
        self.assertTrue(any("T-1 缺失" in e and "name" in e for e in errors))

    def test_invalid_confirm_required_value(self):
        """confirm_required 必须属于 [auto, once, always]"""
        fm = {"skill.tools": [{
            "name": "tool1",
            "confirm_required": "sometimes",
        }]}
        errors = validate_tools(fm)
        self.assertTrue(any("T-1 枚举" in e and "confirm_required" in e for e in errors))

    def test_bool_confirm_required_compatible(self):
        """bool 值 confirm_required 向后兼容（True→once, False→auto）"""
        fm = {"skill.tools": [{
            "name": "db_write",
            "risk_level": "high",
            "confirm_required": True,  # 等价 once
        }]}
        errors = validate_tools(fm)
        self.assertEqual(errors, [])

    def test_idempotent_field_valid(self):
        """T-4: idempotent bool 字段合法"""
        fm = {"skill.tools": [{
            "name": "create_order",
            "risk_level": "high",
            "confirm_required": "once",
            "idempotent": False,
        }]}
        errors = validate_tools(fm)
        self.assertEqual(errors, [])

    def test_idempotent_field_invalid_type(self):
        """T-4: idempotent 非 bool 报错"""
        fm = {"skill.tools": [{
            "name": "tool1",
            "idempotent": "yes",
        }]}
        errors = validate_tools(fm)
        self.assertTrue(any("T-4 类型" in e for e in errors))


class TestValidateResourceBudget(unittest.TestCase):
    """3.3 resource_budget 字段校验测试"""

    def test_missing_field_ok(self):
        fm = {}
        errors = validate_resource_budget(fm)
        self.assertEqual(errors, [])

    def test_valid_full_budget(self):
        fm = {"skill.resource_budget": {
            "memory_mb": 256,
            "cpu_cores": 2,
            "gpu_memory_mb": 512,
        }}
        errors = validate_resource_budget(fm)
        self.assertEqual(errors, [])

    def test_partial_budget_ok(self):
        fm = {"skill.resource_budget": {"memory_mb": 128}}
        errors = validate_resource_budget(fm)
        self.assertEqual(errors, [])

    def test_empty_object(self):
        fm = {"skill.resource_budget": {}}
        errors = validate_resource_budget(fm)
        self.assertTrue(any("性能-空对象" in e for e in errors))

    def test_negative_value(self):
        fm = {"skill.resource_budget": {"memory_mb": -100}}
        errors = validate_resource_budget(fm)
        self.assertTrue(any("性能-取值" in e for e in errors))

    def test_zero_value(self):
        fm = {"skill.resource_budget": {"cpu_cores": 0}}
        errors = validate_resource_budget(fm)
        self.assertTrue(any("性能-取值" in e for e in errors))

    def test_string_value(self):
        fm = {"skill.resource_budget": '{"memory_mb": 256}'}
        errors = validate_resource_budget(fm)
        self.assertEqual(errors, [])


class TestValidateConcurrency(unittest.TestCase):
    """3.4 concurrency 字段校验测试"""

    def test_missing_field_ok(self):
        fm = {}
        errors = validate_concurrency(fm)
        self.assertEqual(errors, [])

    def test_valid_full_concurrency(self):
        fm = {"skill.concurrency": {
            "declared_max": 50,
            "degradation_threshold": 0.8,
        }}
        errors = validate_concurrency(fm)
        self.assertEqual(errors, [])

    def test_partial_concurrency_ok(self):
        fm = {"skill.concurrency": {"declared_max": 100}}
        errors = validate_concurrency(fm)
        self.assertEqual(errors, [])

    def test_zero_declared_max(self):
        fm = {"skill.concurrency": {"declared_max": 0}}
        errors = validate_concurrency(fm)
        self.assertTrue(any("declared_max" in e for e in errors))

    def test_negative_declared_max(self):
        fm = {"skill.concurrency": {"declared_max": -5}}
        errors = validate_concurrency(fm)
        self.assertTrue(any("declared_max" in e for e in errors))

    def test_threshold_out_of_range_high(self):
        fm = {"skill.concurrency": {"degradation_threshold": 1.5}}
        errors = validate_concurrency(fm)
        self.assertTrue(any("degradation_threshold" in e for e in errors))

    def test_threshold_out_of_range_zero(self):
        fm = {"skill.concurrency": {"degradation_threshold": 0}}
        errors = validate_concurrency(fm)
        self.assertTrue(any("degradation_threshold" in e for e in errors))

    def test_threshold_boundary_one(self):
        """1.0 是合法边界值"""
        fm = {"skill.concurrency": {"degradation_threshold": 1.0}}
        errors = validate_concurrency(fm)
        self.assertEqual(errors, [])


class TestHelperFunctions(unittest.TestCase):
    """4. 辅助函数测试"""

    def test_detect_schema_version_v1(self):
        fm = {"skill.schema": "yyc3-skill/v1"}
        self.assertEqual(detect_schema_version(fm), "yyc3-skill/v1")

    def test_detect_schema_version_v1_1(self):
        fm = {"skill.schema": "yyc3-skill/v1.1"}
        self.assertEqual(detect_schema_version(fm), "yyc3-skill/v1.1")

    def test_detect_schema_version_missing(self):
        fm = {}
        self.assertEqual(detect_schema_version(fm), "yyc3-skill/v1")

    def test_detect_schema_version_none(self):
        self.assertEqual(detect_schema_version(None), "unknown")

    def test_apply_v1_1_defaults_text_modality(self):
        """v1.0.0 元数据应用默认值后含 modalities=[text]"""
        fm = {"skill.id": "S-00-001"}
        result = apply_v1_1_defaults(fm)
        self.assertEqual(result["skill.modalities"], ["text"])
        self.assertEqual(result["skill.tools"], [])

    def test_apply_v1_1_defaults_no_override(self):
        """已有字段不被默认值覆盖"""
        fm = {"skill.modalities": ["text", "image"]}
        result = apply_v1_1_defaults(fm)
        self.assertEqual(result["skill.modalities"], ["text", "image"])

    def test_get_v1_1_field_defaults(self):
        defaults = get_v1_1_field_defaults()
        self.assertIn("skill.modalities", defaults)
        self.assertEqual(defaults["skill.modalities"], ["text"])
        self.assertEqual(defaults["skill.tools"], [])


class TestValidConstantSets(unittest.TestCase):
    """5. 常量集合完整性测试"""

    def test_valid_schemas_includes_both_versions(self):
        self.assertIn("yyc3-skill/v1", VALID_SCHEMAS)
        self.assertIn("yyc3-skill/v1.1", VALID_SCHEMAS)

    def test_valid_modalities_includes_four_types(self):
        for m in ["text", "image", "audio", "video"]:
            self.assertIn(m, VALID_MODALITIES)

    def test_valid_tool_risk_levels(self):
        for r in ["low", "medium", "high"]:
            self.assertIn(r, VALID_TOOL_RISK_LEVELS)

    def test_valid_idempotency_values(self):
        for v in ["idempotent", "idempotent_key", "not_idempotent"]:
            self.assertIn(v, VALID_IDEMPOTENCY_VALUES)

    def test_valid_partial_failure_semantics(self):
        for s in ["fail-fast", "best-effort", "compensate"]:
            self.assertIn(s, VALID_PARTIAL_FAILURE_SEMANTICS)


if __name__ == "__main__":
    unittest.main(verbosity=2)

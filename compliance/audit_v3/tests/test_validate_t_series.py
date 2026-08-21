"""校验器 v3 - T 系列复杂工具调用类合规校验模块单元测试

依据：v110-clauses-T-tool-invocation-2026-08-21.md
作者：外部工程师
版本：v1.0.0
创建：2026-08-21

测试覆盖：
1. T-1 工具依赖清单对齐（C-T1-02）
2. T-2 调用链超时预算（C-T2-01~04）
3. T-3 部分失败语义（C-T3-01~04）
4. T-4 幂等性声明（C-T4-01~03）
5. v1.0.0 兼容性：35 件 Skill 无 v1.1 字段不触发 T 系列
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from validate_t_series import (
    validate_t_series, validate_t1_tool_alignment,
    validate_t2_timeout_budget, validate_t3_partial_failure,
    validate_t4_idempotency,
    LEVEL_TIMEOUT_LIMITS, VALID_ORCHESTRATION_MODES,
    VALID_PARTIAL_FAILURE_SEMANTICS, VALID_IDEMPOTENCY_COLUMN_VALUES,
    WRITE_OPERATION_RISK_LEVELS,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SKILLS_DIR = os.path.join(BASE_DIR, "skills")


# ===== 公共测试夹具 =====

NO_TOOLS_FM = {"skill.tools": []}

SINGLE_TOOL_FM = {"skill.tools": [{"name": "query_db", "risk_level": "low", "confirm_required": "auto"}]}

TWO_TOOLS_FM = {
    "skill.tools": [
        {"name": "query_db", "risk_level": "low", "confirm_required": "auto"},
        {"name": "send_email", "risk_level": "high", "confirm_required": "once", "idempotent": False},
    ],
    "skill.level": "L2",
}

# 合规的双工具 SKILL.md 正文样本
COMPLIANT_TWO_TOOLS_BODY = """
<!-- SECTION:INPUT -->
## 模块一：输入定义

| 参数名 | 类型 | 必填 | 约束 | 来源权限 | 幂等性 |
|--------|------|------|------|----------|--------|
| query | string | 是 | SQL | public | — |
| email | string | 是 | RFC5322 | public | — |

工具清单：
- query_db: 数据库查询工具
- send_email: 邮件发送工具，risk_level=high，confirm_required=once，idempotent=false
<!-- SECTION:END -->

<!-- SECTION:PROCESS -->
## 模块二：处理逻辑

| 步骤 | 工具 | 编排模式 | 单工具预算 | 说明 |
|------|------|----------|-----------|------|
| 1 | query_db | 串行 | 3s | 数据查询 |
| 2 | send_email | 串行 | 10s | 发送结果 |
| **总预算** | — | — | **14.3s** | (3+10)×1.1 |

非幂等工具 send_email 失败后禁止自动重试，须人工确认（manual_confirm_required: true）。
<!-- SECTION:END -->

<!-- SECTION:ERROR -->
## 模块四：异常处理

| 场景 | 触发条件 | 语义类型 | 补偿动作 | 输出影响 | 错误码 |
|------|----------|----------|----------|----------|--------|
| 部分失败 | 单工具失败 | fail-fast | 全部回滚 | 无输出 | E-EXEC-001 |
| 部分失败 | 单工具失败 | best-effort | 无 | 输出含 partial 标注 | E-EXEC-002 |
| 部分失败 | 单工具失败 | compensate | 执行补偿工具 | 输出含补偿结果 | E-EXEC-003 |

compensate 语义：失败工具 send_email，补偿工具 rollback_email，
补偿逻辑：恢复已发送邮件标记，补偿幂等性：幂等。
<!-- SECTION:END -->

<!-- SECTION:OUTPUT -->
## 模块三：输出规范

输出信封 metadata 在 best-effort 语义下含 partial 标注：
```json
{
  "metadata": {
    "partial": true,
    "failed_tools": ["send_email"],
    "successful_tools": ["query_db"]
  }
}
```
<!-- SECTION:END -->
"""


class TestT1ToolAlignment(unittest.TestCase):
    """1. T-1 工具依赖清单对齐校验（C-T1-02）"""

    def test_no_tools_exempt(self):
        errors = validate_t1_tool_alignment("## 模块一", NO_TOOLS_FM)
        self.assertEqual(errors, [])

    def test_single_tool_exempt(self):
        """单工具不强制对齐校验（仅 ≥2 工具触发 T-2/T-3）"""
        errors = validate_t1_tool_alignment("query_db 工具", SINGLE_TOOL_FM)
        self.assertEqual(errors, [])

    def test_compliant_alignment(self):
        errors = validate_t1_tool_alignment(COMPLIANT_TWO_TOOLS_BODY, TWO_TOOLS_FM)
        self.assertEqual(errors, [])

    def test_tool_not_in_skill_md(self):
        """元数据声明的工具在 SKILL.md 中未出现"""
        body = "## 模块一\\n无工具描述"
        errors = validate_t1_tool_alignment(body, TWO_TOOLS_FM)
        self.assertTrue(any("C-T1-02" in e for e in errors))


class TestT2TimeoutBudget(unittest.TestCase):
    """2. T-2 调用链超时预算校验（C-T2-01~04）"""

    def test_single_tool_exempt(self):
        errors = validate_t2_timeout_budget("## 模块二", SINGLE_TOOL_FM)
        self.assertEqual(errors, [])

    def test_compliant_budget(self):
        errors = validate_t2_timeout_budget(COMPLIANT_TWO_TOOLS_BODY, TWO_TOOLS_FM)
        self.assertEqual(errors, [], f"合规样本应无错误: {errors}")

    def test_missing_timeout_column(self):
        """C-T2-01：缺「超时预算」列"""
        body = """
<!-- SECTION:PROCESS -->
## 模块二：处理逻辑

| 步骤 | 工具 | 说明 |
|------|------|------|
| 1 | query_db | 查询 |
| 2 | send_email | 发送 |
<!-- SECTION:END -->
"""
        errors = validate_t2_timeout_budget(body, TWO_TOOLS_FM)
        self.assertTrue(any("C-T2-01" in e for e in errors))

    def test_missing_process_section(self):
        """模块二完全缺失"""
        errors = validate_t2_timeout_budget("## 其他", TWO_TOOLS_FM)
        self.assertTrue(any("C-T2-01" in e for e in errors))

    def test_insufficient_budget_declarations(self):
        """C-T2-02：预算值数量不足"""
        body = """
<!-- SECTION:PROCESS -->
## 模块二：处理逻辑

| 步骤 | 工具 | 编排模式 | 单工具预算 | 说明 |
|------|------|----------|-----------|------|
| 1 | query_db | 串行 | 3s | 查询 |
| 2 | send_email | 串行 | 未声明 | 发送 |
| **总预算** | — | — | **5s** | (3+0)×1.1 |
<!-- SECTION:END -->
"""
        errors = validate_t2_timeout_budget(body, TWO_TOOLS_FM)
        self.assertTrue(any("C-T2-02" in e for e in errors))

    def test_budget_exceeds_level_limit(self):
        """C-T2-04：单工具预算超层级上限"""
        fm = {
            "skill.tools": [
                {"name": "t1", "risk_level": "low", "confirm_required": "auto"},
                {"name": "t2", "risk_level": "low", "confirm_required": "auto"},
            ],
            "skill.level": "L1",  # L1 上限 5s
        }
        body = """
<!-- SECTION:PROCESS -->
## 模块二：处理逻辑

| 步骤 | 工具 | 编排模式 | 单工具预算 | 说明 |
|------|------|----------|-----------|------|
| 1 | t1 | 串行 | 10s | 查询 |
| 2 | t2 | 串行 | 3s | 发送 |

总预算 14.3s
<!-- SECTION:END -->
"""
        errors = validate_t2_timeout_budget(body, fm)
        self.assertTrue(any("C-T2-04" in e and "L1" in e for e in errors))

    def test_total_budget_mismatch(self):
        """C-T2-03：总预算与单工具之和不匹配"""
        body = """
<!-- SECTION:PROCESS -->
## 模块二：处理逻辑

| 步骤 | 工具 | 编排模式 | 单工具预算 | 说明 |
|------|------|----------|-----------|------|
| 1 | query_db | 串行 | 3s | 查询 |
| 2 | send_email | 串行 | 10s | 发送 |

总预算 100s
<!-- SECTION:END -->
"""
        errors = validate_t2_timeout_budget(body, TWO_TOOLS_FM)
        self.assertTrue(any("C-T2-03" in e for e in errors))


class TestT3PartialFailure(unittest.TestCase):
    """3. T-3 部分失败语义校验（C-T3-01~04）"""

    def test_single_tool_exempt(self):
        errors = validate_t3_partial_failure("## 模块四", SINGLE_TOOL_FM)
        self.assertEqual(errors, [])

    def test_compliant_partial_failure(self):
        errors = validate_t3_partial_failure(COMPLIANT_TWO_TOOLS_BODY, TWO_TOOLS_FM)
        self.assertEqual(errors, [], f"合规样本应无错误: {errors}")

    def test_missing_partial_failure_row(self):
        """C-T3-01：缺「部分失败」场景行"""
        body = """
<!-- SECTION:ERROR -->
## 模块四：异常处理

| 场景 | 触发条件 | 处理方式 | 错误码 |
|------|----------|----------|--------|
| 其他场景 | 其他条件 | 其他处理 | — |
<!-- SECTION:END -->
"""
        errors = validate_t3_partial_failure(body, TWO_TOOLS_FM)
        self.assertTrue(any("C-T3-01" in e for e in errors))

    def test_missing_error_section(self):
        errors = validate_t3_partial_failure("## 其他", TWO_TOOLS_FM)
        self.assertTrue(any("C-T3-01" in e for e in errors))

    def test_compensate_missing_compensation_tool_p0(self):
        """C-T3-03 P0：compensate 语义缺补偿工具"""
        body = """
<!-- SECTION:ERROR -->
## 模块四：异常处理

| 场景 | 触发条件 | 语义类型 | 补偿动作 | 输出影响 | 错误码 |
|------|----------|----------|----------|----------|--------|
| 部分失败 | 单工具失败 | compensate | 缺失 | 输出含补偿结果 | E-EXEC-003 |

compensate 语义：补偿逻辑：恢复已扣减库存。
<!-- SECTION:END -->
"""
        errors = validate_t3_partial_failure(body, TWO_TOOLS_FM)
        self.assertTrue(any("C-T3-03" in e and "P0" in e and "补偿工具" in e for e in errors))

    def test_compensate_missing_compensation_logic_p0(self):
        """C-T3-03 P0：compensate 语义缺补偿逻辑"""
        body = """
<!-- SECTION:ERROR -->
## 模块四：异常处理

| 场景 | 触发条件 | 语义类型 | 补偿动作 | 输出影响 | 错误码 |
|------|----------|----------|----------|----------|--------|
| 部分失败 | 单工具失败 | compensate | 执行补偿工具 | 输出含补偿结果 | E-EXEC-003 |

compensate 语义：补偿工具：rollback_email。
<!-- SECTION:END -->
"""
        errors = validate_t3_partial_failure(body, TWO_TOOLS_FM)
        self.assertTrue(any("C-T3-03" in e and "P0" in e and "补偿逻辑" in e for e in errors))

    def test_best_effort_missing_partial_output(self):
        """C-T3-04：best-effort 语义缺 partial 标注"""
        body = """
<!-- SECTION:ERROR -->
## 模块四：异常处理

| 场景 | 触发条件 | 语义类型 | 补偿动作 | 输出影响 | 错误码 |
|------|----------|----------|----------|----------|--------|
| 部分失败 | 单工具失败 | best-effort | 无 | 输出含标注 | E-EXEC-002 |
<!-- SECTION:END -->

<!-- SECTION:OUTPUT -->
## 模块三：输出规范

输出信封标准格式，无额外标注字段。
<!-- SECTION:END -->
"""
        errors = validate_t3_partial_failure(body, TWO_TOOLS_FM)
        self.assertTrue(any("C-T3-04" in e for e in errors))


class TestT4Idempotency(unittest.TestCase):
    """4. T-4 幂等性声明校验（C-T4-01~03）"""

    def test_no_tools_exempt(self):
        errors = validate_t4_idempotency("## 模块一", NO_TOOLS_FM)
        self.assertEqual(errors, [])

    def test_low_risk_exempt(self):
        """low 风险工具不强制声明幂等性"""
        fm = {"skill.tools": [{"name": "query", "risk_level": "low", "confirm_required": "auto"}]}
        errors = validate_t4_idempotency("## 模块一", fm)
        self.assertEqual(errors, [])

    def test_compliant_idempotency_in_metadata(self):
        """合规：元数据声明 idempotent 字段"""
        errors = validate_t4_idempotency(COMPLIANT_TWO_TOOLS_BODY, TWO_TOOLS_FM)
        self.assertEqual(errors, [], f"合规样本应无错误: {errors}")

    def test_write_operation_missing_idempotency_p0(self):
        """C-T4-01 P0：写操作工具缺幂等性声明"""
        fm = {
            "skill.tools": [
                {"name": "write_db", "risk_level": "high", "confirm_required": "once"},
            ],
        }
        body = "## 模块一\\n无 write_db 描述"
        errors = validate_t4_idempotency(body, fm)
        self.assertTrue(any("C-T4-01" in e and "P0" in e for e in errors))

    def test_idempotent_false_without_no_retry_p0(self):
        """C-T4-02 P0：idempotent=false 但处理逻辑未声明禁止重试"""
        fm = {
            "skill.tools": [
                {"name": "send_email", "risk_level": "high", "confirm_required": "once", "idempotent": False},
                {"name": "query_db", "risk_level": "low", "confirm_required": "auto"},
            ],
        }
        body = """
<!-- SECTION:PROCESS -->
## 模块二：处理逻辑

| 步骤 | 工具 | 编排模式 | 单工具预算 | 说明 |
|------|------|----------|-----------|------|
| 1 | query_db | 串行 | 3s | 查询 |
| 2 | send_email | 串行 | 10s | 发送 |

send_email 失败后自动重试。
<!-- SECTION:END -->
"""
        errors = validate_t4_idempotency(body, fm)
        self.assertTrue(any("C-T4-02" in e and "P0" in e for e in errors))

    def test_idempotent_false_with_explicit_no_retry(self):
        """idempotent=false 且明确声明禁止重试 → 通过"""
        fm = {
            "skill.tools": [
                {"name": "send_email", "risk_level": "high", "confirm_required": "once", "idempotent": False},
                {"name": "query_db", "risk_level": "low", "confirm_required": "auto"},
            ],
        }
        body = """
<!-- SECTION:PROCESS -->
## 模块二：处理逻辑

| 步骤 | 工具 | 编排模式 | 单工具预算 | 说明 |
|------|------|----------|-----------|------|
| 1 | query_db | 串行 | 3s | 查询 |
| 2 | send_email | 串行 | 10s | 发送 |

send_email 失败后禁止自动重试，须人工确认（manual_confirm_required: true）。
<!-- SECTION:END -->
"""
        errors = validate_t4_idempotency(body, fm)
        # 只关注 C-T4-02 相关错误
        t4_02_errors = [e for e in errors if "C-T4-02" in e]
        self.assertEqual(t4_02_errors, [])


class TestTSeriesIntegration(unittest.TestCase):
    """5. T 系列集成测试"""

    def test_compliant_two_tools_passes_all(self):
        errors = validate_t_series(COMPLIANT_TWO_TOOLS_BODY, TWO_TOOLS_FM)
        self.assertEqual(errors, [], f"合规样本应无错误: {errors}")

    def test_no_tools_passes_all(self):
        errors = validate_t_series("## 简单 Skill", NO_TOOLS_FM)
        self.assertEqual(errors, [])

    def test_empty_frontmatter(self):
        errors = validate_t_series("## 简单 Skill", None)
        self.assertEqual(errors, [])


class TestV1Compat(unittest.TestCase):
    """6. v1.0.0 兼容性：35 件 Skill 不触发 T 系列"""

    @classmethod
    def setUpClass(cls):
        cls.skills = []
        if os.path.isdir(SKILLS_DIR):
            for d in sorted(os.listdir(SKILLS_DIR)):
                path = os.path.join(SKILLS_DIR, d, "SKILL.md")
                if os.path.isfile(path):
                    with open(path, "r", encoding="utf-8") as f:
                        text = f.read()
                        # 仅加载 v1.0.0 Skill（过滤 v1.1.0）
                        if "yyc3-skill/v1.1" not in text[:500]:
                            cls.skills.append((d, text))

    def test_all_v1_skills_loaded(self):
        self.assertEqual(len(self.skills), 35)

    def test_v1_skills_no_t_series_errors(self):
        """v1.0.0 Skill 无 tools 字段，默认 []，不触发 T 系列"""
        for skill_id, text in self.skills:
            errors = validate_t_series(text, {})
            self.assertEqual(errors, [], f"{skill_id} 不应触发 T 系列: {errors}")


class TestConstants(unittest.TestCase):
    """7. 常量集合完整性"""

    def test_level_timeout_limits(self):
        self.assertEqual(LEVEL_TIMEOUT_LIMITS["L1"], 5)
        self.assertEqual(LEVEL_TIMEOUT_LIMITS["L2"], 30)
        self.assertEqual(LEVEL_TIMEOUT_LIMITS["L3"], 120)

    def test_valid_orchestration_modes(self):
        for m in ["串行", "并行", "混合"]:
            self.assertIn(m, VALID_ORCHESTRATION_MODES)

    def test_valid_partial_failure_semantics(self):
        for s in ["fail-fast", "best-effort", "compensate"]:
            self.assertIn(s, VALID_PARTIAL_FAILURE_SEMANTICS)

    def test_valid_idempotency_column_values(self):
        for v in ["idempotent", "idempotent_key", "not_idempotent"]:
            self.assertIn(v, VALID_IDEMPOTENCY_COLUMN_VALUES)

    def test_write_operation_risk_levels(self):
        for r in ["medium", "high"]:
            self.assertIn(r, WRITE_OPERATION_RISK_LEVELS)


if __name__ == "__main__":
    unittest.main(verbosity=2)

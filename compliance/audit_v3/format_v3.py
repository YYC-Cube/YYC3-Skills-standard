"""校验器 v3 - 输出格式 v3 适配模块

依据：compliance/audit-skills-v3-spec-2026-08-21.md 第 5 节
作者：外部工程师
版本：v1.0.0
创建：2026-08-21

实现：
- audit-result.json v3 格式（schema: yyc3-audit/v3）
  * 含 metadata_schema_versions 分布
  * 含 p0/p1/p2 严重级别计数
  * 含 41 项 clause_ids
- compliance-ledger.md v3 格式
  * 总体统计表
  * 技能校验结果表（41 列）
  * M/T 条款专项统计（适用技能数 / 通过 / 不通过 / N/A）

输入约定：
- results: {skill_id: {clause_id: [error_msg, ...]}}
- skill_schemas: {skill_id: "yyc3-skill/v1" | "yyc3-skill/v1.1"}
- 错误消息格式（v3 校验函数输出）：
  * M 系列：[M-{X} C-M{X}-{Y} P{0/1/2}] ...
  * T 系列：[T-{X} C-T{X}-{Y} P{0/1/2}] ...
  * 元数据 v3：[T-1 P0] ..., [M-1 缺失] ...
  * v1.0.0 既有校验：纯文本错误（无 P 级标记）
"""
import datetime

# ─────────────────────────────────────────────────────────────────
# 常量定义
# ─────────────────────────────────────────────────────────────────

# v2 既有 11 项校验
V2_CLAUSES = [
    "C3.1", "C3.2", "C3.2.2", "C3.2.3", "C3.2.4",
    "C3.3", "C3.4a", "C3.4b", "C3.4c", "C4.5", "C6",
]

# v3 新增 M 系列 14 项（多模态合规）
M_SERIES_CLAUSES = [
    "C-M1-01", "C-M1-02", "C-M1-03", "C-M1-04",
    "C-M2-01", "C-M2-02", "C-M2-03",
    "C-M3-01", "C-M3-02", "C-M3-03",
    "C-M4-01", "C-M4-02", "C-M4-03", "C-M4-04",
]

# v3 新增 T 系列 16 项（工具调用合规）
T_SERIES_CLAUSES = [
    "C-T1-01", "C-T1-02", "C-T1-03", "C-T1-04", "C-T1-05",
    "C-T2-01", "C-T2-02", "C-T2-03", "C-T2-04",
    "C-T3-01", "C-T3-02", "C-T3-03", "C-T3-04",
    "C-T4-01", "C-T4-02", "C-T4-03",
]

# v3 完整 41 项校验项
V3_CLAUSES = V2_CLAUSES + M_SERIES_CLAUSES + T_SERIES_CLAUSES

# M/T 系列对 v1.0.0 Skill 不适用
V3_EXTENSION_CLAUSES = M_SERIES_CLAUSES + T_SERIES_CLAUSES

# 合法 schema 版本
VALID_SKILL_SCHEMAS = {"yyc3-skill/v1", "yyc3-skill/v1.1"}

# v3 JSON schema 标识
V3_JSON_SCHEMA = "yyc3-audit/v3"

# v3 变更说明
V3_CHANGELOG = "显式分节锚点 + M/T 条款校验 + schema v1.1 支持"


# ─────────────────────────────────────────────────────────────────
# 错误消息解析（P 级别 + clause_id 提取）
# ─────────────────────────────────────────────────────────────────

# clause_id 正则（匹配 C-M1-01 / C-T4-02 等）
_CLAUSE_ID_PATTERN = r"C-[MT](\d)-(\d{2})"

# P 级别正则（匹配 " P0" / "P0]" / "P0：" 等）
_P_LEVEL_PATTERN = r"\bP([012])\b"


def classify_severity(error_msg):
    """从错误消息提取严重级别

    规则：
    - 含 "P0" 标记 → "P0"
    - 含 "P1" 标记 → "P1"
    - 含 "P2" 标记 → "P2"
    - 无显式标记 → "P1"（默认中级问题）

    Args:
        error_msg: str，错误消息

    Returns:
        str: "P0" | "P1" | "P2"
    """
    if not error_msg or not isinstance(error_msg, str):
        return "P1"

    # 优先匹配 P0/P1/P2（含边界）
    import re
    m = re.search(_P_LEVEL_PATTERN, error_msg)
    if m:
        return f"P{m.group(1)}"

    # 元数据 v3 错误中的隐式 P0：risk_level=high + confirm_required=auto
    if "risk_level=high" in error_msg and "confirm_required" in error_msg:
        if "auto" in error_msg or "缺失" in error_msg:
            return "P0"

    return "P1"


def extract_clause_id(error_msg):
    """从错误消息提取具体 clause_id

    示例：
    - "[M-4 C-M4-01 P0] ..." → "C-M4-01"
    - "[T-4 C-T4-02 P0] ..." → "C-T4-02"
    - "[T-1 P0] ..." → None（无具体 clause_id，归类到 T-1 系列首项）
    - "[M-1 缺失] ..." → None

    Args:
        error_msg: str

    Returns:
        str | None: clause_id（如 "C-M4-01"）或 None
    """
    if not error_msg or not isinstance(error_msg, str):
        return None

    import re
    m = re.search(_CLAUSE_ID_PATTERN, error_msg)
    if m:
        series = "M" if "M" in error_msg[:error_msg.find("C-") + 3] else "T"
        # 更精确：找 "C-M" 或 "C-T"
        m2 = re.search(r"C-([MT])(\d)-(\d{2})", error_msg)
        if m2:
            return f"C-{m2.group(1)}{m2.group(2)}-{m2.group(3)}"
    return None


def extract_series(error_msg):
    """从错误消息提取所属系列（M/T）

    示例：
    - "[M-4 C-M4-01 P0] ..." → "M"
    - "[T-1 P0] ..." → "T"
    - "[M-1 缺失] ..." → "M"
    - "frontmatter 缺失" → None

    Args:
        error_msg: str

    Returns:
        str | None: "M" | "T" | None
    """
    if not error_msg or not isinstance(error_msg, str):
        return None

    # 优先匹配 [M-X 或 [T-X 模式
    import re
    m = re.match(r"\[(M|T)-\d", error_msg)
    if m:
        return m.group(1)

    # 兜底：找 C-M / C-T 模式
    if re.search(r"C-M\d-", error_msg):
        return "M"
    if re.search(r"C-T\d-", error_msg):
        return "T"

    return None


# ─────────────────────────────────────────────────────────────────
# v3 JSON 格式构造
# ─────────────────────────────────────────────────────────────────

def normalize_results(results, skill_schemas=None):
    """规范化校验结果：确保每个 skill 都有全部 41 项 clause

    - 缺失的 clause 视为 N/A（对 v1.0.0 Skill 的 M/T 系列）或 PASS（无错误）
    - 返回新的 dict（不修改输入）

    Args:
        results: {skill_id: {clause_id: [errors]}}
        skill_schemas: {skill_id: schema_version}

    Returns:
        dict: 规范化后的 results
    """
    if skill_schemas is None:
        skill_schemas = {}

    normalized = {}
    for skill_id, clauses in results.items():
        schema = skill_schemas.get(skill_id, "yyc3-skill/v1")
        is_v1_1 = schema == "yyc3-skill/v1.1"

        normalized[skill_id] = {}
        for clause_id in V3_CLAUSES:
            # M/T 系列对 v1.0.0 Skill 不适用（标记为 N/A）
            if not is_v1_1 and clause_id in V3_EXTENSION_CLAUSES:
                normalized[skill_id][clause_id] = ["N/A"]
            else:
                normalized[skill_id][clause_id] = list(clauses.get(clause_id, []))

    return normalized


def is_na(errors):
    """判断 errors 是否为 N/A（不适用）"""
    return len(errors) == 1 and errors[0] == "N/A"


def count_severity(all_errors):
    """统计错误列表中的 P0/P1/P2 分布

    Args:
        all_errors: list[str]，所有 skill 的所有错误消息

    Returns:
        dict: {"P0": N, "P1": N, "P2": N}
    """
    counts = {"P0": 0, "P1": 0, "P2": 0}
    for err in all_errors:
        if not err or err == "N/A":
            continue
        level = classify_severity(err)
        counts[level] = counts.get(level, 0) + 1
    return counts


def build_v3_json(results, skill_schemas=None, audit_date=None):
    """构造 audit-result.json v3 格式

    依据：audit-skills-v3-spec-2026-08-21.md 第 5.1 节

    Args:
        results: {skill_id: {clause_id: [errors]}}
        skill_schemas: {skill_id: "yyc3-skill/v1" | "yyc3-skill/v1.1"}
        audit_date: str（ISO 格式），默认当前时间

    Returns:
        dict: v3 JSON summary
    """
    if skill_schemas is None:
        skill_schemas = {}

    if audit_date is None:
        audit_date = datetime.datetime.now().isoformat(timespec="seconds")

    # 规范化结果（补齐缺失 clause + 标记 N/A）
    norm_results = normalize_results(results, skill_schemas)

    # 统计 schema 版本分布
    schema_versions = {"yyc3-skill/v1": 0, "yyc3-skill/v1.1": 0}
    for skill_id, schema in skill_schemas.items():
        if schema in VALID_SKILL_SCHEMAS:
            schema_versions[schema] = schema_versions.get(schema, 0) + 1
        else:
            # 未知 schema 按路由逻辑归入 v1.0.0
            schema_versions["yyc3-skill/v1"] += 1

    skills_audited = len(results)

    # 计算总校验项数（N/A 也算作校验项，对齐 spec: 22 * 41 = 902）
    total_checks = skills_audited * len(V3_CLAUSES)

    # 计算通过/失败/N/A
    passed = 0
    failed = 0
    na_count = 0
    failing_skills = {}
    all_errors_flat = []

    for skill_id, clauses in norm_results.items():
        skill_failed = False
        for clause_id, errors in clauses.items():
            if is_na(errors):
                na_count += 1
                # N/A 视为通过（不阻断）
                passed += 1
            elif not errors:
                passed += 1
            else:
                failed += 1
                skill_failed = True
                all_errors_flat.extend(errors)

        if skill_failed:
            failing_skills[skill_id] = {
                c: e for c, e in clauses.items() if e and not is_na(e)
            }

    # 严重级别统计
    severity_counts = count_severity(all_errors_flat)

    summary = {
        "schema": V3_JSON_SCHEMA,
        "audit_date": audit_date,
        "skills_audited": skills_audited,
        "metadata_schema_versions": schema_versions,
        "clauses_per_skill": len(V3_CLAUSES),
        "clause_ids": list(V3_CLAUSES),
        "total_checks": total_checks,
        "passed": passed,
        "failed": failed,
        "na_count": na_count,
        "failing_skills": failing_skills,
        "all_pass": not failing_skills,
        "p0_issues": severity_counts["P0"],
        "p1_issues": severity_counts["P1"],
        "p2_issues": severity_counts["P2"],
        "changelog_v3": V3_CHANGELOG,
    }

    return summary


# ─────────────────────────────────────────────────────────────────
# v3 Markdown 台账构造
# ─────────────────────────────────────────────────────────────────

def _format_cell(errors):
    """格式化单元格内容

    Args:
        errors: list[str]

    Returns:
        str: "✅" | "❌" | "N/A" | "❌first_error"
    """
    if not errors:
        return "✅"
    if is_na(errors):
        return "N/A"
    # 取第一条错误的简短描述
    first = errors[0]
    # 截断过长消息
    if len(first) > 40:
        first = first[:37] + "..."
    return f"❌{first}"


def build_v3_markdown(results, skill_schemas=None, summary=None):
    """构造 compliance-ledger.md v3 格式

    依据：audit-skills-v3-spec-2026-08-21.md 第 5.2 节

    Args:
        results: {skill_id: {clause_id: [errors]}}
        skill_schemas: {skill_id: schema_version}
        summary: dict（build_v3_json 的输出），可选

    Returns:
        str: Markdown 内容
    """
    if skill_schemas is None:
        skill_schemas = {}

    if summary is None:
        summary = build_v3_json(results, skill_schemas)

    norm_results = normalize_results(results, skill_schemas)

    lines = [
        "# 合规校验台账（v3 显式分节 + M/T 扩展版，自动生成）",
        "",
        f"> 校验时间：{summary['audit_date']} · 校验器：audit_skills.py v3 · "
        f"技能数：{summary['skills_audited']} · 条款数：{summary['clauses_per_skill']}/技能",
        "",
        "## 一、总体统计",
        "",
        "| 指标 | 值 |",
        "| ---- | -- |",
        f"| 校验技能数 | {summary['skills_audited']} |",
        f"| 每技能校验项 | {summary['clauses_per_skill']} |",
        f"| 总校验项 | {summary['total_checks']} |",
        f"| 通过 | {summary['passed']} |",
        f"| 不通过 | {summary['failed']} |",
        f"| N/A（v1.0.0 Skill 不适用 M/T） | {summary['na_count']} |",
        f"| P0 问题 | {summary['p0_issues']} |",
        f"| P1 问题 | {summary['p1_issues']} |",
        f"| P2 问题 | {summary['p2_issues']} |",
        f"| schema 版本分布 | v1: {summary['metadata_schema_versions']['yyc3-skill/v1']} · "
        f"v1.1: {summary['metadata_schema_versions']['yyc3-skill/v1.1']} |",
        "",
        "## 二、技能校验结果",
        "",
        # 表头：skill.id | 11 v2 项 | 14 M 项 | 16 T 项 | 结论
        "| skill.id | " + " | ".join(V3_CLAUSES) + " | 结论 |",
        "|---|" + "---|" * (len(V3_CLAUSES) + 1),
    ]

    # 每行：skill_id + 41 个 clause + 结论
    for skill_id in sorted(norm_results.keys()):
        clauses = norm_results[skill_id]
        row = [skill_id]
        for clause_id in V3_CLAUSES:
            row.append(_format_cell(clauses.get(clause_id, [])))
        # 结论：任何非 N/A 的非空 errors 视为 FAIL
        has_fail = any(
            clauses.get(c, []) and not is_na(clauses.get(c, []))
            for c in V3_CLAUSES
        )
        row.append("FAIL" if has_fail else "PASS")
        lines.append("| " + " | ".join(row) + " |")

    # ─── M/T 条款专项统计 ───
    lines += [
        "",
        "## 三、M/T 条款专项统计",
        "",
    ]

    # 多模态条款（M 系列）
    lines += [
        "### 多模态条款（M 系列）",
        "",
        "| 条款 | 适用技能数 | 通过 | 不通过 | N/A |",
        "|------|-----------|------|--------|-----|",
    ]
    for clause_id in M_SERIES_CLAUSES:
        applicable = 0
        passed = 0
        failed = 0
        na = 0
        for skill_id, clauses in norm_results.items():
            schema = skill_schemas.get(skill_id, "yyc3-skill/v1")
            errors = clauses.get(clause_id, [])
            if schema != "yyc3-skill/v1.1":
                na += 1
            else:
                applicable += 1
                if not errors:
                    passed += 1
                else:
                    failed += 1
        lines.append(
            f"| {clause_id} | {applicable} | {passed} | {failed} | {na} |"
        )

    # 工具调用条款（T 系列）
    lines += [
        "",
        "### 工具调用条款（T 系列）",
        "",
        "| 条款 | 适用技能数 | 通过 | 不通过 | N/A |",
        "|------|-----------|------|--------|-----|",
    ]
    for clause_id in T_SERIES_CLAUSES:
        applicable = 0
        passed = 0
        failed = 0
        na = 0
        for skill_id, clauses in norm_results.items():
            schema = skill_schemas.get(skill_id, "yyc3-skill/v1")
            errors = clauses.get(clause_id, [])
            if schema != "yyc3-skill/v1.1":
                na += 1
            else:
                applicable += 1
                if not errors:
                    passed += 1
                else:
                    failed += 1
        lines.append(
            f"| {clause_id} | {applicable} | {passed} | {failed} | {na} |"
        )

    # ─── 不通过技能详情 ───
    if summary["failing_skills"]:
        lines += [
            "",
            "## 四、不通过技能详情",
            "",
        ]
        for skill_id, failed_clauses in summary["failing_skills"].items():
            lines.append(f"### {skill_id}")
            lines.append("")
            lines.append("| 条款 | 错误数 | 错误消息 | 严重级别 |")
            lines.append("|------|--------|---------|---------|")
            for clause_id, errors in failed_clauses.items():
                if not errors or is_na(errors):
                    continue
                for err in errors:
                    level = classify_severity(err)
                    # 截断过长消息用于表格展示
                    display_err = err if len(err) <= 80 else err[:77] + "..."
                    # 转义 Markdown 表格特殊字符
                    display_err = display_err.replace("|", "\\|").replace("\n", " ")
                    lines.append(f"| {clause_id} | 1 | {display_err} | {level} |")
            lines.append("")

    # ─── 统计行 ───
    lines += [
        "",
        f"**统计**：{summary['passed']}/{summary['total_checks']} 通过"
        f"（N/A {summary['na_count']}）；"
        f"不达标 {len(summary['failing_skills'])} 个；"
        f"P0 问题 {summary['p0_issues']} 个"
        + ("（无）" if not summary["failing_skills"] else ""),
        "",
    ]

    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────
# 便捷函数：写入文件
# ─────────────────────────────────────────────────────────────────

def write_v3_outputs(results, skill_schemas, output_dir, audit_date=None):
    """生成 v3 格式输出文件并写入磁盘

    Args:
        results: {skill_id: {clause_id: [errors]}}
        skill_schemas: {skill_id: schema_version}
        output_dir: str，输出目录路径
        audit_date: str（可选）

    Returns:
        dict: {
            "json_path": str,
            "markdown_path": str,
            "summary": dict,
        }
    """
    import os
    import json

    summary = build_v3_json(results, skill_schemas, audit_date)
    markdown = build_v3_markdown(results, skill_schemas, summary)

    json_path = os.path.join(output_dir, "audit-result.json")
    md_path = os.path.join(output_dir, "compliance-ledger.md")

    os.makedirs(output_dir, exist_ok=True)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(markdown)

    return {
        "json_path": json_path,
        "markdown_path": md_path,
        "summary": summary,
    }


if __name__ == "__main__":
    # 自测：构造一个最小化的测试场景
    import json

    # 模拟 2 个 v1.0.0 Skill + 1 个 v1.1.0 Skill
    test_results = {
        "S-00-001": {c: [] for c in V2_CLAUSES},  # 全通过
        "S-01-001": {c: [] for c in V2_CLAUSES},  # 全通过
        "S-08-001": {
            **{c: [] for c in V2_CLAUSES},
            # v1.1.0 Skill：M/T 系列错误示例
            "C-M4-01": ["[M-4 C-M4-01 P0] modalities 含非 text 模态，但未声明扫描"],
            "C-T4-02": ["[T-4 C-T4-02 P0] idempotent=false 但未明确禁止重试"],
        },
    }
    test_schemas = {
        "S-00-001": "yyc3-skill/v1",
        "S-01-001": "yyc3-skill/v1",
        "S-08-001": "yyc3-skill/v1.1",
    }

    summary = build_v3_json(test_results, test_schemas, "2026-08-21T12:00:00")
    print("=== v3 JSON 摘要 ===")
    print(json.dumps(summary, ensure_ascii=False, indent=2))

    print("\n=== v3 Markdown 台账（前 30 行）===")
    md = build_v3_markdown(test_results, test_schemas, summary)
    print("\n".join(md.split("\n")[:30]))

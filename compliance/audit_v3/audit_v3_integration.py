"""校验器 v3 - 集成校验器（全链路串联）

依据：compliance/audit-skills-v3-spec-2026-08-21.md 第 6 节
作者：外部工程师
版本：v1.0.0
创建：2026-08-21

职责：
- 串联 section_v3 + validate_metadata_v3 + validate_m_series + validate_t_series + format_v3
- 对 22 件 v1.0.0 Skill 执行全量校验
- 与 v2 audit_skills.py 结果对比，验证零回归
- 生成 v3 格式输出（audit-result.json + compliance-ledger.md）

集成策略：
- v2 既有 11 项校验：复用 audit_skills.py 的 audit_one() 逻辑
  * 改用 section_v3() 替代 v2 section()（锚点优先 + 标题兜底）
- v3 新增 30 项校验（M/T 系列）：
  * v1.0.0 Skill：标记 N/A（不触发）
  * v1.1.0 Skill：触发完整 M/T 校验

输出：
- audit-result.json（yyc3-audit/v3 schema）
- compliance-ledger.md（v3 台账，含 M/T 专项统计）
- v2-v3-comparison.json（对比报告，可选）
"""
import os
import re
import sys
import json
import datetime

# 路径配置
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKILLS_DIR = os.path.join(BASE_DIR, "skills")
COMPLIANCE_DIR = os.path.join(BASE_DIR, "compliance")
WALKTHROUGH_DIR = os.path.join(BASE_DIR, "walkthrough")

# 注入 v3 模块路径
AUDIT_V3_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AUDIT_V3_DIR)
sys.path.insert(0, WALKTHROUGH_DIR)

# 导入 v3 模块
from section_v3 import section_v3, STANDARD_ANCHORS
from validate_metadata_v3 import validate_metadata_v3, detect_schema_version
from validate_m_series import validate_m_series
from validate_t_series import validate_t_series
from format_v3 import (
    build_v3_json, build_v3_markdown, write_v3_outputs,
    V3_CLAUSES, V2_CLAUSES, M_SERIES_CLAUSES, T_SERIES_CLAUSES,
    V3_EXTENSION_CLAUSES,
)

# 导入 v2 模块（用于对比）
sys.path.insert(0, COMPLIANCE_DIR)
import validate_metadata as vm_v2

# v2 风格关键词（与 audit_skills.py 对齐）
STYLE_KEYS = {
    "元启·天枢": ["方案", "依据"],
    "言启·千行": ["复述", "置信"],
    "格物·宗师": ["三元组", "checklist"],
    "智云·守护": ["红线", "分级"],
    "千里·伯乐": ["理由链", "画像"],
    "语枢·万物": ["结论", "来源"],
    "预见·先知": ["基线", "置信区间"],
    "创想·灵韵": ["落地", "审美"],
    "全族共享": [],
}


# ─────────────────────────────────────────────────────────────────
# Frontmatter 解析（复用 v2 逻辑，保持一致性）
# ─────────────────────────────────────────────────────────────────

def parse_frontmatter(text):
    """解析 YAML frontmatter（与 v2 audit_skills.py 对齐 + v1.1.0 多行数组扩展）

    v2 逻辑保留：单行标量 + skill.tags 单层列表
    v1.1.0 扩展：skill.tools / skill.modalities / skill.resource_budget / skill.concurrency
    支持多行 JSON 数组（以 [ 开头，以 ] 结尾）
    """
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not m:
        return None

    fm_text = m.group(1)
    d, in_tags = {}, False

    # 预处理：将多行 JSON 数组/对象合并为单行
    # 策略：识别 key: [ 或 key: { 开头，收集到匹配的 ] 或 }
    merged_lines = []
    i = 0
    raw_lines = fm_text.split("\n")
    while i < len(raw_lines):
        line = raw_lines[i]
        stripped = line.strip()

        # 检测多行 JSON 开始（key: [ 或 key: {）
        # 但要排除 skill.tags: [] 单行情况（已由 v2 逻辑处理）
        if ":" in line and not line.startswith((" ", "\t")):
            k, _, v = line.partition(":")
            k, v = k.strip(), v.strip()

            # 多行 JSON 数组/对象检测
            if k in ("skill.tools", "skill.modalities", "skill.resource_budget", "skill.concurrency"):
                if v.startswith("[") and not v.endswith("]"):
                    # 多行数组：收集到匹配 ]
                    full_val = v
                    bracket_depth = v.count("[") - v.count("]")
                    i += 1
                    while i < len(raw_lines) and bracket_depth > 0:
                        next_line = raw_lines[i]
                        full_val += " " + next_line.strip()
                        bracket_depth += next_line.count("[") - next_line.count("]")
                        i += 1
                    merged_lines.append(f"{k}: {full_val}")
                    continue
                elif v.startswith("{") and not v.endswith("}"):
                    # 多行对象：收集到匹配 }
                    full_val = v
                    brace_depth = v.count("{") - v.count("}")
                    i += 1
                    while i < len(raw_lines) and brace_depth > 0:
                        next_line = raw_lines[i]
                        full_val += " " + next_line.strip()
                        brace_depth += next_line.count("{") - next_line.count("}")
                        i += 1
                    merged_lines.append(f"{k}: {full_val}")
                    continue

        merged_lines.append(line)
        i += 1

    # 使用合并后的行执行 v2 解析逻辑
    for line in merged_lines:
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
            d[k] = [str(x).strip() for x in json.loads(v)]
        elif k == "skill.tags" and not v:
            d[k] = []
            in_tags = True
        elif k in ("skill.tools", "skill.modalities"):
            # v1.1.0 数组字段：尝试 JSON 解析
            try:
                d[k] = json.loads(v) if v else []
            except (json.JSONDecodeError, ValueError):
                d[k] = v  # 保留原始字符串，后续校验会报错
        elif k in ("skill.resource_budget", "skill.concurrency"):
            # v1.1.0 对象字段：尝试 JSON 解析
            try:
                d[k] = json.loads(v) if v else None
            except (json.JSONDecodeError, ValueError):
                d[k] = v  # 保留原始字符串
        else:
            d[k] = v.split(" #")[0].strip().strip('"').strip("'") if k != "skill.schema" else v.strip().strip('"').strip("'")
    return d


# ─────────────────────────────────────────────────────────────────
# v3 单 Skill 校验（41 项）
# ─────────────────────────────────────────────────────────────────

def audit_one_v3(path):
    """v3 单 Skill 校验：41 项条款

    策略：
    - v2 既有 11 项：复用 audit_skills.py 逻辑，但改用 section_v3() 解析
    - v3 新增 M/T 30 项：
      * v1.0.0 Skill：返回空列表（后续 normalize 标记 N/A）
      * v1.1.0 Skill：调用 validate_m_series + validate_t_series

    Args:
        path: str，SKILL.md 文件路径

    Returns:
        tuple: (results_dict, schema_version)
            - results_dict: {clause_id: [errors]}
            - schema_version: "yyc3-skill/v1" | "yyc3-skill/v1.1"
    """
    with open(path, encoding="utf-8") as f:
        text = f.read()

    fm = parse_frontmatter(text) or {}
    schema = detect_schema_version(fm)

    r = {}

    # ─── v2 既有 11 项校验（保留 v2 逻辑，改用 section_v3）───
    # C3.1: 元数据校验（v3 路由）
    v3_meta_result = validate_metadata_v3(fm)
    # v3 元数据校验返回 dict，v2 返回 list
    # 对于 v1.0.0 Skill：v3 的 v1_0_errors 应与 v2 vm.validate() 一致
    # 对于 v1.1.0 Skill：v1_0_errors + v1_1_errors 合并
    r["C3.1"] = v3_meta_result["all_errors"]

    # C3.2: 四模块存在（v2 全文搜索）
    r["C3.2"] = [n for n in ["输入定义", "处理逻辑", "输出规范", "异常处理"] if n not in text]

    # C3.2.2: 安全校验（v2 全文搜索）
    r["C3.2.2"] = [] if "安全校验" in text else ["处理逻辑缺少首节点安全校验"]

    # C3.2.3: 输出信封五字段（v2 全文搜索）
    r["C3.2.3"] = [k for k in ["status", "confidence", "duration_ms", "deliverable", "metadata"] if f'"{k}"' not in text]

    # C3.2.4: 异常分类（v3 改用 section_v3 解析）
    exc_v3 = section_v3(text, "exception-handling") or ""
    # section_v3 返回的文本可能不含标题行，v2 section() 含标题行
    # 为确保零回归，同时尝试 v2 的 section() 逻辑
    exc_v2 = _v2_section(text, "模块四：异常处理") or ""
    exc = exc_v3 or exc_v2
    r["C3.2.4"] = [s for s in ["输入非法", "执行超时", "置信度不足"] if s not in exc]

    # C3.3: 命名正则（v2 逻辑）
    name = fm.get("skill.name", "")
    ok = bool(re.fullmatch(r"(基础|决策|路由|质量|安全|匹配|分析|预测|创意)·[\w\u4e00-\u9fff \-，,]+\.Skill", name))
    r["C3.3"] = [] if ok else [f"命名不符「领域简称·能力描述.Skill」: {name}"]

    # C3.4a: 使用示例（v3 改用 section_v3）
    ex_v3 = section_v3(text, "usage-examples") or ""
    ex_v2 = _v2_section(text, "使用示例") or ""
    ex = ex_v3 or ex_v2
    r["C3.4a"] = [] if ("使用示例" in text and ("输入" in ex or "期望输出" in ex or "```" in ex)) else (["缺「使用示例」章节"] if not ex else ["使用示例缺输入/期望输出"])

    # C3.4b: 边界与限制（v3 改用 section_v3）
    bd_v3 = section_v3(text, "boundaries-limitations") or ""
    bd_v2 = _v2_section(text, "边界与限制") or ""
    bd = bd_v3 or bd_v2
    n_bound = len([l for l in bd.split("\n") if l.strip().startswith("-")])
    r["C3.4b"] = [] if n_bound >= 3 else [f"边界与限制仅 {n_bound} 条（需≥3）" if bd else "缺「边界与限制」章节"]

    # C3.4c: 维护说明（v3 改用 section_v3）
    mt_v3 = section_v3(text, "maintenance-notes") or section_v3(text, "maintenance") or ""
    mt_v2 = _v2_section(text, "维护说明") or ""
    mt = mt_v3 or mt_v2
    r["C3.4c"] = [] if ("维护" in text and ("责任人" in mt or "迭代" in mt or "天枢" in mt)) else (["缺「维护说明」章节"] if not mt else ["维护说明缺责任人/迭代入口"])

    # C4.5: 门禁阈值（v2 逻辑）
    r["C4.5"] = [] if ("95%" in text or "99%" in text or "90%" in text) else ["未声明量化门禁阈值"]

    # C6: 风格关键词（v2 逻辑）
    owner = fm.get("owner.agent", "")
    body = text.split("---", 2)[-1] if text.count("---") >= 2 else text
    r["C6"] = [f"缺风格关键词「{k}」" for k in STYLE_KEYS.get(owner, []) if k not in body]

    # ─── v3 新增 M/T 30 项校验 ───
    if schema == "yyc3-skill/v1.1":
        # v1.1.0 Skill：触发 M/T 校验
        body_text = text.split("---", 2)[-1] if text.count("---") >= 2 else text
        m_errors = validate_m_series(body_text, fm)
        t_errors = validate_t_series(body_text, fm)

        # 将 M/T 错误归类到对应 clause_id
        from format_v3 import extract_clause_id, extract_series

        # M 系列：初始化全部为空
        for clause_id in M_SERIES_CLAUSES:
            r[clause_id] = []

        # T 系列：初始化全部为空
        for clause_id in T_SERIES_CLAUSES:
            r[clause_id] = []

        # 归类 M 错误
        for err in m_errors:
            series = extract_series(err)
            clause_id = extract_clause_id(err)
            if clause_id and clause_id in r:
                r[clause_id].append(err)
            elif series == "M":
                # 无具体 clause_id 的 M 错误，归类到对应 M-X 系列首项
                # 例如 [M-1 缺失] → C-M1-01
                m_match = re.match(r"\[M-(\d)", err)
                if m_match:
                    series_num = m_match.group(1)
                    fallback_clause = f"C-M{series_num}-01"
                    if fallback_clause in r:
                        r[fallback_clause].append(err)
                    else:
                        r["C-M1-01"].append(err)  # 兜底
                else:
                    r["C-M1-01"].append(err)  # 兜底

        # 归类 T 错误
        for err in t_errors:
            series = extract_series(err)
            clause_id = extract_clause_id(err)
            if clause_id and clause_id in r:
                r[clause_id].append(err)
            elif series == "T":
                t_match = re.match(r"\[T-(\d)", err)
                if t_match:
                    series_num = t_match.group(1)
                    fallback_clause = f"C-T{series_num}-01"
                    if fallback_clause in r:
                        r[fallback_clause].append(err)
                    else:
                        r["C-T1-01"].append(err)
                else:
                    r["C-T1-01"].append(err)
    else:
        # v1.0.0 Skill：M/T 不触发（返回空列表，后续 normalize 标记 N/A）
        for clause_id in V3_EXTENSION_CLAUSES:
            r[clause_id] = []

    return r, schema


def _v2_section(text, title):
    """v2 section() 函数的精确复制（用于对比/兜底）

    与 audit_skills.py 的 section() 完全一致。
    """
    m = re.search(rf"^##+ {re.escape(title)}[^\n]*$", text, re.M)
    if not m:
        return None
    nxt = re.search(r"^##+ ", text[m.end():], re.M)
    return m.group(0) + text[m.end():m.end() + (nxt.start() if nxt else len(text))]


# ─────────────────────────────────────────────────────────────────
# 全量校验 + v2 对比
# ─────────────────────────────────────────────────────────────────

def audit_all_v3(skills_dir=None):
    """对所有 Skill 执行 v3 全量校验

    Args:
        skills_dir: str，技能目录（默认 SKILLS_DIR）

    Returns:
        dict: {
            "results": {skill_id: {clause_id: [errors]}},
            "schemas": {skill_id: schema_version},
        }
    """
    if skills_dir is None:
        skills_dir = SKILLS_DIR

    results = {}
    schemas = {}

    for d in sorted(os.listdir(skills_dir)):
        skill_path = os.path.join(skills_dir, d, "SKILL.md")
        if os.path.isfile(skill_path):
            skill_results, schema = audit_one_v3(skill_path)
            results[d] = skill_results
            schemas[d] = schema

    return {"results": results, "schemas": schemas}


def compare_v2_v3(skills_dir=None):
    """v2 与 v3 结果对比

    对比范围：v2 既有 11 项校验（V2_CLAUSES）
    对比标准：v3 的 v1.0.0 校验结果应与 v2 100% 一致

    Args:
        skills_dir: str

    Returns:
        dict: {
            "v2_results": {skill_id: {clause_id: [errors]}},
            "v3_results": {skill_id: {clause_id: [errors]}},
            "differences": [{skill_id, clause_id, v2_errors, v3_errors}],
            "v2_pass_count": int,
            "v3_pass_count": int,
            "consistent": bool,
        }
    """
    if skills_dir is None:
        skills_dir = SKILLS_DIR

    # 运行 v2 校验
    sys.path.insert(0, COMPLIANCE_DIR)
    # 重新导入以确保使用最新 audit_skills 模块
    import importlib
    import audit_skills
    importlib.reload(audit_skills)

    v2_results = {}
    v3_schemas = {}
    for d in sorted(os.listdir(skills_dir)):
        p = os.path.join(skills_dir, d, "SKILL.md")
        if os.path.isfile(p):
            # 检查 schema 版本：v1.1.0 Skill 不参与 v2-v3 对比（v2 不支持 v1.1）
            text = open(p, encoding="utf-8").read()
            schema_match = re.search(r'skill\.schema:\s*"?([^"\s]+)"?', text[:500])
            schema = schema_match.group(1) if schema_match else "yyc3-skill/v1"
            v3_schemas[d] = schema
            if schema == "yyc3-skill/v1.1":
                continue  # v1.1.0 Skill 跳过 v2 校验
            v2_results[d] = audit_skills.audit_one(p)

    # 运行 v3 校验
    v3_data = audit_all_v3(skills_dir)
    v3_results = v3_data["results"]

    # 对比 v2 既有 11 项
    differences = []
    v2_pass_count = 0
    v3_pass_count = 0

    for skill_id in sorted(v2_results.keys()):
        v2_clauses = v2_results[skill_id]
        v3_clauses = v3_results.get(skill_id, {})

        for clause_id in V2_CLAUSES:
            v2_errs = v2_clauses.get(clause_id, [])
            v3_errs = v3_clauses.get(clause_id, [])

            # 标准化比较：空列表视为通过
            v2_pass = len(v2_errs) == 0
            v3_pass = len(v3_errs) == 0

            if v2_pass:
                v2_pass_count += 1
            if v3_pass:
                v3_pass_count += 1

            # 对比错误内容（可能有顺序差异）
            if v2_pass != v3_pass or set(v2_errs) != set(v3_errs):
                differences.append({
                    "skill_id": skill_id,
                    "clause_id": clause_id,
                    "v2_errors": v2_errs,
                    "v3_errors": v3_errs,
                })

    return {
        "v2_results": v2_results,
        "v3_results": v3_results,
        "differences": differences,
        "v2_pass_count": v2_pass_count,
        "v3_pass_count": v3_pass_count,
        "total_comparisons": len(v2_results) * len(V2_CLAUSES),
        "consistent": len(differences) == 0,
    }


def generate_v3_outputs(output_dir=None, audit_date=None):
    """生成 v3 格式输出文件

    Args:
        output_dir: str，输出目录（默认 compliance/）
        audit_date: str

    Returns:
        dict: {json_path, markdown_path, summary, comparison}
    """
    if output_dir is None:
        output_dir = COMPLIANCE_DIR
    if audit_date is None:
        audit_date = datetime.datetime.now().isoformat(timespec="seconds")

    # 运行 v3 全量校验
    v3_data = audit_all_v3()
    results = v3_data["results"]
    schemas = v3_data["schemas"]

    # 生成 v3 输出
    output = write_v3_outputs(results, schemas, output_dir, audit_date)

    # 运行 v2-v3 对比
    comparison = compare_v2_v3()
    comparison_path = os.path.join(output_dir, "v2-v3-comparison.json")
    with open(comparison_path, "w", encoding="utf-8") as f:
        json.dump({
            "total_comparisons": comparison["total_comparisons"],
            "v2_pass_count": comparison["v2_pass_count"],
            "v3_pass_count": comparison["v3_pass_count"],
            "differences_count": len(comparison["differences"]),
            "consistent": comparison["consistent"],
            "differences": comparison["differences"][:20],  # 只存前 20 条差异
        }, f, ensure_ascii=False, indent=2)

    output["comparison"] = comparison_path
    output["comparison_result"] = {
        "total_comparisons": comparison["total_comparisons"],
        "v2_pass_count": comparison["v2_pass_count"],
        "v3_pass_count": comparison["v3_pass_count"],
        "differences_count": len(comparison["differences"]),
        "consistent": comparison["consistent"],
    }

    return output


# ─────────────────────────────────────────────────────────────────
# 主入口
# ─────────────────────────────────────────────────────────────────

def main():
    """主入口：运行 v3 全量校验 + v2 对比 + 输出文件"""
    print("=" * 60)
    print("校验器 v3 集成校验")
    print("=" * 60)

    # 1. 运行 v3 全量校验
    print("\n[1/3] 运行 v3 全量校验...")
    v3_data = audit_all_v3()
    results = v3_data["results"]
    schemas = v3_data["schemas"]

    print(f"  校验技能数: {len(results)}")
    print(f"  schema 分布: v1={sum(1 for s in schemas.values() if s == 'yyc3-skill/v1')}, "
          f"v1.1={sum(1 for s in schemas.values() if s == 'yyc3-skill/v1.1')}")

    # 2. 生成 v3 输出
    print("\n[2/3] 生成 v3 输出文件...")
    output = generate_v3_outputs()
    print(f"  JSON: {output['json_path']}")
    print(f"  Markdown: {output['markdown_path']}")
    print(f"  对比报告: {output['comparison']}")

    # 3. v2-v3 对比结果
    print("\n[3/3] v2-v3 对比结果:")
    comp = output["comparison_result"]
    print(f"  总对比项: {comp['total_comparisons']}")
    print(f"  v2 通过: {comp['v2_pass_count']}")
    print(f"  v3 通过: {comp['v3_pass_count']}")
    print(f"  差异数: {comp['differences_count']}")
    print(f"  一致性: {'✅ 100% 一致' if comp['consistent'] else '❌ 存在差异'}")

    if not comp["consistent"]:
        print("\n  ⚠️ 差异详情见 v2-v3-comparison.json")

    # 4. v3 摘要
    summary = output["summary"]
    print("\n" + "=" * 60)
    print("v3 校验摘要")
    print("=" * 60)
    print(f"  schema: {summary['schema']}")
    print(f"  skills_audited: {summary['skills_audited']}")
    print(f"  clauses_per_skill: {summary['clauses_per_skill']}")
    print(f"  total_checks: {summary['total_checks']}")
    print(f"  passed: {summary['passed']}")
    print(f"  failed: {summary['failed']}")
    print(f"  na_count: {summary['na_count']}")
    print(f"  p0_issues: {summary['p0_issues']}")
    print(f"  p1_issues: {summary['p1_issues']}")
    print(f"  p2_issues: {summary['p2_issues']}")
    print(f"  all_pass: {summary['all_pass']}")

    return 0 if summary["all_pass"] and comp["consistent"] else 1


if __name__ == "__main__":
    sys.exit(main())

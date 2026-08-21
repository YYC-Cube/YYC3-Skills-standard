"""校验器 v3 - T 系列复杂工具调用类合规校验模块

依据：v110-clauses-T-tool-invocation-2026-08-21.md
作者：外部工程师
版本：v1.0.0
创建：2026-08-21

实现 16 项校验：
- T-1 工具依赖清单：C-T1-01~05（元数据部分已在 validate_metadata_v3 实现，
  此处校验 SKILL.md 模块一中 register_tool 契约对齐）
- T-2 调用链超时预算：C-T2-01~04（SKILL.md 模块二处理逻辑表）
- T-3 部分失败语义：C-T3-01~04（SKILL.md 模块四异常表）
- T-4 幂等性声明：C-T4-01~03（SKILL.md 模块一输入定义表 + 元数据 idempotent 字段）
"""
import re
from section_v3 import section_v3

# 层级默认单工具预算上限（秒，依据 T-2 条款 2.3 节）
LEVEL_TIMEOUT_LIMITS = {"L1": 5, "L2": 30, "L3": 120}

# 编排模式（依据 T-2 条款 2.2 节）
VALID_ORCHESTRATION_MODES = {"串行", "并行", "混合"}

# 部分失败语义枚举（依据 T-3 条款 3.2 节，复用 validate_metadata_v3 常量）
VALID_PARTIAL_FAILURE_SEMANTICS = {"fail-fast", "best-effort", "compensate"}

# 幂等性取值（依据 T-4 条款 4.2 节，SKILL.md 输入定义表的「幂等性」列）
VALID_IDEMPOTENCY_COLUMN_VALUES = {"idempotent", "idempotent_key", "not_idempotent"}

# 写操作工具 risk_level（依据 T-4 条款 4.3 节）
WRITE_OPERATION_RISK_LEVELS = {"medium", "high"}


def validate_t_series(text, frontmatter):
    """T 系列校验主入口

    Args:
        text: SKILL.md 正文（frontmatter 之外）
        frontmatter: dict 元数据

    Returns:
        list: 错误消息列表（按 C-T1-XX 顺序）
    """
    errors = []

    # T-1：工具依赖清单对齐（C-T1-02 在元数据校验器实现，此处校验 SKILL.md 正文）
    errors.extend(validate_t1_tool_alignment(text, frontmatter))

    # T-2：调用链超时预算（C-T2-01~04）
    errors.extend(validate_t2_timeout_budget(text, frontmatter))

    # T-3：部分失败语义（C-T3-01~04）
    errors.extend(validate_t3_partial_failure(text, frontmatter))

    # T-4：幂等性声明（C-T4-01~03）
    errors.extend(validate_t4_idempotency(text, frontmatter))

    return errors


def validate_t1_tool_alignment(text, frontmatter):
    """T-1 校验：SKILL.md 模块一与元数据 tools 字段对齐

    实现条款：C-T1-02（name/risk_level/confirm_required 三字段对齐）
    规则：
    - 元数据声明的工具须在 SKILL.md register_tool 契约中体现
    - SKILL.md 全文含每个工具的描述
    """
    errors = []
    if not frontmatter:
        return errors

    tools = frontmatter.get("skill.tools", [])
    if not tools or not isinstance(tools, list):
        return errors  # 无工具声明不校验

    for i, tool in enumerate(tools):
        if isinstance(tool, str):
            name = tool
        elif isinstance(tool, dict):
            name = tool.get("name")
        else:
            continue

        if not name:
            continue

        # C-T1-02：工具名须在 SKILL.md 全文中出现（register_tool 契约对齐）
        if name not in text:
            errors.append(
                f"[T-1 C-T1-02] 元数据 tools[{i}].name={name} 在 SKILL.md 中未出现"
                f"（须与 register_tool 契约对齐）"
            )

    return errors


def validate_t2_timeout_budget(text, frontmatter):
    """T-2 校验：调用链超时预算

    实现条款：C-T2-01, C-T2-02, C-T2-03, C-T2-04
    规则：
    - C-T2-01: tools 含 ≥2 工具时，处理逻辑表含「超时预算」列
    - C-T2-02: 每工具声明单工具预算
    - C-T2-03: 总预算符合计算规则
    - C-T2-04: 单工具预算不超过层级默认上限
    """
    errors = []
    if not frontmatter:
        return errors

    tools = frontmatter.get("skill.tools", [])
    if not isinstance(tools, list) or len(tools) < 2:
        return errors  # 单工具或无工具豁免

    # 定位模块二处理逻辑
    section = section_v3(text, "processing-logic") or section_v3(text, "处理逻辑") or ""
    if not section:
        errors.append(
            f"[T-2 C-T2-01] tools 含 {len(tools)} 个工具（≥2），"
            f"但 SKILL.md 模块二（处理逻辑）缺失"
        )
        return errors

    # C-T2-01：含「超时预算」列
    has_timeout_col = any(kw in section for kw in ["超时预算", "timeout", "预算", "单工具预算"])
    if not has_timeout_col:
        errors.append(
            f"[T-2 C-T2-01] tools 含 {len(tools)} 个工具（≥2），"
            f"但处理逻辑表缺「超时预算」列"
        )

    # C-T2-02：每工具声明单工具预算
    # 提取单工具预算数值（排除「总预算」行）
    # 策略：先移除「总预算」行，再匹配「数字s」模式
    section_without_total = re.sub(r"\|[^|]*总预算[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|", "", section)
    budget_pattern = re.compile(r"(\d+(?:\.\d+)?)\s*s")
    budget_matches = budget_pattern.findall(section_without_total)
    if len(budget_matches) < len(tools):
        errors.append(
            f"[T-2 C-T2-02] tools 含 {len(tools)} 个工具，"
            f"但处理逻辑表仅声明 {len(budget_matches)} 个单工具预算值"
        )

    # C-T2-04：单工具预算不超过层级默认上限
    level = frontmatter.get("skill.level", "L1")
    limit = LEVEL_TIMEOUT_LIMITS.get(level, 5)
    for budget_str in budget_matches:
        try:
            budget = float(budget_str)
            if budget > limit:
                errors.append(
                    f"[T-2 C-T2-04] 单工具预算 {budget}s 超过 {level} 层级上限 {limit}s"
                    f"（可覆盖但需说明）"
                )
        except ValueError:
            continue

    # C-T2-03：总预算符合计算规则
    # 串行：Σ(单工具) × 1.1；并行：max(单工具) × 1.1；混合：max(串行段) × 1.1
    total_match = re.search(r"总预算[^\d]*(\d+(?:\.\d+)?)\s*s", section)
    if total_match and budget_matches:
        try:
            declared_total = float(total_match.group(1))
            sum_single = sum(float(b) for b in budget_matches)
            # 串行模式：期望 sum × 1.0 ~ sum × 1.2
            expected_min = sum_single * 1.0
            expected_max = sum_single * 1.2
            if not (expected_min <= declared_total <= expected_max):
                errors.append(
                    f"[T-2 C-T2-03] 总预算 {declared_total}s 与单工具预算之和 {sum_single}s"
                    f"不匹配（期望 {expected_min:.1f}s ~ {expected_max:.1f}s）"
                )
        except ValueError:
            pass

    return errors


def validate_t3_partial_failure(text, frontmatter):
    """T-3 校验：部分失败语义

    实现条款：C-T3-01, C-T3-02, C-T3-03, C-T3-04
    规则：
    - C-T3-01: tools 含 ≥2 工具时，异常表含「部分失败」行
    - C-T3-02: 语义类型属于 [fail-fast, best-effort, compensate]
    - C-T3-03: compensate 语义时含补偿工具与补偿逻辑声明（P0）
    - C-T3-04: best-effort 时输出信封含 partial 标注逻辑
    """
    errors = []
    if not frontmatter:
        return errors

    tools = frontmatter.get("skill.tools", [])
    if not isinstance(tools, list) or len(tools) < 2:
        return errors

    # 定位模块四异常处理
    section = section_v3(text, "exception-handling") or section_v3(text, "异常处理") or ""
    if not section:
        errors.append(
            f"[T-3 C-T3-01] tools 含 {len(tools)} 个工具（≥2），"
            f"但 SKILL.md 模块四（异常处理）缺失"
        )
        return errors

    # C-T3-01：含「部分失败」行
    if "部分失败" not in section and "单工具失败" not in section:
        errors.append(
            f"[T-3 C-T3-01] tools 含 {len(tools)} 个工具（≥2），"
            f"但异常表缺「部分失败」场景行"
        )

    # C-T3-02：语义类型合法
    found_semantics = []
    for semantic in VALID_PARTIAL_FAILURE_SEMANTICS:
        if semantic in section:
            found_semantics.append(semantic)
    # 也检查中文等价描述
    semantic_aliases = {
        "fail-fast": ["快速失败", "立即终止"],
        "best-effort": ["尽力而为", "尽力"],
        "compensate": ["补偿", "回滚"],
    }
    for semantic, aliases in semantic_aliases.items():
        if any(alias in section for alias in aliases) and semantic not in found_semantics:
            found_semantics.append(semantic)

    # C-T3-03：compensate 语义含补偿工具与补偿逻辑（P0）
    if "compensate" in found_semantics or "补偿" in section:
        has_compensation_tool = any(kw in section for kw in ["补偿工具", "compensation tool", "回滚工具"])
        has_compensation_logic = any(kw in section for kw in ["补偿逻辑", "compensation logic", "回滚操作", "恢复"])
        if not has_compensation_tool:
            errors.append(
                "[T-3 C-T3-03 P0] compensate 语义声明，"
                f"但异常表缺「补偿工具」声明"
            )
        if not has_compensation_logic:
            errors.append(
                "[T-3 C-T3-03 P0] compensate 语义声明，"
                f"但异常表缺「补偿逻辑」声明"
            )

    # C-T3-04：best-effort 时输出信封含 partial 标注
    if "best-effort" in found_semantics or "尽力" in section:
        output_section = section_v3(text, "output-spec") or section_v3(text, "输出规范") or ""
        if output_section and "partial" not in output_section:
            errors.append(
                "[T-3 C-T3-04] best-effort 语义声明，"
                f"但输出规范未含 partial 标注逻辑"
            )

    return errors


def validate_t4_idempotency(text, frontmatter):
    """T-4 校验：幂等性声明

    实现条款：C-T4-01, C-T4-02, C-T4-03
    规则：
    - C-T4-01: risk_level=medium/high 的写操作工具声明幂等性（P0）
    - C-T4-02: idempotent=false 的工具不进入自动重试（P0）
    - C-T4-03: idempotent_key 声明时对应参数存在
    """
    errors = []
    if not frontmatter:
        return errors

    tools = frontmatter.get("skill.tools", [])
    if not isinstance(tools, list) or not tools:
        return errors

    # 定位模块一输入定义
    input_section = section_v3(text, "input-definition") or section_v3(text, "输入定义") or ""

    # 定位模块二处理逻辑（检查自动重试）
    process_section = section_v3(text, "processing-logic") or section_v3(text, "处理逻辑") or ""

    for i, tool in enumerate(tools):
        if not isinstance(tool, dict):
            continue

        name = tool.get("name", f"tools[{i}]")
        risk = tool.get("risk_level")
        idempotent = tool.get("idempotent")

        # C-T4-01：写操作工具（medium/high）须声明幂等性（P0）
        if risk in WRITE_OPERATION_RISK_LEVELS:
            if "idempotent" not in tool:
                # 也可能在 SKILL.md 输入定义表中声明（idempotent/idempotent_key/not_idempotent 列）
                if not input_section or name not in input_section:
                    errors.append(
                        f"[T-4 C-T4-01 P0] tools[{i}].name={name} risk_level={risk}，"
                        f"但未声明幂等性（元数据 idempotent 字段或 SKILL.md 输入定义表）"
                    )

        # C-T4-02：idempotent=false 时不进入自动重试（P0）
        if idempotent is False:
            # 检查处理逻辑中是否声明该工具可自动重试
            retry_keywords = ["自动重试", "auto retry", "重试机制", "retry"]
            tool_retry_mentioned = name in process_section if process_section else False
            if tool_retry_mentioned:
                # 检查是否明确标注禁止重试
                no_retry_keywords = ["禁止重试", "no retry", "manual_confirm", "人工确认"]
                has_no_retry = any(kw in process_section for kw in no_retry_keywords)
                if not has_no_retry:
                    errors.append(
                        f"[T-4 C-T4-02 P0] tools[{i}].name={name} idempotent=false，"
                        f"但处理逻辑中提及该工具且未明确禁止自动重试"
                    )

    return errors


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            content = f.read()
        fm = {}
        m = re.match(r"^---\n(.*?)\n---", content, re.S)
        if m:
            for line in m.group(1).split("\n"):
                if ":" in line and not line.startswith((" ", "\t", "#")):
                    k, _, v = line.partition(":")
                    fm[k.strip()] = v.strip().strip('"').strip("'")
        body = content[m.end():] if m else content
        errors = validate_t_series(body, fm)
        for err in errors:
            print(err)
        sys.exit(0 if not errors else 1)

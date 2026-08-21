"""校验器 v3 - 元数据 v1.1 校验模块

依据：compliance/audit-skills-v3-spec-2026-08-21.md 第 3.2 节
作者：外部工程师
版本：v1.0.0
创建：2026-08-21

功能：
1. validate_metadata_v3(frontmatter) - 主入口，schema 版本路由
2. validate_v1_0(frontmatter) - v1.0.0 既有校验（委托 vm.validate）
3. validate_v1_1(frontmatter) - v1.1.0 扩展校验（modalities + tools + resource_budget + concurrency）
4. validate_modalities(fm) - M-1 元数据校验（modalities 字段）
5. validate_tools(fm) - T-1 元数据校验（tools 字段）
6. validate_resource_budget(fm) - 资源预算校验（性能门禁草案 C）
7. validate_concurrency(fm) - 并发能力校验（性能门禁草案 C）
"""
import os
import sys
import re
import json

# 添加 walkthrough/ 到 sys.path，复用 v1.0.0 validate 模块
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WALKTHROUGH_DIR = os.path.join(BASE_DIR, "walkthrough")
sys.path.insert(0, WALKTHROUGH_DIR)
import validate_metadata as vm

# 合法 schema 版本
VALID_SCHEMAS = {"yyc3-skill/v1", "yyc3-skill/v1.1"}

# v1.1.0 新增字段与默认值（默认值用于 v1.0.0 元数据，保持兼容）
V1_1_DEFAULTS = {
    "skill.modalities": ["text"],       # M-1 默认
    "skill.tools": [],                 # T-1 默认
    "skill.resource_budget": None,     # 性能门禁草案 C（默认不声明）
    "skill.concurrency": None,         # 性能门禁草案 C（默认不声明）
}

# 合法模态枚举（M-1 条款）
VALID_MODALITIES = {"text", "image", "audio", "video"}

# 合法工具风险级别（T-1 条款）
VALID_TOOL_RISK_LEVELS = {"low", "medium", "high"}

# 合法确认要求枚举（T-1 条款，依据 v110-clauses-T 1.2 节）
VALID_CONFIRM_REQUIRED_VALUES = {"auto", "once", "always"}

# 合法幂等性声明（T-4 条款，依据 v110-clauses-T 4.2 节）
# 注意：T-4 元数据字段为 bool（idempotent: true/false），
# 而 SKILL.md 输入定义表的「幂等性」列取值为 [idempotent, idempotent_key, not_idempotent]
VALID_IDEMPOTENCY_VALUES = {"idempotent", "idempotent_key", "not_idempotent"}

# 合法部分失败语义（T-3 条款）
VALID_PARTIAL_FAILURE_SEMANTICS = {"fail-fast", "best-effort", "compensate"}


def validate_metadata_v3(frontmatter):
    """v3 元数据校验主入口 - 根据 schema 版本路由

    依据：audit-skills-v3-spec-2026-08-21.md 第 3.2.1 节

    Args:
        frontmatter: dict，已解析的 frontmatter

    Returns:
        dict: {
            "schema": str,          # 检测到的 schema 版本
            "v1_0_errors": [...],   # v1.0.0 既有校验错误
            "v1_1_errors": [...],   # v1.1.0 扩展校验错误（仅 v1.1.0 触发）
            "all_errors": [...],    # 合并后的错误列表
            "ok": bool,             # 是否通过
        }
    """
    if not frontmatter:
        return {
            "schema": None,
            "v1_0_errors": ["frontmatter 缺失"],
            "v1_1_errors": [],
            "all_errors": ["frontmatter 缺失"],
            "ok": False,
        }

    schema = frontmatter.get("skill.schema", "yyc3-skill/v1")

    # 校验 schema 版本本身
    schema_errors = []
    if schema not in VALID_SCHEMAS:
        schema_errors.append(f"[schema 版本未知] skill.schema={schema}，合法值: {sorted(VALID_SCHEMAS)}")
        # 未知 schema 时仍按 v1.0.0 校验，避免完全阻断
        schema = "yyc3-skill/v1"

    # 阶段一：v1.0.0 既有校验（所有版本必须通过）
    v1_0_errors = validate_v1_0(frontmatter)

    # 阶段二：v1.1.0 扩展校验（仅 v1.1.0 触发）
    v1_1_errors = []
    if schema == "yyc3-skill/v1.1":
        v1_1_errors = validate_v1_1(frontmatter)

    all_errors = schema_errors + v1_0_errors + v1_1_errors
    return {
        "schema": schema,
        "v1_0_errors": v1_0_errors,
        "v1_1_errors": v1_1_errors,
        "all_errors": all_errors,
        "ok": len(all_errors) == 0,
    }


def validate_v1_0(frontmatter):
    """v1.0.0 既有校验 - 委托 vm.validate

    依据：保留 v2 既有 11 项校验中的元数据部分
    扩展：v1.1.0 Skill 豁免 skill.schema 值强制检查（允许 v1.1）

    Args:
        frontmatter: dict

    Returns:
        list: 错误消息列表（空列表表示通过）
    """
    if not frontmatter:
        return ["frontmatter 缺失"]

    # v1.1.0 Skill：调用 vm.validate 前，临时将 schema 改为 v1
    # 避免 v2 校验器报 "[取值] skill.schema 必须恒为 yyc3-skill/v1" 错误
    schema = frontmatter.get("skill.schema", "yyc3-skill/v1")
    if schema == "yyc3-skill/v1.1":
        import copy
        fm_copy = copy.deepcopy(frontmatter)
        fm_copy["skill.schema"] = "yyc3-skill/v1"
        return vm.validate(fm_copy)

    return vm.validate(frontmatter)


def validate_v1_1(frontmatter):
    """v1.1.0 扩展校验 - 4 个子函数组合

    依据：audit-skills-v3-spec-2026-08-21.md 第 3.2.2 节

    Args:
        frontmatter: dict

    Returns:
        list: 错误消息列表
    """
    errors = []
    errors.extend(validate_modalities(frontmatter))
    errors.extend(validate_tools(frontmatter))
    errors.extend(validate_resource_budget(frontmatter))
    errors.extend(validate_concurrency(frontmatter))
    return errors


def validate_modalities(fm):
    """M-1 元数据校验：modalities 字段

    规则：
    - 必须为 list
    - 默认值 [text]（v1.0.0 兼容）
    - 每个元素必须在 VALID_MODALITIES 中
    - 至少包含 text（强制要求）
    - 声明非 text 模态时，须在 SKILL.md 模块一声明质量基线（此处只校验元数据，
      质量基线由 validate_M2 进一步校验）

    Args:
        fm: frontmatter dict

    Returns:
        list: 错误消息
    """
    errors = []
    key = "skill.modalities"

    if key not in fm:
        # v1.1.0 强制声明（虽默认 [text]，但 v1.1.0 Skill 必须显式声明）
        errors.append(f"[M-1 缺失] {key} 字段未声明（v1.1.0 强制要求）")
        return errors

    val = fm[key]
    if val is None:
        errors.append(f"[M-1 空值] {key} 不能为空")
        return errors

    if not isinstance(val, list):
        # 解析后的 frontmatter 中，列表可能被解析为字符串（如 "[text, image]"）
        # 尝试 JSON 解析
        if isinstance(val, str):
            val = val.strip()
            if val.startswith("["):
                try:
                    val = json.loads(val)
                except json.JSONDecodeError:
                    errors.append(f"[M-1 格式] {key} 必须为数组，当前: {type(val).__name__}")
                    return errors
            else:
                errors.append(f"[M-1 格式] {key} 必须为数组，当前: {type(val).__name__}")
                return errors
        else:
            errors.append(f"[M-1 格式] {key} 必须为数组，当前: {type(val).__name__}")
            return errors

    if len(val) == 0:
        errors.append(f"[M-1 空数组] {key} 至少包含 text")
        return errors

    # 每个元素必须是合法枚举
    invalid = [m for m in val if m not in VALID_MODALITIES]
    if invalid:
        errors.append(f"[M-1 枚举] {key} 含非法值: {invalid}，合法值: {sorted(VALID_MODALITIES)}")

    # 必须包含 text（v1.0.0 兼容要求）
    if "text" not in val:
        errors.append(f"[M-1 强制] {key} 必须包含 text（v1.0.0 兼容要求）")

    # 去重检查
    if len(val) != len(set(val)):
        errors.append(f"[M-1 重复] {key} 含重复值: {val}")

    return errors


def validate_tools(fm):
    """T-1 元数据校验：tools 字段

    规则（依据 v110-clauses-T-tool-invocation-2026-08-21.md 1.2/1.3 节）：
    - 必须为 list（默认空 list，v1.0.0 兼容）
    - 每个工具必须有 name 字段
    - risk_level 字段可选，若声明须在 VALID_TOOL_RISK_LEVELS 中
    - confirm_required 字段可选，若声明须在 VALID_CONFIRM_REQUIRED_VALUES 中（auto/once/always）
    - idempotent 字段可选（T-4 条款），若声明须为 bool
    - P0 强制：risk_level=high 时 confirm_required 须 ∈ {once, always}（即 ≠ auto）

    Args:
        fm: frontmatter dict

    Returns:
        list: 错误消息
    """
    errors = []
    key = "skill.tools"

    if key not in fm:
        # v1.0.0 兼容：tools 字段默认为空 list，v1.1.0 Skill 含工具调用时须声明
        # 此处不强制（默认 []），由 T 系列其他校验项判断 Skill 是否含工具调用
        return errors

    val = fm[key]
    if val is None:
        return errors  # None 视为空 list

    if not isinstance(val, list):
        errors.append(f"[T-1 格式] {key} 必须为数组，当前: {type(val).__name__}")
        return errors

    for i, tool in enumerate(val):
        if not isinstance(tool, dict):
            # 简化场景：tool 可能是字符串（仅 name）
            if isinstance(tool, str):
                if not tool.strip():
                    errors.append(f"[T-1 空值] {key}[{i}].name 不能为空")
                continue
            errors.append(f"[T-1 格式] {key}[{i}] 必须为对象或字符串，当前: {type(tool).__name__}")
            continue

        # name 必填
        name = tool.get("name")
        if not name or not str(name).strip():
            errors.append(f"[T-1 缺失] {key}[{i}].name 字段必填")

        # risk_level 可选，若声明须合法
        risk = tool.get("risk_level")
        if risk is not None and risk not in VALID_TOOL_RISK_LEVELS:
            errors.append(
                f"[T-1 枚举] {key}[{i}].risk_level={risk} 非法，"
                f"合法值: {sorted(VALID_TOOL_RISK_LEVELS)}"
            )

        # confirm_required 可选，若声明须为合法枚举（auto/once/always）
        confirm = tool.get("confirm_required")
        if confirm is not None:
            # 兼容 bool 输入（向后兼容旧测试场景）：True→once, False→auto
            if isinstance(confirm, bool):
                # 转换为等价枚举值用于后续 P0 校验
                confirm_equiv = "once" if confirm else "auto"
            elif confirm in VALID_CONFIRM_REQUIRED_VALUES:
                confirm_equiv = confirm
            else:
                errors.append(
                    f"[T-1 枚举] {key}[{i}].confirm_required={confirm} 非法，"
                    f"合法值: {sorted(VALID_CONFIRM_REQUIRED_VALUES)}"
                )
                confirm_equiv = None
        else:
            confirm_equiv = None

        # idempotent 字段（T-4 条款）：可选，若声明须为 bool
        idempotent = tool.get("idempotent")
        if idempotent is not None and not isinstance(idempotent, bool):
            errors.append(
                f"[T-4 类型] {key}[{i}].idempotent 必须为 bool，当前: {type(idempotent).__name__}"
            )

        # P0 强制：risk_level=high 时 confirm_required 须 ∈ {once, always}（即 ≠ auto）
        if risk == "high":
            if confirm_equiv == "auto":
                errors.append(
                    f"[T-1 P0] {key}[{i}].name={name} risk_level=high，"
                    f"confirm_required 不能为 auto（须 once 或 always，P0 强制）"
                )
            elif confirm_equiv is None and confirm is None:
                errors.append(
                    f"[T-1 P0] {key}[{i}].name={name} risk_level=high，"
                    f"confirm_required 字段缺失（须声明 once 或 always，P0 强制）"
                )

    return errors


def validate_resource_budget(fm):
    """性能门禁草案 C - 资源预算校验

    规则：
    - 字段可选（v1.0.0 兼容，不声明视为无预算约束）
    - 若声明，须为 dict
    - 含 3 个子字段：memory_mb / cpu_cores / gpu_memory_mb
    - 数值须为正数

    Args:
        fm: frontmatter dict

    Returns:
        list: 错误消息
    """
    errors = []
    key = "skill.resource_budget"

    if key not in fm or fm[key] is None:
        return errors  # 可选字段

    val = fm[key]
    if isinstance(val, str):
        val = val.strip()
        if not val:
            return errors
        try:
            val = json.loads(val)
        except json.JSONDecodeError:
            errors.append(f"[性能-格式] {key} 必须为对象，当前: 字符串无法解析")
            return errors

    if not isinstance(val, dict):
        errors.append(f"[性能-格式] {key} 必须为对象，当前: {type(val).__name__}")
        return errors

    expected_fields = {"memory_mb", "cpu_cores", "gpu_memory_mb"}
    for field in expected_fields:
        if field in val:
            v = val[field]
            if not isinstance(v, (int, float)) or v <= 0:
                errors.append(f"[性能-取值] {key}.{field} 须为正数，当前: {v}")

    # 至少声明一个字段
    declared = expected_fields & set(val.keys())
    if not declared:
        errors.append(f"[性能-空对象] {key} 至少声明一个字段: {sorted(expected_fields)}")

    return errors


def validate_concurrency(fm):
    """性能门禁草案 C - 并发能力校验

    规则：
    - 字段可选（v1.0.0 兼容）
    - 若声明，须为 dict
    - 含 2 个子字段：declared_max / degradation_threshold
    - declared_max 须为正整数
    - degradation_threshold 须为 0-1 之间的浮点数

    Args:
        fm: frontmatter dict

    Returns:
        list: 错误消息
    """
    errors = []
    key = "skill.concurrency"

    if key not in fm or fm[key] is None:
        return errors  # 可选字段

    val = fm[key]
    if isinstance(val, str):
        val = val.strip()
        if not val:
            return errors
        try:
            val = json.loads(val)
        except json.JSONDecodeError:
            errors.append(f"[性能-格式] {key} 必须为对象，当前: 字符串无法解析")
            return errors

    if not isinstance(val, dict):
        errors.append(f"[性能-格式] {key} 必须为对象，当前: {type(val).__name__}")
        return errors

    # declared_max 校验
    if "declared_max" in val:
        max_val = val["declared_max"]
        if not isinstance(max_val, int) or max_val <= 0:
            errors.append(f"[性能-取值] {key}.declared_max 须为正整数，当前: {max_val}")

    # degradation_threshold 校验
    if "degradation_threshold" in val:
        threshold = val["degradation_threshold"]
        if not isinstance(threshold, (int, float)) or not (0 < threshold <= 1):
            errors.append(
                f"[性能-取值] {key}.degradation_threshold 须为 (0, 1] 范围浮点数，当前: {threshold}"
            )

    return errors


def detect_schema_version(frontmatter):
    """检测 schema 版本（辅助函数）

    Args:
        frontmatter: dict

    Returns:
        str: schema 版本字符串（None frontmatter 返回 "unknown"，
              缺字段返回 "yyc3-skill/v1" 默认值）
    """
    if frontmatter is None:
        return "unknown"
    return frontmatter.get("skill.schema", "yyc3-skill/v1")


def get_v1_1_field_defaults():
    """获取 v1.1.0 新增字段的默认值（用于 v1.0.0 元数据兼容）

    Returns:
        dict: 字段 -> 默认值
    """
    return V1_1_DEFAULTS.copy()


def apply_v1_1_defaults(frontmatter):
    """对 v1.0.0 frontmatter 应用 v1.1.0 默认值（仅用于校验场景，不修改原数据）

    Args:
        frontmatter: dict

    Returns:
        dict: 填充默认值后的副本
    """
    if not frontmatter:
        return {}
    result = frontmatter.copy()
    for k, v in V1_1_DEFAULTS.items():
        if k not in result or result[k] is None:
            if v is not None:
                result[k] = v
    return result

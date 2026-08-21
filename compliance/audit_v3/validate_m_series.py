"""校验器 v3 - M 系列多模态合规校验模块

依据：v110-clauses-M-multimodal-2026-08-21.md
作者：外部工程师
版本：v1.0.0
创建：2026-08-21

实现 14 项校验：
- M-1 输入模态声明：C-M1-01~04（元数据已在 validate_metadata_v3 实现，此处校验 SKILL.md 模块一质量基线）
- M-2 模态降级链：C-M2-01~03（SKILL.md 模块四异常表）
- M-3 内容溯源：C-M3-01~03（SKILL.md 模块三输出规范 + 输出信封）
- M-4 模态合规双扫：C-M4-01~04（SKILL.md 扫描声明 + AUDIT 日志）
"""
import re
import json
from section_v3 import section_v3

# 模态对应质量基线关键字（用于模块一输入定义表检查）
MODALITY_QUALITY_KEYWORDS = {
    "image": ["分辨率", "格式", "大小", "MB", "px"],
    "audio": ["采样率", "声道", "时长", "kHz", "WAV", "MP3"],
    "video": ["分辨率", "帧率", "时长", "fps", "MP4", "WebM"],
}

# 降级路径合法目标模态（M-2 条款 2.4）
DEGRADATION_VALID_TARGETS = {"text", "image", "audio", "video"}

# 生成方法枚举（M-3 条款 3.2）
VALID_GENERATION_METHODS = {"generated", "synthesized", "edited"}

# 素材类型枚举（M-3 条款 3.2）
VALID_SOURCE_TYPES = {"image", "audio", "video", "text", "dataset"}

# 敏感信息模式（M-3 条款 3.6 安全约束）
SENSITIVE_PATTERNS = [
    r"/(?:Users|home|var|etc|opt|root)/[^\s\"']+",  # 绝对路径
    r"mongodb://[^\s\"']+",                          # MongoDB 连接串
    r"postgres(?:ql)?://[^\s\"']+",                  # PostgreSQL 连接串
    r"redis://[^\s\"']+",                             # Redis 连接串
    r"sk-[A-Za-z0-9]{20,}",                          # OpenAI API Key
    r"AKIA[0-9A-Z]{16}",                              # AWS Access Key
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",            # 私钥头
]


def validate_m_series(text, frontmatter):
    """M 系列校验主入口

    Args:
        text: SKILL.md 正文（frontmatter 之外）
        frontmatter: dict 元数据

    Returns:
        list: 错误消息列表（按 C-M1-XX 顺序）
    """
    errors = []

    # M-1：模态质量基线（C-M1-03）
    errors.extend(validate_m1_quality_baseline(text, frontmatter))

    # M-2：模态降级链（C-M2-01~03）
    errors.extend(validate_m2_degradation_chain(text, frontmatter))

    # M-3：内容溯源（C-M3-01~03）
    errors.extend(validate_m3_provenance(text, frontmatter))

    # M-4：模态合规双扫（C-M4-01~04）
    errors.extend(validate_m4_scan(text, frontmatter))

    return errors


def validate_m1_quality_baseline(text, frontmatter):
    """M-1 校验：SKILL.md 模块一输入定义表含每模态质量基线

    实现条款：C-M1-03
    规则：modalities 含非 text 模态时，SKILL.md 模块一含对应模态质量基线
    豁免：modalities=[text] 或缺失（默认 [text]）不校验
    """
    errors = []
    modalities = frontmatter.get("skill.modalities", ["text"]) if frontmatter else ["text"]
    if not isinstance(modalities, list):
        return errors  # 类型校验由元数据校验器负责

    non_text = [m for m in modalities if m != "text"]
    if not non_text:
        return errors  # 纯文本 Skill 豁免

    # 定位模块一输入定义表（通过锚点或标题兜底）
    section = section_v3(text, "input-definition") or section_v3(text, "输入定义") or ""
    if not section:
        for m in non_text:
            errors.append(f"[M-1 C-M1-03] modalities 含 {m}，但 SKILL.md 模块一（输入定义）缺失")
        return errors

    for modality in non_text:
        keywords = MODALITY_QUALITY_KEYWORDS.get(modality, [])
        matched = any(kw in section for kw in keywords)
        if not matched:
            errors.append(
                f"[M-1 C-M1-03] 模态 {modality} 在 SKILL.md 模块一输入定义表中未声明质量基线"
                f"（期望关键字: {keywords}）"
            )

    return errors


def validate_m2_degradation_chain(text, frontmatter):
    """M-2 校验：模态降级链声明

    实现条款：C-M2-01, C-M2-02, C-M2-03
    规则：
    - C-M2-01: modalities 含非 text 时，异常表含「模态缺失」场景行
    - C-M2-02: 降级路径合法（每级目标模态在 modalities 或为 text）
    - C-M2-03: 纯 text Skill 可豁免
    """
    errors = []
    modalities = frontmatter.get("skill.modalities", ["text"]) if frontmatter else ["text"]
    if not isinstance(modalities, list):
        return errors

    non_text = [m for m in modalities if m != "text"]
    if not non_text:
        return errors  # C-M2-03 豁免

    # 定位模块四异常处理表
    section = section_v3(text, "exception-handling") or section_v3(text, "异常处理") or ""
    if not section:
        errors.append(
            f"[M-2 C-M2-01] modalities 含非 text 模态 {non_text}，"
            f"但 SKILL.md 模块四（异常处理）缺失"
        )
        return errors

    # C-M2-01：含「模态缺失」场景行
    if "模态缺失" not in section and "模态不可用" not in section:
        errors.append(
            f"[M-2 C-M2-01] 异常处理表缺失「模态缺失」场景行"
            f"（modalities={modalities}）"
        )

    # C-M2-02：降级路径合法性
    # 匹配模式：源模态 → 目标模态（如 image → text）
    pattern = r"([a-zA-Z]+)\s*[→\-\.]+\s*([a-zA-Z]+)"
    for match in re.finditer(pattern, section):
        src, tgt = match.group(1).lower(), match.group(2).lower()
        if src not in DEGRADATION_VALID_TARGETS:
            continue  # 非模态词（如"步骤 1 → 步骤 2"）跳过
        if tgt not in DEGRADATION_VALID_TARGETS:
            continue  # 同上
        # 降级目标须在 modalities 中或为 text
        if tgt != "text" and tgt not in modalities:
            errors.append(
                f"[M-2 C-M2-02] 降级路径非法: {src} → {tgt}，"
                f"目标模态未在 modalities={modalities} 中声明"
            )

    return errors


def validate_m3_provenance(text, frontmatter):
    """M-3 校验：内容溯源字段

    实现条款：C-M3-01, C-M3-02, C-M3-03
    规则：
    - C-M3-01: 输出含生成类多模态内容时，metadata 含 generation_provenance
    - C-M3-02: generation_provenance.method 属于 [generated, synthesized, edited]
    - C-M3-03: sources[].ref 已脱敏（不含敏感信息）→ P0
    """
    errors = []
    if not frontmatter:
        return errors

    modalities = frontmatter.get("skill.modalities", ["text"])
    if not isinstance(modalities, list):
        modalities = ["text"]

    # 纯文本 Skill 豁免 M-3 校验
    if modalities == ["text"]:
        return errors

    # 定位模块三输出规范
    section = section_v3(text, "output-spec") or section_v3(text, "输出规范") or ""

    # C-M3-01：含生成类多模态内容时须声明 generation_provenance
    # 判定：输出包含 image/audio/video 生成
    has_generation = False
    if section:
        generation_indicators = ["生成", "generate", "synthesize", "合成", "edit", "编辑", "文生图", "文生音"]
        has_generation = any(ind in section for ind in generation_indicators)

    if has_generation:
        if "generation_provenance" not in section and "generation_provenance" not in text:
            errors.append(
                "[M-3 C-M3-01] 输出含生成类多模态内容，"
                f"但 SKILL.md 未声明 generation_provenance 字段"
            )

    # 提取 generation_provenance 块（JSON 或 yaml 片段）
    provenance_block = _extract_provenance_block(text, section)
    if provenance_block:
        # C-M3-02：method 枚举
        method_match = re.search(r'"?method"?\s*[:=]\s*"?(generated|synthesized|edited)"?', provenance_block)
        if method_match:
            method = method_match.group(1)
            if method not in VALID_GENERATION_METHODS:
                errors.append(
                    f"[M-3 C-M3-02] generation_provenance.method={method} 非法，"
                    f"合法值: {sorted(VALID_GENERATION_METHODS)}"
                )
        elif "method" in provenance_block:
            # method 存在但未匹配到枚举值
            method_val = re.search(r'"?method"?\s*[:=]\s*"?([^",}\s]+)', provenance_block)
            if method_val:
                errors.append(
                    f"[M-3 C-M3-02] generation_provenance.method={method_val.group(1)} 非法，"
                    f"合法值: {sorted(VALID_GENERATION_METHODS)}"
                )

        # C-M3-03：sources[].ref 脱敏检查（P0）
        ref_matches = re.findall(r'"?ref"?\s*[:=]\s*"([^"]+)"', provenance_block)
        for ref in ref_matches:
            for pattern in SENSITIVE_PATTERNS:
                if re.search(pattern, ref):
                    errors.append(
                        f"[M-3 C-M3-03 P0] generation_provenance.sources[].ref 含敏感信息: {ref}"
                    )
                    break

    return errors


def validate_m4_scan(text, frontmatter):
    """M-4 校验：模态合规双扫

    实现条款：C-M4-01, C-M4-02, C-M4-03, C-M4-04（均 P0）
    规则：
    - C-M4-01: modalities 含非 text 时，SKILL.md 含模态扫描声明
    - C-M4-02: 输入扫描覆盖所有声明的非 text 模态
    - C-M4-03: 输出为生成类多模态时，含输出扫描声明
    - C-M4-04: 扫描结果记入 AUDIT 级日志
    """
    errors = []
    modalities = frontmatter.get("skill.modalities", ["text"]) if frontmatter else ["text"]
    if not isinstance(modalities, list):
        modalities = ["text"]

    non_text = [m for m in modalities if m != "text"]
    if not non_text:
        return errors  # 纯文本 Skill 走 v1.0.0 既有扫描

    # 查找扫描声明（全文搜索，不限于特定 section）
    scan_keywords = ["S-04", "扫描", "scan", "OCR", "ASR", "红线"]
    has_scan_decl = any(kw in text for kw in scan_keywords)

    # C-M4-01：modalities 含非 text 时，SKILL.md 含模态扫描声明
    if not has_scan_decl:
        errors.append(
            f"[M-4 C-M4-01 P0] modalities 含非 text 模态 {non_text}，"
            f"但 SKILL.md 未声明模态扫描（期望关键字: {scan_keywords}）"
        )
        return errors

    # C-M4-02：输入扫描覆盖所有声明的非 text 模态
    # 每模态的扫描方法关键字（依据 M-4 条款 4.2 节）
    # 注意：只用扫描技术名（OCR/ASR/关键帧），不用模态名本身
    scan_method_map = {
        "image": ["OCR"],
        "audio": ["ASR"],
        "video": ["关键帧"],
    }
    for modality in non_text:
        method_kws = scan_method_map.get(modality, [])
        if method_kws and not any(kw in text for kw in method_kws):
            errors.append(
                f"[M-4 C-M4-02 P0] 输入扫描未覆盖模态 {modality}，"
                f"期望扫描方法关键字: {method_kws}"
            )

    # C-M4-03：输出为生成类多模态时，含输出扫描声明
    # 判定：输出包含「生成」「合成」类多模态内容
    output_section = section_v3(text, "output-spec") or section_v3(text, "输出规范") or ""
    if output_section:
        generation_indicators = ["生成", "synthesize", "合成", "文生图", "文生音"]
        is_generation_output = any(ind in output_section for ind in generation_indicators)
        if is_generation_output:
            output_scan_kws = ["输出扫描", "output scan", "OCR 验证", "ASR 验证", "输出拦截"]
            has_output_scan = any(kw in text for kw in output_scan_kws)
            if not has_output_scan:
                errors.append(
                    "[M-4 C-M4-03 P0] 输出为生成类多模态，"
                    f"但未声明输出扫描（期望关键字: {output_scan_kws}）"
                )

    # C-M4-04：扫描结果记入 AUDIT 级日志
    audit_kws = ["AUDIT", "审计日志", "audit log", "不可删除"]
    has_audit_log = any(kw in text for kw in audit_kws)
    if not has_audit_log:
        errors.append(
            "[M-4 C-M4-04 P0] 模态扫描结果须记入 AUDIT 级日志，"
            f"但 SKILL.md 未声明（期望关键字: {audit_kws}）"
        )

    return errors


def _extract_provenance_block(text, section):
    """从 SKILL.md 或模块三中提取 generation_provenance 块"""
    # 优先在模块三中查找
    sources = [section, text] if section else [text]
    for src in sources:
        if not src:
            continue
        # JSON 块匹配
        pattern = r'"generation_provenance"\s*:\s*\{[^}]+\}'
        match = re.search(pattern, src, re.S)
        if match:
            return match.group(0)
        # YAML 块匹配
        yaml_pattern = r'generation_provenance\s*:\s*\n(?:\s+.+\n?)+'
        match = re.search(yaml_pattern, src, re.M)
        if match:
            return match.group(0)
    return None


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            content = f.read()
        # 简单解析 frontmatter
        fm = {}
        m = re.match(r"^---\n(.*?)\n---", content, re.S)
        if m:
            for line in m.group(1).split("\n"):
                if ":" in line and not line.startswith((" ", "\t", "#")):
                    k, _, v = line.partition(":")
                    fm[k.strip()] = v.strip().strip('"').strip("'")
        body = content[m.end():] if m else content
        errors = validate_m_series(body, fm)
        for err in errors:
            print(err)
        sys.exit(0 if not errors else 1)

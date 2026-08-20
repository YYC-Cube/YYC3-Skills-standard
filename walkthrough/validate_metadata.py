# 元数据校验器 yyc3-skill/v1
# 用法: python3 validate_metadata.py <metadata.yaml>
# 规则与 templates/metadata-field-reference.md 一一对应；无第三方依赖

import sys, re

DOMAIN_MAP = {
    "S-00": ("通用基础域", "全族共享"),
    "S-01": ("决策统筹域", "元启·天枢"),
    "S-02": ("意图路由域", "言启·千行"),
    "S-03": ("质量管控域", "格物·宗师"),
    "S-04": ("安全合规域", "智云·守护"),
    "S-05": ("推荐匹配域", "千里·伯乐"),
    "S-06": ("经营分析域", "语枢·万物"),
    "S-07": ("预测预警域", "预见·先知"),
    "S-08": ("创意生成域", "创想·灵韵"),
}
GRAN_BY_LEVEL = {"L1": {"原子 Skill"}, "L2": {"原子 Skill", "组合 Skill"}, "L3": {"场景 Skill"}}

def parse_simple_yaml(path):
    """解析本 schema 的扁平 YAML（顶层标量 + 单层 tags 列表）。"""
    data, key, in_tags = {}, None, False
    for ln, raw in enumerate(open(path, encoding="utf-8"), 1):
        line = raw.rstrip("\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith((" ", "\t")) and in_tags and line.strip().startswith("- "):
            v = line.strip()[2:].strip().strip('"').strip("'")
            if v: data.setdefault("skill.tags", []).append(v)
            continue
        in_tags = False
        if ":" not in line:
            return data, f"第 {ln} 行无法解析: {line[:40]}"
        k, _, v = line.partition(":")
        k, v = k.strip(), v.strip()
        if k == "skill.tags" and v.startswith("["):
            import json as _json
            try:
                data[k] = [str(x).strip() for x in _json.loads(v)]
            except Exception:
                data[k] = []
            key = k
            continue
        val = v.split("#")[0].strip().strip('"').strip("'") if k != "skill.schema" else v.strip().strip('"').strip("'")
        if k == "skill.tags" and not val:
            data[k] = []; key = k; in_tags = True
        else:
            data[k] = val; key = k
    return data, None

def validate(d):
    errs = []
    def req(field, checker):
        if field not in d or d[field] in ("", None):
            errs.append(f"[缺失/空] {field}"); return False
        return checker(field, d[field])

    def chk_schema(f, v):
        ok = v == "yyc3-skill/v1"
        if not ok: errs.append(f"[取值] {f} 必须恒为 yyc3-skill/v1，当前: {v}")
        return ok
    def chk_id(f, v):
        ok = bool(re.fullmatch(r"S-\d{2}-\d{3}", v))
        if not ok: errs.append(f"[格式] {f} 须匹配 S-XX-NNN，当前: {v}"); return False
        if d.get("skill.id_domain") and v[:4] != d["skill.id_domain"]:
            errs.append(f"[一致性] {f} 域号 {v[:4]} 与 skill.id_domain={d['skill.id_domain']} 不一致")
        return ok
    def chk_name(f, v):
        if not v.strip(): errs.append(f"[空值] {f} 不能为空")
        return True
    def chk_domain(f, v):
        idm = d.get("skill.id_domain")
        if idm not in DOMAIN_MAP:
            errs.append(f"[取值] skill.id_domain={idm} 不在 S-00~S-08"); return False
        exp_domain, exp_owner = DOMAIN_MAP[idm]
        ok = True
        if v != exp_domain: errs.append(f"[一致性] {f}={v}，但 {idm} 应为 {exp_domain}"); ok = False
        if d.get("owner.agent") != exp_owner:
            errs.append(f"[一致性] owner.agent={d.get('owner.agent')}，但 {idm} 应为 {exp_owner}"); ok = False
        return ok
    def chk_idd(f, v):
        if v not in DOMAIN_MAP: errs.append(f"[取值] {f}={v} 不在 S-00~S-08"); return False
        return True
    def chk_owner(f, v):
        legal = {o for _, o in DOMAIN_MAP.values()}
        if v not in legal: errs.append(f"[取值] {f}={v} 不在八位成员全名+全族共享 内")
        return v in legal
    def chk_ver(f, v):
        ok = bool(re.fullmatch(r"\d+\.\d+\.\d+", v))
        if not ok: errs.append(f"[格式] {f} 须为 X.Y.Z，当前: {v}")
        return ok
    def chk_level(f, v):
        if v not in GRAN_BY_LEVEL: errs.append(f"[取值] {f}={v} 须为 L1/L2/L3"); return False
        g = d.get("skill.granularity")
        if g and g not in GRAN_BY_LEVEL[v]:
            errs.append(f"[组合] level={v} 不允许 granularity={g}（合法: {GRAN_BY_LEVEL[v]}）"); return False
        return True
    def chk_gran(f, v):
        legal = {"原子 Skill", "组合 Skill", "场景 Skill"}
        if v not in legal: errs.append(f"[取值] {f}={v} 须为 原子/组合/场景 Skill"); return False
        return True
    def chk_tags(f, v):
        t = v if isinstance(v, list) else []
        if not (1 <= len(t) <= 6): errs.append(f"[规模] {f} 须 1~6 个标签，当前 {len(t)} 个")
        if any(not str(x).strip() for x in t): errs.append(f"[空值] {f} 含空标签")
        return True
    def chk_entry(f, v):
        if not v.strip(): errs.append(f"[空值] {f} 不能为空")
        if v.startswith("/"): errs.append(f"[格式] {f} 须为相对路径，当前为绝对路径")
        return True
    def chk_date(f, v):
        ok = bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", v)) and v[5:7] <= "12" and v[8:10] <= "31"
        if not ok: errs.append(f"[格式] {f} 须为 YYYY-MM-DD，当前: {v}")
        return ok

    for field, checker in [("skill.schema", chk_schema), ("skill.id", chk_id), ("skill.name", chk_name),
                           ("skill.domain", chk_domain), ("skill.id_domain", chk_idd), ("owner.agent", chk_owner),
                           ("skill.version", chk_ver), ("skill.level", chk_level), ("skill.granularity", chk_gran),
                           ("skill.tags", chk_tags), ("skill.entry", chk_entry), ("updated_at", chk_date)]:
        req(field, checker)
    return errs

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("用法: python3 validate_metadata.py <metadata.yaml>"); sys.exit(2)
    d, perr = parse_simple_yaml(sys.argv[1])
    if perr: print("PARSE FAIL:", perr); sys.exit(2)
    errs = validate(d)
    if errs:
        print(f"FAIL（{len(errs)} 项）:"); [print(" -", e) for e in errs]; sys.exit(1)
    print(f"PASS — 12 字段完整性、取值域、三字段一致性、层级-粒度组合全部通过（skill.id={d.get('skill.id')}）")

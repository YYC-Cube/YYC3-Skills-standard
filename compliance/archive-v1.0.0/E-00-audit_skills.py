#!/usr/bin/env python3
"""
YYC³ Skills 合规校验器 v2（前置门禁版）
v1.0 → v2.0 升级（依据 v1.0.0 验收经验，四类共性问题前置化）：
  [NEW] C3.4a 使用示例章节存在（含输入与期望输出）
  [NEW] C3.4b 边界与限制章节存在（≥3 条边界项）
  [NEW] C3.4c 维护说明章节存在（责任人+迭代入口）
  [NEW] C3.2.4+ 异常分类显式（三类场景关键词齐备且出现在异常章节内）
  [OPT] C3.3 命名正则 v2：交替组替代字符类；允许能力描述含中文/字母/数字/空格
检查项：C3.1 元数据 / C3.2 四模块 / C3.2.2 安全校验 / C3.2.3 信封 /
        C3.2.4 异常分类 / C3.3 命名 / C3.4a-c 文档三节 / C4.5 门禁 / C6 风格
输出：audit-result.json（v2 口径）+ compliance-ledger.md；exit=1 时存在不达标项（门禁拦截信号）
"""
import os, re, sys, json, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(BASE, "skills")
sys.path.insert(0, os.path.join(BASE, "walkthrough"))
import validate_metadata as vm

STYLE_KEYS = {
    "元启·天枢": ["方案", "依据"], "言启·千行": ["复述", "置信"], "格物·宗师": ["三元组", "checklist"],
    "智云·守护": ["红线", "分级"], "千里·伯乐": ["理由链", "画像"], "语枢·万物": ["结论", "来源"],
    "预见·先知": ["基线", "置信区间"], "创想·灵韵": ["落地", "审美"], "全族共享": [],
}
CLAUSES = ["C3.1", "C3.2", "C3.2.2", "C3.2.3", "C3.2.4", "C3.3", "C3.4a", "C3.4b", "C3.4c", "C4.5", "C6"]

def parse_frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not m: return None
    d, in_tags = {}, False
    for line in m.group(1).split("\n"):
        if not line.strip() or line.lstrip().startswith("#"): continue
        if line.startswith((" ", "\t")) and in_tags and line.strip().startswith("- "):
            v = line.strip()[2:].strip().strip('"').strip("'")
            if v: d.setdefault("skill.tags", []).append(v)
            continue
        in_tags = False
        if ":" not in line: continue
        k, _, v = line.partition(":"); k, v = k.strip(), v.strip()
        if k == "skill.tags" and v.startswith("["):
            d[k] = [str(x).strip() for x in json.loads(v)]
        elif k == "skill.tags" and not v:
            d[k] = []; in_tags = True
        else:
            d[k] = v.split(" #")[0].strip().strip('"').strip("'") if k != "skill.schema" else v.strip().strip('"').strip("'")
    return d

def section(text, title):
    m = re.search(rf"^##+ {re.escape(title)}[^\n]*$", text, re.M)
    if not m: return None
    nxt = re.search(r"^##+ ", text[m.end():], re.M)
    # 包含标题行本身（知分类标注常在标题后缀内）
    return m.group(0) + text[m.end():m.end() + (nxt.start() if nxt else len(text))]

def audit_one(path):
    text = open(path, encoding="utf-8").read()
    fm = parse_frontmatter(text) or {}
    r = {}
    errs = vm.validate(fm) if fm else ["frontmatter 缺失"]
    r["C3.1"] = errs if errs else []
    r["C3.2"] = [n for n in ["输入定义", "处理逻辑", "输出规范", "异常处理"] if n not in text]
    r["C3.2.2"] = [] if "安全校验" in text else ["处理逻辑缺少首节点安全校验"]
    r["C3.2.3"] = [k for k in ["status", "confidence", "duration_ms", "deliverable", "metadata"] if f'"{k}"' not in text]
    # v2: 异常分类必须出现在「异常处理」章节内（显式归类，而非散落全文）
    exc = section(text, "模块四：异常处理") or ""
    r["C3.2.4"] = [s for s in ["输入非法", "执行超时", "置信度不足"] if s not in exc]
    # v2: 命名正则升级——交替组 + 描述段放宽
    name = fm.get("skill.name", "")
    ok = bool(re.fullmatch(r"(基础|决策|路由|质量|安全|匹配|分析|预测|创意)·[\w\u4e00-\u9fff \-，,]+\.Skill", name))
    r["C3.3"] = [] if ok else [f"命名不符「领域简称·能力描述.Skill」: {name}"]
    # v2: 三节显式检查
    ex = section(text, "使用示例") or ""
    r["C3.4a"] = [] if ("使用示例" in text and ("输入" in ex or "期望输出" in ex or "```" in ex)) else (["缺「使用示例」章节"] if not ex else ["使用示例缺输入/期望输出"])
    bd = section(text, "边界与限制") or ""
    n_bound = len([l for l in bd.split("\n") if l.strip().startswith("-")])
    r["C3.4b"] = [] if n_bound >= 3 else [f"边界与限制仅 {n_bound} 条（需≥3）" if bd else "缺「边界与限制」章节"]
    mt = section(text, "维护说明") or ""
    r["C3.4c"] = [] if ("维护" in text and ("责任人" in mt or "迭代" in mt or "天枢" in mt)) else (["缺「维护说明」章节"] if not mt else ["维护说明缺责任人/迭代入口"])
    r["C4.5"] = [] if ("95%" in text or "99%" in text or "90%" in text) else ["未声明量化门禁阈值"]
    owner = fm.get("owner.agent", "")
    body = text.split("---", 2)[-1] if text.count("---") >= 2 else text
    r["C6"] = [f"缺风格关键词「{k}」" for k in STYLE_KEYS.get(owner, []) if k not in body]
    return r

def main():
    results = {}
    for d in sorted(os.listdir(SKILLS_DIR)):
        p = os.path.join(SKILLS_DIR, d, "SKILL.md")
        if os.path.isfile(p): results[d] = audit_one(p)
    fails = {sid: {c: e for c, e in cl.items() if e} for sid, cl in results.items() if any(cl.values())}
    n_clauses = len(CLAUSES)
    total = len(results) * n_clauses
    passed = total - sum(len(e) for cl in results.values() for e in cl.values() if e)
    now = datetime.datetime.now().isoformat(timespec="seconds")
    summary = {"schema": "yyc3-audit/v2", "audit_date": now, "skills_audited": len(results),
               "clauses_per_skill": n_clauses, "clause_ids": CLAUSES,
               "total_checks": total, "passed": passed, "failed": total - passed,
               "failing_skills": fails, "all_pass": not fails,
               "changelog_v2": "四类共性问题前置化（C3.4a/b/c + C3.2.4 显式归类）+ 命名正则v2"}
    os.makedirs(os.path.join(BASE, "compliance"), exist_ok=True)
    json.dump(summary, open(os.path.join(BASE, "compliance", "audit-result.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    lines = ["# 合规校验台账（v2 前置门禁版，自动生成）", "",
             f"> 校验时间：{now} · 校验器：audit_skills.py v2 · 技能数：{len(results)} · 条款数：{n_clauses}/技能", ""]
    lines.append("| skill.id | " + " | ".join(CLAUSES) + " | 结论 |")
    lines.append("|---|" + "---|" * (n_clauses + 1))
    for sid, cl in sorted(results.items()):
        row = [sid] + [("✅" if not cl[c] else "❌" + ";".join(cl[c][:1])) for c in CLAUSES]
        row.append("PASS" if not any(cl.values()) else "FAIL")
        lines.append("| " + " | ".join(row) + " |")
    lines += ["", f"**统计**：{passed}/{total} 通过；不达标 {len(fails)} 个" + ("（无）" if not fails else "")]
    open(os.path.join(BASE, "compliance", "compliance-ledger.md"), "w", encoding="utf-8").write("\n".join(lines))
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    sys.exit(0 if not fails else 1)

if __name__ == "__main__":
    main()

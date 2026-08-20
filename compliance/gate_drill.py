#!/usr/bin/env python3
"""前置门禁流程演练：模拟一次真实技能变更
  ① 修改 S-05-002（删除「边界与限制」章节 → 引入违规）
  ② 跑校验 → 应 FAIL 且精确指出 C3.4b（门禁拦截）
  ③ 还原修改 → 复检 → PASS（放行提交）
留档：compliance/gate-drill-record.json"""
import subprocess, json, os, shutil, datetime, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(BASE, "skills", "S-05-002", "SKILL.md")
BAK = TARGET + ".bak"

def run_audit():
    r = subprocess.run(["python3", os.path.join(BASE, "compliance", "audit_skills.py")],
                       capture_output=True, text=True, cwd=BASE)
    d = json.load(open(os.path.join(BASE, "compliance", "audit-result.json"), encoding="utf-8"))
    return r.returncode, d

log = {"drill_date": datetime.datetime.now().isoformat(timespec="seconds"), "target": "S-05-002", "steps": []}

# ① 引入违规变更（等价于一次不合格的提交内容）
shutil.copy(TARGET, BAK)
text = open(TARGET, encoding="utf-8").read()
head, sep, tail = text.partition("## 边界与限制")
_, sep2, rest = tail.partition("## 维护说明")
assert sep and sep2, "目标章节不存在，演练前提失效"
open(TARGET, "w", encoding="utf-8").write(head + "## 维护说明" + rest)
log["steps"].append({"step": 1, "action": "删除「边界与限制」章节（模拟不合格变更）", "result": "done"})

# ② 校验应拦截
rc, d = run_audit()
blocked = (rc == 1 and "S-05-002" in d["failing_skills"] and "C3.4b" in d["failing_skills"]["S-05-002"])
log["steps"].append({"step": 2, "action": "运行校验（前置门禁）", "result": "BLOCKED" if blocked else "NOT_BLOCKED",
                     "detail": d["failing_skills"].get("S-05-002", {})})

# ③ 还原并复检
shutil.move(BAK, TARGET)
rc2, d2 = run_audit()
passed = (rc2 == 0 and d2["all_pass"])
log["steps"].append({"step": 3, "action": "还原修改后复检", "result": "PASS(放行提交)" if passed else "FAIL"})

log["drill_verdict"] = "PASS — 门禁真实生效（拦截→修复→放行闭环）" if (blocked and passed) else "FAIL"
json.dump(log, open(os.path.join(BASE, "compliance", "gate-drill-record.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(log, ensure_ascii=False, indent=2))
sys.exit(0 if log["drill_verdict"].startswith("PASS") else 1)

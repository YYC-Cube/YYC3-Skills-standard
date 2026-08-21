"""校验器 v3 - v1.0.0 Skill 锚点批量迁移工具

依据：compliance/audit-skills-v3-development-plan-2026-08-21.md 第 8 节
作者：外部工程师
版本：v1.0.0
创建：2026-08-21

功能：
- 批量为 22 件 v1.0.0 Skill 的 SKILL.md 补充 7 个标准 HTML 注释锚点
- 锚点插入策略：在每个章节标题行前插入对应锚点注释
- 幂等性：已含锚点的文件不会被重复插入
- 迁移报告：生成 anchor-migration-report.json

7 个标准锚点（对齐 section_v3.STANDARD_ANCHORS）：
1. input-definition       → ## 模块一：输入定义
2. processing-logic       → ## 模块二：处理逻辑
3. output-spec            → ## 模块三：输出规范
4. exception-handling     → ## 模块四：异常处理
5. evaluation-metrics     → ## 评测指标
6. maintenance            → ## 维护说明
7. usage-examples         → ## 使用示例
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

# 注入 v3 模块
AUDIT_V3_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AUDIT_V3_DIR)

from section_v3 import STANDARD_ANCHORS, TITLE_MAP, validate_anchors

# 锚点 -> 匹配的标题正则模式（与 section_v3.TITLE_MAP 对齐）
# 优先匹配最常见的中文标题
ANCHOR_TITLE_PATTERNS = {
    "input-definition": [
        r"^##\s*模块一[：:]\s*输入定义",
        r"^##\s*模块一\s*[-—]\s*输入定义",
        r"^##\s*Module\s*1\s*[:：]\s*Input\s*Definition",
    ],
    "processing-logic": [
        r"^##\s*模块二[：:]\s*处理逻辑",
        r"^##\s*模块二\s*[-—]\s*处理逻辑",
        r"^##\s*Module\s*2\s*[:：]\s*Processing\s*Logic",
    ],
    "output-spec": [
        r"^##\s*模块三[：:]\s*输出规范",
        r"^##\s*模块三\s*[-—]\s*输出规范",
        r"^##\s*Module\s*3\s*[:：]\s*Output\s*Specification",
    ],
    "exception-handling": [
        r"^##\s*模块四[：:]\s*异常处理",
        r"^##\s*模块四\s*[-—]\s*异常处理",
        r"^##\s*Module\s*4\s*[:：]\s*Exception\s*Handling",
    ],
    "evaluation-metrics": [
        r"^##\s*评测指标",
        r"^##\s*评估指标",
        r"^##\s*Evaluation\s*Metrics",
    ],
    "maintenance": [
        r"^##\s*维护说明",
        r"^##\s*维护",
        r"^##\s*Maintenance",
    ],
    "usage-examples": [
        r"^##\s*使用示例",
        r"^##\s*Usage\s*Examples",
    ],
}


def find_anchor_insertion_line(text, anchor_name):
    """查找锚点应插入的行号（章节标题行前）

    Args:
        text: SKILL.md 全文
        anchor_name: 锚点名称

    Returns:
        int: 0-based 行号（在该行前插入锚点）
        None: 未找到对应章节
    """
    lines = text.split("\n")
    patterns = ANCHOR_TITLE_PATTERNS.get(anchor_name, [])

    for i, line in enumerate(lines):
        for pattern in patterns:
            if re.match(pattern, line, re.I):
                return i

    return None


def insert_anchor_before_line(text, anchor_name, line_num):
    """在指定行号前插入锚点注释

    Args:
        text: 原文
        anchor_name: 锚点名称
        line_num: 0-based 行号

    Returns:
        str: 插入后的文本
    """
    lines = text.split("\n")
    anchor_comment = f"<!-- SECTION:{anchor_name} -->"
    lines.insert(line_num, anchor_comment)
    return "\n".join(lines)


def migrate_skill_anchors(skill_md_path):
    """为单个 SKILL.md 迁移锚点

    策略：
    1. 检查现有锚点（幂等性）
    2. 对缺失的锚点，查找对应章节标题行
    3. 在标题行前插入锚点注释

    Args:
        skill_md_path: SKILL.md 文件路径

    Returns:
        dict: {
            "skill_path": str,
            "success": bool,
            "already_migrated": bool,
            "inserted": [anchor_name, ...],
            "skipped": [anchor_name, ...],  # 找不到对应章节
            "error": str | None,
        }
    """
    result = {
        "skill_path": skill_md_path,
        "success": False,
        "already_migrated": False,
        "inserted": [],
        "skipped": [],
        "error": None,
    }

    try:
        with open(skill_md_path, "r", encoding="utf-8") as f:
            text = f.read()
    except Exception as e:
        result["error"] = f"读取失败: {e}"
        return result

    # 检查现有锚点
    validation = validate_anchors(text)
    if validation["ok"]:
        result["already_migrated"] = True
        result["success"] = True
        return result

    missing_anchors = validation["missing"]
    if not missing_anchors:
        result["success"] = True
        return result

    # 对每个缺失的锚点，查找插入位置
    # 从后往前插入，避免行号偏移
    insertions = []  # [(line_num, anchor_name), ...]

    for anchor_name in missing_anchors:
        line_num = find_anchor_insertion_line(text, anchor_name)
        if line_num is None:
            result["skipped"].append(anchor_name)
        else:
            insertions.append((line_num, anchor_name))

    # 按行号降序排序（从后往前插入）
    insertions.sort(key=lambda x: x[0], reverse=True)

    # 执行插入
    for line_num, anchor_name in insertions:
        text = insert_anchor_before_line(text, anchor_name, line_num)
        result["inserted"].append(anchor_name)

    # 写回文件
    try:
        with open(skill_md_path, "w", encoding="utf-8") as f:
            f.write(text)
        result["success"] = True
    except Exception as e:
        result["error"] = f"写入失败: {e}"
        return result

    # 验证插入后锚点完整性
    post_validation = validate_anchors(text)
    if not post_validation["ok"]:
        result["error"] = f"插入后仍有缺失锚点: {post_validation['missing']}"
        result["success"] = False

    return result


def migrate_batch(skill_ids):
    """批量迁移锚点

    Args:
        skill_ids: [skill_id, ...]

    Returns:
        dict: {
            "total": int,
            "success": int,
            "already_migrated": int,
            "failed": int,
            "details": [migrate_skill_anchors_result, ...],
        }
    """
    results = []
    for skill_id in skill_ids:
        skill_md_path = os.path.join(SKILLS_DIR, skill_id, "SKILL.md")
        if not os.path.isfile(skill_md_path):
            results.append({
                "skill_path": skill_md_path,
                "success": False,
                "already_migrated": False,
                "inserted": [],
                "skipped": [],
                "error": "文件不存在",
            })
            continue
        result = migrate_skill_anchors(skill_md_path)
        result["skill_id"] = skill_id
        results.append(result)

    success_count = sum(1 for r in results if r["success"])
    already_count = sum(1 for r in results if r["already_migrated"])
    failed_count = sum(1 for r in results if not r["success"])

    return {
        "total": len(results),
        "success": success_count,
        "already_migrated": already_count,
        "failed": failed_count,
        "details": results,
    }


def migrate_all():
    """迁移全部 22 件 v1.0.0 Skill

    Returns:
        dict: 迁移结果汇总
    """
    # 获取所有 skill 目录
    skill_ids = sorted([
        d for d in os.listdir(SKILLS_DIR)
        if os.path.isdir(os.path.join(SKILLS_DIR, d)) and d.startswith("S-")
    ])

    return migrate_batch(skill_ids)


def generate_migration_report():
    """生成锚点迁移报告

    Returns:
        dict: 报告内容
    """
    now = datetime.datetime.now().isoformat(timespec="seconds")

    # 执行迁移
    migration_result = migrate_all()

    # 验证迁移后状态
    verification_results = []
    for detail in migration_result["details"]:
        skill_id = detail.get("skill_id", "")
        skill_md_path = detail["skill_path"]

        if not os.path.isfile(skill_md_path):
            verification_results.append({
                "skill_id": skill_id,
                "anchors_ok": False,
                "found": [],
                "missing": STANDARD_ANCHORS[:],
                "unknown": [],
            })
            continue

        with open(skill_md_path, "r", encoding="utf-8") as f:
            text = f.read()
        validation = validate_anchors(text)
        verification_results.append({
            "skill_id": skill_id,
            "anchors_ok": validation["ok"],
            "found": validation["found"],
            "missing": validation["missing"],
            "unknown": validation["unknown"],
        })

    report = {
        "report_date": now,
        "migration": migration_result,
        "verification": verification_results,
        "summary": {
            "total_skills": migration_result["total"],
            "migration_success": migration_result["success"],
            "already_migrated": migration_result["already_migrated"],
            "migration_failed": migration_result["failed"],
            "verification_all_ok": all(v["anchors_ok"] for v in verification_results),
            "total_anchors_inserted": sum(len(d["inserted"]) for d in migration_result["details"]),
            "total_anchors_skipped": sum(len(d["skipped"]) for d in migration_result["details"]),
        },
    }

    # 保存报告
    report_path = os.path.join(COMPLIANCE_DIR, "audit_v3", "anchor-migration-report.json")
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    return report


def main():
    """主入口"""
    print("=" * 60)
    print("v1.0.0 Skill 锚点批量迁移")
    print("=" * 60)

    # 执行迁移
    report = generate_migration_report()

    print(f"\n[1/2] 迁移执行:")
    print(f"  总技能数: {report['summary']['total_skills']}")
    print(f"  迁移成功: {report['summary']['migration_success']}")
    print(f"  已迁移（幂等）: {report['summary']['already_migrated']}")
    print(f"  迁移失败: {report['summary']['migration_failed']}")
    print(f"  插入锚点数: {report['summary']['total_anchors_inserted']}")
    print(f"  跳过锚点数: {report['summary']['total_anchors_skipped']}")

    print(f"\n[2/2] 迁移验证:")
    print(f"  全部锚点完整: {'✅ 是' if report['summary']['verification_all_ok'] else '❌ 否'}")

    # 显示失败详情
    failed = [d for d in report["migration"]["details"] if not d["success"]]
    if failed:
        print("\n  失败详情:")
        for d in failed:
            print(f"    {d.get('skill_id', '?')}: {d['error']}")

    # 显示验证失败详情
    verification_failed = [v for v in report["verification"] if not v["anchors_ok"]]
    if verification_failed:
        print("\n  验证失败详情:")
        for v in verification_failed:
            print(f"    {v['skill_id']}: 缺失 {v['missing']}")

    print(f"\n报告已生成: compliance/audit_v3/anchor-migration-report.json")

    return 0 if report["summary"]["verification_all_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

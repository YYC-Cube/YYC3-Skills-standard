<!--
  file: v110-capture-kickoff-checklist-2026-08-21.md
  description: v1.1.0 性能采集启动准备清单 + 环境校验脚本
  author: 格物·宗师（采集执行）+ 外部工程师（脚本开发）
  version: v1.0.0
  created: 2026-08-21
  updated: 2026-08-21
  status: draft
  tags: [v1.1.0],[perf-capture],[kickoff],[checklist],[W9-W10]
-->

# v1.1.0 性能采集启动准备清单（W9-W10）

> 依据：v1.1.0 性能门禁数据采集方案（v110-perf-baseline-capture-plan-2026-08-21.md）
> 目标：W9-W10 启动首批 22 件 v1.0.0 Skill 的 4 项指标采集
> 性质：启动前准备清单 + 环境校验脚本，确保采集可复现、可追溯

---

## 一、启动前准备清单

### 1.1 环境准备

| 项 | 要求 | 校验方式 | 状态 |
| -- | ---- | -------- | ---- |
| Python 版本 | 3.10+（对齐 v1.0.0 benchmark.py 的 3.12.8） | `python3 --version` | ⬜ |
| 操作系统 | macOS arm64（对齐 v1.0.0 基线环境） | `uname -sm` | ⬜ |
| 独立测试进程 | 不触线上，单进程内执行 | 脚本不导入线上模块 | ⬜ |
| 固定随机种子 | 对齐 v1.0.0 benchmark.py（种子=skill.id） | 脚本种子声明 | ⬜ |
| psutil 库 | 已安装（资源采样用） | `python3 -c "import psutil"` | ⬜ |
| tracemalloc 库 | Python 标准库（内存追踪） | `python3 -c "import tracemalloc"` | ⬜ |
| concurrent.futures | Python 标准库（并发加压） | `python3 -c "import concurrent.futures"` | ⬜ |

### 1.2 采集对象确认

| 对象 | 数量 | 来源 | 状态 |
| ---- | ---- | ---- | ---- |
| v1.0.0 现有 Skill | 22 | skills/S-XX-NNN/SKILL.md | ⬜ 已确认 |
| v1.1.0 新增 Skill | 0（W9-W10 时点无新建） | — | ⬜ 暂无 |
| managed 池收编卡 | 0（阶段二扩展采集） | — | ⬜ 阶段二 |

**首批采集范围**：22 件 v1.0.0 Skill，纯逻辑层（对齐 v1.0.0 基线口径）。

### 1.3 采集指标与样本规模

| 指标 | 样本规模 | 采样方法 | 说明 |
| ---- | -------- | -------- | ---- |
| P95 响应时长（冷启动） | 10 次/ Skill | 首次调用单独统计 | 进程首次加载后的首次调用 |
| P95 响应时长（热运行） | 90 次/ Skill | 串行实测 | 进程已加载后的稳态调用 |
| 稳定性（成功率） | 100 次/ Skill | 批量执行（异常隔离计数） | success = ok/100 |
| 资源占用 | 20 次/ Skill | psutil+tracemalloc 采样 | 进程峰值 RSS + 单次调用峰值内存 |
| 并发能力 | 4 阶梯 × 100 次 | 1/max÷4/max÷2/max | 各阶梯 P95 对比 |

### 1.4 采集脚本准备

| 脚本 | 用途 | 来源 | 状态 |
| ---- | ---- | ---- | ---- |
| `compliance/perf/benchmark.py` | v1.0.0 基线压测（既有） | 已有 | ✅ 可复跑 |
| `compliance/perf/benchmark_v2.py` | v1.1.0 扩展压测（冷热分离/并发/资源） | 待开发 | ⬜ |
| `compliance/perf/w9-w10-capture.py` | W9-W10 首批采集入口脚本 | 待开发 | ⬜ |

### 1.5 输出文件规划

| 输出文件 | 内容 | 路径 |
| -------- | ---- | ---- |
| 首批采集原始数据 | 22 件 Skill × 4 指标完整记录 | `compliance/perf/w9-w10-capture-2026-10.json` |
| 首批采集报告 | 数据汇总 + 隐患分析 + 对比 v1.0.0 | `compliance/perf/w9-w10-capture-report-2026-10.md` |
| 环境校验记录 | 环境信息 + 依赖库版本 + 校验结论 | `compliance/perf/w9-w10-env-check.json` |

---

## 二、环境校验脚本

### 2.1 脚本规格

```python
#!/usr/bin/env python3
"""W9-W10 性能采集环境校验脚本
用途：采集前确认环境、依赖、对象齐全，生成 env-check.json
执行：python3 compliance/perf/w9-w10-env-check.py
"""
import os, sys, json, platform, datetime, importlib.util

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKILLS_DIR = os.path.join(BASE, "skills")

REQUIRED_SKILLS = [f"S-{i:02d}-{j:03d}" for i in range(9) for j in range(1, 4)]
EXPECTED_COUNT = 22  # v1.0.0 现有 22 件

def check_python_version():
    v = sys.version_info
    ok = v >= (3, 10)
    return {"ok": ok, "version": f"{v.major}.{v.minor}.{v.micro}",
            "expected": "3.10+", "note": "对齐 v1.0.0 benchmark.py 的 3.12.8" if ok else "版本过低"}

def check_os():
    info = {"system": platform.system(), "machine": platform.machine(),
            "platform": platform.platform()}
    info["ok"] = "darwin" in sys.platform and "arm64" in platform.machine()
    info["note"] = "对齐 v1.0.0 基线环境" if info["ok"] else "非 macOS arm64，结果不可与 v1.0.0 直接对比"
    return info

def check_lib(name, required=True):
    spec = importlib.util.find_spec(name)
    if spec is None:
        return {"ok": not required, "installed": False,
                "note": f"未安装 {name}（{'必需' if required else '可选'}）"}
    try:
        mod = importlib.import_module(name)
        ver = getattr(mod, "__version__", "unknown")
        return {"ok": True, "installed": True, "version": ver, "note": "已安装"}
    except Exception as e:
        return {"ok": not required, "installed": False, "note": f"导入失败: {e}"}

def check_skills():
    if not os.path.isdir(SKILLS_DIR):
        return {"ok": False, "expected": EXPECTED_COUNT, "actual": 0,
                "missing": list(REQUIRED_SKILLS), "note": "skills/ 目录不存在"}
    actual = sorted(d for d in os.listdir(SKILLS_DIR) if d.startswith("S-"))
    missing = [s for s in REQUIRED_SKILLS if s not in actual and os.path.isfile(os.path.join(SKILLS_DIR, s, "SKILL.md"))]
    # 实际 v1.0.0 有 22 件，部分 S-XX-NNN 槽位未填
    actual_count = len([d for d in actual if os.path.isfile(os.path.join(SKILLS_DIR, d, "SKILL.md"))])
    return {"ok": actual_count == EXPECTED_COUNT,
            "expected": EXPECTED_COUNT, "actual": actual_count,
            "skills": actual, "note": "v1.0.0 现有 22 件全部就绪" if actual_count == EXPECTED_COUNT else f"实际 {actual_count} 件"}

def check_seed_reproducibility():
    """校验固定种子可复现（对齐 v1.0.0 benchmark.py 做法）"""
    import random
    rd1 = random.Random("S-00-001")
    v1 = [rd1.random() for _ in range(5)]
    rd2 = random.Random("S-00-001")
    v2 = [rd2.random() for _ in range(5)]
    return {"ok": v1 == v2, "sample": v1[:3], "note": "固定种子可复现" if v1 == v2 else "种子不可复现"}

def main():
    checks = {
        "python": check_python_version(),
        "os": check_os(),
        "lib_psutil": check_lib("psutil", required=True),
        "lib_tracemalloc": check_lib("tracemalloc", required=True),
        "lib_concurrent": check_lib("concurrent.futures", required=True),
        "skills": check_skills(),
        "seed_reproducibility": check_seed_reproducibility(),
    }
    all_ok = all(c.get("ok", False) for c in checks.values())
    result = {
        "check_date": datetime.datetime.now().isoformat(timespec="seconds"),
        "all_ok": all_ok,
        "checks": checks,
        "conclusion": "环境就绪，可启动 W9-W10 采集" if all_ok else "环境存在问题，需修复后启动",
    }
    out_path = os.path.join(BASE, "compliance", "perf", "w9-w10-env-check.json")
    json.dump(result, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if all_ok else 1)

if __name__ == "__main__":
    main()
```

### 2.2 校验通过标准

| 校验项 | 通过标准 | 失败处理 |
| ------ | -------- | -------- |
| Python 版本 | ≥ 3.10 | 升级 Python |
| 操作系统 | macOS arm64 | 标注环境差异，结果不可直接对比 |
| psutil | 已安装 | `pip install psutil` |
| tracemalloc | 已安装（标准库） | 标准库缺失需重装 Python |
| concurrent.futures | 已安装（标准库） | 同上 |
| skills/ 目录 | 22 件 SKILL.md 齐备 | 补齐缺失 Skill |
| 固定种子可复现 | 相同种子产生相同序列 | 检查 random 模块使用方式 |

---

## 三、采集执行计划（W9-W10）

### 3.1 W9 任务

| 任务 | 责任方 | 输出 | 状态 |
| ---- | ------ | ---- | ---- |
| 环境校验 | 格物·宗师 | w9-w10-env-check.json | ⬜ |
| 开发 benchmark_v2.py | 外部工程师 | benchmark_v2.py | ⬜ |
| P95 响应时长采集（22 件） | 格物·宗师 | w9-w10-capture-2026-10.json | ⬜ |
| 资源占用采集（22 件） | 格物·宗师 | 同上 | ⬜ |

### 3.2 W10 任务

| 任务 | 责任方 | 输出 | 状态 |
| ---- | ------ | ---- | ---- |
| 并发能力采集（10 件代表性 Skill） | 格物·宗师 | w9-w10-capture-2026-10.json | ⬜ |
| 稳定性采集（灰度发布期 Skill，≥7 天） | 格物·宗师 | 同上 | ⬜ |
| 数据汇总 + 隐患分析 | 格物·宗师 | w9-w10-capture-report-2026-10.md | ⬜ |
| 与 v1.0.0 基线对比 | 格物·宗师 | 同上 | ⬜ |

### 3.3 代表性并发测试对象（10 件）

从 22 件 v1.0.0 Skill 中选 10 件代表性对象进行并发阶梯加压：

| Skill | 选取理由 |
| ----- | -------- |
| S-00-001 | 文档解析（I/O 模拟） |
| S-00-003 | 向量检索（CPU 密集） |
| S-01-002 | DAG 拓扑（组合编排） |
| S-03-001 | checklist 遍历（循环密集） |
| S-04-001 | 正则扫描（模式匹配） |
| S-04-003 | z-score 异常检测（数值计算） |
| S-05-002 | 加权相似匹配（数值计算） |
| S-06-001 | 聚合+排序（数据密集） |
| S-07-001 | 线性回归（数值计算） |
| S-08-002 | 骨架闭合检查（逻辑判断） |

---

## 四、benchmark_v2.py 扩展规格

### 4.1 扩展点清单

| 扩展项 | 说明 | 新增字段 |
| ------ | ---- | -------- |
| 冷热分离采样 | 首次调用单独统计，后续调用单独统计 | cold_p95_ms, hot_p95_ms |
| 并发阶梯加压 | ThreadPoolExecutor 4 阶梯 | concurrency_p95_at_1, _at_max4, _at_max2, _at_max |
| 资源采样 | psutil + tracemalloc 集成 | peak_memory_mb, cpu_usage_percent, exceeds_budget |
| managed 池 I/O | 扩展 workload 含真实 I/O（阶段二） | io_included: true/false |
| 输出格式 | v1.1.0 扩展字段 | schema: "yyc3-perf/v1.1" |

### 4.2 输出 JSON 格式（v1.1）

```json
{
  "schema": "yyc3-perf/v1.1",
  "test_date": "2026-10-XX",
  "environment": {
    "python": "3.12.8",
    "os": "darwin arm64",
    "process": "独立测试进程",
    "libs": {"psutil": "X.X.X", "tracemalloc": "builtin"}
  },
  "method": {
    "cold_p95": "前 10 次调用 95 分位",
    "hot_p95": "后 90 次调用 95 分位",
    "success": "100 次批量成功率",
    "resource": "psutil+tracemalloc 20 次均值",
    "concurrency": "4 阶梯 × 100 次/阶梯"
  },
  "records": [
    {
      "skill_id": "S-00-001",
      "avg_ms": 0.009,
      "cold_p95_ms": 0.015,
      "hot_p95_ms": 0.010,
      "reported_p95_ms": 0.015,
      "success_rate": 1.0,
      "cpu_ms_per_call": 0.008,
      "peak_rss_mb": 18.8,
      "peak_memory_mb": 2.5,
      "cpu_usage_percent": 0.1,
      "exceeds_budget": false,
      "concurrency": {
        "declared_max": 50,
        "p95_at_1": 0.010,
        "p95_at_max4": 0.012,
        "p95_at_max2": 0.015,
        "p95_at_max": 0.020,
        "degradation_ratio": 2.0
      }
    }
  ]
}
```

### 4.3 与 v1.0.0 基线对比规则

| 指标 | v1.0.0 基线 | v1.1.0 扩展 | 对比方法 |
| ---- | ----------- | ----------- | -------- |
| avg_ms | 50 次均值 | 同（热运行 90 次均值） | 直接对比，恶化 >10 倍触发回归 |
| p95_ms | 50 次分布 95 分位 | max(cold_p95, hot_p95) | 取最劣值对比 |
| success_rate | 100 次批量 | 同 | <100% 触发分析 |
| cpu_ms_per_call | 20 次均值 | 同 | 直接对比 |
| peak_rss_mb | 进程峰值 | 同 | 直接对比 |
| peak_memory_mb | — | 单次调用峰值（tracemalloc） | 新增指标，无对比基线 |
| concurrency | — | 4 阶梯 | 新增指标，无对比基线 |

---

## 五、验收标准

### 5.1 采集完成验收

- [ ] 22 件 v1.0.0 Skill 全部完成 P95/稳定性/资源 3 项指标采集
- [ ] 10 件代表性 Skill 完成并发能力采集
- [ ] 数据格式符合 yyc3-perf/v1.1 schema
- [ ] 原始数据可复跑验证（同环境同种子复跑得到相同结果）
- [ ] 环境校验脚本通过（all_ok=true）

### 5.2 报告完成验收

- [ ] w9-w10-capture-report-2026-10.md 生成
- [ ] 与 v1.0.0 基线对比分析完成
- [ ] 隐患排查结论（有/无）
- [ ] 局限声明（未含 managed 池 I/O，阶段二扩展）

### 5.3 治理留痕

- [ ] compliance-master-ledger.json 追加 L-014 性能采集完成条目
- [ ] 执行日志更新 W9-W10 完成状态

---

**文档状态**: ✅ 起草完成，待 W9 启动
**执行周期**: W9-W10（2026-10）
**主责**: 格物·宗师（采集执行）+ 外部工程师（脚本开发）
**下一步**: W9 环境校验 + 脚本开发启动

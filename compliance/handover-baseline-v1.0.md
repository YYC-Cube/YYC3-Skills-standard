# 基线固化交接说明（v1.0.0 归档快照）

> 固化时间：2026-08-20 12:05 | 快照目录：compliance/archive-v1.0.0/（12 个证据文件）
> 性质：只读基准版本——后续版本迭代（v1.1+）以此为对比锚点，任何对快照的修改都视为基线破坏事件。

## 一、权限设置记录（可审计交接）

```bash
# 实际执行的命令（2026-08-20，zsh，注意本机 chmod 是 'chmod --preserve-root' 别名，须用 command chmod）
cd /Users/yanyu/Documents/AutoClaw/yyc3-skills-standard/compliance
command chmod 555 archive-v1.0.0                        # 目录：r-xr-xr-x
find archive-v1.0.0 -type f -exec command chmod 444 {} \;  # 文件：r--r--r--
# 验证（双写入测试均被拒）：
#   touch archive-v1.0.0/x  → permission denied ✅
#   echo x >> archive-v1.0.0/E-01-audit-result.json → permission denied ✅
# 解除只读（如确需更新基线，须走变更评审）：
#   command chmod 755 archive-v1.0.0 && find archive-v1.0.0 -type f -exec command chmod 644 {} \;
```

## 二、内容清单（六类归档物 → 12 文件）

| 归档类 | 文件 | SHA-256（前 16 位） |
|--------|------|--------------------|
| ① 校验脚本 | E-00-audit_skills.py（v2） | 0aa21d7997c4719d |
| ② 校验输出/台账 | E-01-audit-result.json / E-02-compliance-ledger.md | 6daa89d5248e56fb / 87f2bb75dc307b22 |
| ③ 修复日志 | E-03-fix-closure-log.md | （见 manifest） |
| ④ 抽检记录 | E-04-sampling-records.json / E-05-audit-v2-replay.json / E-06-gate-drill-record.json | （见 manifest） |
| ⑤ 条款矩阵 | E-07-clause-coverage-matrix.md | （见 manifest） |
| ⑤ 结项报告 | E-09-final-acceptance-report.md | （见 manifest） |
| ⑥ 性能基线 | E-12-perf-baseline-raw.json / E-13-perf-baseline-report.md | （见 manifest） |
| 前瞻 | E-11-v110-research-charter.md | （见 manifest） |

完整 256 位校验和见同目录 `manifest-sha256.txt`（本身亦为 444 只读）。

## 三、对比锚点用法（v1.1+ 迭代）

1. 性能对比：复跑 `python3 compliance/perf/benchmark.py`，对照 E-12/E-13——avg 恶化 >10× 或成功率 <100% 触发回归分析。
2. 条款对比：复跑 `python3 compliance/audit_skills.py`，对照 E-01——新增检查项导致的 FAIL 需在版本说明中登记。
3. 完整性校验：`cd archive-v1.0.0 && shasum -a 256 -c manifest-sha256.txt`——任何 OK→FAILED 变化即基线被篡改。

## 四、登记

本次基线固化事件已登记合规台账（见 compliance/compliance-master-ledger.json 第 L-001~L-004 条）：基线固化、性能基线归档、闭环规则 v1.0 发布、标准公告发布。

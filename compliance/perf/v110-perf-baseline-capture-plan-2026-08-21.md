<!--
  file: v110-perf-baseline-capture-plan-2026-08-21.md
  description: v1.1.0 性能门禁数据采集方案（草案 C 校准）
  author: 格物·宗师（标准迭代）+ 元启·天枢（规范维护）
  version: v1.0.0
  created: 2026-08-21
  updated: 2026-08-21
  status: draft
  tags: [v1.1.0],[performance],[baseline],[gate-capture],[C-series]
-->

# v1.1.0 性能门禁数据采集方案（草案 C 校准）

> 依据：v1.1.0 草案 C 评审纪要（YYC3-RV-2026-0821-01）第四章
> 性质：性能门禁数据采集方案，不改正式门禁，两季度后用数据校准阈值
> 采集周期：2026-09 ~ 2027-02（两个季度，对应阶段一 W9-W10 + 阶段二全周期）

---

## 一、采集目标

### 1.1 校准对象

| 指标 | 草案阈值（待校准） | 校准依据 |
| ---- | ------------------ | -------- |
| P95 响应时长 | L1 ≤ 3s / L2 ≤ 15s / L3 ≤ 120s | 两季度实测 P95 分布 |
| 稳定性（成功率） | 连续 7 天 ≥ 99% | 灰度期监控数据 |
| 资源占用 | 单次调用峰值内存 ≤ 声明预算；超限告警 | 运行时采样数据 |
| 并发能力 | 声明并发度下 P95 不劣化 >20% | 阶梯加压数据 |

### 1.2 采集范围

| 采集对象 | 数量 | 说明 |
| -------- | ---- | ---- |
| v1.0.0 现有 22 件 Skill | 22 | 纯逻辑层基线已采集，本方案扩展至含 I/O 场景 |
| v1.1.0 新增 M/T 条款相关 Skill | 预计 2-4 件 | 多模态 + 工具调用类 Skill |
| managed 池物理实现（S-00-001 等 11 件收编卡） | 11 | 含真实 I/O 与模型调用 |
| **合计** | **35-37 件** | — |

### 1.3 采集场景划分

| 场景 | 说明 | 统计口径 |
| ---- | ---- | -------- |
| 冷启动 | 进程首次加载后的首次调用 | 独立统计 P95 |
| 热运行 | 进程已加载后的稳态调用 | 独立统计 P95 |
| 串行负载 | 单请求顺序执行 | avg + P95 |
| 并发负载 | 阶梯加压（1 → max/4 → max/2 → max） | 各阶梯 P95 |
| 长尾观测 | 持续 7 天 × 100 次/日 | 成功率 + P99 |

---

## 二、采集方法规范

### 2.1 P95 响应时长采集

#### 2.1.1 测试样本规模

| 层级 | 最小样本数 | 采样方法 | 说明 |
| ---- | ---------- | -------- | ---- |
| L1 | 100 次 | 串行实测 | 含冷启动 10 次 + 热运行 90 次 |
| L2 | 100 次 | 串行实测 | 同上 |
| L3 | 30 次 | 串行实测 | L3 场景含人工介入节点，仅统计系统执行段 |

#### 2.1.2 统计口径

```python
# P95 计算方法
samples = sorted(latency_samples)  # 升序
p95_index = int(len(samples) * 0.95)  # 95 分位索引
p95 = samples[p95_index]

# 冷启动/热运行分别统计
cold_p95 = percentile(cold_samples, 95)
hot_p95 = percentile(hot_samples, 95)
reported_p95 = max(cold_p95, hot_p95)  # 取最劣值上报
```

#### 2.1.3 人工介入节点处理

L3 场景含人工审批/确认节点时：

| 节点类型 | 处理方式 | 说明 |
| -------- | -------- | ---- |
| 自动执行段 | 计入响应时长 | 系统执行时间 |
| 人工审批等待 | 扣除 | 从输入到人工介入前 + 人工介入后到输出 |
| 人工操作耗时 | 扣除 | 仅统计系统侧时间 |

记录字段：`{total_duration, auto_segments_sum, human_wait_sum, reported_p95}`

### 2.2 稳定性（成功率）采集

#### 2.2.1 采集窗口

| 窗口 | 周期 | 采集方式 |
| ---- | ---- | -------- |
| 日窗口 | 连续 7 天 | 每日 100 次调用，统计成功率 |
| 周窗口 | 连续 4 周 | 每周汇总，识别异常日 |
| 灰度窗口 | 灰度发布期（≥7 天） | 全量调用统计 |

#### 2.2.2 成功率计算

```python
# 成功率统计口径
success_count = total_invocations - failed_invocations
# 排除项：输入非法（E-INP）导致的失败不计入失败数
excluded_failures = count_errors(code="E-INP")
adjusted_success_rate = (success_count + excluded_failures) / total_invocations
```

#### 2.2.3 告警阈值

| 条件 | 告警级别 | 处理 |
| ---- | -------- | ---- |
| 单日成功率 < 95% | P1 | 提前告警，调查根因 |
| 7 天累计成功率 < 99% | P0 | 门禁不通过，不可发布 |
| 连续 3 日成功率 < 97% | P1 | 趋势告警，预防性介入 |

### 2.3 资源占用采集

#### 2.3.1 元数据字段扩展

```yaml
skill.resource_budget:
  type: object
  required: false
  description: "Skill 资源预算声明"
  properties:
    memory_mb:
      type: number
      description: "单次调用峰值内存预算（MB）"
    cpu_cores:
      type: number
      description: "CPU 核心数预算"
    gpu_memory_mb:
      type: number
      required: false
      description: "GPU 显存预算（多模态 Skill 必填）"
```

#### 2.3.2 采样方法

```python
import psutil
import tracemalloc

def capture_resource_usage(skill_invocation):
    tracemalloc.start()
    process = psutil.Process()
    cpu_before = process.cpu_percent()
    
    result = skill_invocation()  # 执行 Skill
    
    cpu_after = process.cpu_percent()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    return {
        "peak_memory_mb": peak / 1024 / 1024,
        "cpu_usage_percent": cpu_after - cpu_before,
        "exceeds_budget": peak > declared_budget_bytes
    }
```

#### 2.3.3 预算阈值草案

| 层级 | 默认 memory_mb | 默认 cpu_cores | 多模态额外预算 |
| ---- | -------------- | -------------- | -------------- |
| L1 | 50 MB | 0.5 | — |
| L2 | 256 MB | 1.0 | +512 MB（图像）/ +256 MB（音频） |
| L3 | 512 MB | 2.0 | +1024 MB（视频） |

#### 2.3.4 超限处理

| 场景 | 告警级别 | 处理 |
| ---- | -------- | ---- |
| 单次超限 | P1 | 记录 + 告警 |
| 连续 3 次超限 | P0 | 升级为 P0，强制优化 |
| 持续超限（7 天内 >50% 调用） | P0 | 门禁不通过 |

### 2.4 并发能力采集

#### 2.4.1 元数据字段扩展

```yaml
skill.concurrency:
  type: object
  required: false
  description: "Skill 并发能力声明"
  properties:
    declared_max:
      type: integer
      description: "声明最大并发度"
    degradation_threshold:
      type: number
      default: 1.2
      description: "P95 劣化阈值（相对单并发）"
```

#### 2.4.2 阶梯加压序列

```python
# 阶梯加压序列
pressure_levels = [1, declared_max // 4, declared_max // 2, declared_max]

for level in pressure_levels:
    with ThreadPoolExecutor(max_workers=level) as executor:
        futures = [executor.submit(skill_invocation) for _ in range(100)]
        latencies = [f.result().duration for f in futures]
        p95_at_level = percentile(latencies, 95)
    
    # 不劣化 >20% 判定
    if p95_at_level > single_concurrency_p95 * 1.2:
        record_degradation(level, p95_at_level)
```

#### 2.4.3 默认并发度草案

| 层级 | 默认 declared_max | 说明 |
| ---- | ----------------- | ---- |
| L1 | 50 | 原子工具可高并发 |
| L2 | 10 | 领域能力中等并发 |
| L3 | 3 | 场景编排低并发 |

---

## 三、采集执行计划

### 3.1 阶段一 W9-W10（2026-10）

| 周期 | 采集项 | 对象 | 方法 | 交付物 |
| ---- | ------ | ---- | ---- | ------ |
| W9 | P95 响应时长（首批） | 22 件 v1.0.0 Skill | 冷启动+热运行各 100 次 | 10 月 P95 基线数据 |
| W9 | 资源占用（首批） | 22 件 v1.0.0 Skill | psutil+tracemalloc 采样 | 10 月资源基线数据 |
| W10 | 并发能力（首批） | 10 件代表性 Skill | 阶梯加压 | 10 月并发基线数据 |
| W10 | 稳定性（首批） | 灰度发布期 Skill | 7 天 × 100 次/日 | 10 月稳定性数据 |

### 3.2 阶段二全周期（2027-Q1）

| 周期 | 采集项 | 对象 | 方法 | 交付物 |
| ---- | ------ | ---- | ---- | ------ |
| W1-W4 | P95 响应时长（扩展） | managed 池 11 件 + v1.1.0 新增 Skill | 含 I/O 与模型调用 | Q1 P95 扩展数据 |
| W1-W6 | 稳定性（持续） | 灰度发布期 Skill | 7 天 × 100 次/日 | Q1 稳定性数据 |
| W7-W8 | 并发能力（扩展） | managed 池 11 件 | 阶梯加压 | Q1 并发扩展数据 |
| W9-W10 | 两季度数据汇总 | 全部采集对象 | 数据校准分析 | 阈值校准报告 |
| W11-W12 | 阈值校准 | — | 基于 Q1+Q2 数据 | v1.1.0 正式门禁阈值 |

### 3.3 采集工具

| 工具 | 用途 | 状态 |
| ---- | ---- | ---- |
| `compliance/perf/benchmark.py` | v1.0.0 基线压测脚本 | 已有，需扩展 |
| `compliance/perf/benchmark_v2.py` | v1.1.0 扩展压测（含冷热分离/并发/资源） | 待开发 |
| `psutil` | 进程资源采样 | 第三方库 |
| `tracemalloc` | 内存峰值追踪 | Python 标准库 |
| `concurrent.futures.ThreadPoolExecutor` | 并发加压 | Python 标准库 |

### 3.4 benchmark.py 扩展点

| 扩展项 | 说明 | 影响范围 |
| ------ | ---- | -------- |
| 冷热分离采样 | 首次调用单独统计，后续调用单独统计 | 采样逻辑 |
| 并发阶梯加压 | 新增 ThreadPoolExecutor 模式 | 新增函数 |
| 资源采样 | 新增 psutil/tracemalloc 集成 | 新增函数 |
| managed 池 I/O | 扩展 workload 含真实 I/O 调用 | skill_workload() 扩展 |
| 输出格式 | 新增 cold_p95/hot_p95/concurrency/resource 字段 | 输出 JSON |

---

## 四、数据校准规则

### 4.1 阈值校准方法

| 指标 | 校准公式 | 说明 |
| ---- | -------- | ---- |
| P95 阈值 | `草案阈值 × (1 + 安全余量)` | 安全余量根据数据分布确定 |
| 稳定性阈值 | 保持 99%（数据验证是否可达成） | 不放宽 |
| 资源预算 | `实测 P95 × 1.5` | 50% 余量 |
| 并发劣化 | 保持 20%（数据验证是否合理） | 不放宽 |

### 4.2 校准决策矩阵

| 实测数据 vs 草案阈值 | 决策 | 说明 |
| -------------------- | ---- | ---- |
| 实测 P95 < 草案阈值 × 50% | 收紧阈值 | 草案过宽松 |
| 实测 P95 在草案阈值 × 50%-90% | 维持草案 | 草案合理 |
| 实测 P95 在草案阈值 × 90%-100% | 维持草案 + 监控 | 临界，需持续观测 |
| 实测 P95 > 草案阈值 | 放宽阈值（附说明）或优化 Skill | 草案过严 |

### 4.3 v1.0.0 基线参考

依据 `compliance/perf/perf-baseline-report-v1.0.md`：

| 指标 | v1.0.0 实测（纯逻辑层） | 草案阈值 | 余量评估 |
| ---- | ----------------------- | -------- | -------- |
| 最高 P95 | 0.42 ms（S-00-003 向量检索） | L1 ≤ 3s | 余量 7000+ 倍 |
| 最低成功率 | 100%（22/22） | ≥ 99% | 满足 |
| 内存峰值 | 19.5 MB | L1 ≤ 50 MB | 余量 2.5 倍 |
| CPU 占用 | 0.36 ms/次 | — | 极低 |

**局限声明**：v1.0.0 基线为纯逻辑层，未含 managed 池物理实现的 I/O 与模型调用开销。本方案 W9-W10 扩展采集将覆盖此局限。

---

## 五、数据归档与版本管理

### 5.1 数据归档路径

```
compliance/perf/
├── baseline-raw.json              # v1.0.0 基线（已有）
├── benchmark.py                    # v1.0.0 压测脚本（已有）
├── perf-baseline-report-v1.0.md    # v1.0.0 报告（已有）
├── v110-capture-plan-2026-08-21.md # 本方案
├── w9-w10-capture-2026-10.json     # 阶段一 W9-W10 采集数据（待生成）
├── q1-capture-2027-02.json         # 阶段二 Q1 采集数据（待生成）
└── threshold-calibration-2027-02.md # 阈值校准报告（待生成）
```

### 5.2 版本管理

| 版本 | 内容 | 生成时间 |
| ---- | ---- | -------- |
| v1.0 | v1.0.0 基线（22 件纯逻辑层） | 2026-08-20（已有） |
| v1.1-rc1 | 阶段一 W9-W10 首批数据 | 2026-10（待生成） |
| v1.1-rc2 | 阶段二 Q1 扩展数据 | 2027-02（待生成） |
| v1.1-final | 阈值校准报告 + 正式门禁 | 2027-02 末（待生成） |

### 5.3 复现性要求

- 采集脚本须固定随机种子（对齐 v1.0.0 benchmark.py 做法）
- 环境信息须完整记录（Python 版本、OS、CPU、内存）
- 原始数据须可复跑验证（任何验收方可复跑同一脚本对比）

---

## 六、验收标准

### 6.1 采集完成验收

- [ ] 阶段一 W9-W10：22 件 v1.0.0 Skill 全部完成 4 项指标采集
- [ ] 阶段二 Q1：managed 池 11 件 + v1.1.0 新增 Skill 全部完成采集
- [ ] 数据格式符合 schema 规范
- [ ] 原始数据可复跑验证

### 6.2 阈值校准验收

- [ ] 基于 ≥2 季度数据完成校准分析
- [ ] 每项指标给出校准后阈值 + 校准依据
- [ ] 校准报告经格物·宗师签字
- [ ] 校准后阈值纳入 v1.1.0 正式门禁（走规范 5.1 流程）

---

**方案状态**: ✅ 起草完成，待执行
**执行周期**: 2026-09 ~ 2027-02（两季度）
**主责**: 格物·宗师（采集执行 + 阈值校准）
**协助**: 外部工程师（benchmark.py v2 扩展开发）
**下一步**: 阶段一 W9-W10 启动首批采集

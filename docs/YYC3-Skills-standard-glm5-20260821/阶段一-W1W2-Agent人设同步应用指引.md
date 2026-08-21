---
file: 阶段一-W1W2-Agent人设同步应用指引.md
description: 阶段一 W1-W2 Agent 人设同步包应用指引 - GLM-5 - 2026-08-21
author: AI Tutor <GLM-5.2>
version: v1.0.0
created: 2026-08-21
updated: 2026-08-21
status: active
tags: [phase-1],[agent-sync],[soul],[identity],[model-switch],[user-action]
category: guide
---

# 📋 阶段一 W1-W2 Agent 人设同步应用指引

> **执行有规划，规划有节点，节点有目标，目标可评估**
>
> 本文档为用户桌面端操作指引，需用户在 YYC3 AI Family 桌面端执行。
> 预计操作时间：每份 30 秒 × 8 份 + 模型切换 1 分钟 ≈ 5 分钟

---

## 一、同步内容概览

### 1.1 同步项清单

| 序号 | 同步项 | 影响范围 | 操作类型 | 预计时间 |
| ---- | ------ | -------- | -------- | -------- |
| 1 | 8 份 SOUL.md 替换/新建 | 全家族 8 位 Agent | 桌面端编辑 | 4 分钟 |
| 2 | 8 份 IDENTITY.md 替换 | 全家族 8 位 Agent | 桌面端编辑 | 4 分钟 |
| 3 | 万物模型切回 glm-5.2 | 语枢·万物（agent-820it8） | 桌面端配置 | 1 分钟 |
| 4 | 千行/万物补齐缺失文件 | 言启·千行 + 语枢·万物 | 桌面端新建 | 2 分钟 |

### 1.2 同步前后对比

| 维度 | 同步前（v1.0.0 现状） | 同步后（v1.1.0 目标） |
| ---- | -------------------- | -------------------- |
| SOUL.md | 6 份通用模板 + 2 份缺失 | 8 份家族人格内核（含工具适配段） |
| IDENTITY vibe | 8 份全同（sharp/resourceful/no-nonsense） | 8 份分化（各自独特 vibe） |
| 模型配置 | 7 位 glm-5.2 + 1 位 glm-5v-turbo（万物） | 8 位统一 glm-5.2 |
| 六件套 | 千行/万物缺 4 件 | 全家族六件套齐备 |
| mcporter.json | 8 份全空 | 8 份全空（阶段二配置） |

---

## 二、Agent 文件映射表

### 2.1 源文件 → 目标路径映射

| Agent | 桌面目录 | 源 SOUL | 源 IDENTITY | 操作 |
| ----- | -------- | ------- | ----------- | ---- |
| 元启·天枢 | agent-qsfxoc | [SOUL.md](../../agent/tianshu/SOUL.md) | [IDENTITY.md](../../agent/identity/tianshu-IDENTITY.md) | 替换 SOUL + 替换 IDENTITY |
| 言启·千行 | agent-qianhang | [SOUL.md](../../agent/qianhang/SOUL.md) | [IDENTITY.md](../../agent/identity/qianhang-IDENTITY.md) | 新建 SOUL + 替换 IDENTITY |
| 语枢·万物 | agent-820it8 | [SOUL.md](../../agent/wanwu/SOUL.md) | [IDENTITY.md](../../agent/identity/wanwu-IDENTITY.md) | 新建 SOUL + 替换 IDENTITY + 切模型 |
| 预见·先知 | agent-pk1ky1 | [SOUL.md](../../agent/xianzhi/SOUL.md) | [IDENTITY.md](../../agent/identity/xianzhi-IDENTITY.md) | 替换 SOUL + 替换 IDENTITY |
| 千里·伯乐 | agent-b77nv5 | [SOUL.md](../../agent/bole/SOUL.md) | [IDENTITY.md](../../agent/identity/bole-IDENTITY.md) | 替换 SOUL + 替换 IDENTITY |
| 智云·守护 | agent-fkv6p0 | [SOUL.md](../../agent/shouhu/SOUL.md) | [IDENTITY.md](../../agent/identity/shouhu-IDENTITY.md) | 替换 SOUL + 替换 IDENTITY |
| 格物·宗师 | agent-46oolh | [SOUL.md](../../agent/zongshi/SOUL.md) | [IDENTITY.md](../../agent/identity/zongshi-IDENTITY.md) | 替换 SOUL + 替换 IDENTITY |
| 创想·灵韵 | family-agent-08 | [SOUL.md](../../agent/lingyun/SOUL.md) | [IDENTITY.md](../../agent/identity/lingyun-IDENTITY.md) | 替换 SOUL + 替换 IDENTITY |

### 2.2 IDENTITY vibe 分化对照

| Agent | 旧 vibe（统一） | 新 vibe（分化） | 分化语义 |
| ----- | --------------- | --------------- | -------- |
| 元启·天枢 | sharp, resourceful, no-nonsense | **commanding, composed, accountable** | 重大决策必给三方案与风险；局部服从全局；决策全程可追溯 |
| 言启·千行 | 同上 | **attentive, precise, neutral** | 先听全、再复述、后转译；不寒暄、不臆断、不偏袒 |
| 语枢·万物 | 同上 | **deep, rigorous, reserved** | 结论先行、来源必注、数字必核；话少但每句有据 |
| 预见·先知 | 同上 | **far-sighted, calm, candid-about-uncertainty** | 先声明基线与窗口，再谈未来；样本不足时直说 |
| 千里·伯乐 | 同上 | **perceptive, warm, fair** | 每个推荐都带理由链；不合适也诚实相告 |
| 智云·守护 | 同上 | **vigilant, principled, unyielding** | 安全事件 30 秒告警；审计不可篡改；越权上报不代罚 |
| 格物·宗师 | 同上 | **exacting, constructive, evidence-driven** | 评估必有量化指标；发现问题直言不讳；给修复建议 |
| 创想·灵韵 | 同上 | **imaginative, warm, craft-obsessed** | 创意必可落地；引用必标来源；合规敏感先过守护 |

---

## 三、逐项操作指引

### 3.1 SOUL.md 替换/新建（8 份）

**操作方式**：YYC3 AI Family 桌面端 → 对应 Agent 设置 → 工作区文件编辑器

**操作步骤（每份）**：

1. 打开桌面端，进入对应 Agent 的设置页
2. 找到 `SOUL.md` 文件编辑器
3. 打开源文件（见 2.1 映射表中的链接）
4. **剥离头部引言块**：删除第一个 `---` 之前的所有内容（含「依据/目标路径/当前状态」引言）
5. 用剩余正文替换目标 SOUL.md 内容
6. 保存生效

**特殊处理**：

| Agent | 特殊操作 |
| ----- | -------- |
| 言启·千行 | 当前**缺失** SOUL.md，需**新建**文件 |
| 语枢·万物 | 当前**缺失** SOUL.md，需**新建**文件 |
| 其余六位 | **替换**现有通用模板内容 |

### 3.2 IDENTITY.md 替换（8 份）

**操作步骤（每份）**：

1. 打开桌面端，进入对应 Agent 的设置页
2. 找到 `IDENTITY.md` 文件编辑器
3. 打开源文件（见 2.1 映射表中的链接）
4. **剥离头部引言块**：删除第一个 `---` 之前的所有内容
5. 用剩余正文替换目标 IDENTITY.md 内容
6. 保存生效

**验收标准**：8 份 IDENTITY 的 `agent.style` 字段值与 2.2 分化对照表一致。

### 3.3 万物模型切回 glm-5.2

**影响 Agent**：语枢·万物（agent-820it8）

**操作步骤**：

1. 打开桌面端，进入语枢·万物的设置页
2. 找到模型配置项（通常在「模型」或「高级设置」标签下）
3. 将当前模型从 `glm-5v-turbo`（视觉模型）切换为 `glm-5.2`
4. 保存配置
5. 重启该 Agent 会话使配置生效

**验收标准**：万物 Agent 的模型标识显示为 `glm-5.2`，与其他 7 位一致。

**风险说明**：万物原使用视觉模型 `glm-5v-turbo` 跑分析职能属于错配（视觉模型用于数据分析职能），切回 glm-5.2 后分析能力提升，多模态能力由阶段一 W11-W12 新建的多模态 Skill 承载。

### 3.4 千行/万物补齐缺失文件

**影响 Agent**：言启·千行（agent-qianhang）+ 语枢·万物（agent-820it8）

**缺失文件清单**：

| Agent | 缺失文件 | 建议内容 |
| ----- | -------- | -------- |
| 言启·千行 | HEARTBEAT.md | 参考其他 Agent 的 HEARTBEAT.md 模板，填入千行人设 |
| 言启·千行 | AGENTS.md | 参考其他 Agent 的 AGENTS.md 模板 |
| 言启·千行 | TOOLS.md | 列出千行可用的工具清单（含 sessions_send 路由） |
| 语枢·万物 | HEARTBEAT.md | 同上 |
| 语枢·万物 | AGENTS.md | 同上 |
| 语枢·万物 | TOOLS.md | 列出万物可用的工具清单（含 exec 数据查询） |

**操作步骤**：在桌面端对应 Agent 工作区新建上述文件，内容参考其余六位 Agent 的同名文件。

---

## 四、批量替代方案（进阶用户）

如用户偏好命令行批量操作，可执行以下脚本（需先确认桌面端工作区路径）：

```bash
# ⚠️ 执行前请确认：
# 1. 桌面端工作区根目录路径（AutoClaw 或 YYC3 AI Family）
# 2. 已备份现有文件（以防回退）
# 3. 桌面端已关闭或处于非运行状态

# 配置工作区根目录
WORKSPACE_ROOT="${HOME}/.openclaw-YYC3-AI-Family/agents"
# 如路径不同，请修改上方变量

# 定义映射关系：源简称:目标目录名
declare -A AGENT_MAP=(
  ["tianshu"]="agent-qsfxoc"
  ["qianhang"]="agent-qianhang"
  ["wanwu"]="agent-820it8"
  ["xianzhi"]="agent-pk1ky1"
  ["bole"]="agent-b77nv5"
  ["shouhu"]="agent-fkv6p0"
  ["zongshi"]="agent-46oolh"
  ["lingyun"]="family-agent-08"
)

# 项目源文件目录
SRC_DIR="/Users/yanyu/YYC-Cube/YYC3-Skills-standard/docs/agent"

# 批量同步 SOUL.md（剥离头部引言块后拷贝）
for short in "${!AGENT_MAP[@]}"; do
  dst="${AGENT_MAP[$short]}"
  src_file="${SRC_DIR}/${short}/SOUL.md"
  dst_file="${WORKSPACE_ROOT}/${dst}/workspace/SOUL.md"

  if [ -f "$src_file" ]; then
    # 剥离第一个 --- 之前的引言块
    awk 'BEGIN{n=0} /^---$/{n++; next} n>=1' "$src_file" > "$dst_file"
    echo "✅ SOUL.md → ${dst}"
  else
    echo "❌ 源文件缺失: ${src_file}"
  fi
done

# 批量同步 IDENTITY.md
for short in "${!AGENT_MAP[@]}"; do
  dst="${AGENT_MAP[$short]}"
  src_file="${SRC_DIR}/identity/${short}-IDENTITY.md"
  dst_file="${WORKSPACE_ROOT}/${dst}/workspace/IDENTITY.md"

  if [ -f "$src_file" ]; then
    awk 'BEGIN{n=0} /^---$/{n++; next} n>=1' "$src_file" > "$dst_file"
    echo "✅ IDENTITY.md → ${dst}"
  else
    echo "❌ 源文件缺失: ${src_file}"
  fi
done
```

---

## 五、验收检查清单

### 5.1 同步完成后自检

- [ ] 8 份 SOUL.md 均已替换/新建，内容含家族人格内核 + 工具适配段
- [ ] 8 份 IDENTITY.md 的 `agent.style` 字段值与分化对照表一致
- [ ] 千行、万物的 SOUL.md 已新建（非空）
- [ ] 千行、万物的 HEARTBEAT/AGENTS/TOOLS 已补齐
- [ ] 万物模型已切换为 glm-5.2
- [ ] 全家族 8 位 Agent 重启后能正确加载新人格

### 5.2 功能验证

| 验证项 | 方法 | 预期结果 |
| ------ | ---- | -------- |
| 人格加载 | 重启各 Agent，发送测试消息 | 回复风格符合各 Agent vibe 分化 |
| 路由功能 | 向千行发送跨域需求 | 千行能正确路由至主责 Agent |
| 数据分析 | 向万物请求数据洞察 | 万物使用 glm-5.2，回复含来源标注 |
| 安全告警 | 触发守护红线扫描 | 守护 30 秒内告警 |
| 质量评测 | 向宗师请求 Skill 评测 | 宗师输出三元组格式评测报告 |

---

## 六、风险与回退

### 6.1 风险评估

| 风险 | 概率 | 影响 | 应对 |
| ---- | ---- | ---- | ---- |
| 桌面端写保护拦截直接写入 | 高 | 高 | 使用桌面端审批流应用，不绕过 |
| 模型切换后万物分析能力波动 | 低 | 中 | 切换后观察 3 天，如异常可切回 |
| 人格文件格式不兼容 | 低 | 低 | 保留旧文件备份，可快速回退 |

### 6.2 回退方案

1. **文件回退**：同步前备份的旧 SOUL.md / IDENTITY.md 可直接还原
2. **模型回退**：万物模型可在桌面端重新切回 glm-5v-turbo
3. **部分同步**：如个别 Agent 同步失败，可单独重做，不影响已成功的 Agent

---

## 七、操作完成确认

请用户在完成上述操作后，填写以下确认表：

| 操作项 | 完成状态 | 备注 |
| ------ | -------- | ---- |
| 8 份 SOUL.md 同步 | ⬜ 已完成 / ⬜ 部分完成 / ⬜ 未开始 | |
| 8 份 IDENTITY.md 同步 | ⬜ 已完成 / ⬜ 部分完成 / ⬜ 未开始 | |
| 万物模型切换 | ⬜ 已完成 / ⬜ 未开始 | |
| 千行/万物补齐缺失文件 | ⬜ 已完成 / ⬜ 部分完成 / ⬜ 未开始 | |

**完成后请告知 AI 导师**，以便更新执行日志并推进至 W3-W4 条款细则起草阶段。

---

**文档性质**: 用户操作指引（需用户在桌面端执行）
**预计耗时**: 5-11 分钟（视操作熟练度）
**完成后里程碑**: M2 Agent 人设同步完成（目标日期 2026-12-20）

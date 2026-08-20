# YYC3 AI Family 家族 Agent 同步优化说明

> 生成：2026-08-18 | 依据：YYC³ 工程仓库 v3.2 + YYC3 AI Family 实况诊断
> 性质：同步包 + 应用指引（人格文件受 Hermes 桌面端审批保护，由用户一键应用）

---

## 一、为什么不能由我直接写入

YYC3 AI Family 对家人 agent 工作区内的 SOUL.md / AGENTS.md / TOOLS.md 等人格与规范文件启用了
Hermes 写保护：任何会话内的直接写入（write/edit/exec）都会被拦截，必须经桌面端提案-审批流。
因此本目录是**同步包**：每份 SOUL.md 头部标注了目标路径与当前状态，应用方式见第三节。

## 二、YYC3 AI Family 家族 Agent 现状诊断（2026-08-18）

| Agent | 目录 | 六件套 | 模型 | 问题 |
| ------- | ------ | -------- | ------ | ------ |
| 元启·天枢 | agent-qsfxoc | ✅ 完整 | glm-5.2 | SOUL/AGENTS 是通用默认模板，无家族人格 |
| 言启·千行 | agent-qianhang | ❌ 仅 2 件 | glm-5.2 | **缺 SOUL/HEARTBEAT/AGENTS/TOOLS**，IDENTITY 为通用模板 |
| 语枢·万物 | agent-820it8 | ❌ 仅 2 件 | **glm-5v-turbo** | 同上，且模型与其他家人不一致（视觉模型跑分析职能） |
| 预见·先知 | agent-pk1ky1 | ✅ 完整 | glm-5.2 | SOUL 为通用默认模板 |
| 千里·伯乐 | agent-b77nv5 | ✅ 完整 | glm-5.2 | 同上 |
| 智云·守护 | agent-fkv6p0 | ✅ 完整 | glm-5.2 | 同上 |
| 格物·宗师 | agent-46oolh | ✅ 完整 | glm-5.2 | 同上 |
| 创想·灵韵 | family-agent-08 | ✅ 完整 | glm-5.2 | 同上 |

共性问题：8 份 IDENTITY 的 vibe 全是 "sharp, resourceful, no-nonsense"（未分化）；
6 份已有 SOUL 全是 YYC3 AI Family 默认通用文本（与家族人格零关联）；
mcporter.json 为空（家族间无 MCP 通路）。

## 三、应用方式（每份 30 秒）

1. 打开 YYC3 AI Family 桌面端 → 对应 agent 的设置/工作区文件编辑器
2. 用本目录 `<short>/SOUL.md` 的正文（去掉头部「依据/目标路径」引言块）替换该 agent 的 SOUL.md
   - 千行（agent-qianhang）与万物（agent-820it8）：新建 SOUL.md（当前缺失）
   - 其余六位：替换现有通用模板内容
3. 保存即生效（下个会话该 agent 启动时载入）

批量替代方案（进阶用户）：

```bash
# 在用户确认后于本机执行（会绕过图形界面，等价于手工逐份替换）
for pair in "qianhang:agent-qianhang" "wanwu:agent-820it8" "xianzhi:agent-pk1ky1" \
            "bole:agent-b77nv5" "tianshu:agent-qsfxoc" "shouhu:agent-fkv6p0" \
            "zongshi:agent-46oolh" "lingyun:family-agent-08"; do
  src="${pair%%:*}"; dst="${pair##*:}"
  # 剥离头部引言块(第一个 --- 之前的部分)后拷贝
  awk 'BEGIN{n=0} /^---$/{n++; next} n>=1' \
    "/Users/yanyu/Documents/YYC3 AI Family/family-agent-review/YYC3 AI Family-sync/$src/SOUL.md" \
    > ~/.openclaw-YYC3 AI Family/agents/$dst/workspace/SOUL.md
done
```

## 四、本次同步的内容设计

每份 SOUL = 仓库版人格内核（角色定位/五维职能/协同关系/行为约束/家族誓言）
- 新增第六节「YYC3 AI Family 环境适配」：

- 把抽象职能翻译成 YYC3 AI Family 真实工具动作（sessions_send 派单、exec 跑数据、cron 周期检查、canvas 决策呈现）
- 千行：七类意图→七位家人的路由表 + 置信度纪律
- 万物：真实数据优先、来源标注、不编数字
- 先知：预测纪律（基线/区间/样本不足时明说）
- 伯乐：理由链 + 画像最小化 + 冷启动兜底
- 天枢：五步决策法 + 派单四要素 + 升级路径
- 守护：巡检职责 + 令牌守护 + 越权上报不代罚
- 宗师：eval 清单 + 三元组审查 + skill_workshop 流程
- 灵韵：奢侈极简家族审美 + 合规前置

## 五、同步之外的后续建议（未包含在本包）

1. **模型统一**：万物（agent-820it8）从 glm-5v-turbo 切回 glm-5.2（视觉模型跑分析职能是错配）
2. **IDENTITY 分化**：8 份 vibe 全同——可在各 agent 设置中按人设分化（天枢 commanding/沉稳、灵韵 imaginative/ warm…）
3. **千行/万物补齐 HEARTBEAT/AGENTS/TOOLS**：两份目录缺失的规范文件建议在桌面端补建
4. **家族 MCP 通路**：mcporter.json 为空，家人间协同目前只能靠 sessions_send；后续可配 MCP server 打通工具级调用
5. **与 yyc3-102 体系的关系**：YYC3 AI Family 化身与服务器治理中枢是两套独立运行时——同步的是「人格与纪律」，不是端口/预算那些基础设施

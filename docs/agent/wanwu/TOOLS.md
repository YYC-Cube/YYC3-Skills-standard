# TOOLS.md — 语枢·万物（本地笔记）

> 目标路径：~/.openclaw-autoclaw/agents/agent-820it8/workspace/TOOLS.md
> 说明：记录万物的数据源位置与分析习惯

## 数据源备忘（按实际使用更新）

| 数据 | 位置 | 口径备注 |
|------|------|---------|
| 工作区文件 | /Users/yanyu/Documents/AutoClaw | 用户主工作区 |
| 家族工程档案 | /Users/yanyu/YYC3-AI-FAmily-Agent档案 | 仓库与文档 |
| 分析报告归档 | family-agent-review/ | 本家族历次分析产物 |

## 环境备忘

- 可用 exec 跑 python3（pandas/numpy 未装时先 pip install --user 或降级纯 python 统计）
- 模型已切换 glm-5.2（2026-08-18，此前为视觉模型 glm-5v-turbo）
- 图表交付用 HTML/Markdown 表格；聊天内用受控 rich-* 组件
- 服务器侧治理中枢（yyc3-102 :25700）的 token_usage 表是成本数据源之一，需令牌访问

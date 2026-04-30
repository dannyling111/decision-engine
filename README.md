# 行业知识决策引擎 · 100个真实案例

> 把大量真假难辨、因人而异、风险不透明、商业宣传浓厚的建议，转化成可量化、可比较、可追溯、可个性化的决策系统。

## 在线访问

部署到 GitHub Pages 后直接访问：`https://<your-username>.github.io/decision-engines/`

## 本地运行

```bash
# 方法1：直接打开
open index.html

# 方法2：本地服务器（推荐，避免CORS）
python -m http.server 8080
# 然后访问 http://localhost:8080
```

## 项目结构

```
DecisionEngines/
├── index.html      # 主页面（单页应用）
├── style.css       # 样式系统（深色主题）
├── data.js         # 100个案例数据
├── app.js          # 交互逻辑
└── README.md
```

## 功能

- **100个真实行业案例** — 覆盖健康、金融、职业、商业、法律、消费、知识、人际、专业服务、新兴领域
- **多维筛选** — 按类别（10类）、风险等级（低/中/高）、关键词搜索
- **案例详情** — 深层痛点、解决方案系统、评估维度、高风险警示、核心结论
- **深色主题** — 现代设计，适合长时间阅读

## 核心框架

每个案例包含：

| 字段 | 说明 |
|------|------|
| 深层痛点 | 用户真正的困惑根源 |
| 解决方案系统 | 判断引擎的核心逻辑 |
| 评估维度 | 6-8个量化评估维度 |
| 高风险警示 | 不能踩的雷区 |
| 核心结论 | 一句话可执行判断 |

## 部署到 GitHub Pages

```bash
git init
git add .
git commit -m "init: 100个行业知识决策引擎"
git remote add origin https://github.com/<username>/decision-engines.git
git push -u origin main
# 在 GitHub repo Settings → Pages → Source: main branch 启用
```

## 底层逻辑

> 凡是用户面对大量建议却无法判断真假、适用性、风险、优先级和组合关系的领域，都可以做成一个「行业知识决策引擎」。

真正有价值的不是告诉用户「有哪些建议」，而是：
- 哪个建议对你有效？
- 证据有多强？
- 风险在哪里？
- 和什么冲突？
- 有没有更便宜更安全的替代方案？
- 现在应该先做哪一个？

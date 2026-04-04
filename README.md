# OpenClaw 使用数据监控面板

## 📊 系统概述

这是一个全面的OpenClaw使用数据监控系统，包含：
1. **数据收集器** - 自动收集各类使用指标
2. **可视化面板** - 美观的HTML仪表板
3. **定时任务** - 定期更新数据

---

## 🚀 快速开始

### 1. 手动运行数据收集
```bash
cd ~/.openclaw/workspace
python3 metrics/collector.py
```

### 2. 查看监控面板
打开 `metrics/dashboard.html` 文件（用浏览器直接打开）

### 3. 添加到定时任务（可选）
```bash
# 每6小时收集一次数据
crontab -e
# 添加:
0 */6 * * * /Users/xiaotianwu/.openclaw/workspace/metrics/run_collector.sh
```

---

## 📈 监控指标说明

### 核心指标
| 指标 | 说明 | 计算方式 |
|------|------|----------|
| 本周活跃天数 | 过去7天使用OpenClaw的天数 | 统计memory文件数量 |
| Skills总数 | 已安装的扩展技能数量 | 统计skills目录 |
| 自动化健康度 | 定时任务正常运行比例 | 健康任务/总任务 |
| 工作区大小 | 所有文件总大小 | 递归计算目录大小 |

### Skills分析
- 有文档：包含SKILL.md的skill
- 有脚本：包含scripts目录的skill
- 最近活跃：按最后修改时间排序

### 自动化任务监控
跟踪所有定时任务的状态：
- ✅ 正常：完全正常运行
- ⚠️ 降级：部分功能受限（如授权过期）
- ❌ 异常：任务失败或停止

---

## 🗂️ 文件结构

```
metrics/
├── collector.py           # 数据收集脚本
├── dashboard.html         # 可视化面板
├── run_collector.sh       # 定时运行脚本
├── collector.log          # 运行日志
├── latest.json            # 最新指标数据
└── metrics_YYYYMMDD.json  # 历史数据归档
```

---

## 🔧 自定义配置

编辑 `collector.py` 修改以下参数：

```python
# 修改工作区路径（如果不同）
collector = OpenClawMetricsCollector("/your/custom/path")

# 添加自定义指标
在 collect_all_metrics() 中添加新的收集方法
```

---

## 📊 数据可视化

面板包含：
1. **核心KPI卡片** - 一目了然的关键指标
2. **活跃度趋势图** - 7天使用趋势（Chart.js）
3. **Skills列表** - 最近活跃的技能
4. **自动化状态** - 定时任务健康度

---

## 🎯 使用建议

### 日常使用
1. 每天早上查看面板了解昨日活跃度
2. 关注自动化健康度，及时处理异常任务
3. 定期检查Skills使用情况，清理不用的skill

### 进阶分析
1. 对比不同时间段的活跃度变化
2. 分析哪些Skills使用频率最高
3. 根据数据优化自动化任务配置

---

## 🐛 故障排除

### 数据未更新
```bash
# 检查日志
cat metrics/collector.log

# 手动运行看报错
python3 metrics/collector.py
```

### 面板显示异常
- 确保 `metrics/latest.json` 存在
- 检查浏览器控制台是否有JS错误
- 尝试刷新页面

### 定时任务不执行
```bash
# 检查crontab是否配置正确
crontab -l

# 确保脚本有执行权限
chmod +x metrics/run_collector.sh
```

---

## 📝 更新计划

- [ ] 添加API调用量统计
- [ ] 集成飞书消息量统计（授权后）
- [ ] 添加Skills使用频率热力图
- [ ] 支持导出周报/月报PDF

---

**创建时间**: 2026-04-04
**版本**: v1.0.0
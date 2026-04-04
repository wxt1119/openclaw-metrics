# OpenClaw Web 监控面板

一个基于 Flask 的实时 Web 监控面板，随时通过浏览器查看 OpenClaw 使用数据。

---

## 🚀 快速启动

### 方式1: 一键启动（推荐）
```bash
cd ~/.openclaw/workspace/metrics
bash start.sh
```

### 方式2: 手动启动
```bash
cd ~/.openclaw/workspace/metrics
python3 app.py
```

---

## 📱 访问方式

启动后，可以通过以下地址访问：

- **本机访问**: http://localhost:5050
- **局域网访问**: http://你的IP:5050

手机/平板在同一WiFi下也能访问！

---

## ✨ 功能特性

### 实时监控
- ⚡ **30秒自动刷新** - 数据实时更新
- 🔄 **一键刷新按钮** - 手动刷新数据
- 📱 **响应式设计** - 手机/平板/电脑自适应

### 核心指标
- 📅 本周活跃天数
- 🛠️ Skills 总数
- ⚙️ 自动化健康度
- 💾 工作区大小

### 可视化图表
- 📈 7天活跃度趋势图
- 🔧 Top 5 活跃 Skills
- ⏰ 自动化任务状态看板

---

## 🔌 API 接口

### 获取当前指标
```bash
curl http://localhost:5050/api/metrics
```

### 刷新数据
```bash
curl -X POST http://localhost:5050/api/refresh
```

### 获取历史数据
```bash
curl http://localhost:5050/api/history
```

---

## 🛠️ 技术栈

- **后端**: Python Flask
- **前端**: HTML5 + CSS3 + JavaScript
- **图表**: Chart.js
- **数据**: 实时收集，JSON存储

---

## 📁 文件结构

```
metrics/
├── app.py                 # Flask 主应用
├── start.sh               # 启动脚本
├── templates/
│   └── dashboard.html     # 监控面板页面
├── latest.json            # 最新数据
└── README.md              # 本文件
```

---

## 🔧 自定义配置

修改 `app.py` 中的配置：

```python
WORKSPACE = Path("/your/custom/path")  # 修改工作区路径
app.run(host='0.0.0.0', port=5050)     # 修改端口
```

---

## 🐛 故障排除

### 端口被占用
```bash
# 查找占用5050端口的进程
lsof -i :5050

# 杀死进程
kill -9 <PID>
```

### 防火墙问题
如果局域网设备无法访问：
```bash
# macOS 允许防火墙
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --add $(which python3)
```

### 依赖安装失败
```bash
pip3 install --user flask
```

---

## 📝 更新日志

**v1.0.0** (2026-04-04)
- ✨ 初始版本发布
- 📊 实时数据监控
- 📱 响应式Web界面
- 🔄 自动刷新功能

---

## 🎯 后续计划

- [ ] 添加用户认证
- [ ] 支持更多历史数据分析
- [ ] 添加邮件/飞书通知
- [ ] 支持导出报表PDF

---

**作者**: 小天  
**创建时间**: 2026-04-04
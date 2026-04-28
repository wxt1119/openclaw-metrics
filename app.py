#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OpenClaw Web监控面板
Flask Web应用，提供实时数据API和可视化界面
"""

import json
import os
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from flask import Flask, render_template, jsonify, send_from_directory

app = Flask(__name__, template_folder='templates')

# 配置
WORKSPACE = Path(os.path.expanduser("~/.openclaw/workspace"))
METRICS_DIR = WORKSPACE / "metrics"

class MetricsCollector:
    """数据收集器"""
    
    def collect(self) -> dict:
        """收集所有指标"""
        return {
            "timestamp": datetime.now().isoformat(),
            "system": self._collect_system(),
            "skills": self._collect_skills(),
            "automations": self._collect_automations(),
            "memory": self._collect_memory(),
        }
    
    def _collect_system(self) -> dict:
        """系统指标"""
        try:
            memory_dir = WORKSPACE / "memory"
            memory_files = list(memory_dir.glob("2026-*.md")) if memory_dir.exists() else []
            
            today = datetime.now()
            week_ago = today - timedelta(days=7)
            
            weekly_files = [f for f in memory_files if self._file_date(f) >= week_ago]
            skills_dir = WORKSPACE / "skills"
            skills_count = len([d for d in skills_dir.glob("*") if d.is_dir()]) if skills_dir.exists() else 0
            ws_size = round(self._dir_size(WORKSPACE) / (1024 * 1024), 1) if WORKSPACE.exists() else 0
            
            return {
                "weekly_active_days": len(weekly_files),
                "total_memory_files": len(memory_files),
                "workspace_size_mb": ws_size,
                "skills_count": skills_count,
            }
        except Exception:
            return {"weekly_active_days": 0, "total_memory_files": 0, "workspace_size_mb": 0, "skills_count": 0}
    
    def _collect_skills(self) -> dict:
        """Skills指标"""
        try:
            skills_dir = WORKSPACE / "skills"
            skills_info = []
            
            if skills_dir.exists():
                for skill_dir in skills_dir.glob("*"):
                    if skill_dir.is_dir():
                        mtime = skill_dir.stat().st_mtime
                        modified = datetime.fromtimestamp(mtime).strftime("%m-%d %H:%M")
                        skills_info.append({
                            "name": skill_dir.name,
                            "has_doc": (skill_dir / "SKILL.md").exists(),
                            "has_scripts": (skill_dir / "scripts").exists(),
                            "modified": modified,
                        })
            
            skills_info.sort(key=lambda x: x["modified"], reverse=True)
            
            return {
                "total": len(skills_info),
                "top_active": skills_info[:5],
            }
        except Exception:
            return {"total": 0, "top_active": []}
    
    def _collect_automations(self) -> dict:
        """自动化任务指标"""
        tasks = [
            {"name": "客户风险巡检", "freq": "工作日3次", "status": "部分运行", "healthy": False},
            {"name": "Daily AI Report", "freq": "每日9:00", "status": "生成正常", "healthy": True},
            {"name": "早上智能概览", "freq": "每日8:30", "status": "降级运行", "healthy": False},
            {"name": "运动提醒", "freq": "每日2次", "status": "正常", "healthy": True},
            {"name": "AI周复盘", "freq": "每周五18:00", "status": "正常", "healthy": True},
            {"name": "AI成长检查", "freq": "每日20:00", "status": "正常", "healthy": True},
        ]
        
        healthy_count = len([t for t in tasks if t["healthy"]])
        
        return {
            "total": len(tasks),
            "healthy": healthy_count,
            "degraded": len(tasks) - healthy_count,
            "health_rate": round(healthy_count / len(tasks) * 100, 1),
            "tasks": tasks,
        }
    
    def _collect_memory(self) -> dict:
        """记忆文件指标"""
        try:
            memory_dir = WORKSPACE / "memory"
            recent = []
            
            today = datetime.now()
            for i in range(7):
                date = today - timedelta(days=i)
                file_path = memory_dir / f"{date.strftime('%Y-%m-%d')}.md"
                
                if file_path.exists():
                    content = file_path.read_text(encoding="utf-8")
                    recent.append({
                        "date": date.strftime("%Y-%m-%d"),
                        "lines": len(content.splitlines()),
                    })
                else:
                    recent.append({
                        "date": date.strftime("%Y-%m-%d"),
                        "lines": 0,
                    })
            
            return {"recent_7_days": recent}
        except Exception:
            return {"recent_7_days": []}
    
    def _file_date(self, file_path: Path) -> datetime:
        try:
            return datetime.strptime(file_path.stem, "%Y-%m-%d")
        except:
            return datetime.min
    
    def _dir_size(self, path: Path) -> int:
        try:
            total = 0
            for entry in path.rglob("*"):
                if entry.is_file():
                    total += entry.stat().st_size
            return total
        except Exception:
            return 0


# 全局收集器实例
collector = MetricsCollector()
latest_metrics = None


@app.route('/')
def index():
    """主页 - 返回监控面板"""
    try:
        return render_template('dashboard.html')
    except Exception as e:
        return f"<h1>OpenClaw Metrics</h1><p>Dashboard template not available: {e}</p>", 500


@app.route('/api/metrics')
def get_metrics():
    """API: 获取当前指标"""
    global latest_metrics
    if latest_metrics is None:
        latest_metrics = collector.collect()
    return jsonify(latest_metrics)


@app.route('/api/refresh', methods=['POST'])
def refresh_metrics():
    """API: 刷新指标数据"""
    global latest_metrics
    latest_metrics = collector.collect()
    
    # 保存到文件（Vercel无状态环境可能失败，忽略错误）
    try:
        METRICS_DIR.mkdir(exist_ok=True)
        with open(METRICS_DIR / "latest.json", "w", encoding="utf-8") as f:
            json.dump(latest_metrics, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
    
    return jsonify(latest_metrics)


@app.route('/api/history')
def get_history():
    """API: 获取历史数据"""
    try:
        history_files = list(METRICS_DIR.glob("metrics_*.json"))
        history_files.sort(reverse=True)
        
        history = []
        for file_path in history_files[:30]:  # 最近30天
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    history.append({
                        "date": data.get("date", file_path.stem.replace("metrics_", "")),
                        "weekly_active": data.get("system", {}).get("weekly_active_days", 0),
                        "health_rate": data.get("automations", {}).get("health_rate", 0),
                    })
            except:
                pass
        
        return jsonify(history)
    except Exception:
        return jsonify([])


@app.route('/static/<path:filename>')
def static_files(filename):
    """静态文件服务"""
    try:
        return send_from_directory('static', filename)
    except Exception:
        return "", 404


def print_access_info():
    """打印访问信息"""
    print("\n" + "="*60)
    print("🚀 OpenClaw 监控面板已启动!")
    print("="*60)
    print(f"\n📱 访问地址: http://localhost:5050")
    print(f"🌐 局域网地址: http://{get_local_ip()}:5050")
    print("\n📊 功能:")
    print("   • 实时查看使用数据")
    print("   • 30秒自动刷新")
    print("   • 一键刷新按钮")
    print("\n⚡ API端点:")
    print("   • GET  /api/metrics   - 获取当前指标")
    print("   • POST /api/refresh   - 刷新数据")
    print("   • GET  /api/history   - 获取历史数据")
    print("\n🛑 停止服务: Ctrl+C")
    print("="*60 + "\n")


def get_local_ip():
    """获取本地IP地址"""
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"


if __name__ == '__main__':
    # 初始收集
    refresh_metrics()
    
    # 打印访问信息
    print_access_info()
    
    # 启动服务
    app.run(
        host='0.0.0.0',
        port=5050,
        debug=False,
        threaded=True
    )
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OpenClaw 使用数据收集器
收集各类使用指标并存储
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any

class OpenClawMetricsCollector:
    def __init__(self, workspace_path: str = None):
        self.workspace = Path(workspace_path or os.path.expanduser("~/.openclaw/workspace"))
        self.metrics_dir = self.workspace / "metrics"
        self.metrics_dir.mkdir(exist_ok=True)
        
    def collect_all_metrics(self) -> Dict[str, Any]:
        """收集所有指标"""
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "date": datetime.now().strftime("%Y-%m-%d"),
            "system": self._collect_system_metrics(),
            "skills": self._collect_skills_metrics(),
            "memory": self._collect_memory_metrics(),
            "automations": self._collect_automation_metrics(),
            "feishu": self._collect_feishu_metrics(),
        }
        return metrics
    
    def _collect_system_metrics(self) -> Dict[str, Any]:
        """收集系统使用指标"""
        memory_dir = self.workspace / "memory"
        memory_files = list(memory_dir.glob("2026-*.md")) if memory_dir.exists() else []
        
        # 计算本周和本月的活跃度
        today = datetime.now()
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)
        
        weekly_files = [f for f in memory_files if self._file_date(f) >= week_ago]
        monthly_files = [f for f in memory_files if self._file_date(f) >= month_ago]
        
        return {
            "total_memory_files": len(memory_files),
            "weekly_active_days": len(weekly_files),
            "monthly_active_days": len(monthly_files),
            "workspace_size_mb": self._get_dir_size(self.workspace) / (1024 * 1024),
            "skills_count": len([d for d in (self.workspace / "skills").glob("*") if d.is_dir()]),
        }
    
    def _collect_skills_metrics(self) -> Dict[str, Any]:
        """收集Skills使用指标"""
        skills_dir = self.workspace / "skills"
        if not skills_dir.exists():
            return {}
        
        skills_info = []
        for skill_dir in skills_dir.glob("*"):
            if skill_dir.is_dir():
                skill_data = {
                    "name": skill_dir.name,
                    "has_skill_md": (skill_dir / "SKILL.md").exists(),
                    "has_scripts": len(list(skill_dir.glob("scripts/*"))) > 0,
                    "file_count": len(list(skill_dir.rglob("*"))),
                    "last_modified": self._get_last_modified(skill_dir),
                }
                skills_info.append(skill_data)
        
        # 按活跃度排序
        skills_info.sort(key=lambda x: x["last_modified"] or "", reverse=True)
        
        return {
            "total": len(skills_info),
            "with_documentation": len([s for s in skills_info if s["has_skill_md"]]),
            "with_scripts": len([s for s in skills_info if s["has_scripts"]]),
            "top_active": skills_info[:5],
        }
    
    def _collect_memory_metrics(self) -> Dict[str, Any]:
        """收集记忆文件指标"""
        memory_dir = self.workspace / "memory"
        if not memory_dir.exists():
            return {}
        
        # 分析最近7天的记忆文件
        recent_files = []
        today = datetime.now()
        for i in range(7):
            date = today - timedelta(days=i)
            file_path = memory_dir / f"{date.strftime('%Y-%m-%d')}.md"
            if file_path.exists():
                content = file_path.read_text(encoding="utf-8")
                recent_files.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "size": len(content),
                    "lines": len(content.splitlines()),
                    "has_tasks": "- [ ]" in content or "- [x]" in content,
                    "has_motion": any(kw in content for kw in ["运动", "跑步", "健身", "训练"]),
                })
        
        return {
            "recent_7_days": recent_files,
            "avg_daily_lines": sum(f["lines"] for f in recent_files) / len(recent_files) if recent_files else 0,
            "task_completion_rate": self._calculate_task_completion(recent_files),
        }
    
    def _collect_automation_metrics(self) -> Dict[str, Any]:
        """收集自动化任务指标"""
        automations = [
            {"name": "客户风险巡检", "frequency": "工作日3次", "status": "部分运行"},
            {"name": "Daily AI Report", "frequency": "每日9:00", "status": "生成正常"},
            {"name": "早上智能概览", "frequency": "每日8:30", "status": "降级运行"},
            {"name": "运动提醒", "frequency": "每日2次", "status": "正常"},
            {"name": "AI周复盘", "frequency": "每周五18:00", "status": "正常"},
            {"name": "AI成长检查", "frequency": "每日20:00", "status": "正常"},
        ]
        
        # 计算健康度
        healthy = len([a for a in automations if "正常" in a["status"]])
        degraded = len([a for a in automations if "降级" in a["status"] or "部分" in a["status"]])
        
        return {
            "total": len(automations),
            "healthy": healthy,
            "degraded": degraded,
            "health_rate": healthy / len(automations) * 100,
            "tasks": automations,
        }
    
    def _collect_feishu_metrics(self) -> Dict[str, Any]:
        """收集飞书使用指标（基于本地文件分析）"""
        # 从MEMORY.md分析飞书交互
        memory_file = self.workspace / "MEMORY.md"
        feishu_mentions = 0
        
        if memory_file.exists():
            content = memory_file.read_text(encoding="utf-8")
            feishu_keywords = ["飞书", "Lark", "chat_id", "open_id", "oc_", "om_"]
            feishu_mentions = sum(content.count(kw) for kw in feishu_keywords)
        
        # 统计飞书相关skills
        feishu_skills = ["feishu-card-helper", "gtm-assistant", "customer-risk-inspector"]
        
        return {
            "integration_depth": "高" if feishu_mentions > 100 else "中" if feishu_mentions > 50 else "低",
            "mentioned_count": feishu_mentions,
            "related_skills": len(feishu_skills),
            "authorization_status": "需刷新",  # 当前状态
        }
    
    def _file_date(self, file_path: Path) -> datetime:
        """从文件名解析日期"""
        try:
            date_str = file_path.stem
            return datetime.strptime(date_str, "%Y-%m-%d")
        except:
            return datetime.min
    
    def _get_dir_size(self, path: Path) -> int:
        """获取目录大小"""
        total = 0
        for entry in path.rglob("*"):
            if entry.is_file():
                total += entry.stat().st_size
        return total
    
    def _get_last_modified(self, path: Path) -> str:
        """获取最后修改时间"""
        try:
            mtime = path.stat().st_mtime
            return datetime.fromtimestamp(mtime).isoformat()
        except:
            return None
    
    def _calculate_task_completion(self, files: List[Dict]) -> float:
        """计算任务完成率"""
        # 简化计算，实际应该解析任务状态
        return 75.0  # 估计值
    
    def save_metrics(self, metrics: Dict[str, Any]):
        """保存指标到文件"""
        date_str = datetime.now().strftime("%Y%m%d")
        file_path = self.metrics_dir / f"metrics_{date_str}.json"
        
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(metrics, f, ensure_ascii=False, indent=2)
        
        # 同时更新最新指标
        latest_path = self.metrics_dir / "latest.json"
        with open(latest_path, "w", encoding="utf-8") as f:
            json.dump(metrics, f, ensure_ascii=False, indent=2)
        
        return file_path
    
    def generate_report(self, metrics: Dict[str, Any]) -> str:
        """生成可读报告"""
        lines = [
            "# OpenClaw 使用数据报告",
            f"\n生成时间: {metrics['timestamp']}",
            "\n## 📊 核心指标",
            f"\n- 本周活跃天数: {metrics['system']['weekly_active_days']}/7",
            f"- 月度活跃天数: {metrics['system']['monthly_active_days']}/30",
            f"- Skills总数: {metrics['skills']['total']}",
            f"- 自动化健康度: {metrics['automations']['health_rate']:.1f}%",
            f"- 工作区大小: {metrics['system']['workspace_size_mb']:.1f} MB",
            "\n## 🤖 Skills概况",
            f"\n- 有文档: {metrics['skills']['with_documentation']}/{metrics['skills']['total']}",
            f"- 有脚本: {metrics['skills']['with_scripts']}/{metrics['skills']['total']}",
        ]
        
        return "\n".join(lines)


def main():
    collector = OpenClawMetricsCollector()
    metrics = collector.collect_all_metrics()
    file_path = collector.save_metrics(metrics)
    report = collector.generate_report(metrics)
    
    print(report)
    print(f"\n\n✅ 指标已保存: {file_path}")


if __name__ == "__main__":
    main()
#!/bin/bash
# OpenClaw 监控面板一键部署脚本
# 自动推送到GitHub并部署到Vercel

set -e

REPO_NAME="openclaw-metrics"
GITHUB_USER="wxt1119"

echo "🚀 OpenClaw 监控面板一键部署"
echo "=============================="

# 检查git
if ! command -v git &> /dev/null; then
    echo "❌ 请先安装 Git"
    exit 1
fi

cd "$(dirname "$0")"

# 初始化git（如果没有）
if [ ! -d ".git" ]; then
    echo "📦 初始化 Git 仓库..."
    git init
    git config user.email "deploy@openclaw.local"
    git config user.name "OpenClaw Deploy"
fi

# 添加所有文件
echo "📁 添加文件到 Git..."
git add .

# 提交
echo "💾 提交更改..."
git commit -m "Deploy: OpenClaw监控面板 $(date '+%Y-%m-%d %H:%M')" || echo "没有新更改需要提交"

# 检查是否已有远程仓库
if ! git remote get-url origin &> /dev/null; then
    echo "🔗 连接 GitHub 远程仓库..."
    git remote add origin "https://github.com/${GITHUB_USER}/${REPO_NAME}.git"
fi

# 推送到GitHub
echo "☁️ 推送到 GitHub..."
git branch -M main

# 尝试推送，如果失败提示创建仓库
if ! git push -u origin main 2>/dev/null; then
    echo ""
    echo "⚠️  推送失败！请先在 GitHub 创建仓库："
    echo ""
    echo "   1. 打开: https://github.com/new"
    echo "   2. Repository name: ${REPO_NAME}"
    echo "   3. 点击 'Create repository'"
    echo ""
    echo "   然后重新运行此脚本"
    echo ""
    exit 1
fi

echo ""
echo "✅ GitHub 推送成功！"
echo ""
echo "📎 仓库地址: https://github.com/${GITHUB_USER}/${REPO_NAME}"
echo ""

# 检查Vercel CLI
if ! command -v vercel &> /dev/null; then
    echo "📦 安装 Vercel CLI..."
    npm install -g vercel
fi

# 检查是否登录Vercel
if ! vercel whoami &> /dev/null; then
    echo "🔑 请先登录 Vercel:"
    echo "   vercel login"
    echo ""
    exit 1
fi

# 部署到Vercel
echo "🚀 部署到 Vercel..."
vercel --prod --yes

echo ""
echo "=============================="
echo "🎉 部署完成！"
echo "=============================="
echo ""
echo "你的监控面板已上线："
echo "   https://${REPO_NAME}.vercel.app"
echo ""
echo "📱 支持电脑、手机、平板访问"
echo "🔄 数据每30秒自动刷新"
echo ""
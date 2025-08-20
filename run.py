#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能地图导航系统启动脚本
"""

import os
import sys
from dotenv import load_dotenv

def check_environment():
    """检查环境配置"""
    load_dotenv()
    
    # 检查必要的环境变量
    tencent_key = os.getenv('TENCENT_MAP_KEY')
    openai_key = os.getenv('OPENAI_API_KEY')
    
    print("🔍 检查环境配置...")
    
    if not tencent_key or tencent_key == 'your_tencent_map_key_here':
        print("❌ 错误: 未配置腾讯地图API密钥")
        print("   请在 .env 文件中设置 TENCENT_MAP_KEY")
        print("   访问 https://lbs.qq.com/ 申请API密钥")
        return False
    
    if not openai_key or openai_key == 'your_openai_api_key_here':
        print("⚠️  警告: 未配置OpenAI API密钥")
        print("   AI助手功能将不可用")
        print("   访问 https://platform.openai.com/ 申请API密钥")
    
    print("✅ 环境检查完成")
    return True

def install_dependencies():
    """安装依赖"""
    print("📦 检查依赖...")
    try:
        import flask
        import requests
        print("✅ 依赖已安装")
        return True
    except ImportError:
        print("❌ 缺少必要依赖")
        print("   请运行: pip install -r requirements.txt")
        return False

def main():
    """主函数"""
    print("🚀 启动智能地图导航系统")
    print("=" * 50)
    
    # 检查依赖
    if not install_dependencies():
        sys.exit(1)
    
    # 检查环境配置
    if not check_environment():
        sys.exit(1)
    
    print("\n🌐 启动Web服务器...")
    print("   应用将在 http://localhost:5000 启动")
    print("   按 Ctrl+C 停止服务器")
    print("=" * 50)
    
    # 启动Flask应用
    try:
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main() 
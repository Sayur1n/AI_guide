#!/usr/bin/env python3
"""
简单的导入测试脚本
"""
import sys
import traceback

def test_imports():
    """测试各个模块的导入"""
    print("开始测试导入...")
    
    try:
        print("1. 测试基础模块...")
        import os
        import requests
        import json
        print("✓ 基础模块导入成功")
    except Exception as e:
        print(f"✗ 基础模块导入失败: {e}")
        return False
    
    try:
        print("2. 测试Flask...")
        import flask
        print("✓ Flask导入成功")
    except Exception as e:
        print(f"✗ Flask导入失败: {e}")
        return False
    
    try:
        print("3. 测试python-dotenv...")
        from dotenv import load_dotenv
        print("✓ python-dotenv导入成功")
    except Exception as e:
        print(f"✗ python-dotenv导入失败: {e}")
        return False
    
    try:
        print("4. 测试openai...")
        import openai
        print("✓ openai导入成功")
    except Exception as e:
        print(f"✗ openai导入失败: {e}")
        return False
    
    try:
        print("5. 测试后端配置...")
        from backend.config import Config
        print("✓ 后端配置导入成功")
    except Exception as e:
        print(f"✗ 后端配置导入失败: {e}")
        traceback.print_exc()
        return False
    
    try:
        print("6. 测试后端日志...")
        from backend.utils.logger import logger
        print("✓ 后端日志导入成功")
    except Exception as e:
        print(f"✗ 后端日志导入失败: {e}")
        traceback.print_exc()
        return False
    
    try:
        print("7. 测试地图服务...")
        from backend.services.map_service import map_service
        print("✓ 地图服务导入成功")
    except Exception as e:
        print(f"✗ 地图服务导入失败: {e}")
        traceback.print_exc()
        return False
    
    try:
        print("8. 测试LLM服务...")
        from backend.services.llm_service import llm_service
        print("✓ LLM服务导入成功")
    except Exception as e:
        print(f"✗ LLM服务导入失败: {e}")
        traceback.print_exc()
        return False
    
    try:
        print("9. 测试地图控制器...")
        from backend.controllers.map_controller import map_bp
        print("✓ 地图控制器导入成功")
    except Exception as e:
        print(f"✗ 地图控制器导入失败: {e}")
        traceback.print_exc()
        return False
    
    try:
        print("10. 测试AI控制器...")
        from backend.controllers.ai_controller import ai_bp
        print("✓ AI控制器导入成功")
    except Exception as e:
        print(f"✗ AI控制器导入失败: {e}")
        traceback.print_exc()
        return False
    
    try:
        print("11. 测试主应用...")
        from backend.app import app
        print("✓ 主应用导入成功")
    except Exception as e:
        print(f"✗ 主应用导入失败: {e}")
        traceback.print_exc()
        return False
    
    print("\n所有模块导入成功！")
    return True

if __name__ == '__main__':
    success = test_imports()
    if success:
        print("\n✓ 所有测试通过，可以启动后端服务")
    else:
        print("\n✗ 有测试失败，请检查错误信息")
        sys.exit(1) 
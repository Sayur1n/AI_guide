# -*- coding: utf-8 -*-
"""
配置文件
"""

import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """应用配置类"""
    
    # 腾讯地图API配置
    TENCENT_MAP_KEY = os.getenv('TENCENT_MAP_KEY', '')
    TENCENT_MAP_BASE_URL = "https://apis.map.qq.com"
    
    # OpenAI API配置
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENAI_MODEL = "gpt-4"
    OPENAI_MAX_TOKENS = 1000
    
    # Flask配置
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # 应用配置
    APP_NAME = "智能地图导航系统"
    APP_VERSION = "1.0.0"
    
    @classmethod
    def validate_config(cls):
        """验证配置"""
        errors = []
        
        if not cls.TENCENT_MAP_KEY:
            errors.append("腾讯地图API密钥未配置")
        
        if not cls.OPENAI_API_KEY:
            errors.append("OpenAI API密钥未配置")
        
        return errors
    
    @classmethod
    def get_config_info(cls):
        """获取配置信息"""
        return {
            'app_name': cls.APP_NAME,
            'app_version': cls.APP_VERSION,
            'tencent_map_configured': bool(cls.TENCENT_MAP_KEY),
            'openai_configured': bool(cls.OPENAI_API_KEY),
            'debug_mode': cls.DEBUG
        } 
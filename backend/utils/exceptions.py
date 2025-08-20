"""
自定义异常类
统一管理业务异常
"""

class AIGuideException(Exception):
    """基础异常类"""
    def __init__(self, message, error_code=None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code

class ConfigError(AIGuideException):
    """配置错误"""
    pass

class APIError(AIGuideException):
    """API调用错误"""
    pass

class MapAPIError(APIError):
    """地图API错误"""
    pass

class LLMAPIError(APIError):
    """LLM API错误"""
    pass

class ValidationError(AIGuideException):
    """数据验证错误"""
    pass

class RoutePlanningError(AIGuideException):
    """路径规划错误"""
    pass

class GeocodingError(AIGuideException):
    """地址解析错误"""
    pass 
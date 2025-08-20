"""
LLM服务模块
统一处理所有LLM相关API调用
"""
import json
import openai
from typing import Dict, List, Optional
from backend.config import Config
from backend.utils.logger import logger
from backend.utils.exceptions import LLMAPIError

class LLMService:
    """LLM服务类"""
    
    def __init__(self):
        self.api_key = Config.OPENAI_API_KEY
        self.base_url = Config.OPENAI_BASE_URL
        self.model = Config.OPENAI_MODEL
        
        if not self.api_key:
            raise LLMAPIError("OpenAI API密钥未配置")
        
        # 配置OpenAI客户端
        openai.api_key = self.api_key
        openai.base_url = self.base_url
    
    def _load_prompt_template(self) -> str:
        """加载提示词模板"""
        try:
            with open('prompt.md', 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            logger.warning("prompt.md文件不存在，使用默认提示词")
            return self._get_default_prompt()
    
    def _get_default_prompt(self) -> str:
        """获取默认提示词"""
        return """
你是一个智能地图导航助手，可以帮助用户进行地点搜索和路径规划。

请根据用户的问题，返回JSON格式的响应，包含以下字段：
- operation_type: 操作类型 (0: 不操作, 1: 搜索地点, 2: 路径规划)
- search_keyword: 搜索关键词 (如果是搜索地点)
- search_location: 搜索范围 (如果是搜索地点)
- route_from: 路径起点 (如果是路径规划)
- route_to: 路径终点 (如果是路径规划)
- mode: 交通方式 (driving/walking/bicycling/transit)

示例：
用户: "搜索附近的餐厅"
响应: {"operation_type": 1, "search_keyword": "餐厅", "search_location": "", "route_from": "", "route_to": "", "mode": ""}

用户: "从北京站到天安门怎么走"
响应: {"operation_type": 2, "search_keyword": "", "search_location": "", "route_from": "北京站", "route_to": "天安门", "mode": "driving"}
"""
    
    def analyze_user_intent(self, user_message: str) -> Dict:
        """
        分析用户意图
        将用户自然语言转换为结构化数据
        """
        try:
            prompt = self._load_prompt_template()
            
            messages = [
                {"role": "system", "content": prompt},
                {"role": "user", "content": user_message}
            ]
            
            logger.info(f"发送LLM请求分析用户意图: {user_message}")
            
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=messages,
                temperature=0.1,
                max_tokens=500
            )
            
            content = response.choices[0].message.content.strip()
            logger.debug(f"LLM响应: {content}")
            
            # 尝试解析JSON响应
            try:
                result = json.loads(content)
                logger.info(f"用户意图分析成功: {result}")
                return result
            except json.JSONDecodeError as e:
                logger.error(f"LLM响应不是有效的JSON: {content}")
                # 尝试提取JSON部分
                import re
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    try:
                        result = json.loads(json_match.group())
                        logger.info(f"从响应中提取JSON成功: {result}")
                        return result
                    except json.JSONDecodeError:
                        pass
                
                # 返回默认响应
                return {
                    "operation_type": 0,
                    "search_keyword": "",
                    "search_location": "",
                    "route_from": "",
                    "route_to": "",
                    "mode": ""
                }
                
        except Exception as e:
            logger.error(f"LLM请求失败: {e}")
            raise LLMAPIError(f"LLM服务调用失败: {e}")
    
    def generate_response(self, context: str, user_message: str) -> str:
        """
        生成回复
        根据上下文和用户消息生成自然语言回复
        """
        try:
            messages = [
                {"role": "system", "content": "你是一个友好的地图导航助手，请用简洁自然的语言回复用户。"},
                {"role": "user", "content": f"上下文: {context}\n用户消息: {user_message}"}
            ]
            
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=300
            )
            
            content = response.choices[0].message.content.strip()
            logger.info(f"生成回复成功: {content}")
            
            return content
            
        except Exception as e:
            logger.error(f"生成回复失败: {e}")
            return "抱歉，我现在无法回复您的问题，请稍后再试。"

# 创建全局LLM服务实例
llm_service = LLMService() 
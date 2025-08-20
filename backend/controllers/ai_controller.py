"""
AI控制器
处理所有AI相关的API请求
"""
from flask import Blueprint, request, jsonify
from backend.services.llm_service import llm_service
from backend.services.map_service import map_service
from backend.utils.logger import logger
from backend.utils.exceptions import LLMAPIError, MapAPIError

# 创建蓝图
ai_bp = Blueprint('ai', __name__, url_prefix='/api/ai')

@ai_bp.route('/chat', methods=['POST'])
def chat():
    """AI对话接口"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        current_location = data.get('current_location', '').strip()
        
        if not user_message:
            return jsonify({
                'status': 1,
                'message': '用户消息不能为空'
            }), 400
        
        logger.info(f"收到AI对话请求: {user_message}")
        
        # 分析用户意图
        intent = llm_service.analyze_user_intent(user_message)
        
        response_data = {
            'status': 0,
            'intent': intent,
            'message': '',
            'data': None
        }
        
        # 根据意图执行相应操作
        if intent['operation_type'] == 1:  # 搜索地点
            try:
                places = map_service.search_places(
                    keyword=intent['search_keyword'],
                    location=intent['search_location'],
                    current_location=current_location
                )
                
                response_data['data'] = {
                    'type': 'search',
                    'places': places
                }
                
                # 生成回复消息
                if places:
                    response_data['message'] = f"为您找到了{len(places)}个相关地点"
                else:
                    response_data['message'] = f"抱歉，没有找到与\"{intent['search_keyword']}\"相关的地点"
                    
            except MapAPIError as e:
                response_data['message'] = f"搜索失败: {str(e)}"
                response_data['status'] = 1
                
        elif intent['operation_type'] == 2:  # 路径规划
            try:
                # 地址解析
                from_geocode = map_service.geocode(intent['route_from'])
                to_geocode = map_service.geocode(intent['route_to'])
                
                # 路径规划
                route_result = map_service.plan_route(
                    from_location=f"{from_geocode['lat']},{from_geocode['lng']}",
                    to_location=f"{to_geocode['lat']},{to_geocode['lng']}",
                    mode=intent['mode']
                )
                
                # 构建路径数据
                route_data = {
                    'routes': [{
                        'distance': route_result['distance'],
                        'duration': route_result['duration'],
                        'steps': route_result['steps'],
                        'bounds': route_result['bounds'],
                        'polyline': route_result['polyline'],
                        'paths': route_result['paths']
                    }]
                }
                
                response_data['data'] = {
                    'type': 'route',
                    'route': route_data,
                    'from': {
                        'name': intent['route_from'],
                        'location': from_geocode
                    },
                    'to': {
                        'name': intent['route_to'],
                        'location': to_geocode
                    },
                    'mode': intent['mode']
                }
                
                # 生成回复消息
                distance_km = route_result['distance'] / 1000
                duration_min = route_result['duration']
                mode_name = {
                    'driving': '驾车',
                    'walking': '步行',
                    'bicycling': '骑行',
                    'transit': '公交'
                }.get(intent['mode'], intent['mode'])
                
                response_data['message'] = f"从{intent['route_from']}到{intent['route_to']}的{mode_name}路线已规划完成，距离{distance_km:.1f}公里，预计用时{duration_min}分钟"
                
            except MapAPIError as e:
                response_data['message'] = f"路径规划失败: {str(e)}"
                response_data['status'] = 1
                
        else:  # 不操作
            response_data['message'] = "抱歉，我没有理解您的需求，请尝试更具体的描述"
        
        logger.info(f"AI对话响应: {response_data['message']}")
        return jsonify(response_data)
        
    except LLMAPIError as e:
        logger.error(f"AI对话失败: {e}")
        return jsonify({
            'status': 1,
            'message': f"AI服务暂时不可用: {str(e)}"
        }), 500
    except Exception as e:
        logger.error(f"AI对话异常: {e}")
        return jsonify({
            'status': 1,
            'message': '系统错误，请稍后再试'
        }), 500

@ai_bp.route('/intent', methods=['POST'])
def analyze_intent():
    """单独的用户意图分析接口"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({
                'status': 1,
                'message': '用户消息不能为空'
            }), 400
        
        intent = llm_service.analyze_user_intent(user_message)
        
        return jsonify({
            'status': 0,
            'intent': intent
        })
        
    except LLMAPIError as e:
        logger.error(f"意图分析失败: {e}")
        return jsonify({
            'status': 1,
            'message': f"意图分析失败: {str(e)}"
        }), 500
    except Exception as e:
        logger.error(f"意图分析异常: {e}")
        return jsonify({
            'status': 1,
            'message': '系统错误，请稍后再试'
        }), 500 
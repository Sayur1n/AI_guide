"""
地图控制器
处理所有地图相关的API请求
"""
from flask import Blueprint, request, jsonify
from backend.services.map_service import map_service
from backend.utils.logger import logger
from backend.utils.exceptions import MapAPIError, GeocodingError, RoutePlanningError

# 创建蓝图
map_bp = Blueprint('map', __name__, url_prefix='/api/map')

@map_bp.route('/key', methods=['GET'])
def get_map_key():
    """获取地图API密钥"""
    try:
        from backend.config import Config
        return jsonify({
            'status': 0,
            'key': Config.TENCENT_MAP_KEY
        })
    except Exception as e:
        logger.error(f"获取地图密钥失败: {e}")
        return jsonify({
            'status': 1,
            'message': '获取地图密钥失败'
        }), 500

@map_bp.route('/geocoder', methods=['POST'])
def geocode():
    """地址解析"""
    try:
        data = request.get_json()
        address = data.get('address', '').strip()
        
        if not address:
            return jsonify({
                'status': 1,
                'message': '地址不能为空'
            }), 400
        
        result = map_service.geocode(address)
        
        return jsonify({
            'status': 0,
            'result': result
        })
        
    except GeocodingError as e:
        logger.error(f"地址解析失败: {e}")
        return jsonify({
            'status': 1,
            'message': str(e)
        }), 400
    except Exception as e:
        logger.error(f"地址解析异常: {e}")
        return jsonify({
            'status': 1,
            'message': '地址解析失败'
        }), 500

@map_bp.route('/search', methods=['POST'])
def search_places():
    """搜索地点"""
    try:
        data = request.get_json()
        keyword = data.get('keyword', '').strip()
        location = data.get('location', '').strip()
        current_location = data.get('current_location', '').strip()
        
        if not keyword:
            return jsonify({
                'status': 1,
                'message': '搜索关键词不能为空'
            }), 400
        
        places = map_service.search_places(
            keyword=keyword,
            location=location if location else None,
            current_location=current_location if current_location else None
        )
        
        return jsonify({
            'status': 0,
            'data': places
        })
        
    except MapAPIError as e:
        logger.error(f"地点搜索失败: {e}")
        return jsonify({
            'status': 1,
            'message': str(e)
        }), 400
    except Exception as e:
        logger.error(f"地点搜索异常: {e}")
        return jsonify({
            'status': 1,
            'message': '地点搜索失败'
        }), 500

@map_bp.route('/route', methods=['POST'])
def plan_route():
    """路径规划"""
    try:
        data = request.get_json()
        from_location = data.get('from', '').strip()
        to_location = data.get('to', '').strip()
        from_name = data.get('from_name', '').strip()
        to_name = data.get('to_name', '').strip()
        mode = data.get('mode', 'driving').strip()
        
        if not from_location or not to_location:
            return jsonify({
                'status': 1,
                'message': '起点和终点不能为空'
            }), 400
        
        # 路径规划
        route_result = map_service.plan_route(from_location, to_location, mode)
        
        # 构建完整的路径数据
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
        
        logger.info(f"路径规划成功: 从{from_name}到{to_name}")
        
        return jsonify({
            'status': 0,
            'result': route_data
        })
        
    except RoutePlanningError as e:
        logger.error(f"路径规划失败: {e}")
        return jsonify({
            'status': 1,
            'message': str(e)
        }), 400
    except Exception as e:
        logger.error(f"路径规划异常: {e}")
        return jsonify({
            'status': 1,
            'message': '路径规划失败'
        }), 500

@map_bp.route('/traffic', methods=['POST'])
def get_traffic():
    """获取路况信息"""
    try:
        data = request.get_json()
        bounds = data.get('bounds', '').strip()
        
        if not bounds:
            return jsonify({
                'status': 1,
                'message': '边界参数不能为空'
            }), 400
        
        traffic_info = map_service.get_traffic(bounds)
        
        return jsonify({
            'status': 0,
            'data': traffic_info
        })
        
    except MapAPIError as e:
        logger.error(f"路况查询失败: {e}")
        return jsonify({
            'status': 1,
            'message': str(e)
        }), 400
    except Exception as e:
        logger.error(f"路况查询异常: {e}")
        return jsonify({
            'status': 1,
            'message': '路况查询失败'
        }), 500 
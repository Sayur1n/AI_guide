"""
地图服务模块
统一处理所有地图相关API调用
"""
import requests
import json
from typing import Dict, List, Optional, Tuple
from backend.config import Config
from backend.utils.logger import logger
from backend.utils.exceptions import MapAPIError, GeocodingError, RoutePlanningError

class MapService:
    """地图服务类"""
    
    def __init__(self):
        self.api_key = Config.TENCENT_MAP_KEY
        self.base_url = Config.TENCENT_MAP_BASE_URL
        
        if not self.api_key:
            raise MapAPIError("腾讯地图API密钥未配置")
    
    def _make_request(self, endpoint: str, params: Dict) -> Dict:
        """发送API请求"""
        try:
            url = f"{self.base_url}{endpoint}"
            params['key'] = self.api_key
            
            logger.info(f"发送地图API请求: {endpoint}")
            logger.debug(f"请求参数: {params}")
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            logger.debug(f"API响应: {data}")
            
            if data.get('status') != 0:
                error_msg = data.get('message', '未知错误')
                raise MapAPIError(f"地图API错误: {error_msg}")
            
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"地图API请求失败: {e}")
            raise MapAPIError(f"网络请求失败: {e}")
        except json.JSONDecodeError as e:
            logger.error(f"解析API响应失败: {e}")
            raise MapAPIError(f"响应解析失败: {e}")
    
    def geocode(self, address: str) -> Dict:
        """
        地址解析
        将地址转换为坐标
        """
        try:
            params = {
                'address': address,
                'output': 'json'
            }
            
            data = self._make_request('/ws/geocoder/v1/', params)
            
            if not data.get('result') or not data['result'].get('location'):
                raise GeocodingError(f"无法解析地址: {address}")
            
            result = data['result']
            location = result['location']
            
            logger.info(f"地址解析成功: {address} -> ({location['lat']}, {location['lng']})")
            
            return {
                'lat': location['lat'],
                'lng': location['lng'],
                'formatted_address': result.get('formatted_addresses', {}).get('recommend', address),
                'confidence': result.get('confidence', 0)
            }
            
        except Exception as e:
            logger.error(f"地址解析失败: {address}, 错误: {e}")
            raise GeocodingError(f"地址解析失败: {e}")
    
    def reverse_geocode(self, lat: float, lng: float) -> Dict:
        """
        逆地址解析
        将坐标转换为地址
        """
        try:
            params = {
                'location': f"{lat},{lng}",
                'output': 'json'
            }
            
            data = self._make_request('/ws/geocoder/v1/', params)
            
            if not data.get('result'):
                raise GeocodingError(f"无法解析坐标: ({lat}, {lng})")
            
            result = data['result']
            
            logger.info(f"逆地址解析成功: ({lat}, {lng}) -> {result.get('formatted_addresses', {}).get('recommend', '未知地址')}")
            
            return {
                'address': result.get('formatted_addresses', {}).get('recommend', '未知地址'),
                'province': result.get('address_components', {}).get('province', ''),
                'city': result.get('address_components', {}).get('city', ''),
                'district': result.get('address_components', {}).get('district', ''),
                'street': result.get('address_components', {}).get('street', ''),
                'street_number': result.get('address_components', {}).get('street_number', '')
            }
            
        except Exception as e:
            logger.error(f"逆地址解析失败: ({lat}, {lng}), 错误: {e}")
            raise GeocodingError(f"逆地址解析失败: {e}")
    
    def search_places(self, keyword: str, location: str = None, current_location: str = None) -> List[Dict]:
        """
        搜索地点
        """
        try:
            params = {
                'keyword': keyword,
                'output': 'json',
                'page_size': 20,
                'page_index': 1
            }
            
            if location:
                params['boundary'] = f"region({location},0)"
            elif current_location:
                params['boundary'] = f"nearby({current_location},5000)"
            
            data = self._make_request('/ws/place/v1/search', params)
            
            if not data.get('data'):
                return []
            
            places = []
            for item in data['data']:
                place = {
                    'id': item.get('id', ''),
                    'title': item.get('title', ''),
                    'address': item.get('address', ''),
                    'location': {
                        'lat': item.get('location', {}).get('lat', 0),
                        'lng': item.get('location', {}).get('lng', 0)
                    },
                    'category': item.get('category', ''),
                    'distance': item.get('distance', 0)
                }
                places.append(place)
            
            logger.info(f"地点搜索成功: {keyword}, 找到 {len(places)} 个结果")
            return places
            
        except Exception as e:
            logger.error(f"地点搜索失败: {keyword}, 错误: {e}")
            raise MapAPIError(f"地点搜索失败: {e}")
    
    def plan_route(self, from_location: str, to_location: str, mode: str = 'driving') -> Dict:
        """
        路径规划
        """
        try:
            # 支持的模式映射
            mode_mapping = {
                'driving': 'driving',
                'walking': 'walking', 
                'bicycling': 'bicycling',
                'transit': 'transit'
            }
            
            if mode not in mode_mapping:
                raise RoutePlanningError(f"不支持的交通方式: {mode}")
            
            # 腾讯地图路径规划API参数
            params = {
                'from': from_location,
                'to': to_location,
                'output': 'json'
            }
            
            # 根据交通方式添加不同的参数
            if mode == 'transit':
                # 公交路径规划
                data = self._make_request('/ws/direction/v1/transit', params)
            else:
                # 驾车、步行、骑行路径规划
                data = self._make_request('/ws/direction/v1/' + mode_mapping[mode], params)
            
            if not data.get('result') or not data['result'].get('routes'):
                raise RoutePlanningError("路径规划失败，未找到可行路径")
            
            routes = data['result']['routes']
            if not routes:
                raise RoutePlanningError("路径规划失败，未找到可行路径")
            
            # 返回第一条路径
            route = routes[0]
            
            logger.info(f"路径规划成功: {from_location} -> {to_location}, 模式: {mode}")
            
            return {
                'distance': route.get('distance', 0),  # 米
                'duration': route.get('duration', 0),  # 分钟
                'steps': route.get('steps', []),
                'bounds': route.get('bounds', ''),
                'polyline': route.get('polyline', []),
                'paths': route.get('paths', [])
            }
            
        except Exception as e:
            logger.error(f"路径规划失败: {from_location} -> {to_location}, 模式: {mode}, 错误: {e}")
            raise RoutePlanningError(f"路径规划失败: {e}")
    
    def get_traffic(self, bounds: str) -> Dict:
        """
        获取路况信息
        """
        try:
            params = {
                'bounds': bounds,
                'output': 'json'
            }
            
            data = self._make_request('/ws/traffic/v1/', params)
            
            logger.info(f"路况查询成功: {bounds}")
            
            return {
                'traffic': data.get('result', {}).get('traffic', ''),
                'update_time': data.get('result', {}).get('update_time', '')
            }
            
        except Exception as e:
            logger.error(f"路况查询失败: {bounds}, 错误: {e}")
            raise MapAPIError(f"路况查询失败: {e}")

# 创建全局地图服务实例
map_service = MapService() 
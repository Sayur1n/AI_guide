from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import requests
import json
from openai import OpenAI
from config import Config

app = Flask(__name__)
CORS(app)

# 使用配置类
app.config.from_object(Config)

@app.route('/')
def index():
    """主页"""
    return render_template('index.html')

@app.route('/api/map/search', methods=['POST'])
def search_places():
    """搜索地点"""
    try:
        data = request.json
        keyword = data.get('keyword')
        location = data.get('location', '')
        current_location = data.get('current_location', '')  # 前端传入的当前位置坐标
        
        if not keyword:
            return jsonify({'status': 1, 'message': '请输入搜索关键词'}), 400
        
        url = f"{Config.TENCENT_MAP_BASE_URL}/ws/place/v1/search"
        params = {
            'keyword': keyword,
            'key': Config.TENCENT_MAP_KEY,
            'output': 'json',
            'page_size': 20,
            'page_index': 1
        }
        
        # 如果指定了城市，使用region搜索
        if location.strip():
            params['boundary'] = f'region({location.strip()},0)'
        # 如果没指定城市但有当前位置坐标，使用周边搜索
        elif current_location:
            # current_location格式：lat,lng
            params['boundary'] = f'nearby({current_location},10000)'  # 10公里范围
        else:
            # 默认使用北京作为搜索区域
            params['boundary'] = 'region(北京,0)'
        
        response = requests.get(url, params=params)
        result = response.json()
        
        # 检查API返回状态
        if result.get('status') != 0:
            error_message = result.get('message', '未知错误')
            return jsonify({
                'status': 1,
                'message': f'搜索失败: {error_message}'
            })
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 1, 'message': f'搜索出错: {str(e)}'}), 500

@app.route('/api/map/route', methods=['POST'])
def get_route():
    """路径规划"""
    try:
        data = request.json
        from_location = data.get('from')
        to_location = data.get('to')
        mode = data.get('mode', 'driving')  # driving, walking, bicycling, transit
        from_name = data.get('fromName', '起点')
        to_name = data.get('toName', '终点')
        
        print(f"路径规划请求: 起点={from_location}, 终点={to_location}, 模式={mode}")
        
        # 检查是否已经是坐标格式 (lat,lng)
        from_coords = None
        to_coords = None
        
        # 处理起点
        if ',' in from_location and len(from_location.split(',')) == 2:
            # 已经是坐标格式
            try:
                lat, lng = from_location.split(',')
                from_coords = {'lat': float(lat), 'lng': float(lng)}
                print(f"起点坐标（直接）: {from_coords}")
            except ValueError:
                print(f"起点坐标格式错误: {from_location}")
        else:
            # 需要地址解析
            from_geocode = requests.get(f"{Config.TENCENT_MAP_BASE_URL}/ws/geocoder/v1", params={
                'address': from_location,
                'key': Config.TENCENT_MAP_KEY,
                'output': 'json'
            }).json()
            
            print(f"起点地理编码结果: {from_geocode}")
            
            if from_geocode.get('status') == 0 and from_geocode.get('result', {}).get('location'):
                from_coords = from_geocode['result']['location']
                print(f"起点坐标（解析）: {from_coords}")
            else:
                print(f"起点地理编码失败: {from_geocode.get('message', '未知错误')}")
        
        # 处理终点
        if ',' in to_location and len(to_location.split(',')) == 2:
            # 已经是坐标格式
            try:
                lat, lng = to_location.split(',')
                to_coords = {'lat': float(lat), 'lng': float(lng)}
                print(f"终点坐标（直接）: {to_coords}")
            except ValueError:
                print(f"终点坐标格式错误: {to_location}")
        else:
            # 需要地址解析
            to_geocode = requests.get(f"{Config.TENCENT_MAP_BASE_URL}/ws/geocoder/v1", params={
                'address': to_location,
                'key': Config.TENCENT_MAP_KEY,
                'output': 'json'
            }).json()
            
            print(f"终点地理编码结果: {to_geocode}")
            
            if to_geocode.get('status') == 0 and to_geocode.get('result', {}).get('location'):
                to_coords = to_geocode['result']['location']
                print(f"终点坐标（解析）: {to_coords}")
            else:
                print(f"终点地理编码失败: {to_geocode.get('message', '未知错误')}")
        
        if not from_coords or not to_coords:
            return jsonify({
                'status': 1,
                'message': '无法解析起点或终点地址，请检查地址是否正确'
            })
        
        # 使用坐标进行路径规划
        url = f"{Config.TENCENT_MAP_BASE_URL}/ws/direction/v1/{mode}"
        params = {
            'from': f"{from_coords['lat']},{from_coords['lng']}",
            'to': f"{to_coords['lat']},{to_coords['lng']}",
            'key': Config.TENCENT_MAP_KEY,
            'output': 'json'
        }
        
        print(f"路径规划API请求参数: {params}")
        
        response = requests.get(url, params=params)
        result = response.json()
        
        print(f"路径规划API响应: {result}")
        
        # 如果路径规划失败，返回错误信息
        if result.get('status') != 0:
            error_message = result.get('message', '未知错误')
            print(f"路径规划失败: {error_message}")
            return jsonify({
                'status': 1,
                'message': f'路径规划失败: {error_message}'
            })
        
        print(f"路径规划成功: 从{from_name}到{to_name}")
        return jsonify(result)
    except Exception as e:
        print(f"路径规划异常: {str(e)}")
        return jsonify({
            'status': 1,
            'message': f'路径规划出错: {str(e)}'
        })

@app.route('/api/map/traffic', methods=['POST'])
def get_traffic():
    """获取路况信息"""
    try:
        data = request.json
        bounds = data.get('bounds')  # 格式: "39.915,116.404,39.925,116.414"
        
        # 使用正确的路况API路径
        url = f"{Config.TENCENT_MAP_BASE_URL}/ws/traffic/v1/bound"
        params = {
            'bound': bounds,
            'key': Config.TENCENT_MAP_KEY,
            'output': 'json'
        }
        
        response = requests.get(url, params=params)
        result = response.json()
        
        # 如果路况API不可用，返回模拟数据
        if result.get('status') != 0:
            return jsonify({
                'status': 0,
                'message': '路况信息获取成功',
                'data': {
                    'traffic': '路况信息暂时不可用，请稍后再试'
                }
            })
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/map/geocoder', methods=['POST'])
def geocoder():
    """地址解析（地址转坐标）"""
    try:
        data = request.json
        address = data.get('address')
        
        if not address:
            return jsonify({'status': 1, 'message': '缺少地址参数'}), 400
        
        url = f"{Config.TENCENT_MAP_BASE_URL}/ws/geocoder/v1"
        params = {
            'address': address,
            'key': Config.TENCENT_MAP_KEY,
            'output': 'json',
            'policy': 1  # 宽松解析策略
        }
        
        print(f"地址解析请求: address={address}")
        
        response = requests.get(url, params=params)
        result = response.json()
        
        print(f"地址解析结果: {result}")
        
        return jsonify(result)
    except Exception as e:
        print(f"地址解析异常: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/llm/chat', methods=['POST'])
def chat_with_llm():
    """智能地图对话"""
    try:
        data = request.json
        message = data.get('message')
        
        if not Config.OPENAI_API_KEY:
            return jsonify({'error': 'OpenAI API key not configured'}), 500
             
        # 读取prompt模板
        try:
            with open('prompt.md', 'r', encoding='utf-8') as f:
                prompt_template = f.read()
        except FileNotFoundError:
            return jsonify({'error': 'Prompt template not found'}), 500
        
        # 将用户输入替换到模板中
        prompt = prompt_template.replace('{{用户输入文本}}', message)
        
        # 配置OpenAI客户端
        try:
            client = OpenAI(api_key=Config.OPENAI_API_KEY)
        except Exception as e:
            print(f"OpenAI客户端初始化失败: {e}")
            return jsonify({'error': f'OpenAI客户端初始化失败: {str(e)}'}), 500
        
        # 调用OpenAI API
        response = client.chat.completions.create(
            model=Config.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "你是一个专业的地图服务AI助手。请严格按照要求返回JSON格式的结构化数据，不要添加任何额外的解释或格式化标记。"},
                {"role": "user", "content": prompt}
            ],
            max_tokens=Config.OPENAI_MAX_TOKENS,
            temperature=0.1  # 降低随机性，确保结果更一致
        )
        
        # 解析AI返回的JSON
        ai_response = response.choices[0].message.content.strip()
        print(f"AI原始响应: {ai_response}")
        
        try:
            # 尝试解析JSON
            import json
            # 移除可能的markdown代码块标记
            if ai_response.startswith('```json'):
                ai_response = ai_response[7:]
            if ai_response.startswith('```'):
                ai_response = ai_response[3:]
            if ai_response.endswith('```'):
                ai_response = ai_response[:-3]
            
            ai_response = ai_response.strip()
            result = json.loads(ai_response)
            print(f'原结果:{result}')
            
            # 验证必需字段
            required_fields = ['text_to_show', 'operation_type', 'place_to_search', 'route_from', 'route_to', 'mode']
            for field in required_fields:
                if field not in result:
                    if field == 'operation_type':
                        result[field] = 0
                    elif field == 'mode':
                        result[field] = 'driving'  # 默认驾车
                    else:
                        result[field] = ""
            
            print(f"解析后的结果: {result}")
            return jsonify(result)
            
        except json.JSONDecodeError as e:
            print(f"JSON解析失败: {e}, 原始响应: {ai_response}")
            # 如果JSON解析失败，返回默认响应
            return jsonify({
                'text_to_show': ai_response,  # 直接使用AI的回复
                'operation_type': 0,
                'place_to_search': '',
                'route_from': '',
                'route_to': ''
            })
            
    except Exception as e:
        print(f"聊天API异常: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/map/key')
def get_map_key():
    """获取地图API密钥（前端使用）"""
    return jsonify({'key': Config.TENCENT_MAP_KEY})

@app.route('/api/config')
def get_config():
    """获取应用配置信息"""
    return jsonify(Config.get_config_info())

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000) 
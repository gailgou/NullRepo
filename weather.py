#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
天气查询工具 - 命令行版本
功能：
1. 调用Open-Meteo API获取城市实时天气
2. 支持城市名和拼音模糊匹配
3. 本地缓存查询结果，减少重复请求
4. 处理各种错误并给出提示
5. 格式化输出天气信息
"""

import requests
import json
import time
import os
import sys
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List

# 配置常量
CACHE_FILE = "weather_cache.json"
CACHE_EXPIRE_MINUTES = 30  # 缓存过期时间（分钟）
GEOCODING_API_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"

# 天气代码映射表（WMO标准）
WEATHER_CODES = {
    0: "晴朗",
    1: "大部晴朗",
    2: "局部多云",
    3: "阴天",
    45: "雾",
    48: "雾凇",
    51: "小毛毛雨",
    53: "毛毛雨",
    55: "大毛毛雨",
    56: "冻毛毛雨",
    57: "大冻毛毛雨",
    61: "小雨",
    63: "中雨",
    65: "大雨",
    66: "冻雨",
    67: "大冻雨",
    71: "小雪",
    73: "中雪",
    75: "大雪",
    77: "雪粒",
    80: "小阵雨",
    81: "阵雨",
    82: "大阵雨",
    85: "小阵雪",
    86: "大阵雪",
    95: "雷阵雨",
    96: "雷阵雨伴冰雹",
    99: "雷阵雨伴大冰雹"
}

# 常见中国城市的拼音映射表（拼音 -> 城市名或标准拼音）
# 包含常见的拼音变体和标准拼音
CHINESE_CITY_PINYIN_MAP = {
    # 直辖市
    "beijing": "北京",
    "shanghai": "上海",
    "tianjin": "天津",
    "chongqing": "重庆",
    
    # 省会城市
    "shijiazhuang": "石家庄",
    "taiyuan": "太原",
    "huhehaote": "呼和浩特",
    "huhehot": "呼和浩特",
    "hohhot": "呼和浩特",
    "shenyang": "沈阳",
    "changchun": "长春",
    "haerbin": "哈尔滨",
    "harbin": "哈尔滨",
    "nanjing": "南京",
    "hangzhou": "杭州",
    "hefei": "合肥",
    "fuzhou": "福州",
    "nanchang": "南昌",
    "jinan": "济南",
    "zhengzhou": "郑州",
    "wuhan": "武汉",
    "changsha": "长沙",
    "guangzhou": "广州",
    "nanning": "南宁",
    "haikou": "海口",
    "chengdu": "成都",
    "guiyang": "贵阳",
    "kunming": "昆明",
    "lasa": "拉萨",
    "lhasa": "拉萨",
    "xian": "西安",
    "lanzhou": "兰州",
    "xining": "西宁",
    "yinchuan": "银川",
    "wulumuqi": "乌鲁木齐",
    "urumqi": "乌鲁木齐",
    
    # 副省级城市
    "shenzhen": "深圳",
    "dalian": "大连",
    "qingdao": "青岛",
    "ningbo": "宁波",
    "xiamen": "厦门",
    "wuxi": "无锡",
    "suzhou": "苏州",
    "hangzhou": "杭州",
    "ningbo": "宁波",
    
    # 其他常见城市
    "guilin": "桂林",
    "sanya": "三亚",
    "qingdao": "青岛",
    "dalian": "大连",
    "xiamen": "厦门",
    "suzhou": "苏州",
    "wuxi": "无锡",
    "foshan": "佛山",
    "dongguan": "东莞",
    "zhuhai": "珠海",
    "zhongshan": "中山",
    "huizhou": "惠州",
    "jiangmen": "江门",
    "shantou": "汕头",
    "zhanjiang": "湛江",
    "liuzhou": "柳州",
    "nanning": "南宁",
    "guilin": "桂林",
    "chengdu": "成都",
    "mianyang": "绵阳",
    "deyang": "德阳",
    "panzhihua": "攀枝花",
    "guiyang": "贵阳",
    "zunyi": "遵义",
    "kunming": "昆明",
    "dali": "大理",
    "lijiang": "丽江",
    "lhasa": "拉萨",
    "xian": "西安",
    "baoji": "宝鸡",
    "lanzhou": "兰州",
    "tianshui": "天水",
    "xining": "西宁",
    "yinchuan": "银川",
    "wulumuqi": "乌鲁木齐",
    "kashi": "喀什",
    "hami": "哈密",
    "karamay": "克拉玛依",
    
    # 特别行政区
    "xianggang": "香港",
    "hongkong": "香港",
    "hk": "香港",
    "aomen": "澳门",
    "macau": "澳门",
    "macao": "澳门",
    
    # 台湾地区
    "taipei": "台北",
    "taibei": "台北",
    "gaoxiong": "高雄",
    "kaohsiung": "高雄",
    "taizhong": "台中",
    "taichung": "台中",
    "tainan": "台南",
    "taoyuan": "桃园",
    "xinzhu": "新竹",
    "hsinchu": "新竹",
    "jilong": "基隆",
    "keelung": "基隆",
    "chiayi": "嘉义",
    "jiayi": "嘉义"
}


class WeatherCache:
    """天气缓存管理器"""
    
    def __init__(self, cache_file: str = CACHE_FILE, expire_minutes: int = CACHE_EXPIRE_MINUTES):
        self.cache_file = cache_file
        self.expire_minutes = expire_minutes
        self.cache = self._load_cache()
    
    def _load_cache(self) -> Dict[str, Any]:
        """从文件加载缓存"""
        if not os.path.exists(self.cache_file):
            return {}
        
        try:
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}
    
    def _save_cache(self) -> None:
        """保存缓存到文件"""
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f, ensure_ascii=False, indent=2)
        except IOError:
            pass
    
    def get(self, city: str) -> Optional[Dict[str, Any]]:
        """
        获取缓存的天气数据
        
        Args:
            city: 城市名（标准化后）
        
        Returns:
            缓存的天气数据，如果过期或不存在则返回None
        """
        normalized_city = city.lower().strip()
        
        if normalized_city not in self.cache:
            return None
        
        cache_data = self.cache[normalized_city]
        cache_time = datetime.fromisoformat(cache_data['timestamp'])
        now = datetime.now()
        
        # 检查缓存是否过期
        if now - cache_time > timedelta(minutes=self.expire_minutes):
            # 删除过期缓存
            del self.cache[normalized_city]
            self._save_cache()
            return None
        
        return cache_data['data']
    
    def set(self, city: str, data: Dict[str, Any]) -> None:
        """
        保存天气数据到缓存
        
        Args:
            city: 城市名（标准化后）
            data: 天气数据
        """
        normalized_city = city.lower().strip()
        
        self.cache[normalized_city] = {
            'timestamp': datetime.now().isoformat(),
            'data': data
        }
        self._save_cache()
    
    def clear(self) -> None:
        """清空所有缓存"""
        self.cache = {}
        if os.path.exists(self.cache_file):
            os.remove(self.cache_file)


class WeatherAPI:
    """天气API调用器"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'WeatherCLI/1.0 (https://github.com/open-meteo/open-meteo)'
        })
    
    def geocode_city(self, city: str, language: str = 'zh', country_code: str = None) -> Optional[List[Dict[str, Any]]]:
        """
        通过城市名获取地理编码（经纬度）
        
        Args:
            city: 城市名
            language: 返回结果的语言
            country_code: 国家代码（如'CN'表示中国），用于过滤结果
        
        Returns:
            匹配的城市列表，每个城市包含名称、经纬度等信息
        """
        params = {
            'name': city,
            'count': 10,  # 增加到10个结果，以便有更多选择
            'language': language,
            'format': 'json'
        }
        
        if country_code:
            params['countryCode'] = country_code
        
        try:
            response = self.session.get(
                GEOCODING_API_URL,
                params=params,
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            
            if 'results' not in data or not data['results']:
                return None
            
            return data['results']
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"网络请求失败: {str(e)}")
        except json.JSONDecodeError:
            raise Exception("API返回数据解析失败")
    
    def get_weather(self, latitude: float, longitude: float) -> Dict[str, Any]:
        """
        通过经纬度获取实时天气
        
        Args:
            latitude: 纬度
            longitude: 经度
        
        Returns:
            天气数据字典
        """
        params = {
            'latitude': latitude,
            'longitude': longitude,
            'current': [
                'temperature_2m',
                'relative_humidity_2m',
                'apparent_temperature',
                'weather_code',
                'wind_speed_10m',
                'wind_direction_10m',
                'pressure_msl'
            ],
            'daily': [
                'weather_code',
                'temperature_2m_max',
                'temperature_2m_min'
            ],
            'timezone': 'auto',
            'forecast_days': 3
        }
        
        try:
            response = self.session.get(
                WEATHER_API_URL,
                params=params,
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            
            if 'current' not in data:
                raise Exception("API返回数据格式异常，缺少当前天气信息")
            
            return data
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"网络请求失败: {str(e)}")
        except json.JSONDecodeError:
            raise Exception("API返回数据解析失败")


class WeatherFormatter:
    """天气数据格式化器"""
    
    @staticmethod
    def get_weather_description(code: int) -> str:
        """
        将天气代码转换为中文描述
        
        Args:
            code: WMO天气代码
        
        Returns:
            中文天气描述
        """
        return WEATHER_CODES.get(code, f"未知天气（代码：{code}）")
    
    @staticmethod
    def get_wind_direction(degree: float) -> str:
        """
        将风向角度转换为中文方向
        
        Args:
            degree: 风向角度（0-360度，0为正北）
        
        Returns:
            中文风向描述
        """
        directions = [
            "北风", "东北风", "东风", "东南风",
            "南风", "西南风", "西风", "西北风"
        ]
        index = round(degree / 45) % 8
        return directions[index]
    
    @staticmethod
    def format_weather_data(city_info: Dict[str, Any], weather_data: Dict[str, Any]) -> str:
        """
        格式化天气数据为易读的字符串
        
        Args:
            city_info: 城市信息
            weather_data: 天气数据
        
        Returns:
            格式化的天气信息字符串
        """
        current = weather_data.get('current', {})
        daily = weather_data.get('daily', {})
        units = weather_data.get('current_units', {})
        
        # 构建城市信息行
        city_name = city_info.get('name', '未知城市')
        country = city_info.get('country', '')
        admin1 = city_info.get('admin1', '')
        
        location_parts = [city_name]
        if admin1:
            location_parts.append(admin1)
        if country:
            location_parts.append(country)
        
        location_str = ' - '.join(location_parts)
        
        # 构建输出
        output = []
        output.append("=" * 60)
        output.append(f"【天气查询结果】 {location_str}")
        output.append("=" * 60)
        
        # 当前天气
        output.append("\n【当前天气】")
        
        # 天气状况
        weather_code = current.get('weather_code', 0)
        weather_desc = WeatherFormatter.get_weather_description(weather_code)
        output.append(f"  天气状况: {weather_desc}")
        
        # 温度
        temp = current.get('temperature_2m', 'N/A')
        temp_unit = units.get('temperature_2m', '°C')
        feels_like = current.get('apparent_temperature', 'N/A')
        output.append(f"  当前温度: {temp}{temp_unit}")
        output.append(f"  体感温度: {feels_like}{temp_unit}")
        
        # 湿度
        humidity = current.get('relative_humidity_2m', 'N/A')
        humidity_unit = units.get('relative_humidity_2m', '%')
        output.append(f"  相对湿度: {humidity}{humidity_unit}")
        
        # 气压
        pressure = current.get('pressure_msl', 'N/A')
        pressure_unit = units.get('pressure_msl', 'hPa')
        output.append(f"  大气气压: {pressure}{pressure_unit}")
        
        # 风力
        wind_speed = current.get('wind_speed_10m', 'N/A')
        wind_speed_unit = units.get('wind_speed_10m', 'km/h')
        wind_degree = current.get('wind_direction_10m', 0)
        wind_direction = WeatherFormatter.get_wind_direction(wind_degree)
        
        # 计算风力等级（简化版）
        wind_scale = "微风"
        if wind_speed != 'N/A':
            try:
                speed = float(wind_speed)
                if speed < 1:
                    wind_scale = "无风"
                elif speed < 6:
                    wind_scale = "微风"
                elif speed < 12:
                    wind_scale = "轻风"
                elif speed < 20:
                    wind_scale = "中风"
                elif speed < 29:
                    wind_scale = "强风"
                elif speed < 39:
                    wind_scale = "疾风"
                elif speed < 50:
                    wind_scale = "大风"
                elif speed < 62:
                    wind_scale = "烈风"
                elif speed < 75:
                    wind_scale = "狂风"
                elif speed < 89:
                    wind_scale = "暴风"
                else:
                    wind_scale = "飓风"
            except (ValueError, TypeError):
                pass
        
        output.append(f"  风向风力: {wind_direction} {wind_scale} ({wind_speed}{wind_speed_unit})")
        
        # 简要预报（未来3天）
        if daily and 'time' in daily:
            output.append("\n【简要预报】")
            
            dates = daily.get('time', [])
            weather_codes = daily.get('weather_code', [])
            max_temps = daily.get('temperature_2m_max', [])
            min_temps = daily.get('temperature_2m_min', [])
            
            for i in range(min(3, len(dates))):
                if i >= len(dates):
                    break
                
                date_str = dates[i]
                try:
                    date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                    if i == 0:
                        day_label = "今天"
                    elif i == 1:
                        day_label = "明天"
                    else:
                        day_label = f"第{i+1}天"
                    formatted_date = f"{day_label} ({date_obj.month}月{date_obj.day}日)"
                except ValueError:
                    formatted_date = f"第{i+1}天 ({date_str})"
                
                weather_code = weather_codes[i] if i < len(weather_codes) else 0
                weather_desc = WeatherFormatter.get_weather_description(weather_code)
                
                max_temp = max_temps[i] if i < len(max_temps) else 'N/A'
                min_temp = min_temps[i] if i < len(min_temps) else 'N/A'
                
                output.append(f"  {formatted_date}: {weather_desc}，温度 {min_temp}~{max_temp}°C")
        
        # 数据更新时间
        update_time = current.get('time', 'N/A')
        output.append(f"\n【数据更新时间】 {update_time}")
        output.append("=" * 60)
        
        return '\n'.join(output)


class WeatherCLI:
    """天气查询命令行界面"""
    
    def __init__(self):
        self.api = WeatherAPI()
        self.cache = WeatherCache()
    
    def select_city(self, cities: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """
        让用户从匹配的城市列表中选择
        
        Args:
            cities: 匹配的城市列表
        
        Returns:
            用户选择的城市，或None如果取消选择
        """
        if len(cities) == 1:
            # 只有一个匹配结果，直接返回
            return cities[0]
        
        print("\n找到多个匹配的城市，请选择：")
        for i, city in enumerate(cities, 1):
            name = city.get('name', '未知')
            country = city.get('country', '')
            admin1 = city.get('admin1', '')
            
            parts = [name]
            if admin1:
                parts.append(admin1)
            if country:
                parts.append(country)
            
            print(f"  {i}. {' - '.join(parts)}")
        
        print(f"  0. 取消查询")
        
        while True:
            try:
                choice = input("\n请输入选项编号: ").strip()
                if choice == '0':
                    return None
                
                choice_num = int(choice)
                if 1 <= choice_num <= len(cities):
                    return cities[choice_num - 1]
                else:
                    print(f"无效选项，请输入 0-{len(cities)} 之间的数字")
            except ValueError:
                print("请输入有效的数字")
    
    def query_weather(self, city_input: str, auto_select: bool = False) -> Optional[str]:
        """
        查询天气的主函数
        
        Args:
            city_input: 用户输入的城市名或拼音
            auto_select: 是否自动选择第一个匹配结果（用于命令行参数模式）
        
        Returns:
            格式化的天气信息字符串，或None如果查询失败
        """
        normalized_input = city_input.strip().lower()
        
        if not normalized_input:
            print("错误：请输入城市名")
            return None
        
        # 先检查缓存
        print(f"正在查询 {city_input} 的天气...")
        
        cached_data = self.cache.get(normalized_input)
        if cached_data:
            print("（使用缓存数据）")
            return cached_data
        
        # 地理编码：获取城市经纬度
        try:
            # 多策略搜索：
            # 1. 检查拼音映射表，获取对应的中文名
            mapped_name = CHINESE_CITY_PINYIN_MAP.get(normalized_input)
            
            all_cities = []
            seen_city_ids = set()  # 用于去重
            
            # 策略1：使用拼音映射后的中文名，只搜索中国城市
            if mapped_name:
                print(f"正在尝试搜索 '{mapped_name}'（中国城市优先）...")
                try:
                    cities_cn = self.api.geocode_city(mapped_name, language='zh', country_code='CN')
                    if cities_cn:
                        for city in cities_cn:
                            city_id = city.get('id')
                            if city_id and city_id not in seen_city_ids:
                                seen_city_ids.add(city_id)
                                all_cities.append(city)
                except Exception:
                    pass  # 忽略此策略的错误，继续尝试其他策略
            
            # 策略2：使用标准化后的输入，只搜索中国城市（中文语言）
            print(f"正在尝试搜索 '{city_input}'（中国城市优先）...")
            try:
                cities_cn2 = self.api.geocode_city(normalized_input, language='zh', country_code='CN')
                if cities_cn2:
                    for city in cities_cn2:
                        city_id = city.get('id')
                        if city_id and city_id not in seen_city_ids:
                            seen_city_ids.add(city_id)
                            all_cities.append(city)
            except Exception:
                pass  # 忽略此策略的错误，继续尝试其他策略
            
            # 策略3：使用英文语言参数搜索（可能对拼音支持更好），只搜索中国城市
            if mapped_name or normalized_input.replace(' ', '').isalpha():
                print(f"正在尝试英文搜索...")
                try:
                    cities_en = self.api.geocode_city(normalized_input, language='en', country_code='CN')
                    if cities_en:
                        for city in cities_en:
                            city_id = city.get('id')
                            if city_id and city_id not in seen_city_ids:
                                seen_city_ids.add(city_id)
                                all_cities.append(city)
                except Exception:
                    pass  # 忽略此策略的错误，继续尝试其他策略
            
            # 策略4：如果中国城市没有找到，尝试搜索全球城市
            if not all_cities:
                print(f"未找到中国城市，正在尝试全球搜索...")
                try:
                    cities_global = self.api.geocode_city(normalized_input, language='zh')
                    if cities_global:
                        for city in cities_global:
                            city_id = city.get('id')
                            if city_id and city_id not in seen_city_ids:
                                seen_city_ids.add(city_id)
                                all_cities.append(city)
                except Exception:
                    pass
                
                # 同时尝试英文搜索
                if not all_cities:
                    try:
                        cities_global_en = self.api.geocode_city(normalized_input, language='en')
                        if cities_global_en:
                            for city in cities_global_en:
                                city_id = city.get('id')
                                if city_id and city_id not in seen_city_ids:
                                    seen_city_ids.add(city_id)
                                    all_cities.append(city)
                    except Exception:
                        pass
            
            if not all_cities:
                print(f"错误：未找到城市 '{city_input}'")
                print("提示：请检查城市名拼写是否正确，或尝试使用其他名称")
                return None
            
            # 优先显示中国城市，然后按人口降序排序
            def sort_key(city):
                # 中国城市优先级最高（country_code为CN，或country包含"中国"）
                is_china = (
                    city.get('country_code') == 'CN' or 
                    '中国' in str(city.get('country', ''))
                )
                # 中国城市返回(0, -人口)，其他城市返回(1, -人口)
                # 这样排序时中国城市会排在前面，且各自按人口降序
                return (0 if is_china else 1, -city.get('population', 0))
            
            cities_sorted = sorted(all_cities, key=sort_key)
            
            # 让用户选择城市，或者自动选择第一个
            if auto_select:
                selected_city = cities_sorted[0]
                print(f"自动选择: {selected_city.get('name', '未知')}")
            else:
                selected_city = self.select_city(cities_sorted)
            
            if not selected_city:
                print("查询已取消")
                return None
            
            city_name = selected_city.get('name', normalized_input)
            latitude = selected_city['latitude']
            longitude = selected_city['longitude']
            
            print(f"正在获取 {city_name} 的天气数据...")
            
            # 获取天气数据
            weather_data = self.api.get_weather(latitude, longitude)
            
            # 格式化输出
            formatted_output = WeatherFormatter.format_weather_data(
                selected_city, weather_data
            )
            
            # 保存到缓存
            self.cache.set(normalized_input, formatted_output)
            
            return formatted_output
            
        except Exception as e:
            print(f"查询失败：{str(e)}")
            print("可能的原因：")
            print("  1. 网络连接问题")
            print("  2. API服务暂时不可用")
            print("  3. 请检查您的网络连接后重试")
            return None
    
    def run(self) -> None:
        """运行命令行界面"""
        print("=" * 60)
        print("                    天气查询工具 v1.0")
        print("=" * 60)
        print("功能说明：")
        print("  1. 支持输入城市中文名或拼音进行查询")
        print("  2. 支持简单模糊匹配")
        print("  3. 查询结果会自动缓存30分钟")
        print("  4. 输入 'quit' 或 'exit' 退出程序")
        print("  5. 输入 'clear' 清空缓存")
        print("=" * 60)
        
        while True:
            try:
                user_input = input("\n请输入城市名（或输入 'quit' 退出）: ").strip()
                
                if not user_input:
                    continue
                
                # 处理特殊命令
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("感谢使用天气查询工具，再见！")
                    break
                
                if user_input.lower() == 'clear':
                    self.cache.clear()
                    print("缓存已清空")
                    continue
                
                # 查询天气
                result = self.query_weather(user_input)
                if result:
                    print()
                    print(result)
                    
            except KeyboardInterrupt:
                print("\n\n程序已中断，再见！")
                break
            except Exception as e:
                print(f"发生错误：{str(e)}")


def main():
    """主函数"""
    # 检查是否有命令行参数
    if len(sys.argv) > 1:
        # 命令行参数模式：直接查询指定城市
        city = ' '.join(sys.argv[1:])
        cli = WeatherCLI()
        result = cli.query_weather(city, auto_select=True)
        if result:
            print(result)
        sys.exit(0 if result else 1)
    else:
        # 交互模式
        cli = WeatherCLI()
        cli.run()


if __name__ == "__main__":
    main()
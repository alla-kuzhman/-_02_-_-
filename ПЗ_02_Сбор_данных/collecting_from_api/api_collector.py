import requests
import pandas as pd
import time
from typing import Dict, List
from datetime import datetime
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

class APIDataCollector:
    """Базовый класс для сбора данных через API"""
    
    def __init__(self, api_name: str):
        self.api_name = api_name
        self.session = requests.Session()
        self.setup_session()
    
    def setup_session(self):
        """Настройка HTTP сессии"""
        self.session.headers.update({
            'User-Agent': 'StudentDataCollector/1.0',
            'Accept': 'application/json',
            'Accept-Language': 'ru-RU,ru;q=0.9,en;q=0.8'
        })
    
    def make_request(self, endpoint: str, params: Dict = None) -> Dict:
        """
        Выполнение API запроса
        """
        try:
            url = f"{self.get_base_url()}{endpoint}"
            
            params = params or {}
            if self.api_name == 'openweathermap':
                params['appid'] = os.getenv('OPENWEATHER_API_KEY')
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Ошибка при запросе к {url}: {e}")
            return {}
    
    def get_base_url(self) -> str:
        """Получение базового URL API"""
        from utils.config import API_CONFIG
        return API_CONFIG[self.api_name]['base_url']
    
    def save_to_csv(self, data: List[Dict], filename: str):
        """
        Сохранение данных в CSV
        """
        if not data:
            print("Нет данных для сохранения")
            return
        
        df = pd.DataFrame(data)
        
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"Данные сохранены в {filename}")
        print(f"Всего записей: {len(df)}")
        
        print("\nПервые 5 записей:")
        print(df.head().to_string())


class WeatherDataCollector(APIDataCollector):
    """Сборщик данных о погоде"""
    
    def __init__(self):
        super().__init__('openweathermap')
    
    def get_current_weather(self, city: str, country_code: str = 'RU') -> Dict:
        """
        Получение текущей погоды для города
        """
        params = {
            'q': f'{city},{country_code}',
            'units': 'metric',
            'lang': 'ru'
        }
        
        data = self.make_request('/weather', params)
        
        if data.get('cod') == 200:
            return self._parse_weather_data(data, city)
        else:
            print(f"Ошибка для города {city}: {data.get('message', 'Unknown error')}")
            return {}
    
    def _parse_weather_data(self, data: Dict, city: str) -> Dict:
        """Парсинг данных о погоде"""
        return {
            'city': city,
            'country': data['sys']['country'],
            'temperature': data['main']['temp'],
            'feels_like': data['main']['feels_like'],
            'humidity': data['main']['humidity'],
            'pressure': data['main']['pressure'],
            'weather': data['weather'][0]['description'],
            'wind_speed': data['wind']['speed'],
            'cloudiness': data['clouds']['all'],
            'visibility': data.get('visibility', 'N/A'),
            'timestamp': datetime.fromtimestamp(data['dt']).strftime('%Y-%m-%d %H:%M:%S'),
            'sunrise': datetime.fromtimestamp(data['sys']['sunrise']).strftime('%H:%M:%S'),
            'sunset': datetime.fromtimestamp(data['sys']['sunset']).strftime('%H:%M:%S')
        }
    
    def collect_multiple_cities(self, cities: List[str]) -> List[Dict]:
        """
        Сбор погоды для нескольких городов
        """
        all_weather = []
        
        print("Начинаем сбор данных о погоде...")
        
        for i, city in enumerate(cities, 1):
            print(f"[{i}/{len(cities)}] Получаем погоду для {city}...")
            
            weather_data = self.get_current_weather(city)
            if weather_data:
                all_weather.append(weather_data)
            
            time.sleep(1.2)
        
        print(f"\nСобраны данные для {len(all_weather)} городов")
        return all_weather


class CurrencyDataCollector(APIDataCollector):
    """Сборщик курсов валют ЦБ РФ"""
    
    def __init__(self):
        super().__init__('cbr')
    
    def get_daily_rates(self) -> List[Dict]:
        """Получение ежедневных курсов валют"""
        data = self.make_request('/daily_json.js')
        
        if not data:
            return []
        
        rates = []
        date = data['Date'][:10]
        
        for currency_code, currency_data in data['Valute'].items():
            rates.append({
                'date': date,
                'currency_code': currency_code,
                'currency_name': currency_data['Name'],
                'nominal': currency_data['Nominal'],
                'value': currency_data['Value'],
                'previous': currency_data['Previous']
            })
        
        return rates
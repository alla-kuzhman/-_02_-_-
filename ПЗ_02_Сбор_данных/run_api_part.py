import requests
import pandas as pd
import time
import os
from datetime import datetime
from dotenv import load_dotenv

# Загружаем ключ из .env
load_dotenv()
API_KEY = os.getenv('OPENWEATHER_API_KEY')

# Города
CITIES = ['Moscow', 'Saint Petersburg', 'Novosibirsk', 'London', 'Tokyo']

def collect_weather():
    print("Сбор данных о погоде")
    print(f"API ключ: {'Есть' if API_KEY else 'Нет'}")
    
    all_data = []
    
    for i, city in enumerate(CITIES, 1):
        print(f"[{i}/{len(CITIES)}] Получаем {city}...")
        
        try:
            url = "https://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': f'{city},RU',
                'appid': API_KEY,
                'units': 'metric',
                'lang': 'ru'
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get('cod') == 200:
                weather_data = {
                    'city': city,
                    'country': data['sys']['country'],
                    'temperature': data['main']['temp'],
                    'feels_like': data['main']['feels_like'],
                    'humidity': data['main']['humidity'],
                    'pressure': data['main']['pressure'],
                    'weather': data['weather'][0]['description'],
                    'wind_speed': data['wind']['speed'],
                    'cloudiness': data['clouds']['all'],
                    'timestamp': datetime.fromtimestamp(data['dt']).strftime('%Y-%m-%d %H:%M:%S')
                }
                all_data.append(weather_data)
                print(f"   Успешно")
            else:
                print(f"   Ошибка: {data.get('message')}")
                
        except Exception as e:
            print(f"   Ошибка: {e}")
        
        time.sleep(1.2)
    
    # Сохраняем
    if all_data:
        df = pd.DataFrame(all_data)
        os.makedirs('collecting_from_api/data', exist_ok=True)
        output_file = 'collecting_from_api/data/weather_data.csv'
        df.to_csv(output_file, index=False, encoding='utf-8-sig')
        
        print(f"\nСохранено: {output_file}")
        print(f"Записей: {len(df)}")
        print("\nПервые 3 строки:")
        print(df.head(3).to_string())
    else:
        print("\nНе удалось собрать данные")

if __name__ == "__main__":
    collect_weather()
API_CONFIG = {
    "openweathermap": {
        "base_url": "https://api.openweathermap.org/data/2.5",
        "api_key": "ВАШ_API_КЛЮЧ",
        "endpoints": {
            "current": "/weather",
            "forecast": "/forecast"
        }
    },
    "cbr": {
        "base_url": "https://www.cbr-xml-daily.ru",
        "endpoints": {
            "daily": "/daily_json.js",
            "archive": "/archive/{YEAR}/{MONTH}/{DAY}/daily_json.js"
        }
    }
}

CITIES = ["Moscow", "Saint Petersburg", "Novosibirsk", "London", "Tokyo"]

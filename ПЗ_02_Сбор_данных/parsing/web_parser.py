from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import pandas as pd
import time
import os

class HabrParser:
    """Парсер статей с Habr.com"""
    
    def __init__(self, headless=True):
        """
        Инициализация парсера
        
        Args:
            headless: Запуск браузера в фоновом режиме
        """
        
        # Настройки Chrome
        chrome_options = Options()
        if headless:
            chrome_options.add_argument('--headless=new')  # Новый headless режим
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        # Убираем признаки автоматизации
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Автоустановка ChromeDriver
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # Скрываем автоматизацию
        self.driver.execute_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )
    
    def parse_articles(self, page_count=2):
        """
        Парсинг статей с Habr
        
        Args:
            page_count: Количество страниц для парсинга
        
        Returns:
            Список словарей с данными статей
        """
        all_articles = []
        
        print(f"Начинаем парсинг {page_count} страниц...")
        
        for page_num in range(1, page_count + 1):
            print(f"   Страница {page_num}/{page_count}...")
            
            # URL страницы
            url = f"https://habr.com/ru/all/page{page_num}/"
            
            try:
                # Загружаем страницу
                self.driver.get(url)
                time.sleep(3)  # Ждем загрузки
                
                # Прокручиваем вниз
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)
                
                # Получаем HTML
                html = self.driver.page_source
                articles = self._extract_articles(html)
                
                all_articles.extend(articles)
                print(f"   Найдено статей: {len(articles)}")
                
                # Пауза между страницами
                if page_num < page_count:
                    time.sleep(2)
                    
            except Exception as e:
                print(f"   Ошибка на странице {page_num}: {e}")
                continue
        
        print(f"Всего собрано статей: {len(all_articles)}")
        return all_articles
    
    def _extract_articles(self, html):
        """Извлечение статей из HTML"""
        soup = BeautifulSoup(html, 'html.parser')
        articles = []
        
        # Новые селекторы для Habr
        article_elements = soup.find_all('article', class_='tm-articles-list__item')
        
        for article in article_elements:
            try:
                # Заголовок
                title_elem = article.find('h2', class_='tm-title')
                if title_elem:
                    title_link = title_elem.find('a', class_='tm-title__link')
                    title = title_link.text.strip() if title_link else title_elem.text.strip()
                else:
                    title = "Без заголовка"
                
                # Ссылка
                link = ""
                title_link = article.find('a', class_='tm-title__link')
                if title_link and 'href' in title_link.attrs:
                    link = f"https://habr.com{title_link['href']}"
                
                # Автор
                author_elem = article.find('a', class_='tm-user-info__username')
                author = author_elem.text.strip() if author_elem else "Неизвестно"
                
                # Время публикации
                time_elem = article.find('time')
                if time_elem and 'datetime' in time_elem.attrs:
                    pub_time = time_elem['datetime']
                else:
                    pub_time = ""
                
                # Рейтинг
                rating_elem = article.find('span', class_='tm-votes-meter__value')
                rating = rating_elem.text.strip() if rating_elem else "0"
                
                # Хабы
                hubs = []
                hub_elements = article.find_all('a', class_='tm-publication-hub__link')
                for hub in hub_elements:
                    hubs.append(hub.text.strip())
                
                # Текст превью
                preview_elem = article.find('div', class_='article-formatted-body')
                preview = preview_elem.text.strip()[:200] + '...' if preview_elem else ""
                
                # Сохраняем данные
                article_data = {
                    'title': title,
                    'link': link,
                    'author': author,
                    'publication_time': pub_time,
                    'rating': rating,
                    'hubs': ', '.join(hubs[:3]),  # Первые 3 хаба
                    'preview': preview,
                    'scraped_at': time.strftime('%Y-%m-%d %H:%M:%S')
                }
                
                articles.append(article_data)
                
            except Exception as e:
                # Пропускаем статью с ошибкой
                continue
        
        return articles
    
    def close(self):
        """Закрытие браузера"""
        if self.driver:
            self.driver.quit()

def save_to_csv(data, filename):
    """
    Сохранение данных в CSV
    
    Args:
        data: Список словарей с данными
        filename: Путь к файлу
    """
    if not data:
        print("Нет данных для сохранения")
        return None
    
    try:
        df = pd.DataFrame(data)
        
        # Создаем папку если нет
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        # Сохраняем
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"Данные сохранены: {filename}")
        print(f"Записей: {len(df)} | Колонок: {len(df.columns)}")
        
        return df
        
    except Exception as e:
        print(f"Ошибка при сохранении: {e}")
        return None
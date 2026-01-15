from parsing.web_parser import HabrParser, save_to_csv

def main():
    print("Парсинг статей с habr.com")
    
    parser = None
    try:
        # 1. Создаем парсер (headless=True - браузер не показывается)
        parser = HabrParser(headless=True)
        
        # 2. Парсим 2 страницы
        print("\nСобираем статьи...")
        articles = parser.parse_articles(page_count=2)
        
        if articles:
            # 3. Сохраняем в CSV
            print("\nСохраняем данные...")
            df = save_to_csv(articles, 'parsing/data/habr_articles.csv')
            
            # 4. Показываем результат
            if df is not None:
                print(f"Всего статей: {len(df)}")
                print(f"Колонки: {', '.join(df.columns)}")
                
                print("\nПервые 3 статьи:")
                for i, (_, row) in enumerate(df.head(3).iterrows(), 1):
                    print(f"{i}. {row['title'][:60]}...")
                    print(f"   Автор: {row['author']}")
                    print(f"   Рейтинг: {row['rating']}")
                    print(f"   Время: {row['publication_time'][:10]}")
                    print()
        else:
            print("\nНе удалось собрать статьи")
            
    except Exception as e:
        print(f"\nКритическая ошибка: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        # Всегда закрываем браузер
        if parser:
            parser.close()

if __name__ == "__main__":
    main()
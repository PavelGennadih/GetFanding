import requests
import time
from datetime import datetime, timedelta

print("Загрузка данных...")

# Автоматически рассчитываем даты: год до сегодняшнего дня
end_date = datetime.now()
start_date = end_date - timedelta(days=730)

# Форматируем даты для запроса
start_str = start_date.strftime('%Y-%m-%d')
end_str = end_date.strftime('%Y-%m-%d')

print(f"Период: {start_str} - {end_str}")

all_data = []
for start in range(0, 1000, 100):  # Максимум 10 страниц
    url = f"https://iss.moex.com/iss/history/engines/futures/markets/forts/securities/USDRUBF.json"
    params = {
        'from': start_str,
        'till': end_str,
        'iss.meta': 'off',
        'history.columns': 'TRADEDATE,SWAPRATE',
        'start': start
    }
    
    print(f"Страница {start//100 + 1}...")
    response = requests.get(url, params=params)
    data = response.json()
    
    page_data = data['history']['data']
    if not page_data:
        break
        
    all_data.extend(page_data)
    print(f"  +{len(page_data)} (всего: {len(all_data)})")
    time.sleep(0.5)

print(f"\nЗагружено: {len(all_data)} записей")

# Генерируем код
with open("USDRUBF_funding.pine", "w", encoding="utf-8") as f:
    f.write("//@version=6\n")
    f.write('indicator("Funding Rate USDRUBF", overlay=false)\n\n')
    f.write("isDate(y,m,d) => year==y and month==m and dayofmonth==d\n")
    f.write("var float fundingRate = 0.0\n\n")
    
    for row in all_data:
        date, rate = row[0], row[1]
        y, m, d = date.split('-')
        f.write(f"if isDate({y}, {m}, {d})\n    fundingRate := {rate}\n")
    
    f.write("\nif na(fundingRate)\n    fundingRate := fundingRate[1]\n\n")
    f.write("plot(fundingRate, color=color.orange, linewidth=2)\n")
    f.write("hline(0)\n")

print("✅ Готово! Файл USDRUBF_funding.pine создан")
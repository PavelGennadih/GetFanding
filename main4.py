import requests
from datetime import datetime, timedelta

print("Загрузка данных...")

# Отключаем обработку сигналов полностью
import os
if os.name == 'nt':  # Если Windows
    import msvcrt
    # Функция для проверки клавиш без блокировки
    def kbhit():
        return msvcrt.kbhit()

session = requests.Session()
end_date = datetime.now()
start_date = end_date - timedelta(days=730)

all_data = []
page = 0

while True:
    print(f"\nСтраница {page + 1}...")
    
    params = {
        'from': start_date.strftime('%Y-%m-%d'),
        'till': end_date.strftime('%Y-%m-%d'),
        'iss.meta': 'off',
        'history.columns': 'TRADEDATE,SWAPRATE',
        'start': page * 100
    }
    
    try:
        response = session.get(
            "https://iss.moex.com/iss/history/engines/futures/markets/forts/securities/USDRUBF.json",
            params=params,
            timeout=30
        )
        data = response.json()
        
        page_data = data['history']['data']
        if not page_data:
            break
            
        all_data.extend(page_data)
        print(f"  +{len(page_data)} (всего: {len(all_data)})")
        
        if len(page_data) < 100:
            break
            
    except Exception as e:
        print(f"Ошибка: {e}")
        break
    
    page += 1
    
    # Просто ждем, игнорируя прерывания
    try:
        import time
        time.sleep(0.3)
    except:
        pass  # Игнорируем любые прерывания

print(f"\n📊 Загружено: {len(all_data)} записей")

if all_data:
    with open(f"USDRUBF_funding_{datetime.now().strftime('%Y%m%d')}.pine", "w", encoding="utf-8") as f:
        f.write("//@version=6\nindicator(\"Funding Rate USDRUBF\", overlay=false)\n\n")
        f.write("isDate(y,m,d) => year==y and month==m and dayofmonth==d\n")
        f.write("var float fundingRate = 0.0\n\n")
        
        for row in all_data:
            date, rate = row[0], row[1]
            y, m, d = date.split('-')
            f.write(f"if isDate({y}, {m}, {d})\n    fundingRate := {rate}\n")
        
        f.write("\nif na(fundingRate)\n    fundingRate := fundingRate[1]\n\n")
        f.write("plot(fundingRate, color=color.orange, linewidth=2)\nhline(0)\n")
    
    print(f"✅ Файл создан")
import requests
import time
from datetime import datetime, timedelta

print("Загрузка данных с持久ным соединением...")

# Используем сессию для поддержания соединения
session = requests.Session()
session.headers.update({
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
})

end_date = datetime.now()
start_date = end_date - timedelta(days=730)

all_data = []
page = 0

while True:
    start_offset = page * 100
    print(f"\n📄 Страница {page + 1}...")
    
    url = "https://iss.moex.com/iss/history/engines/futures/markets/forts/securities/USDRUBF.json"
    params = {
        'from': start_date.strftime('%Y-%m-%d'),
        'till': end_date.strftime('%Y-%m-%d'),
        'iss.meta': 'off',
        'history.columns': 'TRADEDATE,SWAPRATE',
        'start': start_offset
    }
    
    try:
        response = session.get(url, params=params, timeout=30)
        data = response.json()
        
        if 'history' in data and 'data' in data['history']:
            page_data = data['history']['data']
            
            if not page_data:
                break
                
            all_data.extend(page_data)
            print(f"  ✅ +{len(page_data)} (всего: {len(all_data)})")
            
            if len(page_data) < 100:
                break
        else:
            break
            
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        break
    
    page += 1
    
    # Маленькие задержки
    for _ in range(3):
        time.sleep(0.1)

print(f"\n📊 Загружено: {len(all_data)} записей")

if all_data:
    filename = f"USDRUBF_funding_{datetime.now().strftime('%Y%m%d')}.pine"
    with open(filename, "w", encoding="utf-8") as f:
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
    
    print(f"✅ Файл {filename} создан")
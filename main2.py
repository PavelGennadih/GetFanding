import requests
import time
from datetime import datetime, timedelta
import signal
import sys

# Флаг для graceful shutdown
running = True

def signal_handler(sig, frame):
    global running
    print("\n⚠️ Получен сигнал прерывания, завершаем работу...")
    running = False

signal.signal(signal.SIGINT, signal_handler)

print("Загрузка данных...")
print("=" * 50)

end_date = datetime.now()
start_date = end_date - timedelta(days=730)

start_str = start_date.strftime('%Y-%m-%d')
end_str = end_date.strftime('%Y-%m-%d')

print(f"Период: {start_str} - {end_str}")

all_data = []
current_date = start_date
page = 0

while running:
    start_offset = page * 100
    print(f"\n📄 Страница {page + 1} (start={start_offset})...")
    
    url = "https://iss.moex.com/iss/history/engines/futures/markets/forts/securities/USDRUBF.json"
    params = {
        'from': start_str,
        'till': end_str,
        'iss.meta': 'off',
        'history.columns': 'TRADEDATE,SWAPRATE',
        'start': start_offset
    }
    
    try:
        response = requests.get(url, params=params, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            
            if 'history' in data and 'data' in data['history']:
                page_data = data['history']['data']
                
                if not page_data:
                    print("  📌 Данные закончились")
                    break
                    
                all_data.extend(page_data)
                print(f"  ✅ +{len(page_data)} (всего: {len(all_data)})")
                
                if len(page_data) < 100:
                    print("  📌 Последняя страница")
                    break
            else:
                print("  ❌ Неверный формат ответа")
                break
        else:
            print(f"  ❌ Ошибка HTTP: {response.status_code}")
            break
            
    except requests.exceptions.Timeout:
        print("  ⏰ Таймаут, пробуем следующую страницу...")
    except requests.exceptions.ConnectionError:
        print("  🔌 Ошибка соединения, пробуем следующую страницу...")
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        if "Connection aborted" in str(e):
            print("  🔌 Соединение прервано, пробуем дальше...")
        else:
            break
    
    page += 1
    
    # Вместо sleep используем небольшую задержку с проверкой флага
    for i in range(3):  # 3 секунды с проверками каждую секунду
        if not running:
            break
        time.sleep(0.1)  # Маленькие задержки вместо одной большой

print("\n" + "=" * 50)
print(f"📊 Загружено: {len(all_data)} записей")

if all_data:
    # Убираем дубликаты
    unique_data = {}
    for row in all_data:
        date, rate = row[0], row[1]
        unique_data[date] = rate
    
    sorted_dates = sorted(unique_data.keys())
    
    print(f"📅 Уникальных дат: {len(sorted_dates)}")
    print(f"📈 Диапазон: {sorted_dates[0]} - {sorted_dates[-1]}")
    
    # Генерируем код
    filename = f"USDRUBF_funding_{datetime.now().strftime('%Y%m%d')}.pine"
    with open(filename, "w", encoding="utf-8") as f:
        f.write("//@version=6\n")
        f.write('indicator("Funding Rate USDRUBF", overlay=false)\n\n')
        f.write("isDate(y,m,d) => year==y and month==m and dayofmonth==d\n")
        f.write("var float fundingRate = 0.0\n\n")
        
        for date in sorted_dates:
            rate = unique_data[date]
            y, m, d = date.split('-')
            f.write(f"if isDate({y}, {m}, {d})\n    fundingRate := {rate}\n")
        
        f.write("\nif na(fundingRate)\n    fundingRate := fundingRate[1]\n\n")
        f.write("plot(fundingRate, color=color.orange, linewidth=2)\n")
        f.write("hline(0)\n")
    
    print(f"✅ Файл {filename} создан")
else:
    print("❌ Нет данных для сохранения")
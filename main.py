import requests
import json
from datetime import datetime, timedelta

# --- НАСТРОЙКИ ---
INSTRUMENT = "USDRUBF"
# Даты можно сделать динамическими, например, брать последний год
END_DATE = datetime.now().strftime("%Y-%m-%d")
START_DATE = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d")
# ---

# 1. Загружаем данные из API MOEX
print(f"Загружаем данные для {INSTRUMENT} с {START_DATE} по {END_DATE}...")
url = f"https://iss.moex.com/iss/history/engines/futures/markets/forts/securities/{INSTRUMENT}.json"
params = {
    'from': START_DATE,
    'till': END_DATE,
    'iss.meta': 'off', # Отключаем метаданные для простоты
    'iss.only': 'history',
    'history.columns': 'TRADEDATE,SWAPRATE'
}

response = requests.get(url, params=params)
data = response.json()

# 2. Извлекаем данные и генерируем строки для Pine Script
pine_lines = []
history_data = data['history']['data']

print(f"Найдено записей: {len(history_data)}")
for row in history_data:
    trade_date = row[0]  # Дата уже в формате ISO (ГГГГ-ММ-ДД)
    swap_rate = row[1]   # Значение ставки
    
    # Создаем строку для Pine Script
    # Используем timestamp с правильным форматом даты
    pine_line = f'fundingRate := time == timestamp("{trade_date}") ? {swap_rate} : fundingRate'
    pine_lines.append(pine_line)

# 3. Формируем полный код индикатора
pine_code = f"""//@version=5
indicator("Funding Rate {INSTRUMENT} (Auto-updated)", overlay=false, max_lines_count=500)

// Данные автоматически обновлены: {datetime.now().strftime("%Y-%m-%d %H:%M")}
// Источник: MOEX ISS

fundingRate = float(na)

// --- НАЧАЛО БЛОКА ДАННЫХ ---
{chr(10).join(pine_lines)}
// --- КОНЕЦ БЛОКА ДАННЫХ ---

// График ставок
plot(fundingRate, title="Funding Rate", color=color.orange, linewidth=2)
hline(0, "Zero Line", color=color.gray, linestyle=hline.style_dashed)

// Заливка области
fill(plot(fundingRate, display=display.none), hline(0), 
     color = fundingRate > 0 ? color.new(color.green, 85) : color.new(color.red, 85))

// Отображение текущего значения
if (barstate.islast)
    label.new(bar_index, high, 
        text="Today's Funding: " + str.tostring(fundingRate),
        color=color.blue, textcolor=color.white, style=label.style_label_lower_right)
"""

# 4. Сохраняем код в файл
with open(f'{INSTRUMENT}_funding_indicator.pine', 'w', encoding='utf-8') as f:
    f.write(pine_code)

print(f"Готово! Индикатор сохранен в файл: {INSTRUMENT}_funding_indicator.pine")
print("Скопируйте содержимое этого файла в Pine Editor TradingView.")

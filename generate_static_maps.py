# -*- coding: utf-8 -*-
"""
Генерация статичных PNG-карт маршрутов (Вариант A и B).
Формат: карта слева + таймлайн справа (travel-инфографика).
Нумерованные точки, стрелки направления, дни, масштаб. Только Корея.
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np
import matplotlib.font_manager as fm

# Пробуем найти шрифт с кириллицей
for fname in ['Arial', 'Segoe UI', 'DejaVu Sans', 'Tahoma']:
    matches = [f for f in fm.fontManager.ttflist if fname.lower() in f.name.lower()]
    if matches:
        plt.rcParams['font.family'] = fname
        break
plt.rcParams['axes.unicode_minus'] = False

# === КООРДИНАТЫ ТОЧЕК (lat, lon) ===
pts = {
    "Incheon": (37.46, 126.44),
    "Gyeongbokgung": (37.5796, 126.977),
    "Bukchon": (37.582, 126.983),
    "Ikseon": (37.5745, 126.987),
    "Ssangmun": (37.648, 127.035),
    "Seongsu": (37.5445, 127.056),
    "Changdeokgung": (37.5794, 126.991),
    "Gwangjang": (37.570, 126.999),
    "Namsan": (37.551, 126.988),
    "HBC": (37.545, 126.985),
    "COEX": (37.5126, 127.059),
    "Myeongdong": (37.5636, 126.983),
    "Hongdae": (37.556, 126.924),
    "Spa_Land": (37.555, 126.971),
    "Gimpo": (37.558, 126.795),
    "Jeju_city": (33.50, 126.53),
    "Seopjikoji": (33.428, 126.935),
    "Seongsan": (33.459, 126.943),
    "Woljeongri": (33.555, 126.85),
    "Udo": (33.505, 126.95),
    "Manjanggul": (33.53, 126.77),
    "Busan": (35.18, 129.08),
    "Gwangalli": (35.146, 129.13),
    "Haedong": (35.254, 129.223),
    "Igidae": (35.105, 129.13),
    "Songdo_cable": (35.077, 129.02),
    "Jagalchi": (35.097, 129.030),
}

# === МАРШРУТ A: Сеул + Чеджу ===
route_a = [
    # (key, short_label, day, category)
    ("Incheon", "Incheon (прилёт)", 2, "transit"),
    ("Gyeongbokgung", "Кёнбоккун (ханбок)", 3, "culture"),
    ("Bukchon", "Bukchon Village", 3, "culture"),
    ("Ikseon", "Ikseon-dong (кафе)", 3, "food"),
    ("Ssangmun", "Ssangmun-dong (дорама)", 4, "kdrama"),
    ("Seongsu", "Seongsu + Korean BBQ", 4, "food"),
    ("Changdeokgung", "Чхандоккун + Сад", 5, "culture"),
    ("Gwangjang", "Рынок Кванджан", 5, "food"),
    ("Namsan", "Namsan Tower (закат)", 5, "nature"),
    ("HBC", "Haebangchon (ужин)", 5, "food"),
    ("COEX", "COEX Library", 6, "shop"),
    ("Myeongdong", "Мёндон (косметика)", 6, "shop"),
    ("Hongdae", "Хондэ (мода)", 6, "shop"),
    ("Spa_Land", "Чимчильбан Spa", 7, "experience"),
    ("Gimpo", "Gimpo→Jeju (Jin Air)", 7, "transit"),
    ("Jeju_city", "Чеджу (заселение)", 7, "transit"),
    ("Seopjikoji", "Seopjikoji (Ва-банк)", 8, "kdrama"),
    ("Seongsan", "Seongsan (UNESCO)", 8, "nature"),
    ("Woljeongri", "Пляж Woljeongri", 8, "nature"),
    ("Udo", "Остров Удо (автобус)", 9, "nature"),
    ("Gimpo", "Jeju→Gimpo (вечер)", 9, "transit"),
    ("Incheon", "Incheon→Москва", 10, "transit"),
]

# === МАРШРУТ B: Сеул + Пусан ===
route_b = [
    ("Incheon", "Incheon (прилёт)", 2, "transit"),
    ("Gyeongbokgung", "Кёнбоккун (ханбок)", 3, "culture"),
    ("Bukchon", "Bukchon Village", 3, "culture"),
    ("Ikseon", "Ikseon-dong (кафе)", 3, "food"),
    ("Ssangmun", "Ssangmun-dong (дорама)", 4, "kdrama"),
    ("Seongsu", "Seongsu + Korean BBQ", 4, "food"),
    ("COEX", "COEX Library", 5, "shop"),
    ("Myeongdong", "Мёндон (косметика)", 5, "shop"),
    ("Hongdae", "Хондэ (мода)", 5, "shop"),
    ("Changdeokgung", "Чхандоккун + Сад", 6, "culture"),
    ("Gwangjang", "Рынок Кванджан", 6, "food"),
    ("Busan", "KTX→Пусан (2.5ч)", 6, "transit"),
    ("Gwangalli", "Пляж Кванали", 6, "nature"),
    ("Haedong", "Храм Haedong", 7, "culture"),
    ("Igidae", "Igidae Walk (5км)", 8, "nature"),
    ("Songdo_cable", "Канатка Сонгдо", 9, "nature"),
    ("Jagalchi", "Хве (рынок Чагальчи)", 9, "food"),
    ("Busan", "KTX→Сеул + чимчильбан", 9, "transit"),
    ("Incheon", "Incheon→Москва", 10, "transit"),
]

# === ЦВЕТА КАТЕГОРИЙ ===
cat_colors = {
    "transit": "#9E9E9E",
    "culture": "#7B1FA2",
    "food": "#F57C00",
    "kdrama": "#388E3C",
    "nature": "#1565C0",
    "shop": "#C62828",
    "experience": "#00838F",
}
cat_labels = {
    "transit": "Транзит",
    "culture": "Культура",
    "food": "Еда",
    "kdrama": "К-драма",
    "nature": "Природа",
    "shop": "Шоппинг",
    "experience": "Опыт",
}

# === УПРОЩЁННЫЙ КОНТУР КОРЕИ ===
korea_mainland = np.array([
    [38.6, 128.3], [38.3, 128.5], [37.8, 129.0], [37.4, 129.2],
    [37.0, 129.4], [36.5, 129.4], [36.0, 129.5], [35.5, 129.3],
    [35.1, 129.1], [34.9, 128.8], [34.8, 128.4], [34.9, 128.0],
    [35.0, 127.5], [34.9, 127.0], [34.8, 126.5], [34.7, 126.2],
    [34.8, 126.0], [35.0, 126.0], [35.3, 126.1], [35.6, 126.2],
    [36.0, 126.0], [36.3, 125.8], [36.6, 125.9], [37.0, 125.7],
    [37.3, 125.5], [37.6, 125.2], [37.8, 125.5], [38.0, 125.8],
    [38.2, 126.0], [38.4, 126.5], [38.6, 127.0], [38.5, 127.5],
    [38.6, 128.0], [38.6, 128.3],
])
jeju_island = np.array([
    [33.55, 126.15], [33.52, 126.3], [33.48, 126.5], [33.45, 126.7],
    [33.42, 126.85], [33.40, 126.9], [33.42, 127.0], [33.45, 127.1],
    [33.50, 127.0], [33.53, 126.85], [33.55, 126.7], [33.57, 126.5],
    [33.56, 126.3], [33.55, 126.15],
])


def draw_map(route, title, filename, route_color, budget_text):
    """Рисует инфографику: карта слева + таймлайн справа."""
    fig = plt.figure(figsize=(16, 20), dpi=150)
    fig.patch.set_facecolor('#FAFAFA')
    
    # Layout: карта 65% слева, таймлайн 35% справа
    ax_map = fig.add_axes([0.02, 0.05, 0.60, 0.88])  # карта
    ax_tl = fig.add_axes([0.65, 0.05, 0.33, 0.88])   # таймлайн
    
    # === КАРТА ===
    ax = ax_map
    ax.set_facecolor('#E8F4FD')
    
    # Контур Кореи
    ax.fill(korea_mainland[:, 1], korea_mainland[:, 0],
            color='#F0EFE8', edgecolor='#BDBDBD', linewidth=1.5, zorder=1)
    ax.fill(jeju_island[:, 1], jeju_island[:, 0],
            color='#F0EFE8', edgecolor='#BDBDBD', linewidth=1.5, zorder=1)
    
    # Моря
    ax.text(125.8, 35.8, 'Жёлтое\nморе', fontsize=9, color='#90CAF9',
            ha='center', style='italic', zorder=1)
    ax.text(129.8, 36.8, 'Восточное\nморе', fontsize=9, color='#90CAF9',
            ha='center', style='italic', zorder=1)
    
    # Границы
    all_lats = [pts[k][0] for k, _, _, _ in route]
    all_lons = [pts[k][1] for k, _, _, _ in route]
    ax.set_xlim(min(all_lons) - 0.25, max(all_lons) + 0.25)
    ax.set_ylim(min(all_lats) - 0.2, max(all_lats) + 0.2)
    
    # Линии маршрута со стрелками
    for i in range(len(route) - 1):
        k1, _, d1, _ = route[i]
        k2, _, d2, _ = route[i + 1]
        if k1 == k2:
            continue
        lat1, lon1 = pts[k1]
        lat2, lon2 = pts[k2]
        is_long = (abs(lat1 - lat2) > 1.0)
        style = "arc3,rad=0.15" if is_long else "arc3,rad=0.08"
        ls = '--' if is_long else '-'
        ax.annotate("", xy=(lon2, lat2), xytext=(lon1, lat1),
                   arrowprops=dict(arrowstyle="-|>", color=route_color,
                                  lw=2.2, linestyle=ls,
                                  connectionstyle=style,
                                  mutation_scale=15),
                   zorder=3)
    
    # Точки (нумерованные кружки)
    plotted = {}
    for i, (key, label, day, cat) in enumerate(route):
        lat, lon = pts[key]
        color = cat_colors[cat]
        offset_key = key
        if offset_key in plotted:
            plotted[offset_key] += 1
            lon += 0.025 * plotted[offset_key]
            lat += 0.02 * plotted[offset_key]
        else:
            plotted[offset_key] = 0
        
        circle = plt.Circle((lon, lat), 0.022, color=color, zorder=5,
                           ec='white', linewidth=1.5)
        ax.add_patch(circle)
        ax.text(lon, lat, str(i + 1), fontsize=7.5, fontweight='bold',
               color='white', ha='center', va='center', zorder=6)
    
    # Масштаб
    sc_lat = min(all_lats) + 0.08
    sc_lon = min(all_lons) - 0.1
    ax.plot([sc_lon, sc_lon + 0.45], [sc_lat, sc_lat], color='#333', lw=2.5, zorder=7)
    ax.plot([sc_lon, sc_lon], [sc_lat - 0.025, sc_lat + 0.025], color='#333', lw=2.5, zorder=7)
    ax.plot([sc_lon + 0.45, sc_lon + 0.45], [sc_lat - 0.025, sc_lat + 0.025], color='#333', lw=2.5, zorder=7)
    ax.text(sc_lon + 0.225, sc_lat + 0.06, '~50 км', fontsize=9, ha='center',
           color='#333', fontweight='bold', zorder=7)
    
    ax.set_title(title, fontsize=15, fontweight='bold', pad=12, color='#1A237E', loc='center')
    ax.grid(True, alpha=0.12, color='#666')
    ax.tick_params(labelsize=7, colors='#999')
    ax.set_xlabel('Долгота (°E)', fontsize=8, color='#999')
    ax.set_ylabel('Широта (°N)', fontsize=8, color='#999')
    
    # === ТАЙМЛАЙН (справа) ===
    ax_tl.set_facecolor('#FAFAFA')
    ax_tl.set_xlim(0, 10)
    ax_tl.set_ylim(0, len(route) + 2)
    ax_tl.axis('off')
    ax_tl.set_title('МАРШРУТ ПО ДНЯМ', fontsize=12, fontweight='bold',
                   color='#333', pad=10)
    
    y_pos = len(route) + 1
    prev_day = None
    for i, (key, label, day, cat) in enumerate(route):
        color = cat_colors[cat]
        
        # Заголовок дня
        if day != prev_day:
            y_pos -= 0.3
            ax_tl.text(0.3, y_pos, f"ДЕНЬ {day}", fontsize=9, fontweight='bold',
                      color='#1A237E', va='center')
            ax_tl.axhline(y=y_pos - 0.15, xmin=0.03, xmax=0.97,
                         color='#E0E0E0', linewidth=0.8)
            y_pos -= 0.7
            prev_day = day
        
        # Точка
        circle = plt.Circle((0.7, y_pos), 0.18, color=color, transform=ax_tl.transData,
                           ec='white', linewidth=1, zorder=5)
        ax_tl.add_patch(circle)
        ax_tl.text(0.7, y_pos, str(i + 1), fontsize=7, fontweight='bold',
                  color='white', ha='center', va='center', zorder=6)
        ax_tl.text(1.2, y_pos, label, fontsize=8.5, color='#333',
                  va='center', ha='left')
        y_pos -= 1.0
    
    # Бюджет внизу таймлайна
    ax_tl.text(0.3, y_pos - 0.5, budget_text, fontsize=10, fontweight='bold',
              color=route_color, va='center')
    ax_tl.text(0.3, y_pos - 1.2, '14-24 сен 2026 | 2 чел | Вылет: 23 сен',
              fontsize=8.5, color='#777', va='center', style='italic')
    
    # Легенда категорий (внизу карты)
    legend_patches = [mpatches.Patch(color=cat_colors[k], label=cat_labels[k])
                     for k in ["culture", "nature", "food", "kdrama", "shop", "experience", "transit"]]
    ax.legend(handles=legend_patches, loc='lower right', fontsize=7.5,
             framealpha=0.92, edgecolor='#ccc', ncol=2, title="Категории:",
             title_fontsize=8)
    
    plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    print(f"Карта сохранена: {filename}")


# === ГЕНЕРАЦИЯ ===
draw_map(route_a, "ВАРИАНТ A: СЕУЛ + ЧЕДЖУ (14-24 сен 2026)",
         "d:/Travel_Korea/map_variant_A.png", "#1565C0",
         "Бюджет: ~233,000 ₽ (запас 67K)")

draw_map(route_b, "ВАРИАНТ B: СЕУЛ + ПУСАН (14-24 сен 2026)",
         "d:/Travel_Korea/map_variant_B.png", "#E65100",
         "Бюджет: ~241,000 ₽ (запас 59K)")

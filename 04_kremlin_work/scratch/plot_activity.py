# 1. Импорты (в самом верху)
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams["font.family"] = "DejaVu Sans"

# 2. Функции-помощники — СРАЗУ после импортов, до любого кода,
#    который их использует
def clean_title(t):
    t = re.split(r"\s+\d{4}-\d{2}-\d{2}\b", str(t))[0]
    t = re.sub(r"Отдел редакции.*$", "", t)
    return t.strip(" ,.")

# 3. Загрузка данных
df = pd.read_csv("news_videos.csv")
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["year"] = df["date"].dt.year
df[df.category == "Прочее"]["title"].head(20)

# 4. Что делает Президент: структура мероприятий по годам ---
piv = df.pivot_table(index="year", columns="category",
                     values="news_id", aggfunc="size").fillna(0)
order = piv.sum().sort_values(ascending=False).index      # категории по убыванию
top, rest = order[:8], order[8:]                          # топ-8 + «прочие»
piv2 = piv[top].copy()
piv2["мелкие категории (9)"] = piv[rest].sum(axis=1)
print("В «мелкие категории» вошли:", ", ".join(rest))

fig, ax = plt.subplots(figsize=(14, 6.5))
bottom = pd.Series(0.0, index=piv2.index)
for i, cat in enumerate(piv2.columns):
    ax.bar(piv2.index, piv2[cat], bottom=bottom, label=cat,
           color=plt.cm.tab20.colors[i % 20], width=0.8)
    bottom = bottom + piv2[cat]

ax.set_title("Мероприятия Президента по категориям, шт. (2000–2026)",
             loc="left", fontsize=13, fontweight="normal", pad=15)
ax.set_ylabel("новостных записей в год")
ax.set_xlim(1999.2, 2026.8)
ax.set_ylim(0, 2400)

# зона каденции — светло-фиолетовая, как в проекте 3
ax.axvspan(2008.4, 2012.35, color="#f3eaf8", zorder=0)
ax.text(2010.4, 0.93, "2008–2012:\nкаденция Медведева",
        transform=ax.get_xaxis_transform(),
        ha="center", va="top", fontsize=11, color="#9b59b6")

ax.legend(loc="upper right", fontsize=8, framealpha=0.9)
ax.set_axisbelow(True)
ax.grid(axis="y", alpha=0.25)
plt.tight_layout()
plt.savefig("scratch/activity_by_category.png", dpi=150)
print("Сохранено: scratch/activity_by_category.png")

# 5. Таблица категорий (исправленная строка с tot["% видео"])
tot = df.groupby("category").agg(
    записей=("news_id", "size"),
    с_видео=("has_video", "sum"),
)
tot["% видео"] = (tot["с_видео"] / tot["записей"] * 100).round(1)
tot = tot.sort_values("записей", ascending=False)
print("\n### Что делает Президент: категории за 1999–2026\n")
print("| Категория | Записей | С видео | % |")
print("|---|---|---|---|")
for cat, r in tot.iterrows():
    print(f"| {cat} | {int(r.записей):,} | {int(r.с_видео):,} | {r['% видео']:.0f} |".replace(",", " "))

# 6. Бонус: топ-10 самых длинных мероприятий ---
v = df[df.has_video].copy()
v["мин"] = v["duration_s"] / 60
top10 = v.nlargest(10, "duration_s")[
    ["title", "date", "category", "мин", "source", "duration_s"]
]
top10["title"] = top10["title"].map(clean_title)
print("\n### Топ-10 самых длинных мероприятий\n")
print("| Мероприятие | Дата | Категория | Хронометраж |")
print("|---|---|---|---|")
for _, r in top10.iterrows():
    if r["source"] == "site" and r["duration_s"] % 3600 == 0:
        t = f"≥{r['мин']:.0f} (сайт указывает только часы)"
    else:
        t = f"{r['мин']:.0f}"
    print(f"| {r.title} | {r.date:%d.%m.%Y} | {r.category} | {t} |")
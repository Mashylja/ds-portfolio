import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams["figure.figsize"] = (12, 6)
plt.rcParams["font.size"] = 11

df = pd.read_csv("trips.csv")
df = df.dropna(subset=["year"])
df["year"] = df["year"].astype(int)

# --- График 1: плотность поездок по годам ---
counts = df["year"].value_counts().sort_index()

fig, ax = plt.subplots()
colors = ["#4C72B0" if (y < 2008 or y >= 2012) else "#CCCCCC" for y in counts.index]
counts.plot(kind="bar", ax=ax, color=colors)

ax.set_title("Плотность поездок Президента РФ по годам, 2000–2026", loc="left")
ax.set_xlabel("")
ax.set_ylabel("Число поездок")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("trips_by_year.png", dpi=150)
print("Сохранено: trips_by_year.png")

# --- Прикидка регионов: сырые фрагменты заголовков ---
# Извлекаем всё после предлога 'в' — без словаря, просто смотрим, что там
frag = df["title"].str.extract(r"(?:Поездка|визит)\s+в\s+([^.,(]+)", expand=False)
print("\nТоп-20 сырых фрагментов (до словаря):")
print(frag.value_counts().head(20))

# Заодно смотрим, сколько заголовков вообще не подошли под шаблон
total = len(df)
matched = frag.notna().sum()
print(f"\nПодошло под шаблон: {matched} из {total} ({matched/total:.0%})")
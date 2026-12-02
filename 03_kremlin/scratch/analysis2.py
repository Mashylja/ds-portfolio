import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams["figure.figsize"] = (12, 6)
plt.rcParams["font.size"] = 11

df = pd.read_csv("trips.csv").dropna(subset=["year"])
df["year"] = df["year"].astype(int)

# --- 1) Флаг «внутри страны / за рубежом» из метки карточки ---
df["is_foreign"] = df["date_raw"].str.contains("| Мир |", regex=False)
print("Зарубежных поездок:", df["is_foreign"].sum(),
      f"({df['is_foreign'].mean():.0%})")

# --- 2) Словарь нормализации: падеж -> каноничное имя ---
REGION_MAP = {
    "Белоруссию": "Белоруссия",
    "Индию": "Индия",
    "Киргизию": "Киргизия",
    "Амурскую область": "Амурская область",
    "Калининградскую область": "Калининградская область",
    "Челябинскую область": "Челябинская область",
    "Архангельскую область": "Архангельская область",
    "Свердловскую область": "Свердловская область",
    "Иркутскую область": "Иркутская область",
    "Ставропольский край": "Ставропольский край",
    # города -> субъекты
    "Казань": "Татарстан",
    "Сочи": "Краснодарский край",
    "Санкт-Петербург": "Санкт-Петербург",
}

frag = df["title"].str.extract(r"(?:Поездка|визит)\s+в\s+([^.,(]+)", expand=False)
df["region"] = frag.map(lambda x: REGION_MAP.get(x, x) if pd.notna(x) else None)

print("\nТоп-15 регионов после нормализации:")
print(df["region"].value_counts().head(15))

# --- 3) Что в непокрытых 34%? ---
print("\nПримеры непокрытых заголовков:")
print(df[df["region"].isna()]["title"].value_counts().head(25))

# --- 4) Периоды по срокам и топ-10 регионов в каждом ---
bins = [1999, 2004, 2008, 2012, 2018, 2024, 2027]
labels = ["2000–2004", "2004–2008", "2008–2012 (М)", "2012–2018", "2018–2024", "2024–2026"]
df["period"] = pd.cut(df["year"], bins=bins, labels=labels)

for period in labels:
    chunk = df[(df["period"] == period) & df["region"].notna()]
    print(f"\n=== {period}: топ-10 направлений ===")
    print(chunk["region"].value_counts().head(10))
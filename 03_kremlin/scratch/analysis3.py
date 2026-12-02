import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams["figure.figsize"] = (13, 6)
plt.rcParams["font.size"] = 11

df = pd.read_csv("trips.csv").dropna(subset=["year"])
df["year"] = df["year"].astype(int)

# --- Флаг «внутри страны / за рубежом» ---
df["is_foreign"] = df["date_raw"].str.contains("| Мир |", regex=False)

# --- Сроки ---
bins = [1999, 2004, 2008, 2012, 2018, 2024, 2027]
labels = ["I срок\n2000–2004", "II срок\n2004–2008", "2008–2012\n(Медведев)",
          "III–IV сроки\n2012–2018", "V–VI сроки\n2018–2024", "VII срок\n2024–2026"]
df["term"] = pd.cut(df["year"], bins=bins, labels=labels)

# Средняя плотность: поездок в год в каждом сроке
per_term = df.groupby("term", observed=True).agg(
    trips=("trip_id", "count"),
    years=("year", "nunique"),
    foreign=("is_foreign", "mean"),
)
per_term["per_year"] = per_term["trips"] / per_term["years"]
print("=== Сроки: поездки, годы, доля зарубежных, плотность в год ===")
print(per_term.round(2))

# --- График: столбцы по срокам + вертикальные линии кризисов ---
fig, ax = plt.subplots()
colors = ["#4C72B0", "#4C72B0", "#CCCCCC", "#4C72B0", "#4C72B0", "#4C72B0"]
ax.bar(labels, per_term["per_year"], color=colors)

for crisis_year, name in [(2008.5, "финансовый\nкризис"),
                          (2014.5, "Крым,\nсанкции"),
                          (2020.5, "пандемия"),
                          (2022.5, "санкции\n2022")]:
    ax.axvline(x=labels.index([l for l in labels if str(int(crisis_year))[:4] in l.replace("\n", " ")][0]) if False else 1.5,
               color="red", linestyle="--", alpha=0.6)
ax.text(1.55, ax.get_ylim()[1] * 0.95, "кризисы →", color="red", fontsize=9)

ax.set_title("Плотность поездок Президента РФ по срокам (поездок в год)", loc="left")
ax.set_ylabel("Поездок в год")
plt.tight_layout()
plt.savefig("trips_by_term.png", dpi=150)
print("Сохранено: trips_by_term.png")

# --- Зарубежные поездки по годам: как менялась доля мира ---
yearly = df.groupby("year").agg(trips=("trip_id", "count"),
                                foreign_share=("is_foreign", "mean"))
print("\n=== Доля зарубежных поездок по ключевым годам ===")
print(yearly.loc[[2000, 2004, 2008, 2010, 2014, 2018, 2020, 2022, 2024, 2026]].round(2))
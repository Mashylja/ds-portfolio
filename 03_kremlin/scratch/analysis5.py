import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams["figure.figsize"] = (13, 6)
plt.rcParams["font.size"] = 11

df = pd.read_csv("trips_clean.csv")
df["year"] = df["year"].astype(int)
df["is_foreign"] = df["date_raw"].str.contains("| Мир |", regex=False)

bins = [1999.99, 2004.33, 2008.33, 2012.33, 2018.33, 2024.33, 2027]
labels = ["I срок 2000–2004", "II срок 2004–2008", "2008–2012 (Медведев)",
          "III–IV сроки 2012–2018", "V–VI сроки 2018–2024", "VII срок 2024–2026"]
df["term"] = pd.cut(df["year"], bins=bins, labels=labels)

# --- 1) Топ-8 направлений каждого срока: таблица ---
tops = {}
for term in labels:
    chunk = df[(df["term"] == term) & df["region"].notna()]
    vc = chunk["region"].value_counts().head(8)
    tops[term] = vc
    print(f"\n=== {term} ===")
    print(vc.to_string())

# Таблица в CSV — для README
table = pd.DataFrame(tops)
table.to_csv("top_regions_by_term.csv", encoding="utf-8-sig")
print("\nСохранено: top_regions_by_term.csv")

# --- 2) Доля зарубежных поездок по годам + линии кризисов ---
yearly = df.groupby("year")["is_foreign"].mean()

fig, ax = plt.subplots()
ax.plot(yearly.index, yearly.values, marker="o", color="#4C72B0")
for x, name in [(2008.7, "финансовый кризис"), (2014.3, "Крым, санкции"),
                (2020.3, "пандемия"), (2022.2, "санкции 2022")]:
    ax.axvline(x, color="red", linestyle="--", alpha=0.5)
    ax.text(x, 1.02, name, rotation=90, va="bottom", ha="right",
            fontsize=8, color="red")
ax.set_ylim(0, 1.05)
ax.set_title("Доля зарубежных поездок по годам, 2000–2026", loc="left")
ax.set_ylabel("Доля поездок за рубеж")
plt.tight_layout()
plt.savefig("foreign_share.png", dpi=150)
print("Сохранено: foreign_share.png")
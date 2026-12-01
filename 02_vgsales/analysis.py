import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("vgsales.csv")

# ===== GTA =====
gta = df[df["Name"].str.contains("Grand Theft Auto", case=False, na=False)]

print("Всего игр серии GTA:", len(gta))

print("\nВсе игры серии (по продажам):")
print(gta.sort_values("Global_Sales", ascending=False)[
    ["Name", "Platform", "Year", "Global_Sales"]
].to_string(index=False))

print("\nПродажи GTA по платформам (млн копий):")
print(gta.groupby("Platform")["Global_Sales"].sum().sort_values(ascending=False))

regions = gta[["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]].sum()
region_names = {
    "NA_Sales": "Северная Америка",
    "EU_Sales": "Европа",
    "JP_Sales": "Япония",
    "Other_Sales": "Остальной мир",
}
total = regions.sum()
print("\nГеография продаж GTA (млн копий):")
for col, name in region_names.items():
    print(f"{name}: {regions[col]:.1f} млн ({regions[col] / total * 100:.1f}%)")

# ===== Need for Speed =====
nfs = df[df["Name"].str.contains("Need for Speed", case=False, na=False)]

print("\n===== Need for Speed =====")
print("Всего игр серии NFS:", len(nfs))

print("\nТоп-5 игр NFS (все платформы сложены):")
nfs_by_game = nfs.groupby("Name")["Global_Sales"].sum().sort_values(ascending=False)
print(nfs_by_game.head(5).round(2).to_string())

print("\nПродажи NFS по платформам (млн копий):")
print(nfs.groupby("Platform")["Global_Sales"].sum().sort_values(ascending=False).head(5).round(2))

# ===== Дуэль серий =====
def series_stats(games, name):
    regions = games[["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]].sum()
    total = regions.sum()
    return pd.Series({
        "Игр (платформенных версий)": len(games),
        "Суммарные продажи, млн": round(total, 1),
        "Средние продажи версии, млн": round(total / len(games), 2),
        "Северная Америка, %": round(regions["NA_Sales"] / total * 100, 1),
        "Европа, %": round(regions["EU_Sales"] / total * 100, 1),
        "Япония, %": round(regions["JP_Sales"] / total * 100, 1),
        "Остальной мир, %": round(regions["Other_Sales"] / total * 100, 1),
        "Лучшая игра": games.groupby("Name")["Global_Sales"].sum().idxmax(),
    }, name=name)

duel = pd.concat([series_stats(gta, "GTA"), series_stats(nfs, "NFS")], axis=1)
print("\n===== Дуэль серий =====")
print(duel.to_string())

# ===== Графики =====
gta_by_game = gta.groupby("Name")["Global_Sales"].sum()
gta_top = gta_by_game.nlargest(10)

fig, ax = plt.subplots(figsize=(10, 5))
sns.barplot(x=gta_top.values, y=gta_top.index, ax=ax)
ax.set_title("Топ-10 игр GTA по продажам, млн копий", loc="left", fontsize=13)
ax.set_xlabel("Млн копий")
ax.set_ylabel("")
plt.tight_layout()
plt.savefig("gta_sales.png", dpi=150)
print("\nГрафик сохранён: gta_sales.png")

nfs_top = nfs_by_game.nlargest(10)

fig, ax = plt.subplots(figsize=(10, 5))
sns.barplot(x=nfs_top.values, y=nfs_top.index, ax=ax)
ax.set_title("Топ-10 игр NFS по продажам, млн копий", loc="left", fontsize=13)
ax.set_xlabel("Млн копий")
ax.set_ylabel("")
plt.tight_layout()
plt.savefig("nfs_sales.png", dpi=150)
print("График сохранён: nfs_sales.png")

region_share = duel.loc[
    ["Северная Америка, %", "Европа, %", "Япония, %", "Остальной мир, %"]
]
region_share.index = ["Северная Америка", "Европа", "Япония", "Остальной мир"]

region_share.plot(kind="bar", figsize=(9, 5))
plt.title("География продаж: GTA против NFS, % от продаж серии", loc="left", fontsize=13)
plt.ylabel("% продаж")
plt.xlabel("")
plt.xticks(rotation=0)
plt.legend(title="Серия")
plt.tight_layout()
plt.savefig("gta_vs_nfs_regions.png", dpi=150)
print("График сохранён: gta_vs_nfs_regions.png")
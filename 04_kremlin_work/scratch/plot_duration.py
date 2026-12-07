import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams["font.family"] = "DejaVu Sans"

df = pd.read_csv("news_videos.csv")
v = df[df.has_video].copy()

fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))

# 1) покрытие по годам — показатель пресс-службы
yr = df.groupby("year").agg(total=("news_id", "size"))
yr["with_video"] = v.groupby("year").size()
yr = yr.fillna(0)
yr["pct"] = yr.with_video / yr.total * 100
yr = yr[yr.index >= 2012]
axes[0].plot(yr.index, yr.pct, marker="o", color="#4a76a8")
axes[0].axvline(2024.7, color="#d94e3d", ls="--", lw=1)
axes[0].annotate("RUTUBE-канал\n(сент. 2024)", xy=(2024.7, 59),
                 xytext=(2021.3, 58), textcoords="data", fontsize=9, color="#d94e3d")
axes[0].set_title("Доля событий с видео, % (2012–2026)")
axes[0].set_ylabel("%")
axes[0].grid(alpha=0.3)

# 2) суммарное экранное время — характеристика повестки
hours = v[v.year >= 2012].groupby("year")["duration_s"].sum() / 3600
axes[1].bar(hours.index, hours.values, color="#4a76a8")
axes[1].set_title("Суммарное экранное время снимаемых событий, ч")
axes[1].set_ylabel("часов")

plt.tight_layout()
plt.savefig("scratch/final_charts.png", dpi=150)
print("Сохранено: scratch/final_charts.png")
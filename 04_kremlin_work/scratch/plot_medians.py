import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams["font.family"] = "DejaVu Sans"

# хронометраж мероприятий = полные версии с RUTUBE-канала;
# краткие клипы сайта — другой слой данных, их медианы искажают картину
df = pd.read_csv("news_videos.csv")
v = df[(df.has_video) & (df.source == "rutube") & (df.duration_s > 0)].copy()
print("Полных версий (rutube):", len(v))

med = (v.groupby("category")["duration_s"].median() / 60).sort_values()

fig, ax = plt.subplots(figsize=(9, 6))
ax.barh(med.index, med.values, color="#4c72b0")
for i, val in enumerate(med.values):
    ax.text(val + 0.5, i, f"{val:.0f}", va="center", fontsize=9)
ax.set_title("Медиана длительности видео, мин", loc="left", fontsize=13, pad=15)
ax.set_xlabel("минуты")
ax.set_axisbelow(True)
ax.grid(axis="x", alpha=0.25)
plt.tight_layout()
plt.savefig("duration_by_category.png", dpi=150)
print("Сохранено: duration_by_category.png")
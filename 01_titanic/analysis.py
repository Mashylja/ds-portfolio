import pandas as pd
import seaborn as sns

df = sns.load_dataset("titanic")

print(df.head())
print("\nПропуски в данных:")
print(df.isnull().sum())

print("Всего пассажиров:", len(df))
print("\nВыживаемость по полу (доля выживших):")
print(df.groupby("sex")["survived"].mean().round(2))
print("\nВыживаемость по классу билета:")
print(df.groupby("class")["survived"].mean().round(2))

import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(10, 4))

sns.barplot(x="sex", y="survived", data=df, ax=axes[0])
axes[0].set_title("Выживаемость по полу")
axes[0].set_ylabel("Доля выживших")

sns.barplot(x="class", y="survived", data=df, ax=axes[1])
axes[1].set_title("Выживаемость по классу билета")
axes[1].set_ylabel("Доля выживших")

plt.tight_layout()
plt.savefig("survival_rates.png", dpi=150)
print("\nГрафик сохранён: survival_rates.png")

adults = df[df["age"] >= 18]
children = df[df["age"] < 18]

print("\nВозраст известен у", len(adults) + len(children), "пассажиров из", len(df))
print("Выживаемость взрослых:", round(adults["survived"].mean(), 2))
print("Выживаемость детей (до 18):", round(children["survived"].mean(), 2))
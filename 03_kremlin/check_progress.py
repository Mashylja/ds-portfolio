import pandas as pd
df = pd.read_csv("news_full.csv", usecols=["year"])
print(f"Записей: {len(df)}, самая ранняя страница дошла до {int(df['year'].min())} года")
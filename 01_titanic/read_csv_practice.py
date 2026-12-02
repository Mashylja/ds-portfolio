import pandas as pd

df = pd.read_csv("coffee.csv")

print(df.head())
print("\nТипы колонок:")
print(df.dtypes)
print("\nСтатистика по числам:")
print(df[["cups", "years"]].describe())
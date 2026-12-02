import pandas as pd

df = pd.read_csv("news_full.csv", dtype={"news_id": str})
print(f"Всего строк: {len(df)}")

# Дубликаты id
dup = df["news_id"].duplicated().sum()
print(f"Дубликатов news_id: {dup}")

# Мусорные строки после места докачки (NaN в year или news_id)
bad = df[df["year"].isna() | df["news_id"].isna()]
print(f"Строк с пропуском year/news_id: {len(bad)}")
if len(bad):
    print(bad.head(5).to_string(index=False))

print(f"Года: {int(df['year'].min())}–{int(df['year'].max())}")

# Самые ранние записи — ищем 31.12.1999
first = df.nsmallest(8, ["year", "month", "day"])
print("\nПервые записи архива:")
print(first[["news_id", "day", "month", "year", "title"]]
      .to_string(index=False))
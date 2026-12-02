import pandas as pd

df = pd.read_csv("news_clean.csv")
df["date"] = pd.to_datetime(df["date"])
pause = df[df["date"].between("2023-02-16", "2023-02-22")]
print(pause[["date", "title"]].to_string(index=False))
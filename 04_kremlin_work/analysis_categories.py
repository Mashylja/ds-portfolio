import re
import pandas as pd
from collections import Counter

df = pd.read_csv("news_clean.csv")
print(f"Записей: {len(df)}")

# --- Мешок слов по всем заголовкам ---
STOP = set("""
и в во не на я с со как а то все она так его но да ты к у же вы за бы по
только её мне было вот от меня ещё нет о из ему теперь когда даже ну вдруг
ли если уже или ни быть был него до вас нибудь опять уж вам сказал ведь там
потом себя ничего ей может они тут где есть надо ней для мы тебя их чем была
сам чтоб без будто человек чего раз тоже себе под будет ж тогда кто этот
того потому этого какой совсем ним здесь этом почти мой тем чтобы нее сейчас
были куда зачем всех никогда можно при наконец два о другой хоть над тот
более всегда
""".split())

words = Counter()
for title in df["title"].dropna():
    for w in re.findall(r"[а-яё]{3,}", str(title).lower()):
        if w not in STOP:
            words[w] += 1

print("\nТоп-50 слов заголовков:")
for w, n in words.most_common(50):
    print(f"{n:6d}  {w}")

# --- Пробные корни-кандидаты: сколько записей заденет каждый ---
ROOTS = ["совеща", "встреч", "подписа", "заседа", "поруч",
         "распоря", "указ", "закон", "конференц", "визит",
         "саммит", "переговор", "церемони", "поздрав"]

print("=== Сырые заголовки: первые 10 ===")
print(df["title"].head(10).to_string(index=False))

print("\n=== Сэмплы по корням ===")
for root in ROOTS:
    mask = df["title"].str.lower().str.contains(root, na=False)
    sub = df.loc[mask, "title"].drop_duplicates()
    print(f"\n--- {root}* : {mask.sum()} записей, {len(sub)} уникальных ---")
    print(sub.sample(min(8, len(sub)), random_state=42).to_string(index=False))

print("\nПокрытие корней-кандидатов:")
for root in ROOTS:
    n = df["title"].dropna().str.lower().str.contains(root).sum()
    print(f"{n:6d}  {root}*")

pd.set_option("display.max_colwidth", None)   # показывать заголовки целиком


# --- 0) Чистка хвоста: дата события + время + ISO-дата + подпись отдела ---
MONTHS = r"(?:января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря)"
TAIL_RX = re.compile(
    rf"\s*,?\s*\d{{1,2}}\s+{MONTHS}\s+\d{{4}}\s+года\s*,?\s*\d{{2}}:\d{{2}}\s+\d{{4}}-\d{{2}}-\d{{2}}.*$",
    re.IGNORECASE,
)

def clean_title(t):
    t = TAIL_RX.sub("", str(t))
    t = re.sub(r"Отдел редакции официального сайта Президента России.*$", "", t, flags=re.IGNORECASE)
    return t.strip(" ,;—-")

df["title_clean"] = df["title"].map(clean_title)

print("=== Заголовки целиком после чистки (первые 5) ===")
print(df["title_clean"].head(5).to_string(index=False))

# контроль: сколько хвостов осталось
tail_mask = df["title_clean"].str.contains(r"Отдел редакции официального сайта", case=False)
print(f"\nОсталось с хвостом: {tail_mask.sum()}")
if tail_mask.sum():
    print(df.loc[tail_mask, "title_clean"].to_string(index=False))

# --- 1) Каскад с расширенным словарём (работаем по title_clean) ---
RULES = [
    ("Поздравления",            r"поздрав|юбиле"),
    ("Соболезнования",          r"соболезнова"),
    ("Телефонные разговоры",    r"телефонн"),
    ("Послания и приветствия",  r"послани|приветств|обращени"),
    ("Совещания",               r"совеща"),
    ("Заседания",               r"заседа"),
    ("Документы",               r"подписа|\bзакон|\bуказ|распоряжени|поручени"),
    ("Международные события",   r"саммит|визит|переговор"),
    ("Конференции и форумы",    r"конференц|форум"),
    ("Церемонии",               r"церемони"),
    ("Посещения объектов",      r"посет|ознакомил|осмотр"),
    ("Выступления",             r"выступ|пленарн"),
    ("Встречи",                 r"встреч|встрет"),
    ("Награждения",             r"наград|медаль|орден"),
    ("Назначения",              r"назнач|освобож|обязанност"),
    ("Интервью",                r"интервью|беседа"),
    ("Посещения объектов",      r"посет|ознакомил|осмотр|посещени"),
]

def classify(title):
    t = str(title).lower()
    for name, rx in RULES:
        if re.search(rx, t):
            return name
    return "Прочее"

df["category"] = df["title_clean"].map(classify)

df.to_csv("news_categorized.csv", index=False)
print(f"\nСохранено: news_categorized.csv")

print("\n=== Распределение по категориям (после чистки) ===")
print(df["category"].value_counts().to_string())

# --- 2) Что ещё осталось в Прочее ---
rest = df.loc[df["category"] == "Прочее", "title_clean"]
words = Counter()
for title in rest:
    for w in re.findall(r"[а-яё]{3,}", str(title).lower()):
        if w not in STOP:
            words[w] += 1
print(f"\nПрочее после добавлений: {len(rest)} записей")
print("Топ-25 слов в Прочее:")
for w, n in words.most_common(25):
    print(f"{n:6d}  {w}")
import re
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams["figure.figsize"] = (11, 6)
plt.rcParams["font.size"] = 11
plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.facecolor"] = "#fafbfc"
plt.rcParams["axes.edgecolor"] = "#c8ced6"
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.color"] = "#e2e7ec"
plt.rcParams["grid.linewidth"] = 0.8
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False
plt.rcParams["axes.prop_cycle"] = plt.cycler(
    color=["#1f4e79", "#e07a3f", "#4c9f70", "#a05eb5"])

NO_REGION = "(не указан)"
EXCEPTIONS = {"Перу"}

CITY2REGION = {
    "Калининград": "Калининградская область",
    "Пермь": "Пермский край",
    "Челябинск": "Челябинская область",
    "Анапа": "Краснодарский край", "Астрахань": "Астраханская область",
    "Великий Новгород": "Новгородская область", "Владивосток": "Приморский край",
    "Владикавказ": "Северная Осетия", "Владимир": "Владимирская область",
    "Волгоград": "Волгоградская область", "Вологда": "Вологодская область",
    "Воронеж": "Воронежская область", "Гагарин": "Смоленская область",
    "Звенигород": "Московская область", "Зеленоград": "Москва",
    "Иваново": "Ивановская область", "Ижевск": "Удмуртия",
    "Иркутск": "Иркутская область", "Калуга": "Калужская область",
    "Клин": "Московская область", "Коломна": "Московская область",
    "Королёв": "Московская область", "Королев": "Московская область",
    "Кострома": "Костромская область", "Краснодар": "Краснодарский край",
    "Красноярск": "Красноярский край", "Крымск": "Краснодарский край",
    "Курск": "Курская область", "Липецк": "Липецкая область",
    "Магадан": "Магаданская область", "Магнитогорск": "Челябинская область",
    "Мурманск": "Мурманская область", "Нальчик": "Кабардино-Балкария",
    "Нижний Новгород": "Нижегородская область",
    "Новороссийск": "Краснодарский край", "Одинцово": "Московская область",
    "Омск": "Омская область", "Оренбург": "Оренбургская область",
    "Орехово-Зуево": "Московская область", "Петрозаводск": "Карелия",
    "Псков": "Псковская область", "Ростов-на-Дону": "Ростовская область",
    "Ростов-на-Дона": "Ростовская область",  # как на сайте
    "Рязань": "Рязанская область", "Саров": "Нижегородская область",
    "Северодвинск": "Архангельская область",
    "Североморск": "Мурманская область",
    "Ставрополь": "Ставропольский край", "Тамбов": "Тамбовская область",
    "Тверь": "Тверская область", "Тобольск": "Тюменская область",
    "Томск": "Томская область", "Туапсе": "Краснодарский край",
    "Тула": "Тульская область", "Уфа": "Башкортостан",
    "Ханты-Мансийск": "Ханты-Мансийский автономный округ",
    "Череповец": "Вологодская область", "Чита": "Забайкальский край",
}

SYNONYMS = {
    "Беларусь": "Белоруссия",
    "Северная Корею": "КНДР",
    "Нидерландов": "Нидерланды",
    "ФРГ": "Германия",
    "Ямано-Немецкий автономный округ": "Ямало-Ненецкий автономный округ",
    "Дмитровский район Московская область": "Московская область",
    "Беслан": "Северная Осетия",
    "Мариуполь": "Донецкая Народная Республика",
    "Сибирский": "Сибирский федеральный округ", 
    "Башкирия": "Башкортостан",
    "Киргизстан": "Киргизия",
    "Объединенные Арабские Эмираты": "ОАЭ",
    "Объединённые Арабские Эмираты": "ОАЭ",
    "Соединённые Штаты Америки": "США",
    "Северная Корея": "КНДР",
    "Северная Осетию": "Северная Осетия",
    "Чувашская Республика": "Чувашия",
    "Удмуртская Республика": "Удмуртия",
    "Чеченская Республика": "Чечня",
    "Республика Беларусь": "Белоруссия",
    "Республика Казахстан": "Казахстан",
    "Корея": "Республика Корея",
    "Алтай": "Республика Алтай",
    "Коми": "Республика Коми",
    "Саха": "Якутия",
    "Тува": "Тыва",
    "Южно-Африканская Республика": "ЮАР",
    "Южная Африка": "ЮАР",
    "Австрийская Республика": "Австрия",
    "Азербайджанская Республика": "Азербайджан",
    "Исламская Республика Иран": "Иран",
    "Турецкая Республика": "Турция",
    "Социалистическая Республика Вьетнам": "Вьетнам",
    "Ямало-Немецкий автономный округ": "Ямало-Ненецкий автономный округ",
    "Таймырский": "Красноярский край",
    "Читинская область": "Забайкальский край",
    "Камчатская область": "Камчатский край",
    "Ивановская": "Ивановская область",
    "Псковская": "Псковская область",
}

def norm(s):
    s = str(s).strip().replace("\xa0", " ")
    if not s or s.lower() in ("nan", "none"):
        return NO_REGION
    # обрезаем редакционные хвосты-поводы
    for mark in (" в связи", " по случаю"):
        i = s.find(mark)
        if i != -1:
            s = s[:i]
    s = s.replace("Республику", "Республика")
    # «Дмитровский район Московской области» → регион
    s = s.replace("Московской области", "Московская область")
    # перечисления: берём первый объект
    if " и " in s:
        s = s.split(" и ")[0]
    # тире с пояснением: «Кемеровская область – Кузбасс», «Северная Осетию – Алания»
    s = re.sub(r"\s*[–—].*$", "", s).strip()
    # официальные приставки стран
    for pref in ("Королевство ", "Султанат ", "Великое герцогство ",
                 "Государство ", "Исламская Республика ",
                 "Социалистическая Республика ", "Республика "):
        if s.startswith(pref):
            s = s[len(pref):]
            break
    # падежные формы
    s = re.sub(r"ую автономную область$", "ая автономная область", s)
    s = re.sub(r"ую область$", "ая область", s)
    s = re.sub(r"([а-яё])ую\b", r"\1ая", s)
    s = re.sub(r"ию$", "ия", s)
    s = re.sub(r"([бвгджзйклмнпрстфхцчшщ])ю$", r"\1я", s)
    if s not in EXCEPTIONS:
        s = re.sub(r"([а-яё])у$", r"\1а", s)
    s = re.sub(r"стане$", "стан", s)
    s = re.sub(r"ции$", "ция", s)
    s = re.sub(r"ии$", "ия", s)
    s = SYNONYMS.get(s, s)
    if s in CITY2REGION:
        s = CITY2REGION[s]
    return s

trips = pd.read_csv("trips_clean.csv")
# только Путин-президент: премьерский срок 2008-2012 не входит в проект
trips = trips[~trips["term"].str.contains("Медведев", na=False)]
# 46 поездок после 7 мая 2008 размечены как II срок, но это уже Медведев
late = (trips["year"] == 2008) & ((trips["month"] > 5) | ((trips["month"] == 5) & (trips["day"] > 7)))
trips = trips[~late]
trips["is_foreign"] = trips["is_foreign"].astype(str).str.lower().eq("true")
trips["region"] = trips["region"].fillna("").map(norm)

dom = trips[~trips["is_foreign"]].copy()
frn = trips[trips["is_foreign"]].copy()

# QA: иностранные названия, ошибочно попавшие в поездки по России
foreign_names = set(frn["region"].unique()) - {NO_REGION}
moved = dom[dom["region"].isin(foreign_names)]
if len(moved):
    print("Перекладываю в зарубежные (метка is_foreign не сработала):")
    print(moved[["date_raw", "region"]].to_string(index=False))
    frn = pd.concat([frn, moved])
    dom = dom[~dom.index.isin(moved.index)]

is_distr = dom["region"].str.contains("федеральн", na=False)

print(f"\nПоездок (только Путин): {len(trips)} — по России {len(dom)}, зарубежных {len(frn)}")
print(f"  округ вместо региона: {int(is_distr.sum())}, без региона: "
      f"{int((dom['region'] == NO_REGION).sum())}, без страны: "
      f"{int((frn['region'] == NO_REGION).sum())}")
print(f"Уникальных субъектов РФ: {dom.loc[~is_distr, 'region'].nunique()}, "
      f"стран: {frn.loc[frn['region'] != NO_REGION, 'region'].nunique()}")

dom.loc[is_distr, "region"].value_counts().to_csv("trips_by_district.csv")

top_r = dom.loc[~is_distr & (dom["region"] != NO_REGION), "region"].value_counts().head(15)
top_c = frn.loc[frn["region"] != NO_REGION, "region"].value_counts().head(15)

def barh(series, title, fname, color):
    s = series.iloc[::-1]
    fig, ax = plt.subplots()
    ax.barh(s.index, s.values, color=color)
    ax.set_title(title)
    ax.set_xlabel("Число поездок")
    for i, v in enumerate(s.values):
        ax.text(v, i, f" {v}", va="center", fontsize=10)
    fig.tight_layout()
    fig.savefig(fname, dpi=150)
    plt.close(fig)

barh(top_r, "Топ-15 регионов России по числу поездок В.В. Путина",
     "top_regions.png", "#1f4e79")
top_r.to_csv("top_regions_total.csv", header=["поездок"])

barh(top_c, "Топ-15 стран мира по числу визитов В.В. Путина",
     "top_countries.png", "#e07a3f")
top_c.to_csv("top_countries_total.csv", header=["визитов"])

print("\nТоп-15 регионов России:")
print(top_r.to_string())
print("\nТоп-15 стран мира:")
print(top_c.to_string())

# --- Доля зарубежных поездок по годам ---
by_year = trips.groupby(["year", "is_foreign"]).size().unstack(fill_value=0)
by_year.columns = ["по России", "зарубежные"]
share = (by_year["зарубежные"] / (by_year["по России"] + by_year["зарубежные"]) * 100)

fig, ax = plt.subplots()
ax.axvspan(2008 + 127/365, 2012 + 128/365,
           color="#f3eef9", zorder=0)          # ← вот эта строка
# кризисные вехи
ax.set_ylim(0, share.max() * 1.18)
for y, label in [(2014, "2014–2015:\nвалютный\nкризис"),
                 (2020, "2020:\nпандемия"),
                 (2022, "2022:\nначало\nСВО")]:
    ax.axvline(y, color="#c0392b", ls=":", lw=1.2, zorder=1)
    ax.text(y, share.max() * 1.12, label, ha="center", va="top",
            fontsize=8, color="#c0392b")
ax.bar(share.index, share.values, color="#4c9f70")
ax.set_title("Доля зарубежных поездок В.В. Путина по годам")
ax.set_ylabel("% поездок за рубеж")
ax.set_xticks(range(2000, 2027, 5))
for y, label in ((2008 + 127/365, "08.05.2008"),
                 (2012 + 128/365, "07.05.2012")):
    ax.axvline(y, color="#a05eb5", ls="--", lw=1)
ax.text(2010.45, 60, "2008–2012:\nкаденция Медведева\n(исключена)",
        ha="center", fontsize=9, color="#a05eb5")
fig.tight_layout()
fig.savefig("foreign_share.png", dpi=150)
plt.close(fig)

by_year.to_csv("foreign_trips_by_year.csv")
print("\nДоля зарубежных поездок по годам, %:")
print(share.round(0).to_string())

# --- Поездки по годам ---
tdate = pd.to_datetime(dict(year=trips["year"], month=trips["month"], day=trips["day"]))
per_year = trips.groupby(tdate.dt.year).size().reindex(range(2000, 2027))

fig, ax = plt.subplots()
ax.axvspan(2008 + 127/365, 2012 + 128/365, color="#f3eef9", zorder=0)
ax.set_ylim(0, per_year.max() * 1.18)
for y, label in [(2014, "2014–2015:\nвалютный\nкризис"),
                 (2020, "2020:\nпандемия"),
                 (2022, "2022:\nначало\nСВО")]:
    ax.axvline(y, color="#c0392b", ls=":", lw=1.2, zorder=1)
    ax.text(y, per_year.max() * 1.12, label, ha="center", va="top",
            fontsize=8, color="#c0392b")
ax.bar(per_year.index, per_year.values, color="#1f4e79")
ax.set_title("Поездки В.В. Путина по годам")
ax.set_ylabel("Поездок за год")
ax.set_xticks(range(2000, 2027, 5))
ax.text(2010.45, per_year.max() * 0.45, "2008–2012:\nкаденция\nМедведева",
        ha="center", fontsize=9, color="#a05eb5")
fig.tight_layout()
fig.savefig("trips_by_year.png", dpi=150)
plt.close(fig)

# --- Поездки по срокам ---
TERMS = [("1-й срок", "1999-12-31", "2004-05-06"),
         ("2-й срок", "2004-05-07", "2008-05-06"),
         ("3-й срок", "2012-05-07", "2018-05-06"),
         ("4-й срок", "2018-05-07", "2024-05-06"),
         ("5-й срок", "2024-05-07", "2026-12-31")]

term = pd.Series(pd.NA, index=trips.index, dtype="object")
for name, start, end in TERMS:
    term[(tdate >= start) & (tdate <= end)] = name
assert term.notna().all(), "Есть поездки вне сроков!"

order = [t[0] for t in TERMS]
counts = term.value_counts().reindex(order)

fig, ax = plt.subplots()
ax.bar(counts.index, counts.values, color="#4c9f70")
for i, v in enumerate(counts.values):
    ax.text(i, v, f" {v}", ha="center", va="bottom", fontsize=10)
ax.set_title("Поездки В.В. Путина по срокам (каденция Медведева исключена)")
ax.set_ylabel("Поездок")
fig.tight_layout()
fig.savefig("trips_by_term.png", dpi=150)
plt.close(fig)

print("\nПоездки по срокам:")
print(counts.to_string(), f"— итого {int(counts.sum())}")
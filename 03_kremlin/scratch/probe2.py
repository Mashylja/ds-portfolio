from bs4 import BeautifulSoup
import re

with open("trips_page.html", encoding="utf-8") as f:
    html = f.read()

soup = BeautifulSoup(html, "html.parser")

# 1) Пары «ссылка + заголовок»
entries = []
for a in soup.select('a[href*="/events/president/trips/"]'):
    title = a.get_text(" ", strip=True)
    if title:  # пустые <a> (обёртки картинок) пропускаем
        entries.append((a["href"], title))

# убираем дубли и показываем первые 10
seen = set()
unique = [(h, t) for h, t in entries if not (h in seen or seen.add(h))]
print("Записей с заголовками:", len(unique))
for href, title in unique[:10]:
    print(f"{href}  {title}")

# 2) Ищем намёки на пагинацию: page=, date=, годовые ссылки
print("\n--- Возможная пагинация ---")
for a in soup.find_all("a", href=True):
    href = a["href"]
    if re.search(r"(page|date|year|month)=", href):
        print(href, "→", a.get_text(" ", strip=True))
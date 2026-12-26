import base64
import html
import json
import os
import textwrap
from pathlib import Path
from urllib.request import Request, urlopen

USER = os.environ.get("CREDLY_USER", "cesar-martinez-andrade")
START, END = "<!-- CREDLY:START -->", "<!-- CREDLY:END -->"
WIDTH, SIZE = 190, 130
# Se ejecuta desde la raíz del repo de perfil.
README, CARDS = Path("README.md"), Path("credly")


def fetch(url):
    req = Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "*/*"})
    with urlopen(req, timeout=30) as res:
        return res.read(), res.headers.get_content_type()


def get_badges():
    url = f"https://www.credly.com/users/{USER}/badges.json"
    badges = []
    while url:
        data = json.loads(fetch(url)[0])
        badges += data["data"]
        url = data["metadata"]["next_page_url"]
    badges = [b for b in badges if b["public"] and b["state"] == "accepted"]
    return sorted(badges, key=lambda b: b["issued_at"], reverse=True)


def card(badge):
    raw, mime = fetch(badge["image_url"])
    data = base64.b64encode(raw).decode()
    name = textwrap.wrap(badge["badge_template"]["name"], 24)
    issuer = ", ".join(e["entity"]["name"] for e in badge["issuer"]["entities"])
    lines = [(t, 13, 600) for t in name] + [(issuer, 11, 400)]
    y, texts = SIZE + 20, []
    for text, size, weight in lines:
        texts.append(
            f'<text x="{WIDTH // 2}" y="{y}" font-size="{size}" font-weight="{weight}">'
            f"{html.escape(text)}</text>"
        )
        y += 17
    # Alto fijo (hasta 3 renglones de nombre) para que las tarjetas queden alineadas.
    height = SIZE + 20 + 17 * max(len(lines), 4)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}">\n'
        f'<image x="{(WIDTH - SIZE) // 2}" y="0" width="{SIZE}" height="{SIZE}" '
        f'href="data:{mime};base64,{data}"/>\n'
        '<g fill="#8b949e" font-family="Segoe UI, Helvetica, Arial, sans-serif" '
        'text-anchor="middle">\n' + "\n".join(texts) + "\n</g>\n</svg>\n"
    )


def main():
    text = README.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise SystemExit("Faltan los marcadores CREDLY en README.md")
    badges = get_badges()
    if not badges:
        raise SystemExit("Sin insignias; no se cambia nada.")
    cards = {f'{b["id"]}.svg': card(b) for b in badges}

    CARDS.mkdir(exist_ok=True)
    for old in CARDS.glob("*.svg"):
        if old.name not in cards:
            old.unlink()
    links = []
    for b in badges:
        file = f'{b["id"]}.svg'
        (CARDS / file).write_text(cards[file], encoding="utf-8")
        name = html.escape(b["badge_template"]["name"])
        links.append(
            f'  <a href="https://www.credly.com/badges/{b["id"]}">'
            f'<img src="./credly/{file}" width="{WIDTH}" alt="{name}" title="{name}"></a>'
        )
    block = "\n".join([START, '<p align="center">', *links, "</p>", END])
    before, rest = text.split(START, 1)
    README.write_text(before + block + rest.split(END, 1)[1], encoding="utf-8")
    print(f"{len(badges)} insignias actualizadas")


if __name__ == "__main__":
    main()

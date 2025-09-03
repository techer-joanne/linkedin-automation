import asyncio
import os
import random
import csv
import re
from dotenv import load_dotenv
from typing import List
from playwright.async_api import (
    async_playwright,
    Page,
    TimeoutError as PlaywrightTimeoutError,
    Error as PlaywrightError
)
import openai


# ----------------------------------------------------------------
# Outils utilisés (de façon générique pour préserver la confidentialité)
# ----------------------------------------------------------------
# Ne pas tout dévoiler pour éviter le plagiat :
TOOLS = "Python, Web Scraping, GPT"


# ----------------------------------------------------------------
# Utils : regex et formatage FR
# ----------------------------------------------------------------

EMAIL_REGEX = re.compile(
    r"[a-zA-Z0-9_.+-]+@"
    r"(?=[A-Za-z0-9.-]*[A-Za-z])"
    r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*"
    r"\.[A-Za-z]{2,}"
)

def format_phone_fr(raw: str) -> str:
    digits = re.sub(r"\D", "", raw or "")
    if digits.startswith("33"):
        digits = digits[2:]
    if len(digits) == 9:
        return "0" + " ".join(digits[i:i+2] for i in range(0, 9, 2))
    if len(digits) == 10:
        return " ".join(digits[i:i+2] for i in range(0, 10, 2))
    return raw.strip()


async def close_cookie_banner(page: Page):
    try:
        for btn in await page.query_selector_all("button"):
            txt = (await btn.inner_text() or "").lower()
            if any(m in txt for m in ("accepter","accept","agree","ok","tout")):
                await btn.click()
                break
        await page.wait_for_timeout(300)
    except PlaywrightError:
        pass


async def extract_emails_from_site(page: Page, url: str) -> List[str]:
    try:
        await page.goto(url, timeout=10_000)
        await page.wait_for_load_state("networkidle")
    except:
        return []
    await close_cookie_banner(page)

    raw = set()
    # mailto
    try:
        for a in await page.query_selector_all('a[href^="mailto:"]'):
            href = (await a.get_attribute("href") or "")
            raw.add(href.split("mailto:")[1].split("?")[0])
    except:
        pass
    # regex HTML
    try:
        html = await page.content()
        for e in EMAIL_REGEX.findall(html):
            raw.add(e)
    except:
        pass

    valid = []
    for e in raw:
        if EMAIL_REGEX.fullmatch(e) and "sentry" not in e.split("@",1)[1].lower():
            valid.append(e)
    return valid


async def extract_phones_from_site(page: Page, url: str) -> List[str]:
    try:
        await page.goto(url, timeout=10_000)
        await page.wait_for_load_state("networkidle")
    except:
        return []
    await close_cookie_banner(page)

    raw = set()
    # tel:
    try:
        for a in await page.query_selector_all('a[href^="tel:"]'):
            num = (await a.get_attribute("href") or "").replace("tel:","").strip()
            raw.add(num)
    except:
        pass
    # regex
    try:
        html = await page.content()
        for m in re.findall(r"[\d\-\s().]{9,}", html):
            raw.add(m.strip())
    except:
        pass

    valid = []
    for num in raw:
        d = re.sub(r"\D","",num)
        if d.startswith("33"):
            d = d[2:]
        if len(d)==9 and d.isdigit():
            valid.append("0" + " ".join(d[i:i+2] for i in range(0,9,2)))

    seen = set(); out=[]
    for v in valid:
        if v not in seen:
            seen.add(v); out.append(v)
    return out


# ----------------------------------------------------------------
# Scraper principal
# ----------------------------------------------------------------

load_dotenv()
CHROME_PATH      = os.getenv("CHROME_PATH")
CHROME_USER_DATA = os.getenv("CHROME_USER_DATA")
OPENAI_API_KEY   = os.getenv("OPENAI_API_KEY")
if not CHROME_PATH or not CHROME_USER_DATA or not OPENAI_API_KEY:
    raise ValueError("🚨 Définir CHROME_PATH, CHROME_USER_DATA et OPENAI_API_KEY dans .env")
openai.api_key = OPENAI_API_KEY

# sélecteurs
WRAPPER       = 'div[data-chameleon-result-urn]'
LINK_SEL      = 'a[data-test-app-aware-link]'
DT_SEL        = 'dt.mb1'
NAV_ITEM      = 'a.org-page-navigation__item-anchor'
PEOPLE_CARD   = 'li[class*="org-people-profile-card__profile-card-spacing"]'
PEOPLE_LINK   = 'a[data-test-app-aware-link]'
PEOPLE_FUNC   = 'div.t-14.t-black--light.t-normal'

FOUNDER_KEYS  = ["founder","co-founder"]
DIRECTOR_KEYS = ["director","directeur"]

URL_SEARCH = (
    "https://www.linkedin.com/search/results/companies/"
    "?companyHqGeo=%5B%22104246759%22%5D&keywords=architecture"
)

async def choose_best_email_with_gpt(emails: List[str], context: str) -> str:
    prompt = (
        f"Adresses e-mail trouvées pour {context}:\n"
        + "\n".join(emails)
        + "\nLaquelle est la plus pertinente ? Réponds juste l'adresse."
    )
    try:
        resp = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role":"user","content":prompt}],
            temperature=0.0,
            max_tokens=20
        )
        ans = resp.choices[0].message.content.strip()
        return ans if ans in emails else emails[0]
    except:
        return emails[0]


async def main():
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(
            user_data_dir=CHROME_USER_DATA,
            executable_path=CHROME_PATH,
            headless=False,  # <–– remis à False pour test visuel
            locale="fr-FR",
            extra_http_headers={"Accept-Language":"fr-FR,fr;q=0.9,en-US;q=0.8"}
        )
        page = ctx.pages[0] if ctx.pages else await ctx.new_page()

        # CSV
        csv_path = "entreprises_archi_fast2.csv"
        f = open(csv_path, "w", newline="", encoding="utf-8-sig")
        writer = csv.writer(f)
        writer.writerow([
            "Entreprise","Nom","Prénom","Fonction",
            "Email","Téléphone","Profil LinkedIn",
            "Site","Lieu","Outil"
        ])
        f.flush(); os.fsync(f.fileno())

        seen = set()
        for pg in range(1, 4):
            if pg == 1:
                await page.goto(URL_SEARCH, timeout=15_000)
            else:
                try:
                    await page.click(f'button[aria-label="Page {pg}"]', timeout=3_000)
                except:
                    pass
            await page.wait_for_selector(WRAPPER, timeout=15_000)

            # scroll minimal
            for _ in range(2):
                await page.evaluate("window.scrollBy(0, 600)")
                await page.wait_for_timeout(random.randint(200, 500))

            cards = await page.query_selector_all(WRAPPER)
            print(f"ℹ️ Page {pg}: {len(cards)} entreprises")

            for card in cards:
                await page.wait_for_timeout(random.randint(200, 500))
                link = await card.query_selector(LINK_SEL)
                if not link: continue
                href = (await link.get_attribute("href") or "").split("?")[0]
                if href in seen: continue
                seen.add(href)

                about = href.rstrip("/") + "/about/"
                tab = await ctx.new_page()
                try:
                    await tab.goto(about, timeout=15_000)
                except:
                    await tab.close()
                    continue

                entreprise=nom=prenom=fonction=profil_url=site=tel=lieu=""

                # Infos LinkedIn
                try:
                    h1 = await tab.wait_for_selector('h1.org-top-card-summary__title', timeout=10_000)
                    entreprise = (await h1.inner_text()).strip()
                except:
                    pass

                # DT/DD
                try:
                    for dt in await tab.query_selector_all(DT_SEL):
                        label = (await dt.inner_text()).strip()
                        dd = (await dt.evaluate_handle("el=>el.nextElementSibling")).as_element()
                        if not dd: continue
                        txt = (await dd.inner_text()).strip()
                        if label == "Site web":
                            a = await dd.query_selector('a[href]')
                            site = await a.get_attribute("href") if a else txt
                        elif label == "Téléphone":
                            raw_tel = txt
                            a = await dd.query_selector('a[href^="tel:"]')
                            if a: raw_tel = (await a.get_attribute("href")).replace("tel:","")
                            tel = format_phone_fr(raw_tel)
                        elif label in ("Siège social","Lieu"):
                            lieu = txt
                except:
                    pass

                # Contact principal
                try:
                    try:
                        btn = await tab.query_selector(f"{NAV_ITEM}[href$='/people/']")
                        await btn.click()
                    except:
                        await tab.goto(href + "/people/", timeout=10_000)
                    await tab.wait_for_selector(PEOPLE_CARD, timeout=10_000)

                    for _ in range(2):
                        await tab.evaluate(
                            "()=>{const c=document.querySelector('div.scaffold-finite-scroll__content');c&&c.scrollBy(0,500);}"
                        )
                        await tab.wait_for_timeout(500)

                    cards_p = await tab.query_selector_all(PEOPLE_CARD)
                    chosen = None
                    for pc in cards_p:
                        role = (await (await pc.query_selector(PEOPLE_FUNC)).inner_text()).lower()
                        if any(k in role for k in FOUNDER_KEYS):
                            chosen = pc; break
                    if not chosen:
                        for pc in cards_p:
                            role = (await (await pc.query_selector(PEOPLE_FUNC)).inner_text()).lower()
                            if any(k in role for k in DIRECTOR_KEYS):
                                chosen = pc; break
                    if not chosen and cards_p:
                        chosen = cards_p[0]

                    if chosen:
                        anc = await chosen.query_selector(PEOPLE_LINK)
                        if anc:
                            profil_url = await anc.get_attribute("href")
                            prof = await ctx.new_page()
                            await prof.goto(profil_url, timeout=10_000)
                            try:
                                h1c = await prof.wait_for_selector('h1.inline.t-24', timeout=8_000)
                                parts = (await h1c.inner_text()).strip().split(" ",1)
                                prenom = parts[0]
                                nom    = parts[1] if len(parts)>1 else ""
                            except:
                                pass
                            await prof.close()
                        fonction = (await (await chosen.query_selector(PEOPLE_FUNC)).inner_text()).strip()
                except:
                    pass

                # Extraction site si manquant
                email = ""
                if site:
                    base = site.rstrip('/')
                    cands=[]
                    for pth in (base, base+'/contact'):
                        try: cands += await extract_emails_from_site(tab, pth)
                        except: pass
                    if cands:
                        email = await choose_best_email_with_gpt(list(dict.fromkeys(cands)), f"{prenom} {nom} de {entreprise}")

                    if not tel:
                        p_cands=[]
                        for pth in (base, base+'/contact'):
                            try: p_cands += await extract_phones_from_site(tab, pth)
                            except: pass
                        if p_cands:
                            tel = format_phone_fr(p_cands[0])

                # CSV + console
                writer.writerow([
                    entreprise, nom, prenom, fonction,
                    email, tel, profil_url,
                    site, lieu, TOOLS
                ])
                f.flush(); os.fsync(f.fileno())
                print(f"✔️ {entreprise} — {prenom} {nom} | Email: {email or '–'} | Tel: {tel or '–'}")

                await tab.close()

        f.close()
        print("✅ Terminé – voir", csv_path)
        await ctx.close()

if __name__ == '__main__':
    asyncio.run(main())

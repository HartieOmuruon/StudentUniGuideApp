import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time
import re
from db import get_connection

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
}

TIMEOUT = 15

LOCATION_KEYWORDS = [
    "campus", "campuses", "location", "locations",
    "where we are", "branch", "centre", "center", "county"
]

FACILITY_KEYWORDS = [
    "facility", "facilities", "library", "laboratory",
    "labs", "hostel", "hostels", "sports", "clinic",
    "resource centre", "student centre", "cafeteria", "gym"
]

# University name → website URL
UNIVERSITY_WEBSITES = {
    "UNIVERSITY OF NAIROBI": "https://www.uonbi.ac.ke",
    "KENYATTA UNIVERSITY": "https://www.ku.ac.ke",
    "MOI UNIVERSITY": "https://www.mu.ac.ke",
    "EGERTON UNIVERSITY": "https://www.egerton.ac.ke",
    "JOMO KENYATTA UNIVERSITY OF AGRICULTURE AND TECHNOLOGY": "https://www.jkuat.ac.ke",
    "MASENO UNIVERSITY": "https://www.maseno.ac.ke",
    "MASINDE MULIRO UNIVERSITY OF SCIENCE AND TECHNOLOGY": "https://www.mmust.ac.ke",
    "DEDAN KIMATHI UNIVERSITY OF TECHNOLOGY": "https://www.dkut.ac.ke",
    "JARAMOGI OGINGA ODINGA UNIVERSITY OF SCIENCE AND TECHNOLOGY": "https://www.jooust.ac.ke",
    "TECHNICAL UNIVERSITY OF KENYA": "https://www.tukenya.ac.ke",
    "TECHNICAL UNIVERSITY OF MOMBASA": "https://www.tum.ac.ke",
    "KISII UNIVERSITY": "https://www.kisii.ac.ke",
    "LAIKIPIA UNIVERSITY": "https://www.laikipia.ac.ke",
    "MACHAKOS UNIVERSITY": "https://www.mksu.ac.ke",
    "KIRINYAGA UNIVERSITY": "https://www.kyu.ac.ke",
    "GARISSA UNIVERSITY": "https://www.garissauniversity.ac.ke",
    "CHUKA UNIVERSITY": "https://www.chuka.ac.ke",
    "RONGO UNIVERSITY": "https://www.rongo.ac.ke",
    "PWANI UNIVERSITY": "https://www.pu.ac.ke",
    "KARATINA UNIVERSITY": "https://www.karatinauniversity.ac.ke",
    "SOUTH EASTERN KENYA UNIVERSITY": "https://www.seku.ac.ke",
    "KIBABII UNIVERSITY": "https://www.kibabii.ac.ke",
    "MAASAI MARA UNIVERSITY": "https://www.mmarau.ac.ke",
    "UNIVERSITY OF ELDORET": "https://www.uoeld.ac.ke",
    "UNIVERSITY OF EMBU": "https://www.embuni.ac.ke",
    "COOPERATIVE UNIVERSITY OF KENYA": "https://www.cuk.ac.ke",
    "ALUPE UNIVERSITY": "https://www.auc.ac.ke",
    "THARAKA UNIVERSITY": "https://www.tharaka.ac.ke",
    "TOM MBOYA UNIVERSITY": "https://www.tmu.ac.ke",
    "BOMET UNIVERSITY COLLEGE": "https://www.bomet.ac.ke",
    "MULTIMEDIA UNIVERSITY OF KENYA": "https://www.mmu.ac.ke",
    "AFRICA NAZARENE UNIVERSITY": "https://www.anu.ac.ke",
    "AFRICA INTERNATIONAL UNIVERSITY": "https://www.aiu.ac.ke",
    "DAYSTAR UNIVERSITY": "https://www.daystar.ac.ke",
    "CATHOLIC UNIVERSITY OF EASTERN AFRICA": "https://www.cuea.edu",
    "STRATHMORE UNIVERSITY": "https://www.strathmore.edu",
    "USIU AFRICA": "https://www.usiu.ac.ke",
    "AGA KHAN UNIVERSITY": "https://www.aku.edu",
    "AMREF INTERNATIONAL UNIVERSITY": "https://www.amref.ac.ke",
    "ADVENTIST UNIVERSITY OF AFRICA": "https://www.aua.ac.ke",
    "GREAT LAKES UNIVERSITY OF KISUMU": "https://www.gluk.ac.ke",
    "MOUNT KENYA UNIVERSITY": "https://www.mku.ac.ke",
    "KENYA METHODIST UNIVERSITY": "https://www.kemu.ac.ke",
    "SCOTT CHRISTIAN UNIVERSITY": "https://www.scott.ac.ke",
    "ST. PAUL'S UNIVERSITY": "https://www.spu.ac.ke",
    "PAN AFRICA CHRISTIAN UNIVERSITY": "https://www.pac.ac.ke",
    "ISLAMIC UNIVERSITY OF KENYA": "https://www.iuk.ac.ke",
    "MURANG'A UNIVERSITY OF TECHNOLOGY": "https://www.mut.ac.ke",
    "KABARAK UNIVERSITY": "https://www.kabarak.ac.ke",
    "KCA UNIVERSITY": "https://www.kca.ac.ke",
    "ZETECH UNIVERSITY": "https://www.zetech.ac.ke",
    "MANAGEMENT UNIVERSITY OF AFRICA": "https://www.mua.ac.ke",
    "PIONEER INTERNATIONAL UNIVERSITY": "https://www.piu.ac.ke",
    "RIARA UNIVERSITY": "https://www.riarauniversity.ac.ke",
    "TANGAZA UNIVERSITY": "https://www.tangaza.ac.ke",
    "TANGAZA UNIVERSITY COLLEGE": "https://www.tangaza.ac.ke",
    "UMMA UNIVERSITY": "https://www.umma.ac.ke",
    "UZIMA UNIVERSITY": "https://www.uzimauniversity.ac.ke",
    "HEKIMA UNIVERSITY": "https://www.hekima.ac.ke",
    "CONSOLATA INTERNATIONAL UNIVERSITY": "https://www.consolata.university",
    "GRETSA UNIVERSITY": "https://www.gretsa.ac.ke",
    "KAIMOSI FRIENDS UNIVERSITY": "https://www.kaimosi.ac.ke",
    "KAG-EAST UNIVERSITY": "https://www.kageast.ac.ke",
    "LUKENYA UNIVERSITY": "https://www.lukenya.ac.ke",
    "TAITA TAVETA UNIVERSITY": "https://www.ttu.ac.ke",
    "UNIVERSITY OF KABIANGA": "https://www.kabianga.ac.ke",
    "NATIONAL DEFENCE UNIVERSITY-KENYA": "https://www.ndu.ac.ke",
    "NATIONAL DEFENCE UNIVERSITY, KENYA": "https://www.ndu.ac.ke",
    "OPEN UNIVERSITY OF KENYA": "https://www.openuniversity.ac.ke",
    "THE EAST AFRICAN UNIVERSITY": "https://www.teau.ac.ke",
    "MAMA NGINA UNIVERSITY COLLEGE": "https://www.mamanginauniversity.ac.ke",
    "NYANDARUA UNIVERSITY COLLEGE": "https://www.nyandaruauniversity.ac.ke",
    "KABARNET UNIVERSITY COLLEGE": "https://www.kabarnetuniversity.ac.ke",
    "TURKANA UNIVERSITY COLLEGE": "https://www.turkanauniversity.ac.ke",
}


# ── Database helpers ──────────────────────────────────────────

def get_university_id(name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM universities WHERE name = %s", (name,))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result[0] if result else None

def save_website(university_id, url, email=None, phone=None):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE universities
        SET website = %s,
            email = COALESCE(%s, email),
            phone = COALESCE(%s, phone)
        WHERE id = %s
    """, (url, email, phone, university_id))
    conn.commit()
    cursor.close()
    conn.close()

def insert_location(university_id, campus_name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id FROM locations WHERE university_id = %s AND campus_name = %s",
        (university_id, campus_name[:300])
    )
    if not cursor.fetchone():
        cursor.execute("""
            INSERT INTO locations (university_id, campus_name)
            VALUES (%s, %s)
        """, (university_id, campus_name[:300]))
        conn.commit()
    cursor.close()
    conn.close()

def insert_facility(university_id, facility_name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id FROM facilities WHERE university_id = %s AND facility_name = %s",
        (university_id, facility_name[:300])
    )
    if not cursor.fetchone():
        cursor.execute("""
            INSERT INTO facilities (university_id, facility_name)
            VALUES (%s, %s)
        """, (university_id, facility_name[:300]))
        conn.commit()
    cursor.close()
    conn.close()


# ── Scraping helpers ──────────────────────────────────────────

def safe_get(url):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        if resp.status_code == 200:
            return resp
        print(f"    HTTP {resp.status_code}: {url}")
        return None
    except Exception as e:
        print(f"    Could not reach {url}: {e}")
        return None

def extract_contact(soup):
    text = soup.get_text()
    email, phone = None, None
    email_match = re.search(r'[\w.+-]+@[\w-]+\.[a-z]{2,}', text)
    if email_match:
        email = email_match.group(0)
    phone_match = re.search(r'(?:\+254|0)[7][0-9]{8}', text)
    if phone_match:
        phone = phone_match.group(0)
    return email, phone

def find_relevant_links(base_url):
    resp = safe_get(base_url)
    if not resp:
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    base_domain = urlparse(base_url).netloc
    links = []

    for a in soup.find_all("a", href=True):
        text = a.get_text().lower().strip()
        href = a["href"].strip()

        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue

        full_url = urljoin(base_url, href)
        if urlparse(full_url).netloc != base_domain:
            continue

        if any(k in text or k in href.lower() for k in LOCATION_KEYWORDS + FACILITY_KEYWORDS):
            if full_url not in links:
                links.append(full_url)

        if len(links) >= 8:
            break

    return links

def scrape_page(url, university_id):
    resp = safe_get(url)
    if not resp:
        return

    soup = BeautifulSoup(resp.text, "html.parser")
    items = []

    for li in soup.find_all("li"):
        text = li.get_text(separator=" ", strip=True)
        if 10 < len(text) < 200:
            items.append(text)

    if not items:
        for p in soup.find_all("p"):
            text = p.get_text(separator=" ", strip=True)
            if 10 < len(text) < 200:
                items.append(text)

    kenyan_places = [
        "nairobi", "mombasa", "kisumu", "nakuru", "eldoret",
        "thika", "nyeri", "meru", "garissa", "kakamega",
        "kisii", "kitale", "machakos", "embu", "kericho",
        "bomet", "bungoma", "busia", "siaya", "kilifi",
        "kwale", "kirinyaga", "kiambu", "kajiado", "narok",
        "laikipia", "nanyuki", "isiolo", "county", "campus",
        "centre", "center", "branch"
    ]

    for item in items:
        lower = item.lower()
        if any(k in lower for k in LOCATION_KEYWORDS) or any(p in lower for p in kenyan_places):
            insert_location(university_id, item)
            print(f"      📍 Location: {item[:70]}")
        elif any(k in lower for k in FACILITY_KEYWORDS):
            insert_facility(university_id, item)
            print(f"      🏛  Facility: {item[:70]}")


# ── Main runner ───────────────────────────────────────────────

def scrape_all():
    total_unis = len(UNIVERSITY_WEBSITES)

    for i, (name, url) in enumerate(UNIVERSITY_WEBSITES.items(), start=1):
        print(f"\n[{i}/{total_unis}] {name}")
        print(f"  Website: {url}")

        uni_id = get_university_id(name)
        if not uni_id:
            print(f"  Skipping — not found in database.")
            continue

        # Save website URL and try to get contact info from homepage
        resp = safe_get(url)
        if resp:
            soup = BeautifulSoup(resp.text, "html.parser")
            email, phone = extract_contact(soup)
            save_website(uni_id, url, email, phone)
            print(f"  Contact → email: {email} | phone: {phone}")
        else:
            save_website(uni_id, url)

        # Find and scrape relevant pages
        links = find_relevant_links(url)
        if not links:
            print("  No relevant links found — trying homepage directly.")
            scrape_page(url, uni_id)
        else:
            print(f"  Found {len(links)} relevant page(s).")
            for link in links:
                print(f"  Visiting: {link}")
                scrape_page(link, uni_id)
                time.sleep(1)

        time.sleep(2)

    print("\n✅ All done!")

scrape_all()
import pdfplumber
import re
from db import get_connection

PDF_PATH = "cue_universities.pdf"

# Known public universities in Kenya
PUBLIC_UNIVERSITIES = {
    "UNIVERSITY OF NAIROBI",
    "KENYATTA UNIVERSITY",
    "EGERTON UNIVERSITY",
    "MOI UNIVERSITY",
    "MASENO UNIVERSITY",
    "JOMO KENYATTA UNIVERSITY OF AGRICULTURE AND TECHNOLOGY",
    "MASINDE MULIRO UNIVERSITY OF SCIENCE AND TECHNOLOGY",
    "DEDAN KIMATHI UNIVERSITY OF TECHNOLOGY",
    "JARAMOGI OGINGA ODINGA UNIVERSITY OF SCIENCE AND TECHNOLOGY",
    "UNIVERSITY OF ELDORET",
    "LAIKIPIA UNIVERSITY",
    "KISII UNIVERSITY",
    "MACHAKOS UNIVERSITY",
    "MURANG'A UNIVERSITY OF TECHNOLOGY",
    "KIRINYAGA UNIVERSITY",
    "GARISSA UNIVERSITY",
    "CHUKA UNIVERSITY",
    "TECHNICAL UNIVERSITY OF KENYA",
    "TECHNICAL UNIVERSITY OF MOMBASA",
    "RONGO UNIVERSITY",
    "PWANI UNIVERSITY",
    "KARATINA UNIVERSITY",
    "BOMET UNIVERSITY COLLEGE",
    "ALUPE UNIVERSITY",
    "THARAKA UNIVERSITY",
    "SOUTH EASTERN KENYA UNIVERSITY",
    "KIBABII UNIVERSITY",
    "MAASAI MARA UNIVERSITY",
    "UNIVERSITY OF EMBU",
    "TOM MBOYA UNIVERSITY",
    "COOPERATIVE UNIVERSITY OF KENYA",
    "MULTIMEDIA UNIVERSITY OF KENYA",
    "KENYA METHODIST UNIVERSITY",
    "MERU UNIVERSITY",
}

def detect_programme_type(programme_name, section):
    name = programme_name.lower()
    if section == "Postgraduate":
        if any(w in name for w in ["doctor", "ph.d", "philosophy"]):
            return "PhD"
        elif any(w in name for w in ["master", "msc", "mba"]):
            return "Masters"
        elif "diploma" in name:
            return "Postgraduate Diploma"
        else:
            return "Postgraduate"
    else:
        if "diploma" in name:
            return "Diploma"
        return "Undergraduate"

def parse_row(row_text, section):
    """
    Each row in the PDF looks like:
    UNIVERSITY NAME        Programme Name        2020
    Split by 2+ spaces to get the columns.
    """
    row_text = row_text.strip()
    if not row_text:
        return None

    # Must end with a 4-digit year
    year_match = re.search(r'\b(19|20)\d{2}\b', row_text)
    if not year_match:
        return None

    year = year_match.group(0)
    before_year = row_text[:year_match.start()].rstrip()

    # Split on 2+ spaces
    parts = re.split(r' {2,}', before_year)
    parts = [p.strip() for p in parts if p.strip()]

    if len(parts) < 2:
        return None

    university = parts[0]
    programme = " ".join(parts[1:])

    # Basic sanity checks
    if len(university) < 3 or len(programme) < 5:
        return None
    if re.match(r'^\d', university):
        return None
    if "PROGRAMMES OFFERED" in university:
        return None

    ownership = "Public" if university in PUBLIC_UNIVERSITIES else "Private"
    prog_type = detect_programme_type(programme, section)

    return university, programme, year, ownership, prog_type

def insert_university(cursor, name, ownership):
    cursor.execute(
        "INSERT IGNORE INTO universities (name, ownership) VALUES (%s, %s)",
        (name, ownership)
    )

def insert_programme(cursor, university, programme, year, ownership, prog_type):
    cursor.execute("""
        INSERT INTO programmes
            (university_name, programme_name, year_approved, ownership, programme_type)
        VALUES (%s, %s, %s, %s, %s)
    """, (university, programme, year, ownership, prog_type))

def scrape():
    print("Opening PDF...")
    conn = get_connection()
    cursor = conn.cursor()

    # Clear old data so we don't get duplicates on re-run
    cursor.execute("DELETE FROM programmes")
    cursor.execute("DELETE FROM universities")
    conn.commit()
    print("Cleared old data.")

    section = "Undergraduate"
    total = 0
    errors = 0

    with pdfplumber.open(PDF_PATH) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            # Extract text preserving layout (keeps column spacing)
            text = page.extract_text(layout=True)
            if not text:
                continue

            for line in text.split("\n"):
                # Detect section changes
                if re.search(r"POST.?GRADUATE ACADEMIC PROGRAMMES", line, re.IGNORECASE):
                    section = "Postgraduate"
                    continue
                if re.search(r"UNDERGRADUATE PROGRAMMES", line, re.IGNORECASE):
                    section = "Undergraduate"
                    continue

                result = parse_row(line, section)
                if not result:
                    continue

                university, programme, year, ownership, prog_type = result

                try:
                    insert_university(cursor, university, ownership)
                    insert_programme(cursor, university, programme, year, ownership, prog_type)
                    total += 1
                    if total % 200 == 0:
                        conn.commit()
                        print(f"  {total} programmes inserted so far...")
                except Exception as e:
                    errors += 1
                    print(f"  Error: {e} | {university} | {programme}")

    conn.commit()
    cursor.close()
    conn.close()

    print(f"\nDone! {total} programmes inserted. {errors} errors.")

scrape()
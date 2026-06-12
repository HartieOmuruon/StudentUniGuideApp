from db import get_connection

def update(name, email=None, phone=None, county=None):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE universities
        SET
            email = COALESCE(%s, email),
            phone = COALESCE(%s, phone)
        WHERE name = %s
    """, (email, phone, name))
    conn.commit()
    cursor.close()
    conn.close()
    print(f"Updated: {name}")

def update_location_county(university_name, campus_name, city, county):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE locations l
        JOIN universities u ON u.id = l.university_id
        SET l.city = %s, l.county = %s
        WHERE u.name = %s AND l.campus_name LIKE %s
    """, (city, county, university_name, f"%{campus_name}%"))
    conn.commit()
    cursor.close()
    conn.close()
    print(f"Updated location for: {university_name}")

# ── Add missing details here ──────────────────────────────────
# Format: update("UNIVERSITY NAME", email="...", phone="...")

update("UNIVERSITY OF NAIROBI",
       email="vc@uonbi.ac.ke",
       phone="+254202722444")

update("KENYATTA UNIVERSITY",
       email="registrar@ku.ac.ke",
       phone="+254206601000")

update("MOI UNIVERSITY",
       email="vc@mu.ac.ke",
       phone="+254537863001")

update("EGERTON UNIVERSITY",
       email="registrar@egerton.ac.ke",
       phone="+254512217681")

update("JOMO KENYATTA UNIVERSITY OF AGRICULTURE AND TECHNOLOGY",
       email="registrar@jkuat.ac.ke",
       phone="+254672870001")

update("MASENO UNIVERSITY",
       email="registrar@maseno.ac.ke",
       phone="+254572020000")

update("MASINDE MULIRO UNIVERSITY OF SCIENCE AND TECHNOLOGY",
       email="registrar@mmust.ac.ke",
       phone="+254556431600")

update("DEDAN KIMATHI UNIVERSITY OF TECHNOLOGY",
       email="registrar@dkut.ac.ke",
       phone="+254612022000")

update("TECHNICAL UNIVERSITY OF KENYA",
       email="registrar@tukenya.ac.ke",
       phone="+254202490000")

update("TECHNICAL UNIVERSITY OF MOMBASA",
       email="registrar@tum.ac.ke",
       phone="+254412492222")

update("STRATHMORE UNIVERSITY",
       email="admissions@strathmore.edu",
       phone="+254703034000")

update("DAYSTAR UNIVERSITY",
       email="admissions@daystar.ac.ke",
       phone="+254800723723")

update("MOUNT KENYA UNIVERSITY",
       email="info@mku.ac.ke",
       phone="+254206000000")

update("CATHOLIC UNIVERSITY OF EASTERN AFRICA",
       email="admissions@cuea.edu",
       phone="+254722204958")

update("AFRICA NAZARENE UNIVERSITY",
       email="registrar@anu.ac.ke",
       phone="+254722205700")

update("USIU AFRICA",
       email="admissions@usiu.ac.ke",
       phone="+254730116000")

update("KABARAK UNIVERSITY",
       email="registrar@kabarak.ac.ke",
       phone="+254512224000")

update("KCA UNIVERSITY",
       email="info@kca.ac.ke",
       phone="+254202056000")

update("ZETECH UNIVERSITY",
       email="info@zetech.ac.ke",
       phone="+254200400000")

update("KENYA METHODIST UNIVERSITY",
       email="info@kemu.ac.ke",
       phone="+254645320000")

print("\nAll updates done!")
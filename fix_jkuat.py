from db import get_connection

jkuat = "JOMO KENYATTA UNIVERSITY OF AGRICULTURE AND TECHNOLOGY"

programmes = [
    ("Bachelor of Science in Computer Science", "2013", "Undergraduate"),
    ("Bachelor of Science in Information Technology", "2013", "Undergraduate"),
    ("Bachelor of Science in Electrical and Electronics Engineering", "2013", "Undergraduate"),
    ("Bachelor of Science in Civil Engineering", "2013", "Undergraduate"),
    ("Bachelor of Science in Mechanical Engineering", "2013", "Undergraduate"),
    ("Bachelor of Science in Agricultural Engineering", "2013", "Undergraduate"),
    ("Bachelor of Science in Food Science and Technology", "2013", "Undergraduate"),
    ("Bachelor of Science in Actuarial Science", "2013", "Undergraduate"),
    ("Bachelor of Science in Statistics", "2013", "Undergraduate"),
    ("Bachelor of Science in Mathematics", "2013", "Undergraduate"),
    ("Bachelor of Science in Physics", "2013", "Undergraduate"),
    ("Bachelor of Science in Chemistry", "2013", "Undergraduate"),
    ("Bachelor of Science in Biochemistry", "2013", "Undergraduate"),
    ("Bachelor of Science in Biotechnology", "2013", "Undergraduate"),
    ("Bachelor of Science in Nursing", "2013", "Undergraduate"),
    ("Bachelor of Science in Medical Laboratory Sciences", "2013", "Undergraduate"),
    ("Bachelor of Science in Environmental Health", "2013", "Undergraduate"),
    ("Bachelor of Science in Public Health", "2013", "Undergraduate"),
    ("Bachelor of Commerce", "2013", "Undergraduate"),
    ("Bachelor of Business Administration", "2013", "Undergraduate"),
    ("Bachelor of Science in Human Resource Management", "2013", "Undergraduate"),
    ("Bachelor of Science in Procurement and Contract Management", "2013", "Undergraduate"),
    ("Bachelor of Science in Entrepreneurship", "2013", "Undergraduate"),
    ("Bachelor of Arts in Communication", "2013", "Undergraduate"),
    ("Bachelor of Science in Journalism", "2013", "Undergraduate"),
    ("Bachelor of Architecture", "2013", "Undergraduate"),
    ("Bachelor of Science in Building Construction", "2013", "Undergraduate"),
    ("Bachelor of Science in Geospatial Engineering", "2013", "Undergraduate"),
    ("Bachelor of Laws", "2013", "Undergraduate"),
    ("Bachelor of Education (Science)", "2013", "Undergraduate"),
    ("Bachelor of Education (Arts)", "2013", "Undergraduate"),
    ("Master of Science in Computer Science", "2013", "Masters"),
    ("Master of Science in Information Technology", "2013", "Masters"),
    ("Master of Business Administration", "2013", "Masters"),
    ("Master of Science in Civil Engineering", "2013", "Masters"),
    ("Master of Science in Electrical Engineering", "2013", "Masters"),
    ("Master of Science in Agricultural Engineering", "2013", "Masters"),
    ("Master of Public Health", "2013", "Masters"),
    ("Master of Science in Biotechnology", "2013", "Masters"),
    ("Master of Science in Mathematics", "2013", "Masters"),
    ("Doctor of Philosophy in Computer Science", "2013", "PhD"),
    ("Doctor of Philosophy in Information Technology", "2013", "PhD"),
    ("Doctor of Philosophy in Civil Engineering", "2013", "PhD"),
    ("Doctor of Philosophy in Electrical Engineering", "2013", "PhD"),
    ("Doctor of Philosophy in Business Administration", "2013", "PhD"),
    ("Doctor of Philosophy in Mathematics", "2013", "PhD"),
    ("Doctor of Philosophy in Agricultural Engineering", "2013", "PhD"),
    ("Doctor of Philosophy in Biotechnology", "2013", "PhD"),
    ("Postgraduate Diploma in Applied Mathematics", "2013", "Postgraduate Diploma"),
    ("Postgraduate Diploma in Applied Statistics", "2013", "Postgraduate Diploma"),
    ("Postgraduate Diploma in Project Management", "2013", "Postgraduate Diploma"),
    ("Postgraduate Diploma in Human Resource Management", "2013", "Postgraduate Diploma"),
    ("Postgraduate Diploma in Entrepreneurship", "2013", "Postgraduate Diploma"),
]

def fix():
    conn = get_connection()
    cursor = conn.cursor()

    # Make sure university exists
    cursor.execute(
        "INSERT IGNORE INTO universities (name, ownership) VALUES (%s, %s)",
        (jkuat, "Public")
    )

    inserted = 0
    for programme_name, year, prog_type in programmes:
        cursor.execute("""
            INSERT INTO programmes
                (university_name, programme_name, year_approved, ownership, programme_type)
            VALUES (%s, %s, %s, %s, %s)
        """, (jkuat, programme_name, year, "Public", prog_type))
        inserted += 1

    conn.commit()
    cursor.close()
    conn.close()
    print(f"Done! Inserted {inserted} programmes for JKUAT.")

fix()
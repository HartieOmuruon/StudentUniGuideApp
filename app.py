from flask import Flask, render_template, request
from db import get_connection

GOOGLE_MAPS_API_KEY = "AIzaSyD0GRgAhl-ABpypInly1k-BvI5aGfAVvAs"

app = Flask(__name__)

def query(sql, params=()):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(sql, params)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

def query_one(sql, params=()):
    rows = query(sql, params)
    return rows[0] if rows else None

# ── Homepage ──────────────────────────────────────────────────
@app.route("/")
def index():
    stats = query_one("""
        SELECT
            (SELECT COUNT(*) FROM universities)  AS universities,
            (SELECT COUNT(*) FROM programmes)    AS programmes,
            (SELECT COUNT(*) FROM locations)     AS locations,
            (SELECT COUNT(*) FROM facilities)    AS facilities
    """)
    return render_template("index.html", stats=stats)

# ── Search ────────────────────────────────────────────────────
@app.route("/search")
def search():
    q         = request.args.get("q", "").strip()
    ownership = request.args.get("ownership", "")
    prog_type = request.args.get("type", "")

    if not q and not ownership and not prog_type:
        return render_template("search.html", results=[], query="", total=0)

    conditions = []
    params = []

    if q:
        conditions.append("(p.programme_name LIKE %s OR p.university_name LIKE %s)")
        params += [f"%{q}%", f"%{q}%"]
    if ownership:
        conditions.append("p.ownership = %s")
        params.append(ownership)
    if prog_type:
        conditions.append("p.programme_type = %s")
        params.append(prog_type)

    where = "WHERE " + " AND ".join(conditions)

    rows = query(f"""
        SELECT
            p.university_name,
            p.programme_name,
            p.programme_type,
            p.year_approved,
            p.ownership,
            u.website,
            (SELECT COUNT(*) FROM locations l WHERE l.university_id = u.id) AS campus_count,
            (SELECT COUNT(*) FROM facilities f WHERE f.university_id = u.id) AS facility_count
        FROM programmes p
        LEFT JOIN universities u ON u.name = p.university_name
        {where}
        ORDER BY p.university_name, p.programme_name
        LIMIT 300
    """, params)

    # Group by university
    grouped = {}
    for row in rows:
        uname = row["university_name"]
        if uname not in grouped:
            grouped[uname] = {
                "name": uname,
                "ownership": row["ownership"],
                "website": row["website"],
                "campus_count": row["campus_count"],
                "facility_count": row["facility_count"],
                "programmes": []
            }
        grouped[uname]["programmes"].append({
            "name": row["programme_name"],
            "type": row["programme_type"],
            "year": row["year_approved"]
        })

    return render_template("search.html",
                           results=list(grouped.values()),
                           query=q,
                           total=len(rows))

# ── All universities ──────────────────────────────────────────
@app.route("/universities")
def universities():
    ownership = request.args.get("ownership", "")
    if ownership:
        unis = query("""
            SELECT u.name, u.ownership, u.website,
                (SELECT COUNT(*) FROM programmes p WHERE p.university_name = u.name) AS prog_count,
                (SELECT COUNT(*) FROM locations l WHERE l.university_id = u.id) AS campus_count
            FROM universities u
            WHERE u.ownership = %s
            ORDER BY u.name
        """, (ownership,))
    else:
        unis = query("""
            SELECT u.name, u.ownership, u.website,
                (SELECT COUNT(*) FROM programmes p WHERE p.university_name = u.name) AS prog_count,
                (SELECT COUNT(*) FROM locations l WHERE l.university_id = u.id) AS campus_count
            FROM universities u
            ORDER BY u.name
        """)
    return render_template("universities.html", unis=unis, ownership=ownership)

# ── University profile ────────────────────────────────────────
@app.route("/university/<path:name>")
def university(name):
    uni = query_one("SELECT * FROM universities WHERE name = %s", (name,))
    if not uni:
        return "University not found", 404

    programmes = query("""
        SELECT programme_name, programme_type, year_approved
        FROM programmes WHERE university_name = %s
        ORDER BY programme_type, programme_name
    """, (name,))

    # Group programmes by type
    by_type = {}
    for p in programmes:
        t = p["programme_type"]
        by_type.setdefault(t, []).append(p)

    locations = query("""
        SELECT campus_name, city, county
        FROM locations WHERE university_id = %s
    """, (uni["id"],))

    facilities = query("""
        SELECT facility_name, description
        FROM facilities WHERE university_id = %s
    """, (uni["id"],))

    total_programmes = sum(len(progs) for progs in by_type.values())

    return render_template("university.html",
                           uni=uni,
                           by_type=by_type,
                           locations=locations,
                           facilities=facilities,
                           total_programmes=total_programmes,
                           api_key=GOOGLE_MAPS_API_KEY)
# ── Compare ───────────────────────────────────────────────────
@app.route("/compare")
def compare():
    uni1_name = request.args.get("uni1", "")
    uni2_name = request.args.get("uni2", "")

    # Get all university names for the dropdowns
    all_unis = query("SELECT name FROM universities ORDER BY name")

    if not uni1_name or not uni2_name:
        return render_template("compare.html",
                               all_unis=all_unis,
                               uni1=None, uni2=None)

    def get_uni_data(name):
        uni = query_one("SELECT * FROM universities WHERE name = %s", (name,))
        if not uni:
            return None

        programmes = query("""
            SELECT programme_name, programme_type, year_approved
            FROM programmes WHERE university_name = %s
            ORDER BY programme_type, programme_name
        """, (name,))

        by_type = {}
        for p in programmes:
            t = p["programme_type"]
            by_type.setdefault(t, []).append(p)

        locations = query("""
            SELECT campus_name, city, county
            FROM locations WHERE university_id = %s
        """, (uni["id"],))

        facilities = query("""
            SELECT facility_name FROM facilities WHERE university_id = %s
        """, (uni["id"],))

        return {
            "info": uni,
            "by_type": by_type,
            "total_programmes": sum(len(p) for p in by_type.values()),
            "locations": locations,
            "facilities": facilities
        }

    uni1 = get_uni_data(uni1_name)
    uni2 = get_uni_data(uni2_name)

    return render_template("compare.html",
                           all_unis=all_unis,
                           uni1=uni1,
                           uni2=uni2,
                           uni1_name=uni1_name,
                           uni2_name=uni2_name)
if __name__ == "__main__":
    app.run(debug=True)
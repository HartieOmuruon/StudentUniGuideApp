from db import get_connection

def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS universities (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(300) NOT NULL UNIQUE,
            ownership ENUM('Public', 'Private') DEFAULT 'Private',
            website VARCHAR(300),
            email VARCHAR(200),
            phone VARCHAR(100)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS programmes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            university_name VARCHAR(300) NOT NULL,
            programme_name VARCHAR(500) NOT NULL,
            year_approved VARCHAR(10),
            ownership ENUM('Public', 'Private') DEFAULT 'Private',
            programme_type VARCHAR(50) DEFAULT 'Undergraduate'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS locations (
            id INT AUTO_INCREMENT PRIMARY KEY,
            university_id INT NOT NULL,
            campus_name VARCHAR(300),
            city VARCHAR(100),
            county VARCHAR(100),
            FOREIGN KEY (university_id) REFERENCES universities(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS facilities (
            id INT AUTO_INCREMENT PRIMARY KEY,
            university_id INT NOT NULL,
            facility_name VARCHAR(300),
            description TEXT,
            FOREIGN KEY (university_id) REFERENCES universities(id)
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()
    print("All tables created successfully!")

create_tables()
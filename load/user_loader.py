from load.db_connection import get_connection


def load_users(users):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM users")

    for u in users:
        cur.execute(
            """INSERT INTO users
            (user_id, first_name, last_name, email, phone, gender,
             date_of_birth, city, country, signup_date, is_active)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (
                u["user_id"], u["first_name"], u["last_name"], u["email"],
                u["phone"], u["gender"], u["date_of_birth"], u["city"],
                u["country"], u["signup_date"], u["is_active"],
            ),
        )

    conn.commit()
    cur.close()
    conn.close()
    return len(users)

import sqlite3


def query_all(db_file, sql, values=()):
    with sqlite3.connect(db_file) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(sql, values)]


def query_one(db_file, sql, values=()):
    rows = query_all(db_file, sql, values)
    return rows[0] if rows else None


def change(db_file, sql, values=()):
    with sqlite3.connect(db_file) as conn:
        cursor = conn.execute(sql, values)
        conn.commit()
        return cursor.lastrowid


def create_tables(db_file):
    with open("schema.sql") as f:
        script = f.read()
    with sqlite3.connect(db_file) as conn:
        conn.executescript(script)


def find_property(db_file, property_id):
    return query_one(
        db_file,
        "SELECT * FROM properties WHERE property_id = ?",
        (property_id,),
    )


def find_showing(db_file, showing_id):
    return query_one(
        db_file,
        "SELECT * FROM showings WHERE showing_id = ?",
        (showing_id,),
    )


def add_change_request(db_file, showing_id, new_time):
    return change(
        db_file,
        "INSERT INTO change_requests (showing_id, new_time) VALUES (?, ?)",
        (showing_id, new_time),
    )


def find_request(db_file, number):
    return query_one(
        db_file,
        "SELECT * FROM change_requests WHERE number = ?",
        (number,),
    )


def waiting_requests(db_file):
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = ?",
        ("waiting",),
    )


def approve_request(db_file, number):
    with sqlite3.connect(db_file) as conn:
        conn.execute("BEGIN IMMEDIATE")
        request = find_request(db_file, number)
        if request is None:
            return f"There is no request {number}."
        if request["status"] != "waiting":
            return f"Request {number} is already {request['status']}."
        conn.execute(
            "UPDATE showings SET showing_time = ? WHERE showing_id = ?",
            (request["new_time"], request["showing_id"]),
        )
        conn.execute(
            "UPDATE change_requests SET status = ? WHERE number = ?",
            ("approved", number),
        )
    return f"Request {number} approved."


def reject_request(db_file, number):
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE change_requests SET status = ? WHERE number = ?",
        ("rejected", number),
    )
    return f"Request {number} rejected."


def all_showings(db_file):
    return query_all(db_file, "SELECT * FROM showings")


def property_status_report(db_file):
    """Count properties by status."""
    return query_all(
        db_file,
        "SELECT status, COUNT(*) AS properties FROM properties "
        "GROUP BY status ORDER BY status",
    )


def set_property_price(db_file, property_id, price):
    """Update the price of one property."""
    change(
        db_file,
        "UPDATE properties SET price = ? WHERE property_id = ?",
        (price, property_id),
    )


def property_ids(db_file):
    """Return property IDs for the staff form."""
    rows = query_all(db_file, "SELECT property_id FROM properties ORDER BY property_id")
    return [row["property_id"] for row in rows]


def list_properties(db_file):
    """Return all property listings."""
    return query_all(db_file, "SELECT * FROM properties ORDER BY property_id")


def reset_database(db_file):
    """Rebuild the database using the original sample data."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS showings")
    conn.execute("DROP TABLE IF EXISTS properties")
    conn.commit()
    conn.close()
    create_tables(db_file)

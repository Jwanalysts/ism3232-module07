import database


def make_db(tmp_path):
    db = tmp_path / "test.db"
    database.create_tables(db)
    return db


def test_create_tables_twice(tmp_path):
    db = make_db(tmp_path)
    before = database.all_showings(db)
    database.create_tables(db)
    assert database.all_showings(db) == before


def test_exact_id(tmp_path):
    db = make_db(tmp_path)
    assert database.find_property(db, "P101") is not None
    assert database.find_property(db, "P1010") is None


def test_sql_injection(tmp_path):
    db = make_db(tmp_path)
    assert database.find_showing(db, "S101' OR '1'='1") is None


def test_request_waits(tmp_path):
    db = make_db(tmp_path)
    number = database.add_change_request(db, "S101", "16:00")
    assert number == 1
    assert database.find_request(db, number)["status"] == "waiting"
    assert database.find_showing(db, "S101")["showing_time"] == "14:00"


def test_approve_once(tmp_path):
    db = make_db(tmp_path)
    number = database.add_change_request(db, "S101", "16:00")
    assert database.approve_request(db, number) == "Request 1 approved."
    assert database.find_showing(db, "S101")["showing_time"] == "16:00"
    assert "already approved" in database.approve_request(db, number)
    assert database.waiting_requests(db) == []


def test_reject_request(tmp_path):
    db = make_db(tmp_path)
    number = database.add_change_request(db, "S101", "16:00")
    database.reject_request(db, number)
    assert database.find_request(db, number)["status"] == "rejected"
    assert database.find_showing(db, "S101")["showing_time"] == "14:00"
    assert "already rejected" in database.approve_request(db, number)


def test_property_status_report(tmp_path):
    db = make_db(tmp_path)
    report = database.property_status_report(db)
    counts = {row["status"]: row["properties"] for row in report}
    assert sum(counts.values()) == 5
    assert counts["available"] >= 2


def test_set_property_price(tmp_path):
    db = make_db(tmp_path)
    database.set_property_price(db, "P101", 360000.00)
    assert database.find_property(db, "P101")["price"] == 360000.00


def test_price_update_leaves_other_properties(tmp_path):
    db = make_db(tmp_path)
    database.set_property_price(db, "P101", 360000.00)
    assert database.find_property(db, "P102")["price"] == 425000.00

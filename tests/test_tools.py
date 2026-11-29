import database
from tools import RealEstateTools


def make_tools(tmp_path):
    db = tmp_path / "test.db"
    database.create_tables(db)
    return RealEstateTools(db)


def customer(text):
    return [{"role": "user", "content": text}]


def test_property_lookup(tmp_path):
    tools = make_tools(tmp_path)
    assert "350,000" in tools.look_up_property("Tell me about P101")


def test_showing_lookup(tmp_path):
    tools = make_tools(tmp_path)
    assert "14:00" in tools.look_up_showing("When is S101?")


def test_change_waits(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_time_change",
        {"showing_id": "S101", "new_time": "16:00"},
        customer("Change S101 to 16:00"),
    )
    assert "waiting" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1
    assert database.find_showing(tools.db_file, "S101")["showing_time"] == "14:00"


def test_unknown_tool(tmp_path):
    tools = make_tools(tmp_path)
    assert "no tool" in tools.run("unknown", {}, [])


def test_missing_value(tmp_path):
    tools = make_tools(tmp_path)
    assert "missing" in tools.run("look_up_property", {}, [])


def test_made_up_id(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_property",
        {"property_id": "P101"},
        customer("Tell me about P1010"),
    )
    assert "has not given" in reply

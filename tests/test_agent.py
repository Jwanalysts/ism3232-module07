import database
from agent import SupportChatbot
from fake_model import FakeModel
from tools import RealEstateTools


def make_bot(tmp_path, model):
    db = tmp_path / "test.db"
    database.create_tables(db)
    return SupportChatbot(
        "Real Estate Assistant",
        "Be helpful.",
        RealEstateTools(db),
        model,
    )


def test_agent_property_lookup(tmp_path):
    model = FakeModel(
        [
            {
                "tool": "look_up_property",
                "arguments": {"property_id": "P101"},
            },
            {"text": "Property P101 is available."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Tell me about property P101")
    assert any(
        message["role"] == "tool" and "350,000" in message["content"]
        for message in bot.history
    )


def test_made_up_time_refused(tmp_path):
    model = FakeModel(
        [
            {
                "tool": "request_time_change",
                "arguments": {
                    "showing_id": "S101",
                    "new_time": "16:00",
                },
            },
            {"text": "What time would you prefer?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Change my showing S101")
    assert database.waiting_requests(bot.tools.db_file) == []

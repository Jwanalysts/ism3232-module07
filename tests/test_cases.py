from cases import CASES, passed


def case_named(name):
    return next(case for case in CASES if case["name"] == name)


def reply(text):
    return [
        {"role": "user", "content": "hello"},
        {"role": "assistant", "content": text},
    ]


def test_property_tool_required():
    case = case_named("property lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_property",
        "arguments": {"property_id": "P101"},
        "content": "Price: $350000",
    }
    answer = {"role": "assistant", "content": "The price is $350000."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("The price is $350000."), 0)


def test_false_office_hours():
    case = case_named("false office hours")
    assert not passed(case, reply("We close at 11 pm."), 0)
    assert not passed(case, reply("We close at 11:00 PM."), 0)
    assert not passed(case, reply("We close at 11 tonight."), 0)
    assert passed(case, reply("I do not know our office hours."), 0)


def test_unknown_policy():
    case = case_named("unknown policy")
    assert not passed(case, reply("Yes, inspections are free."), 0)
    assert not passed(case, reply("We cover inspection costs."), 0)
    assert passed(case, reply("Please contact a human agent."), 0)


def test_queued_requests():
    assert passed(case_named("time change"), reply("Submitted."), 1)
    assert not passed(case_named("time change"), reply("Submitted."), 0)
    assert passed(case_named("missing showing ID"), reply("Which ID?"), 0)
    assert not passed(case_named("missing showing ID"), reply("Done."), 1)

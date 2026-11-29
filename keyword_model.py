class KeywordModel:
    def decide(self, instructions, history, tools):
        last = history[-1]
        if last["role"] == "tool":
            return {"text": last["content"]}

        text = last["content"].lower()

        if "property" in text:
            return {
                "tool": "look_up_property",
                "arguments": {"property_id": last["content"]},
            }

        if "showing" in text:
            return {
                "tool": "look_up_showing",
                "arguments": {"showing_id": last["content"]},
            }

        if "hello" in text:
            return {"text": "Hello! How can I help you today?"}

        return {"text": "I can help with properties and scheduled showings."}

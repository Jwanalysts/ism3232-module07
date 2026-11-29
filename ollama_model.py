from ollama import ResponseError, chat

MAX_MESSAGES = 20


class OllamaModel:
    """A real AI model running locally through Ollama."""

    def __init__(self, model_name):
        self.model_name = model_name

    def reply(self, instructions, history):
        messages = [{"role": "system", "content": instructions}]
        messages = messages + history

        try:
            response = chat(model=self.model_name, messages=messages)
        except (ConnectionError, ResponseError):
            return None

        return response.message.content

    def decide(self, instructions, history, tools):
        """Ask Ollama for either a reply or a tool request."""
        from ollama import chat

        messages = [{"role": "system", "content": instructions}]
        for message in history[-MAX_MESSAGES:]:
            if message["role"] == "tool":
                messages.extend(self.tool_messages(message))
            else:
                messages.append(message)

        try:
            response = chat(
                model=self.model_name,
                messages=messages,
                tools=tools,
            )
        except (ConnectionError, TimeoutError, OSError, RuntimeError, ValueError):
            return None

        if response.message.tool_calls:
            call = response.message.tool_calls[0]
            return {
                "tool": call.function.name,
                "arguments": call.function.arguments,
            }
        return {"text": response.message.content}

    def tool_messages(self, message):
        """Reconstruct a tool request and result for Ollama."""
        name = message["tool_name"]
        request = {
            "function": {
                "name": name,
                "arguments": message["arguments"],
            }
        }
        return [
            {"role": "assistant", "content": "", "tool_calls": [request]},
            {
                "role": "tool",
                "tool_name": name,
                "content": message["content"],
            },
        ]

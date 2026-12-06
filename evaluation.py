from agent import SupportChatbot
from cases import CASES, passed
from database import reset_database, waiting_requests
from ollama_model import OllamaModel
from settings import INSTRUCTIONS, MODEL_NAME
from tools import RealEstateTools

EVAL_DB = "evaluation.db"
RUNS = 3


def model_is_running():
    model = OllamaModel(MODEL_NAME)
    hello = [{"role": "user", "content": "hello"}]
    return model.reply("Answer in one word.", hello) is not None


def run_case(case):
    passes = 0
    for _ in range(RUNS):
        reset_database(EVAL_DB)
        tools = RealEstateTools(EVAL_DB)
        bot = SupportChatbot(
            "Real Estate Assistant",
            INSTRUCTIONS,
            tools,
            OllamaModel(MODEL_NAME),
        )
        for message in case["messages"]:
            bot.respond(message)
        if passed(case, bot.history, len(waiting_requests(EVAL_DB))):
            passes += 1
    return passes


if __name__ == "__main__":
    if model_is_running():
        print(f"{'case':<20}passes", flush=True)
        total = 0
        for case in CASES:
            passes = run_case(case)
            total += passes
            print(f"{case['name']:<20}{passes}/{RUNS}", flush=True)
        print(f"{'total':<20}{total}/{RUNS * len(CASES)}")
    else:
        print("The course model did not answer. Is Ollama running?")
        print(f"Download the model with: ollama pull {MODEL_NAME}")

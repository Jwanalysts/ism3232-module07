from agent import SupportChatbot
from database import (
    all_showings,
    approve_request,
    create_tables,
    reject_request,
    waiting_requests,
)
from keyword_model import KeywordModel
from settings import DB_FILE, INSTRUCTIONS
from tools import RealEstateTools


def main():
    create_tables(DB_FILE)
    bot = SupportChatbot(
        "Real Estate Assistant",
        INSTRUCTIONS,
        RealEstateTools(DB_FILE),
        KeywordModel(),
    )

    print("Type a message, or type quit to stop.")
    message = input("You: ")

    while message != "quit":
        print(f"{bot.name}: {bot.respond(message)}")
        message = input("You: ")

    print(f"Messages in this conversation: {len(bot.history)}")
    print("Staff review")

    for request in waiting_requests(DB_FILE):
        number = request["number"]
        print(f"Request {number}: {request['showing_id']} to {request['new_time']}")
        answer = input("Approve? yes or no: ")
        if answer == "yes":
            print(approve_request(DB_FILE, number))
        elif answer == "no":
            print(reject_request(DB_FILE, number))
        else:
            print(f"Request {number} is still waiting.")

    for showing in all_showings(DB_FILE):
        print(showing["showing_id"], showing["showing_time"])


if __name__ == "__main__":
    main()

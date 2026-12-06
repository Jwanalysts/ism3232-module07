import streamlit as st

from agent import SupportChatbot
from database import (
    all_showings,
    approve_request,
    create_tables,
    list_properties,
    property_ids,
    property_status_report,
    reject_request,
    set_property_price,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import RealEstateTools

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    if choice == KEYWORDS_ONLY:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    st.markdown(text.replace("$", "\\$"))


create_tables(DB_FILE)

st.title("Real Estate Support Center")

choice = st.sidebar.radio("Model", [COURSE_MODEL, KEYWORDS_ONLY])

st.sidebar.caption(
    "Keyword rules can look up properties and showings "
    "but cannot file showing change requests."
)

if "bot" not in st.session_state:
    tools = RealEstateTools(DB_FILE)
    st.session_state.bot = SupportChatbot(
        "Real Estate Assistant", INSTRUCTIONS, tools, KeywordModel()
    )

bot = st.session_state.bot
bot.model = make_model(choice)

chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    for message in bot.history:
        if message["role"] in ("user", "assistant"):
            with st.chat_message(message["role"]):
                if message["content"]:
                    show(message["content"])

    user_message = st.chat_input(
        "Ask about a property, showing, or showing time change"
    )

    if user_message:
        with st.spinner("Assistant is thinking..."):
            bot.respond(user_message)
        st.rerun()

with staff_tab:
    if "notice" in st.session_state:
        st.success(st.session_state.notice)
        del st.session_state.notice

    st.subheader("Waiting for approval")
    waiting = waiting_requests(DB_FILE)

    if not waiting:
        st.write("Nothing is waiting.")

    for request in waiting:
        number = request["number"]
        text_col, approve_col, reject_col = st.columns([4, 1, 1])

        text_col.text(
            f"Request {number}: {request['showing_id']} to {request['new_time']}"
        )

        if approve_col.button("Approve", key=f"approve{number}"):
            st.session_state.notice = approve_request(DB_FILE, number)
            st.rerun()

        if reject_col.button("Reject", key=f"reject{number}"):
            st.session_state.notice = reject_request(DB_FILE, number)
            st.rerun()

    st.subheader("Scheduled Showings")
    st.dataframe(all_showings(DB_FILE))

    st.subheader("Property Listings")
    st.dataframe(list_properties(DB_FILE))

    st.subheader("Properties by Status")
    st.dataframe(property_status_report(DB_FILE))

    st.subheader("Update Property Price")

    with st.form("update_price"):
        property_id = st.selectbox("Property ID", property_ids(DB_FILE))
        price = st.number_input("New price", min_value=0.0, step=0.01)

        if st.form_submit_button("Save"):
            set_property_price(DB_FILE, property_id, price)
            st.session_state.notice = (
                f"Property {property_id} updated to ${price:,.2f}."
            )
            st.rerun()

import database


class RealEstateTools:
    def __init__(self, db_file):
        self.db_file = db_file

    def tool_list(self):
        return [
            self.look_up_property,
            self.look_up_showing,
            self.request_time_change,
            self.check_request,
        ]

    def look_up_property(self, property_id):
        """Find property information.

        Args:
            property_id: Property ID such as P101.
        """
        for word in property_id.upper().split():
            p = database.find_property(self.db_file, word.strip("?.!,"))
            if p:
                return (
                    f"Property {p['property_id']} at {p['address']} "
                    f"costs ${p['price']:,.2f} and is {p['status']}."
                )
        return "Property not found."

    def look_up_showing(self, showing_id):
        """Find a scheduled showing.

        Args:
            showing_id: Showing ID such as S101.
        """
        for word in showing_id.upper().split():
            s = database.find_showing(self.db_file, word.strip("?.!,"))
            if s:
                return (
                    f"Showing {s['showing_id']} is scheduled for "
                    f"{s['showing_date']} at {s['showing_time']}."
                )
        return "Showing not found."

    def request_time_change(self, showing_id, new_time):
        """Request a showing time change for staff approval.

        Args:
            showing_id: Showing ID.
            new_time: Requested new showing time.
        """
        showing_id = showing_id.upper()
        if database.find_showing(self.db_file, showing_id) is None:
            return "Showing not found."
        number = database.add_change_request(self.db_file, showing_id, new_time)
        return f"Request {number} was sent to staff and is waiting."

    def check_request(self, number):
        """Check a staff approval request.

        Args:
            number: Request number.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except (ValueError, OverflowError):
            return "Invalid request number."
        if request is None:
            return f"There is no request {number}."
        return f"Request {number} is {request['status']}."

    def clean(self, arguments, key):
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        wanted = self.words(text)
        return any(
            message["role"] == "user" and wanted in self.words(message["content"])
            for message in history
        )

    def run(self, name, arguments, history):
        rules = {
            "look_up_property": ("property_id",),
            "look_up_showing": ("showing_id",),
            "request_time_change": ("showing_id", "new_time"),
            "check_request": ("number",),
        }
        if name not in rules:
            return f"There is no tool named {name}."
        values = {}
        for key in rules[name]:
            value = self.clean(arguments, key)
            if not value:
                return f"The {key} is missing. Ask the customer for it."
            if not self.customer_said(history, value):
                return f"The customer has not given that {key}."
            values[key] = value
        return getattr(self, name)(**values)

class FakeModel:
    """Play back predetermined model decisions for testing."""

    def __init__(self, decisions):
        self.decisions = decisions
        self.calls = 0

    def decide(self, instructions, history, tools):
        decision = self.decisions[self.calls]
        self.calls += 1
        return decision

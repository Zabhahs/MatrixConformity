"""The seam between the character service and whatever writes his replies.

A provider is any object with reply(request) -> REPLY, the request being context.build's:

  text        str    what he says
  sources     list   the ids of the request's sources the text rests on
  tokens_in   int    for the ledger
  tokens_out  int    for the ledger
  refused     bool   the provider declined to answer; text and sources are then not read
"""


class FakeProvider:
    """Answers from recorded replies, {the person's message: REPLY}. `requests` keeps what it was asked."""

    def __init__(self, recorded):
        self.recorded = recorded
        self.requests = []

    def reply(self, request):
        self.requests.append(request)
        return self.recorded[request["messages"][-1]["text"]]

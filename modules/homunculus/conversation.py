"""One turn of the conversation: turn(provider, day, messages, ...) -> what the server stores and shows.

  status    ok        text and sources are his reply
            scripted  the self-harm trigger fired: resources, ended and referral_card (scripted.py); no provider called
            refused   the provider declined; nothing to show
            failed    the reply did not pass grounding.check and is dropped; failures says why
  counted   whether the turn counts against the person's allowance: only ok does
  tokens_in, tokens_out   for the ledger, whatever the status
"""
from . import context, grounding, scripted


def turn(provider, day, messages, *, country=None, **extra):
    """day, messages and extra (sky, journal, memory, intensity) are context.build's."""
    if scripted.triggered(messages[-1]["text"]):
        return dict(scripted.response(country), status="scripted", counted=False, tokens_in=0, tokens_out=0)
    request = context.build(day, messages, **extra)
    reply = provider.reply(request)
    out = {"counted": False, "tokens_in": reply["tokens_in"], "tokens_out": reply["tokens_out"],
           "versions": request["versions"]}
    if reply["refused"]:
        return dict(out, status="refused")
    failures = grounding.check(reply, request)
    if failures:
        return dict(out, status="failed", failures=failures)
    return dict(out, status="ok", counted=True, text=reply["text"], sources=reply["sources"])

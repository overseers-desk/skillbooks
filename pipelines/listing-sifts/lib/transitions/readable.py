"""Readable: no AI has read the listing, and its page is saved. An AI reads it, in a batch."""


def ready(run, pic):
    return [r for r in pic.rows if pic.state[r["id"]] == "readable"], ""


def run(run):
    while not run.stopped("readable"):
        if not run.judged("readable", "reader", run.narrowed("readable", ready(run, run.picture())[0])):
            break

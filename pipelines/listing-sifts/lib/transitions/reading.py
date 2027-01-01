"""Reading: no AI has read the listing, and its page is saved. An AI reads it, in a batch."""


def ready(run, pic):
    return [r for r in pic.rows if pic.state[r["id"]] == "reading"], ""


def run(run):
    while not run.stopped("reading"):
        if not run.judged("reading", "reader", run.narrowed("reading", ready(run, run.picture())[0])):
            break

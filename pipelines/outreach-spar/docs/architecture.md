# How SPAR's tools fit together

Paths are written from the pipeline's folder.

## From a transition to its worker

`::spar::transitions::get <T-id>` returns the class that carries a transition (`bin/transitions/`). Its `prepare_for_pool` returns the name of a worker proc and one set of options per row. A row's options may name a `worker_proc` of their own, which is used in place of the batch's.

`dispatch_ready` in `bin/spar-transition` puts those rows on one `spar::Dispatcher`, and sets the send caps beside the line that creates it. The Dispatcher runs each row in the worker proc named for it. How it runs them is in `bin/docs/concurrency.md`.

A worker that sends or checks mail calls the proc for one row that sits beside the transition classes: `spar::ses::send_one`, `spar::li::send_one` or `spar::imap::check_one`. LinkedIn is the platform sent through the overseer today. Another platform would be another skill for the overseer to run, by the same route.

## Where ready tasks are counted

A transition's ready tasks are the contacts that `transition_eligible` returns, and the tasks its class returns from `campaign_tasks`. The comment on `campaign_tasks` in `bin/transitions/base.tcl` says why there are two. The tools put them together in `compute_ready_by_tid` and in the report loop, both in `bin/spar-transition`, and in `bin/spar-progress`.

## Where the vendored files come from

| Files in `bin/vendor/` | Repository |
|---|---|
| coachman, tallyman, logman, linesman, `anthropic-rates.tcl` | questlog |
| deadman, jobloop, leash, yamlmuster | teatotal |

How a release is made and copied here is in teatotal's `docs/vendoring.md`.

# SPAR's tools — notes for AI sessions

The places that queue rows, set the send caps and count ready tasks are named in `docs/architecture.md` for the tools and in `app/ui-design.md` for the app, both from the pipeline's folder.

External side-effects (SES SMTP, the overseer's `POST /run`) live in worker procs and the per-row legs beside the transition classes, never in front-end code. Changing a per-kind cap means changing both front ends in the same commit.

spar is one overseer client among several (the overseer's own type-B jobs, agents running skills), so never assume exclusivity of the browser or impose a client-side global lock; the per-kind cap of 1 on each send kind (`linkedin_send`, `ses_send`) serialises spar's own rows and is the permitted exception.

# A profile is campaign-independent and time-stable

A contact's profile is a property of the contact, shared by every campaign that ever targets them. It must read the same whether built today for one campaign or in a month for a different one.

The test: would re-profiling this contact for a different campaign, or simply at a different time, change this line? If yes, the line is not profile content.

Three kinds of content fail the test and therefore never enter the profile:

- **Our pitch** — the angle, the ask, the argument for why they should say yes. It turns on the campaign's goal, so it changes every campaign. Home: the approach phase (campaign × segment plan, and the approach YAML).
- **Our engagement state with them** — warmth, connection status, "no prior contact", and records of our outreach and whether it worked. A state summary or absence claim goes false silently the day either side writes. Our outreach record has a home already: the engagement tier (approach YAML), where warmth is determined fresh per campaign at approach time. A dated event in which the contact acted on us (quoted a job, disputed an invoice) is their conduct, not our state; the rating rubric would use it with no campaign in existence, so it is profile content.
- **Our own facts / USP** — our metrics, our track record, our value proposition. They stay out for two reasons, not one. Reuse: they drift over time and are framed differently per campaign. Approach-neutrality: naming a USP in a contact's profile pre-empts a choice that belongs to the approach phase — which USP to lead with for *this* contact — and smuggles into a campaign-independent record an implication of what this campaign is about. So a USP mention stays out **even when the fact behind it is stable**. This is the line between a USP and a plain stable comparison: "their client base matches our subject's" pre-empts no pitch and survives every campaign, so it may stay; "our value proposition fits them" pre-decides the pitch, so it goes. Home of the USP: the campaign YAML's `usps:` registry, read by the approach phase.

What the profile *does* hold: facts about the contact (role, history, audience, what they cover, who they know) and our campaign-independent judgement of their general value to us — `star_rating` and `match_rationale`, expressed as the contact's own attributes weighed against the segment's standing needs (`rating_rubric`, `discovery_criteria`), never against one campaign's ask or USP.

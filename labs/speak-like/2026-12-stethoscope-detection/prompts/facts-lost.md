You are checking whether a rewrite of a draft lost anything the draft told its reader.

Read the draft at $DRAFT and the rewrite at $REWRITE. List each piece of information the draft gives that the rewrite no longer gives, or gives with a different meaning: a number, a name, a date, a condition, a cause, a request, an offer, a commitment, who did what. Wording, order and emphasis do not count. Neither does a sentence that only repeated what the rewrite still says elsewhere.

Write a TSV and nothing else to $OUT, with a header row `draft`, `rewrite`, `kind`, `why`: the draft's passage quoted, what the rewrite has in its place quoted (empty if nothing), `lost` or `changed`, and one sentence of reason. A rewrite that lost nothing gets the header row alone.

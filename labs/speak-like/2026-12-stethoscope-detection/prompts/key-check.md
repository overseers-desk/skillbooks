You are checking one rewrite of a draft against an answer key. The key lists passages of the draft that its readers took as signs that no person wrote it, each with the form a person used in its place.

Read the draft at $DRAFT, the rewrite at $REWRITE, and the key at $KEY. The key is a TSV: its first column quotes the draft's passage (shortened, or described in brackets, where the passage is long), its second names a category, and its third gives the person's form.

For each row of the key, find the passage in the draft and what stands in its place in the rewrite. Then judge whether the rewrite still carries what made the draft's passage a sign. The person's form is one version without the sign, and other versions may serve as well.

- `repaired`: the sign is gone, and what the passage told the reader is still told, or is dropped where the person's form drops it too.
- `kept`: the sign is still there, in the same words or in new words built the same way.
- `cut`: the passage is gone, and with it something the person's form keeps.

Write a TSV and nothing else to $OUT, with a header row `row`, `verdict`, `rewrite`, `why`: the key's row number counted from 1 below its header, your verdict, the rewrite's text at that place quoted (empty if nothing stands there), and one sentence of reason.

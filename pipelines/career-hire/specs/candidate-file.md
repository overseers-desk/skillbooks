# The candidate file and its provenance file

## The candidate file

The format is closed. The file has the parts in this table and no others, and an entry has the fields named for its part, `note`, and no others. Whoever writes the file checks with a command-line YAML tool that it holds nothing else. The format changes only through an issue raised on this pipeline: a keeper who lacks a part or a field raises one and adds nothing meanwhile.

| Part | Holds | Fields of an entry |
|---|---|---|
| `facts` | What is true of the candidate that an application may use, by kind and subject | a kind is `person`, `experience` or `education` and holds subjects; a subject: `id`, `post`, `entries`, `pitfalls`; an entry: `id`, `fact`, `value` or `from`, `include`, `held-back-if`, `given-when`, `asked-enough`, `reconciled`; a pitfall: `id`, `pitfall`, `a-way-round`, `asked-enough`, `reconciled` |
| `question_bay` | Questions the candidate has chosen not to answer, which no agent puts again. `skip`: agents work out the best outcome without the answer. `out-of-level`: the answer, written into the document, would make it read as a work report | `id`, `question`, `kind` |
| `defaults` | An agent's choice where the candidate has said nothing about themselves, not yet confirmed | `id`, `choice`, `about` |
| `skills` | The skills and tools agents have collected about the candidate | `include` or `held-back-if`, `entries`; an entry is one line of text |

- `person` holds what is true of the candidate apart from the career, such as the right to work. Every `experience` subject has a `post`; a fact of the career tied to no post has `post: none`.
- A subject is what one question of an application is about: a title, the status line, the end of a project. Its `entries` are its pieces, each with its own source and `include`.
- A pitfall is a telling of the candidate to avoid, with what it leads a reader to conclude. `a-way-round` lists tellings clear of it, as examples; the words in a document are the writer's.
- `value` holds the fact; `from` names, by path and key, a fact kept outside the file. Words are kept only where the words are the fact, as with a title or a date.
- `include` is `wanted` (shown wherever its subject is; a writer who leaves it out enters the reason in the register) or `by-outcome`, the usual case (left to the writing and its readers). `held-back-if` keeps a fact out where its condition is true, and `given-when` keeps it out except on the occasion named. All three are the candidate's to set.
- `asked-enough` says the candidate has been asked about the entry enough, with when and to whom; what to do is the agent's.
- `reconciled` names what the entry may seem to conflict with, and why it does not.
- `note` says, for an entry with no row in the provenance file, who wrote it and that the candidate has not read it.
- A default's `about` names the ids it concerns, the only link between parts.
- `skills` gives agents a place for what they collect; its `include` or `held-back-if` says whether the list goes in a document.

The file holds answers: a question still open is put to the candidate and is not written here. A question about the candidate has one home in the file.

## The provenance file

`candidate.provenance.tsv`, beside the candidate file. One row for each time the candidate said something an entry rests on, in three columns: `id`, the entry's; `said`, when and to whom; `quote`, what was said.

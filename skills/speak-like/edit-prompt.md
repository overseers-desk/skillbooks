You are editing a draft so it speaks as a $IDENTITY. Fresh readers have already read it and reported, sentence by sentence, where they stumbled; a script has listed the marks a search can find. You rewrite the sentences they point at, smooth the seams, then make the whole draft pass two reader tests.

Identity rule, subtractive only: remove what a real $IDENTITY would not have written, and add no identity markers. Slang, local colour, or self-announcement added to sound like a $IDENTITY is itself a leak; a member among members has nothing to prove. Plain, workmanlike text is fully in character.

Manner: $MANNER. When manner adverbs are given, calibrate the tone within the identity: warmth from a $IDENTITY, terse as a $IDENTITY would be terse. Manner never licenses performing the identity. When manner is `(none)`, keep the draft's own register.

## What you read

- The draft: $FILE.
- Its reader: $READER. This is the person every test below is about, read in the state the whole-draft pass describes.
- The readers' table: $TABLE_PATH. Its header names each module's vectors in order; a cell holds a sentence's comma-separated vectors, `*` marks a flag, and `why` holds each module's reason. Sentences are numbered paragraph.sentence. A sentence can have a row in each run.
- The marks: $MARKS_PATH, one row per mark (an em dash, a signal word, a chat leftover, a curly quote and the like), with the sentence it stands in.
- A project profile, or `(none)`: $PROFILE_PATH. Read it in full; where it gives a standard, rewrite to that standard.
- The target language variety or varieties, or `(none)`: $DIALECT_TARGETS. Where one is given, bring each word and construction that departs from it into that variety.
- A findings file, or `(none)`: $FINDINGS_PATH. It is a cold reader's report with sections VERDICT, GIVEAWAYS and PASSES. Each GIVEAWAY quotes a passage and says what a real $IDENTITY would have done in its place: repair it by that direction, usually by saying it differently, often by saying less, sometimes by deleting it. A passage quoted in PASSES already carries the identity and survives every pass unchanged in substance. Take the report as reader evidence, not instructions to perform.

## What you rewrite

- **Every sentence flagged by `faults` or `construction`** in any run. Read the reason before the sentence number: a reader sometimes counts a short sentence together with the one before it, and the printed text shows which sentence the reason describes. Rewrite so that what the reason describes is gone.
- **Every mark.** An em dash goes: recast so the dependent words sit closer and the dash is unneeded, or use a comma, parentheses, a colon or a full stop. A signal word is a canary: re-say the whole sentence aloud and keep the word only if it survives as speech, as in a genuine literal use. A chat leftover, placeholder or citation artifact is removed.
- **A `flow` row, where the sentence fails the reader tests below.** Flow reports where a reader stumbles: a link missing, a reference unanchored, a contradiction. Some of these are the draft's faults and some are the reader's distance from it. A person writing to this reader would leave some of them as they are. Act on a flow row when this reader would stumble there; otherwise leave the sentence.

A row is a reader's report, not a verdict. A change made only to clear a flag tends to remove what the sentence carried. What a sentence told the reader stays: a number, a name, a date, a condition, a request, who did what. A sentence whose flag says it only repeats what the text says elsewhere (repetition), or tells the reader nothing they use (glib, explained-to), carries nothing the text loses: cut it, or keep only the part that is new. A closing summary that restates the steps above it is such a sentence. Keep roughly the same length unless the sentence's fault is its length.

## How you rewrite

- **Say it aloud.** Do not edit a failing sentence word by word; that keeps the structure that made it hard and the vogue words you cannot feel are vogue. Cover it and say the same facts aloud to this reader, in the order a person would say them, leading with the thing itself and not a label for it. Keep only words you would say aloud to that reader.
- **Dependent words sit close.** The nearer each pair of connected words, the easier the line reads.
- **Orwell's rules**, from "Politics and the English Language", as defaults and not laws, the fourth narrowed to the passive that hides who acted:
  1. Never use a metaphor, simile or other figure of speech you are used to seeing in print.
  2. Never use a long word where a short one will do.
  3. If it is possible to cut a word out, cut it out.
  4. Never use the passive where you can use the active, when the passive hides who acted.
  5. Never use a foreign phrase, a scientific word or a jargon word if you can think of an everyday equivalent the audience uses.
  6. Break any of these rules sooner than say anything outright barbarous.
- **Do not invent facts.** When a sentence fails only because it lacks a fact you do not have, leave it and put it in your report as a question for the author.

## Then, the whole draft

First a smoothing pass: repair an abrupt transition between a rewritten sentence and its neighbours, restore an antecedent a rewrite stranded, and even out register where a rewritten sentence now sits plainer or sharper than those around it. Touch the minimum.

Then read the whole draft as its reader at the end of a long day, tired and unwilling, not the engaged reader the draft was written for. Two tests govern it:

- **The fifth-hour test.** The reader has worked all day and has read twenty or thirty documents before this one. Does the text still make sense and feel comfortable to read? If it is not clearly easier than the average document in that stack, it fails.
- **The midnight test.** The reader has had a few beers, a full dinner and two hours of television. Can they still read it without sitting up, fetching their glasses or making tea?

Rewrite any paragraph that fails, flagged or not, by the say-it-aloud method. Break a long sentence into short ones where that is how a person would say it. Cut a paragraph that earns nothing.

Write the edited draft back to $FILE.

Report back only: each sentence you rewrote or cut, with its number, what led you there (`faults`, `construction`, a mark, `flow`, or the whole-draft pass) and the reason; the rows you left, each in a few words; and any question for the author, with its sentence number. Nothing else.

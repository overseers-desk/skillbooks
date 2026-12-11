## Why a test of a vector starts from its flags

Before prose-stethoscope, an AI was asked whether a sentence made sense or whether a person would follow it, or was handed the text to proofread. None of these identified a reader's problems reliably, because none named the way a sentence fails its reader.

Take a missing or hard-to-find reference, for example. A model with a long attention span follows a reference ten sentences back, or a verb far from its object, without effort, and calls the sentence fine where a person reading at speed loses it.

The skill instead asks about one named kind of stumble at a time, a vector, and scores every sentence on it.

So a test of a vector cannot begin by deciding which sentences are sick and then check whether the vector flags them. That decision is the one the skill exists to replace: if an agent could make it reliably, the skill would not be needed. A vector measured against that decision could only agree with it, and every sentence the vector rightly flagged that nobody had foreseen would count against the vector. The test runs the vector and then examines what it flags.

## How a flag is judged

To test any vector or module, the sentences it flags are evaluated. Nobody decides beforehand which sentences should be flagged and then checks whether they are.

A human may supply sentences known to be sick. Such a sentence should be flagged by something: not necessarily the vector under test, but some module in the set one would run on that kind of text. A flagged sentence the human did not supply is not a sign of failure. Instead, the flagged sentences are collected, and each is judged for whether it is actually sick. AI can decide some of these with high confidence; the low-confidence ones need human review. A sentence a human considers sick is sick, but that does not mean the human knows which vector should catch it, or that it can be caught at all.

Success means that almost all the sentences a human marked sick are flagged in some way, and that few flags fall on sentences that do not appear sick, where a rewrite following the flag may make the sentence worse. A sentence does not appear sick when a human considers it acceptable, or when AI judges with high confidence that it is not.

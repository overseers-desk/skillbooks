## Why a test of a vector starts from its flags

Before prose-stethoscope, an AI was asked whether a sentence made sense or whether a person would follow it, or was handed the text to proofread. None of these identified a reader's problems reliably, because none named the way a sentence fails its reader.

Take a missing or hard-to-find reference, for example. A model with a long attention span follows a reference ten sentences back, or a verb far from its object, without effort, and calls the sentence fine where a person reading at speed loses it.

The skill instead names the ways we know a text can fail, one vector for each, groups the vectors into modules, and flags sentences by vector.

Because the skill works this way, a test of a vector cannot begin by having an AI decide which sentences are sick and then check whether the vector flags them. The skill exists to replace that decision: if an agent could make it reliably, the skill would not be needed. Measured against that decision, a vector can score well only by agreeing with it, and every sentence it rightly flagged that nobody had foreseen would count against it. The test runs the vector and then examines what it flags. This holds for a module as for a vector.

## How a flag is judged

A human may supply sentences known to be sick. Such a sentence should be flagged by something: not necessarily the vector under test, but some module in the set one would run on that kind of text. A flagged sentence the human did not supply is not a sign of failure. It is judged, like every flagged sentence, for whether it is actually sick. AI can decide some of these with high confidence; the low-confidence ones need human review. A human's marking a sentence sick stands; however, it does not imply that the human knows or cares which vector should catch it, or whether any can. So it cannot be read as a verdict on the quality of a particular vector, unless the human said which vector was expected to catch it.

Success means that almost all the sentences a human marked sick are flagged in some way, and that false positives are reasonably few. A flag on a sentence a human finds acceptable is not, for that reason, a false positive: acceptable does not mean perfect, and an acceptable sentence may still be made better. Whether a flag is a false positive is judged by weighing the improvement a rewrite in its direction would bring against the risk that the rewrite makes the sentence worse. A false positive is a flag where that rewrite is risky. For example, a sentence written in the passive is flagged and the rewrite supplies a subject, when the context shows the author left the subject out on purpose.

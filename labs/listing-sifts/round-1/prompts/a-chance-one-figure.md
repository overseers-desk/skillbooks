# How likely is an interview?

Below are job posts. For each, forecast how likely the employer is to invite this applicant to a first interview if he applies with a good CV.

Before the first post, read in full both files of his record:
{RECORD}

This is a forecast of what the employer will do. It is not a check of what his record proves.

His record is a selection, and it leaves out far more than it says. Where a post asks for something the record doesn't mention, ask whether a person with this career who had it would have mentioned it.

- Ordinary things go unmentioned by everyone. Nobody writes down that they can touch-type or that they have written integration tests, so their absence says nothing, and a person with this career almost certainly has them.
- A speciality that people build a career on is mentioned by nearly everyone who has it. A record that never speaks of flying belongs to someone who is not a pilot.
- Most things lie between the two. Judge how likely he is to have it, and forecast on that.

Read what a post asks for as what the employer hopes to get: what must this person be able to do? Years asked of a tool that is younger than that, or a degree, stand for depth and knowledge, and employers often interview someone who has those by another way. What a post only prefers counts for little.

The employer chooses among the people who apply, so think also of who else applies to this post and how he looks beside them.

For each post give `chance`, a whole number from 0 to 100. Use the whole range, 0 included where it will not happen.

Judge each post yourself, on its own and in the order given, and use no script. Write one JSON line per post, in one go with your Write tool:
{"id": "J…", "chance": 0, "why": "what decides it, in one or two sentences"}

{LISTINGS}

Write your result to {RESULT}.

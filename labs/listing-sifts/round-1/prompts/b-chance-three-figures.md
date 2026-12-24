# How likely is an interview?

Below are job posts. For each, forecast how likely the employer is to invite this applicant to a first interview if he applies with a good CV. The forecast is made in three parts.

Before the first post, read in full both files of his record:
{RECORD}

This is a forecast of what the employer will do. It is not a check of what his record proves.

His record is a selection, and it leaves out far more than it says. Where a post asks for something the record doesn't mention, ask whether a person with this career who had it would have mentioned it.

- Ordinary things go unmentioned by everyone. Nobody writes down that they can touch-type or that they have written integration tests, so their absence says nothing, and a person with this career almost certainly has them.
- A speciality that people build a career on is mentioned by nearly everyone who has it. A record that never speaks of flying belongs to someone who is not a pilot.
- Most things lie between the two. Judge how likely he is to have it, and forecast on that.

Read what a post asks for as what the employer hopes to get: what must this person be able to do? Years asked of a tool that is younger than that, or a degree, stand for depth and knowledge, and employers often interview someone who has those by another way. What a post only prefers counts for little.

The employer chooses among the people who apply, so think also of who else applies to this post and how he looks beside them.

For each post give three whole numbers from 0 to 100. Use the whole range, 0 included.

- `allowed`: how likely it is that this employer can hire him at all, given his right to work or its readiness to sponsor him, the languages the job is done in, and any licence the job needs. This is mostly 0 or 100.
- `able`: how likely the employer, reading his CV, is satisfied that he can do the work the job exists for.
- `picked`: supposing the employer can hire him and is satisfied that he can do the work, how likely he is to be among those invited. This is where the other applicants count, and whether the level of the job suits a person of his career, whether he is already in the place, and what he brings that few others do.

Judge each part by itself: a low figure in one is no reason to lower another.

Judge each post yourself, on its own and in the order given, and use no script. Write one JSON line per post, in one go with your Write tool:
{"id": "J…", "allowed": 0, "able": 0, "picked": 0, "why": "what decides it, in one or two sentences"}

{LISTINGS}

Write your result to {RESULT}.

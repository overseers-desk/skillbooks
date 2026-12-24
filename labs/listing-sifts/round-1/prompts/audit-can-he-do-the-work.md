# Can he do the work each post is for?

Below are job posts. For each, judge whether the applicant can do the work the post exists for, as the hiring manager would see it after reading his record.

Before the first post, read in full both files of his record:
{RECORD}

A post's requirements are the employer's demand put into words. Read each one for the work behind it: what must the hire be able to do? A requirement nobody could meet literally (ten years of a tool that is two years old) stands for the depth of that work. A degree stands for the knowledge it gives, not for the certificate. Then judge from his record whether he can meet that demand now:

- `covers`: his record shows the core work, or work close enough that the manager would accept it.
- `partly`: his record covers part of the core work, and the manager would see the rest as learnable in the job.
- `no`: the core work is a specialism his record does not show, such as a field of mathematics, a clinical or legal qualification, or a tool or method the work is built on.

What the work is worth to him, and where it is, are not part of this judgement.

Judge each post yourself, in the order given, and use no script. Write one JSON line per post, in one go with your Write tool:
{"id": "J…", "verdict": "covers" | "partly" | "no", "core_work": "the work the post is for, in a few words", "why": "what in his record meets it or is missing"}

{LISTINGS}

Write your result to {RESULT}.

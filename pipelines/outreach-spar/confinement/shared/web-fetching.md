# Web fetching and browser serialisation

S and P both research from the open web, and some of what they read sits behind rate limiting or a login (signed-in platform sites, busier directory sites). Hit such a site too fast or too often and it throttles the address or flags the logged-in profile. Both phases reach these sites the same way, so the rule lives here once.

Fetches that need a browser go through the serialised browser, which the serialised-browsing skill provides. It paces access across every SPAR worker at once, which a per-phase or per-worker throttle cannot: S and P overlap, since some records are profiled while others are still being swept, so several workers may want the same site at once. The dispatcher resolves the fetch command and passes it to the worker; spar never launches a browser itself, and a host without the serialiser gets an error. Reference the skill by the capability it provides, never by a wrapper or script name.

## Context management for fetched pages

A rendered page costs far more context tokens than the facts it yields. Send the fetch to a file, convert it to plain text (`pandoc -f html -t plain --wrap=none`), and extract the needed fact with `grep`. Process one page at a time, fetching, extracting, then moving on; parallel WebFetch calls land all their results in context at once. With `WebFetch`, ask a tight extraction prompt that returns only the fact needed; more than 5-6 pages a session still strain context.

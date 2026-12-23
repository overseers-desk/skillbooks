# Invariants — HIRE

Rules the rest of the pipeline does not contradict. Where a procedure, a resource or a case here disagrees with one, the invariant wins and the other is the bug.

- The pipeline's files name roles; the candidate, the employers and the clients of any run are named only in that run's own folder, outside this repository.
- A run handed a post writes its document. The one check is that the post is still open, made as the run starts; no change adds another.

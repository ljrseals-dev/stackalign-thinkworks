# Search runbook

## Running a search
See Recipe 09.

## A shard failed
1. `thinkworks-search status --search-id <id>` shows which shard failed.
2. The coordinator marks the shard failed and computes the frontier over
   the remaining shards. The report is `partial`, not `failed`.
3. Retry the shard: `thinkworks-search retry --search-id <id> --shard <n>`.
4. If the retry also fails, check the accelerator: `thinkworks-search probe`.
   A hardware failure is a Recipe 07 (inference runbook) situation for the
   search node.

## The report's frontier is empty
- All cells failed or were invalid. Check the realizability table: if it
  says 0 realizable, the framework is broken and the search is meaningless.
- If cells were scored but the frontier is empty, all scored cells are
  dominated. This can happen with a single objective that has ties —
  check the objective set.

## The report's frontier is too large (>= 10 cells)
- The objective set is too narrow. Add objectives to disambiguate.
- Do not filter the frontier after the fact; re-run with a better
  objective set. The frontier is a *result* of the objectives, not a
  *filter* on the cells.

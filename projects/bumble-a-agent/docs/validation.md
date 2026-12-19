# Validation record

- Initial runtime baseline: Ruff passed; 7 tests passed.
- DAG extension: the first expanded run exposed a dependency scheduling defect; the scheduler was corrected so nodes wait for unresolved dependencies instead of reading absent results.
- Expanded suite: CI rerun is in progress; its result is authoritative for the DAG-enabled commit.

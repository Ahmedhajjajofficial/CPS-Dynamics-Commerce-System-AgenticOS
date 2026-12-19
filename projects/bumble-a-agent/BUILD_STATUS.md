# Build status

The initial CI run exposed lint-policy mismatches (import sorting and Python-version modernization rules), not runtime test failures. The nested project now declares a focused Ruff correctness rule set. A fresh CI run is requested by this commit; its result is authoritative.

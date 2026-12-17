# Quality validation

Show how each material acceptance criterion and affected boundary was verified.
For a reproducible defect, observe the expected failure before changing the code
when feasible, then rerun the same check after repair. Reuse existing tests and add
regression coverage for observable gaps. Use manual, device, or hosted checks
when the behavior requires them, and report the evidence each check provides.

Inspect the repository's scripts, lockfiles, and CI to select relevant formatter,
lint, type, test, build, and security checks. Use the repository's package manager.
When opening a PR, apply the repository gate described by create-pr.

Use the repository's security checks or a targeted scan of changed files. Keep
secrets out of output and expand scope only when evidence or policy calls for it.

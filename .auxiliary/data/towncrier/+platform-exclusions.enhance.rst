CI platform selection now uses operating-system and CPU
architecture answers with ``platform_exclusions`` (defaulting to
``macos:x86_64`` plus the non-default ARM cells, preserving the
current runner matrix); ``matrix-exclusions`` for Python-version
combinations is unchanged.

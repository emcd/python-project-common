Generated projects now ship a pre-push guard that refuses to push
``fixup!``, ``squash!``, or ``amend!`` commits to ``master`` or
``release-*`` branches, scoped to the pushed range.

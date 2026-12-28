## 1. Caller

- [x] 1.1 Render `final-gate` unconditionally in the template tester workflow Jinja; render the `needs` list from the same flag (`[test, report]`, plus `custom` when the flag is on)
- [x] 1.2 Mirror the identical change into this repository's rendered `.github/workflows/tester.yaml` and verify the template/rendered pair stays in sync

## 2. Verification

- [x] 2.1 Render flag-off fixtures: assert `final-gate` is present and reports failure for failed, cancelled, and unexpectedly skipped test or report prerequisites
- [x] 2.2 Render flag-on fixtures: assert existing gates-contract behavior is unchanged (custom required alongside template gates)
- [x] 2.3 Verify a flag flip changes only the `needs` list, never the job's presence
- [x] 2.4 Run the repo linters and rendered-consumer checks over the edited workflow

## 3. Contract Notes

- [x] 3.1 Record the activation/rollback sequencing for requiring `final-gate` in branch protection as operator-owned alongside rollout (add only after a green run with existing protections retained; explicitly retire the requirement before reverting to a render without the aggregate); revise the existing runbook flag-on-only wording in place (approved wording: flag-off gains the aggregate, custom lane stays gated)
- [x] 3.2 Add the flag-off aggregate to the release-validation checklist for the dogfood release carrying this change (moved to todos/handbook/49 on 2026-12-28; record-keeping, not implementation)

---
name: implement-code-change
description: Use when implementing, fixing, or refactoring code, including when a discussion, investigation, or PR review turns into edits. Resume unfinished commits, RoboRev reviews, and draft PR delivery after interruptions.
---

# Implement code changes

Scale effort to scope and risk. Feedback can arrive in any phase.

Determine ownership from the current assignment. A standalone implementation thread owns delivery,
including when it started as read-only exploration. Delegated workers stay within their assignment
and return a focused handoff. Unless reassigned, the parent owns integration, commit curation,
full verification, reviews, PRs and authorized finalization. A worker's no-commit instruction
applies only to that worker.

**Before handing back as delivery owner**, check the actual diff, commits, RoboRev jobs and PR.
Continue through step 5 while required work remains. Report the commit IDs, verification, review
outcomes and PR link, identifying any explicit exclusions or concrete blockers. Answer side
questions without dropping the implementation task.

1. **Align.** Inspect code, repository guidance, and task artifacts before asking questions. Resolve
   consequential ambiguity until outcome and workplan are clear. Necessary coordinated API/consumer
   changes are in scope; discuss large expansions. Keep acceptance criteria, scope, base/head,
   verification, and outstanding obligations in existing task state. After restoration, re-read this
   skill and task artifacts. Reconcile outstanding work against Git, RoboRev and the remote PR
   before resuming.
2. **Implement and commit.** Route design to [codebase-design](../codebase-design/SKILL.md),
   existing-code changes to the [refactor policy](references/refactor-policy.md), behavior to
   [TDD](../tdd/SKILL.md), and mechanical work to
   [structural-code-change](../structural-code-change/SKILL.md); split mixed work accordingly. Read
   [commit](references/commits.md)/[review](references/roborev.md) mechanics before starting.
   Use [documentation](../documentation/SKILL.md) to decide what to document and where.
   After focused checks pass for a coherent unit, commit it and confirm its RoboRev job before
   moving to the next unit. Keep inseparable changes together.

   With a remote, push after the first commit and open a draft PR or update the existing PR.
   Keep it current and link it from every changelog entry for this work. If publication requires
   permission, ask promptly and continue local commits, checks and reviews. Respect explicit
   limits such as a request for an uncommitted patch.
3. **Verify proportionately.** Follow repository requirements. Run relevant static checks and tests
   for changed paths and consumers; run long tests when affected, broader verification at readiness,
   final CI at finalization. Reuse passing evidence until inputs change; messages and commit hashes
   alone do not invalidate it. Automate repetitive edits after verifying one transformation.
4. **Review commits.** Use asynchronous RoboRev throughout; check at natural pauses and resolve
   relevant jobs before readiness.
5. **Ready for user review.** Check acceptance and changelog PR links, curate reviewable commits,
   verify, and request full-range review. Resolve concerns, update the PR, and report evidence and
   limits. This is not merge authorization.
6. **Integrate feedback.** User-requested corrections always stay separate follow-up commits,
   including before readiness. Preserve full-range-review corrections too. Parent rebases remain
   allowed; preserve units and revalidate changed resolutions. For GitHub comments and reviews, use
   [handling-pr-reviews](../handling-pr-reviews/SKILL.md).
7. **Finalize on user instruction.** Follow [finalization](references/finalization.md): delegate
   cleanup within this PR and assigned responsibilities, remove disposable artifacts, request final
   range review, finalize the PR description, run final CI, merge. Use judgment on renewed approval
   for material changes.

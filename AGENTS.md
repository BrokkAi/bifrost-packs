# Working in this repository

- This repository is public. Review source licensing and Bifrost open-core
  classification before importing content from private repositories.
- Inspect the branch, worktree, dirty state, remotes, and relevant guidance
  before editing. Preserve unrelated changes.
- Keep stable policy and semantic-pack identities when migrating files.
- Preserve language and dependency scope, positive and realistic near-miss
  fixtures, and exact engine and semantic-model validation provenance.
- Keep incomplete and unsupported outcomes explicit. An empty result under
  incomplete coverage is not evidence of a clean program.
- Packaging and scanner enablement are separate from storing content here.
- Every first-party pack must have `safety.review_required: false`: review-required
  packs remain dormant until users enable them in `.bifrost/packs.json`, leaving
  default language support without their models. The native release input check
  enforces this rule for packs that reach users. One temporary exception is
  `bifrost.rust-stdlib`: bifrost-dev #10045 (an active std pack's partial
  callable family weakens authored locators) and bifrost-packs #325 (remodel
  std.env.var/args sources as module functions) must both land before enabling
  it stops losing findings. Remove that exception then. The authored companion
  `bifrost.rust-std-deref-summaries` is also intentionally review-required: its
  two exact Identity contracts form a reviewed trust boundary and the product
  recipe must explicitly enable it wherever it enables the matching stdlib.
  Missing companions must fail closed. Source-only and staged
  packs still need an owner decision before their review-required flags change.
- Author public semantic packs and generation specifications here. The engine
  copy supplies existing embedded sources and focused fixtures; it is not a
  second public authoring destination. Reconcile reviewed baseline changes with
  exact source revisions and hashes. Corpus-only models remain engine assurance
  assets even when their paths were historically public.
- A new authored model does not enter a native release automatically. The
  release recipe selects its explicit inputs. Check their actual schema against
  the pinned producer and consumer before adding them to that recipe.
- Apply the [release versioning guidance](docs/release-versioning.md) when
  selecting independent stream versions; evaluate all included changes before
  tagging.
- Give every issue exactly one priority label when you open it, and never
  open one without it: `P0` (a shipped rule lost findings or reports a false
  clean, or a release is blocked), `P1` (high-value rules: injection,
  deserialization, XXE, traversal, SSRF, auth and TLS-verification bypasses in
  widely used stacks, and the model or engine work that unblocks them), `P2`
  (denial of service, XSS, crypto, disclosure, model coverage, research) or
  `P3` (code smell, style, micro-performance, exotic platform corners). Rank by
  value to users, not by ease; a blocked P1 stays P1. Prefer P1 leads over
  low-value ones when choosing what to work on next.

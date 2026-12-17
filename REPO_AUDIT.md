# Repository Health Audit — `mayankjain1815-commits`

_Generated 2026-10-19. Read-only audit; no repos were modified._

Scope: 21 repositories under the account. Question asked: *why are they "not functioning properly"?*
Finding: **almost none of the code is broken.** Nearly every failing check is automation that
needs **secrets / infrastructure the copies don't have** — not bugs in the projects themselves.
The one exception is `OmniRoute`, which has genuine quality-gate and dependency failures.

## Summary

| Status | Count | Repos |
|---|---|---|
| 🟢 CI green | 4 | `ai-ml-portfolio`, `Next-Role`, `Feature-Engine`, `Agent-Wallet-SDK` |
| 🔴 CI failing | 4 | `OmniRoute`, `CITADEL`, `n8n`, `Agent-Memory-Guard` |
| ⚪ No CI at all | 12 | `TrustBoost-PII-Sanitizer`, `ShoppingGPT`, `Movie-Recommendation-System`, `Marketinsight`, `Doclify`, `AI-Trading-Bot`, `AI-Slop-Detector`, `sih-main`, `MirrorGPT`, `strix`, `Synapse`, `mayankjain1815-commits` |
| ❓ Not under your account | 3 | `GSTACK` (404s under your account), `main-repo` + `my-main-repo` (clones of **CrewAI**) |

Most repos are **copies of upstream open-source projects** re-uploaded under your account
(CITADEL ← SethGammon, n8n ← n8n/n8n, strix, Doclify, Synapse, MirrorGPT, AI-Slop-Detector,
Agent-Memory-Guard, OmniRoute). Only `ai-ml-portfolio` is wholly your own original work.

---

## 🔴 Failing CI — root cause per workflow

### `OmniRoute` — the only repo with **real** failures (and your most active one)

| Workflow | Failing step | Root cause | Type |
|---|---|---|---|
| **CI** (main **and** every dependabot PR) | Vulnerability ratchet (osv-scanner) · `npm run audit:deps` · Boot-smoke packed tarball | Dependency tree reports **50 vulns (13 moderate, 33 high, 4 critical)** incl. `@grpc/grpc-js`, `axios` (HTTP/2 DoS), `braces`, `simple-git`. The audit gate is *blocking*. | **real — deps** |
| **Nightly Node Compat** | Run unit test shard (Node 24 & 26) | Real test `AssertionError`s: guard tests, "fabricated-docs drift found", "fragment-list heuristic has no gpt-5.x entry". | **real — tests** |
| **Release-Green (continuous)** | Release-green validation (full) | (1) tautological test `expect(true).toBe(true)` in `open-sse/services/__tests__/tierResolver.test.ts` (weakened-assert gate); (2) stale-version doc ref `1.2.3` (fabricated-docs strict); (3) job killed at ~25 min, `exit 143` (timeout/cancel during the ~100 min full validation). | **real — gates** |
| **Nightly LLM Security** | promptfoo guard-validation | promptfoo eval: **2 errors (100%)** — provider rate-limit/connectivity; needs model access. | infra/secret |
| **Dependabot Updates** | Run Dependabot | GitHub's dynamic dependabot job. | infra |

**Fixable in-repo:** run `npm audit fix` + bump `@grpc/grpc-js`/`axios`; fix the tautological test;
fix the stale `1.2.3` doc reference; give the LLM-security job a model key (or make it non-blocking).

### `CITADEL` — copy of `SethGammon/CITADEL`

| Workflow | Failing step | Root cause | Type |
|---|---|---|---|
| HOL Plugin Scanner | HOL Plugin Scanner | Fails **only on dependabot PRs** — dependabot-triggered runs receive *no repo secrets* and a read-only token, so the scanner's `token` input is empty. Note: the **Tests** workflow itself is green. | infra / upstream-specific |

**Fix:** skip the scanner on dependabot (`if: github.actor != 'dependabot[bot]'`) or remove that
workflow from your copy.

### `n8n` — 548 MB copy of `n8n/n8n`

4 nightly workflows fail; **all** require n8n's own infrastructure, which a personal copy cannot have:

- `Mutation Health (nightly)` — `Build matrix`
- `Test: Benchmark Nightly` / `Benchmark Destroy Env` — `Azure login`
- `Test: E2E Coverage Nightly` — `Run tests` (E2E services / Postgres / shards)

**Fix:** these can never pass here — disable the schedules in your copy, or ignore them.

### `Agent-Memory-Guard` — 3 scheduled failures from **missing secrets**

| Workflow | Failing step | Exact error |
|---|---|---|
| GitHub Clone Count Update Everyday | `gh login` | `echo "" \| gh auth login --with-token` → empty token → falls back to browser auth → `context deadline exceeded` |
| Track Referrers & Analytics | `Collect GitHub Traffic Referrers` | `GH_TOKEN:` empty → `gh: To use GitHub CLI ... set the GH_TOKEN environment variable` (exit 4) |
| Update Download Stats Daily | `actions/checkout` | `##[error]Input required and not supplied: token` |
| (OpenSSF Scorecard) | Pull gcr.io image / Run analysis | gcr/analysis infra |

**Fix:** these need a **PAT** (traffic/clone APIs require push/admin scope that the default
`GITHUB_TOKEN` lacks). Either add a `GH_PAT`/`ACCESS_TOKEN` secret, or disable the schedules.

---

## ⚪ No-CI repos

Nothing is red, but nothing is verified either.

- **Have tests but no CI** — *not actually a quick win* (see blockers below): `ShoppingGPT`
  (4 test files), `sih-main` (41 tests), `strix` (63 tests).

  **Why CI was not added blindly (would create red X's, not green ones):**
  - `sih-main` — its own `requirements.txt` says **Python 3.13 is unsupported** (numpy 1.26 has no
    3.13 wheel) and it pins heavy ML deps (`fastapi`, `xgboost`, `shap`, `scipy`, `sqlalchemy`).
    It is also a **fork**: GitHub reports `total_count: 0` registered workflows even though
    `.github/workflows/setup.yml` (which runs pytest) is on `main` — forks need workflows enabled
    before they run. Enabling would run a full Windows+Linux × 3.11/3.12 training matrix.
  - `ShoppingGPT` — pins old heavy deps (`chainlit 1.1.306`, `anthropic 0.25.7`); has only a
    deploy workflow. Unlikely to install cleanly on the current Python.
  - `strix` — needs `uv` + Python ≥3.12 + heavy deps (`openai-agents`, `litellm`); some tests touch
    auth/cost paths. Has only a build/release workflow.
- **No tests**: `TrustBoost-PII-Sanitizer`, `Movie-Recommendation-System`, `Marketinsight`,
  `Doclify`, `AI-Trading-Bot`, `AI-Slop-Detector`, `MirrorGPT`, `Synapse`.

## ❓ Anomalies

- `GSTACK` — local clone whose remote is named `GSTACK`, but the repo **404s** under your account
  (private or different owner). Not pushable as-is.
- `main-repo`, `my-main-repo` — local clones of **CrewAI** (not your repos).
- Duplicated working copies on disk: `~/sih/OmniRoute` vs `~/OmniRoute-fix`; `~/sih-main` vs
  `~/Documents/sih-main`; `~/sih/CITADEL` vs `~/CITADEL`. Risk of editing/pushing the wrong one.

---

## Actions taken (2026-10-19) — "silence the un-passable schedules"

### Disabled at the repo level — `gh workflow disable` (reversible: `gh workflow enable`)

This is a repository setting, **not a file edit**, so it creates no divergence from the upstream
project and is undone with a single command.

| Repo | Workflow disabled | Why it can never pass here |
|---|---|---|
| `n8n` | Mutation Health (nightly) | upstream infra / self-hosted runners |
| `n8n` | Test: Benchmark Destroy Env | `Azure login` (no cloud creds) |
| `n8n` | Test: Benchmark Nightly | `Azure login` (no cloud creds) |
| `n8n` | Test: E2E Coverage Nightly | E2E services / Postgres shards |
| `n8n` | Docker Build Smoke Test | needs `blacksmith-4vcpu-ubuntu-2204` runner |
| `n8n` | Test: E2E Infrastructure | needs `blacksmith-2vcpu-ubuntu-2204` runner |
| `n8n` | Build and Push Docker Image | push/PR workflow needs `DOCKERHUB_USERNAME` + `DOCKERHUB_TOKEN` secrets (`##[error]Username and password required`) |
| `Agent-Memory-Guard` | GitHub Clone Count Update Everyday | needs a PAT (`gh auth` got an empty token) |
| `Agent-Memory-Guard` | Track Referrers & Analytics | needs a PAT (`GH_TOKEN` empty) |
| `Agent-Memory-Guard` | Update Download Stats Daily | needs a PAT (`token` input empty) |

### Committed & pushed

| Repo | Change | Commit |
|---|---|---|
| `CITADEL` | `.github/workflows/hol-plugin-scanner.yml`: added `if: github.actor != 'dependabot[bot]'` so the scanner is skipped on Dependabot PRs (which never receive repo secrets / get a read-only token). | `49119fa` |
| `n8n` | Removed the daily `schedule:` trigger from `docker-build-push.yml` and `test-e2e-performance-reusable.yml` (kept `workflow_call` so `release-publish.yml` / `build-v3-nightly.yml` / `ci-pull-requests.yml` still work). These scheduled runs used Blacksmith runners that don't exist here. | `b8640c7` |

### Also cleaned up

- **Cancelled 4 n8n runs stuck in `QUEUED`** forever (Docker Build Smoke Test, Docker: Build and Push,
  Test: E2E Infrastructure, Test: E2E Performance) — Blacksmith runners never become available.
- Verified **no queued runs remain** in any repo.

### Left alone (deliberately)

- **OmniRoute**'s real dependency/quality-gate failures — not selected in this pass.
- **Agent-Memory-Guard → OpenSSF Scorecard** — now **passing** (success Oct 5 & Oct 12; the earlier
  failures were only on Sep 29), so no action needed.
- **n8n** Docker / E2E jobs that show *cancelled* (stuck queued on missing self-hosted runners).
  **Now handled** (see above): 2 disabled, 2 schedules removed, stuck runs cancelled.

---

## Recommended fix plan (in priority order)

1. **OmniRoute (real work):** dependency audit fixes + repair the 3 quality gates. Highest effort,
   highest value — it's your flagship repo.
2. **Silence the un-passable inherited schedules:** `n8n` (4), `Agent-Memory-Guard` (3), and the
   `CITADEL` scanner. These exist only in the upstream projects and can't run in a personal copy.
3. **Add CI to the 3 test-bearing repos** (`ShoppingGPT`, `sih-main`, `strix`) so they show a green
   badge like the portfolio. **Blocked on environment work** (see the No-CI section): each needs a
   matching Python version (3.11/3.12, not 3.13) and heavy dependency installs first; `sih-main`
   additionally needs its fork workflows enabled.

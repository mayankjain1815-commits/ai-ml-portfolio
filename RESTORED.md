# Restored AI/ML portfolio

This repository restores Mayank Jain's original **AI/ML portfolio** (the Solar Atlas
landing page, projects `01`–`09`, Flask Word Atlas backend, docs and CI) and keeps
**every commit from both past repositories** in one continuous history.

## What was combined

| Source | What it contributed |
|---|---|
| `mayankjain1815-commits/ai-ml-portfolio` | Original portfolio, Solar Atlas frontend, projects, backend, docs, report/PPT commits |
| `mayankjain1815-commits/mayank-portfolio-3d-atrium` | 3D Atrium frontend, `repo_details.json`, local API, grouped repo viewer, config and sync scripts |

The two histories shared a common base (`04e0cf9`) and were merged without conflicts.
The original `index.html`, `assets/portfolio-hero.gif` and `assets/portfolio-systems.gif`
were restored from `ai-ml-portfolio` so this repo's front door is the original portfolio.
Files added by later work were kept, so nothing from the past was discarded.

## Verify nothing is missing

After cloning, every commit from both source repos is an ancestor of `HEAD`:

```bash
git fetch https://github.com/mayankjain1815-commits/ai-ml-portfolio.git main
git fetch https://github.com/mayankjain1815-commits/mayank-portfolio-3d-atrium.git main
git rev-list FETCH_HEAD..HEAD   # from each fetch — should print nothing
```

## Related

- Live 3D Atrium portfolio: https://mayankjain1815-commits.github.io/
- All repos with full frontend/backend/architecture: https://mayankjain1815-commits.github.io/repo_viewer.html
- 3D Atrium source repo: https://github.com/mayankjain1815-commits/mayank-portfolio-3d-atrium

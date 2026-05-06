# GitHub Upload Guide

Recommended repository name:

```text
soc-ticketing-tool
```

GitHub repository names should use hyphens instead of spaces.

## Option A: GitHub Web Upload

Use this if `git` and `gh` are not installed locally.

1. Go to GitHub and create a new repository named `soc-ticketing-tool`.
2. Keep it empty. Do not add a README, license, or `.gitignore` on GitHub.
3. Upload the source files from this project folder.
4. Do not upload:
   - `soc_incidents.db`
   - `exports/` contents except `.gitkeep`
   - Excel tracker files
   - `__pycache__/`
5. Commit directly to `main`.

The current Codex environment does not expose a GitHub repository creation tool and does not have `git` or `gh` installed. After the empty repo exists, the source can be pushed with Git/GitHub CLI or uploaded from the prepared ZIP.

## Option B: Git CLI

Install Git, then run from the project directory:

```powershell
git init
git branch -M main
git add .
git commit -m "Initial SOC ticketing tool"
git remote add origin https://github.com/0xsidpandya/soc-ticketing-tool.git
git push -u origin main
```

## Option C: GitHub CLI

Install GitHub CLI, then run:

```powershell
gh auth login
gh repo create 0xsidpandya/soc-ticketing-tool --private --source . --remote origin --push
```

Use `--public` instead of `--private` only after removing all sensitive data.

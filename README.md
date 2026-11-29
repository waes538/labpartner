# Lab Study Coach

A study guide and launch environment for learning AWS CloudFormation. The full guide is in [`study-guide.md`](study-guide.md), and `index.html` renders it as a GitHub Pages site with Mermaid diagrams.

## Run from GitHub Actions

1. Add the repository secrets `CREWAI_URL`, `CREWAI_TOKEN`, and `CANVAS_ACCESS_TOKEN` under **Settings → Secrets and variables → Actions**.
2. Open the **Actions** tab and choose **Run Lab Study Coach** (or open the workflow directly).
3. Select **Run workflow**, enter `lab_instructions`, and start the run. The workflow launches a study session and polls until it completes.

## Run from a Codespace

Create or open a Codespace for this repository. Add `CREWAI_URL`, `CREWAI_TOKEN`, and `CANVAS_ACCESS_TOKEN` as Codespaces secrets in your GitHub settings. Provide `LAB_INSTRUCTIONS` in the Codespace terminal environment, then run:

```bash
export LAB_INSTRUCTIONS='Paste the lab instructions or context for this session'
python scripts/run_coach.py
```

The script uses the API URL and credentials from environment variables. Never put secret values in source files or commit them. The study guide is educational content; its AWS CLI examples are not run by the launcher.

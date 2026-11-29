# Lab Study Coach

A static GitHub Pages viewer for the CloudFormation lab study guide, plus a manually triggered GitHub Actions workflow and a Python runner for launching a Lab Study Coach session. The static page only renders the checked-in guide; it does not contain credentials or contact CrewAI directly.

## Run from GitHub Actions

1. Add the repository Actions secrets `CREWAI_URL`, `CREWAI_TOKEN`, and `CANVAS_ACCESS_TOKEN` under **Settings → Secrets and variables → Actions**.
2. Open the **Actions** tab and choose **Run Lab Study Coach** (or visit [Run workflow](https://github.com/waes538/labpartner/actions/workflows/run-coach.yml)).
3. Select **Run workflow**, enter the lab instructions, and start the run. The job sends the instructions and Canvas access token to the configured service and polls for completion.

## Run from a Codespace

1. Add the same names as Codespaces secrets in your GitHub account’s **Settings → Codespaces → Secrets**: `CREWAI_URL`, `CREWAI_TOKEN`, and `CANVAS_ACCESS_TOKEN`. Grant the `labpartner` repository access.
2. Open a Codespace for this repository. The dev container installs `requests`.
3. Set `LAB_INSTRUCTIONS` in the Codespace terminal to the lab instructions, then run:

   ```bash
   export LAB_INSTRUCTIONS='Paste the lab instructions here'
   python scripts/run_coach.py
   ```

The runner reads `CREWAI_URL`, `CREWAI_TOKEN`, `LAB_INSTRUCTIONS`, and `CANVAS_ACCESS_TOKEN` from the environment. Never commit credentials or Canvas tokens.

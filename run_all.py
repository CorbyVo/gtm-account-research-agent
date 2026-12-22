"""Run the whole pipeline: research -> score -> digest -> HubSpot sync."""
import logging
import os
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler(PROJECT_DIR / "run.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)


def run_step(script):
    """Run one script. Return True if it finished without crashing."""
    logging.info("START %s", script)
    try:
        result = subprocess.run(
                [sys.executable, "-m", script],
                cwd=PROJECT_DIR,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                timeout= 1800,
        )
    except subprocess.TimeoutExpired:  
        logging.error("FAILED %s: stopped after 30 minutes", script)
        return False
   
    if result.stdout:
        logging.info("Output of %s:\n%s", script, result.stdout.strip())
    if result.stderr:  # log stderr even if the script succeeds
        logging.warning("Stderr of %s:\n%s", script, result.stderr.strip())
    if result.returncode != 0:
        logging.error("FAILED %s (exit code %s)", script, result.returncode)
        return False
    
    logging.info("OK %s", script)
    return True


def main():
    failed = []

    # If research fails, we can still score the records we already have.
    if not run_step("gtm_agent.main"):
        failed.append("gtm_agent.main")

    # Digest and sync need fresh scores, so they only run if scoring works.
    if run_step("gtm_agent.score"):
        for script in ["gtm_agent.digest", "gtm_agent.hubspot_sync"]:
            if not run_step(script):
                failed.append(script)
    else:
        failed.append("gtm_agent.score")
        logging.error("Skipping digest and HubSpot sync (scores are outdated)")

    if failed:
        logging.error("Run finished with failures: %s", ", ".join(failed))
        sys.exit(1)
    logging.info("Run finished successfully")


if __name__ == "__main__":
    main()
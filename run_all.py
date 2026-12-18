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
    result = subprocess.run(
        [sys.executable, script],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )
    if result.stdout:
        logging.info("Output of %s:\n%s", script, result.stdout.strip())
    if result.returncode != 0:
        logging.error("FAILED %s:\n%s", script, result.stderr.strip())
        return False
    logging.info("OK %s", script)
    return True


def main():
    failed = []

    # If research fails, we can still score the records we already have.
    if not run_step("main.py"):
        failed.append("main.py")

    # Digest and sync need fresh scores, so they only run if scoring works.
    if run_step("score.py"):
        for script in ["digest.py", "hubspot_sync.py"]:
            if not run_step(script):
                failed.append(script)
    else:
        failed.append("score.py")
        logging.error("Skipping digest and HubSpot sync (scores are outdated)")

    if failed:
        logging.error("Run finished with failures: %s", ", ".join(failed))
        sys.exit(1)
    logging.info("Run finished successfully")


if __name__ == "__main__":
    main()
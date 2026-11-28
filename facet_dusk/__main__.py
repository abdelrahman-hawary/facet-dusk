"""Run the workstation manager with python -m facet_dusk."""

import subprocess
import sys

from facet_dusk.cli import main

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(f"facet-dusk: {error}")

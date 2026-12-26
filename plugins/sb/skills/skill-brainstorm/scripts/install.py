#!/usr/bin/env python3
"""Install the pinned dependencies that the health check reports as MISSING.

Run it only after the user agreed. It is safe to run again, and never uses sudo.
"""
import shutil
import subprocess
import sys

from health_check import check_dependency, load_settings


def main() -> int:
    missing = [item for item in load_settings()["dependencies"]
               if "install" in item and check_dependency(item)[0] == "MISSING"]
    if not missing:
        print("Nothing to install.")
        return 0
    for item in missing:
        program = shutil.which(item["install"][0])
        if program is None:
            print(f"Error: {item['install'][0]} not found, so {item['name']} cannot be installed.", file=sys.stderr)
            return 1
        if subprocess.run([program] + item["install"][1:]).returncode != 0:
            print(f"Error: the installation of {item['name']} failed.", file=sys.stderr)
            return 1
        print(f"Installed: {item['name']} {item['version']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

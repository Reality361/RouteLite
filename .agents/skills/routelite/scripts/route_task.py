"""Run the RouteLite CLI from the source checkout or an installed package."""
from pathlib import Path
import sys


def run() -> int:
    script = Path(__file__).resolve()
    if len(script.parents) > 4:
        checkout = script.parents[4]
        if (checkout / "pyproject.toml").is_file() and (checkout / "routelite" / "__main__.py").is_file():
            sys.path.insert(0, str(checkout))
    try:
        from routelite.__main__ import main
    except ModuleNotFoundError as exc:
        if exc.name != "routelite":
            raise
        print("RouteLite is unavailable. Open the full checkout or install it with python -m pip install <checkout>.",
              file=sys.stderr)
        return 1
    return main()


if __name__ == "__main__":
    raise SystemExit(run())

"""Prepare local configuration without replacing existing settings."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    for directory in (ROOT, ROOT / "frontend"):
        destination = directory / ".env"
        try:
            with destination.open("xb") as output:
                output.write((directory / ".env.example").read_bytes())
        except FileExistsError:
            print(f"Keeping {destination.relative_to(ROOT)}")
        else:
            print(f"Created {destination.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

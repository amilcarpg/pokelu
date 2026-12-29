"""Copy the original temporary artwork without replacing existing files."""
from pathlib import Path

ART = Path(__file__).resolve().parents[2] / "frontend/src/assets/pokemon"
TEMPLATE = Path(__file__).with_name("square.webp")


def create(target: Path) -> int:
    target.mkdir(parents=True, exist_ok=True)
    data = TEMPLATE.read_bytes()
    count = 0
    for number in range(1, 152):
        try:
            with (target / f"{number:03}.webp").open("xb") as output:
                output.write(data)
        except FileExistsError:
            continue
        count += 1
    return count


if __name__ == "__main__":
    print(f"{create(ART)} archivos nuevos")

from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
from nucleo import main
if __name__ == "__main__":
    raise SystemExit(main("recalcular"))

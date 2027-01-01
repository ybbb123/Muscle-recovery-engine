"""Where things are. Run every script from one scratch folder."""
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = str(HERE.parents[2]) + "/"
TENSET = os.environ.get("TENSET", "tenset")  # a checkout at 1b6b6b0
FIGURE = os.environ.get("FIGURE", ".") + "/"  # where figure.py wrote fig.npz

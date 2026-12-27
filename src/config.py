"""Central paths and reproducibility settings for the project.

Team-written configuration: project paths and the seed utility.
"""

import random
from pathlib import Path

import numpy as np


SEED = 42
MAX_PASSAGE_WORDS = 150
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
FIGURES_DIR = PROJECT_ROOT / "figures"

HISTORICAL_FIGURE = "Marcus Aurelius"
LONG_PATH = RAW_DATA_DIR / "long_meditations.txt"
BRITANNICA_PATH = RAW_DATA_DIR / "britannica_1911.txt"
WIKIPEDIA_PATH = RAW_DATA_DIR / "wikipedia_marcus_aurelius.txt"
PASSAGES_PATH = PROCESSED_DATA_DIR / "passages.csv"
QUESTIONS_PATH = DATA_DIR / "questions" / "questions.csv"
BASELINE_RESULTS_PATH = FIGURES_DIR / "baseline_results.csv"


def set_seed(seed: int = SEED) -> None:
    """Set Python and NumPy random seeds.

    Team-written utility. Scikit-learn receives this seed explicitly in
    deterministic operations that support a random_state parameter.
    """

    random.seed(seed)
    np.random.seed(seed)

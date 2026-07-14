import logging
from datetime import datetime
from pathlib import Path


def setup_logger(log_folder="logs", log_level="INFO"):
    project_root = Path(__file__).resolve().parents[1]
    log_path = project_root / log_folder
    log_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    log_file = log_path / f"claim_run_{timestamp}.log"

    logger = logging.getLogger("darren_lazy_machine")
    logger.setLevel(
        getattr(logging, str(log_level).upper(), logging.INFO)
    )

    logger.handlers.clear()

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    file_handler = logging.FileHandler(
        log_file,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger.info("Logging started")
    logger.info("Log file: %s", log_file)

    return logger
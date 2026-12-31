from pathlib import Path

from app.retrieval import build_vector_store


BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "data" / "tickets.json"
VECTOR_STORE_PATH = BASE_DIR / "storage" / "chroma"


def main() -> None:
    """Build the persistent Chroma index."""

    if not DATASET_PATH.is_file():
        raise FileNotFoundError(
            f"Knowledge-base dataset not found: {DATASET_PATH}"
        )

    if VECTOR_STORE_PATH.exists():
        raise FileExistsError(
            f"Vector store already exists: {VECTOR_STORE_PATH}. "
            "Refusing to overwrite it."
        )

    VECTOR_STORE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("Loading synthetic support documents...")
    print("Initialising local embedding model...")
    print("The first run may download the model.")

    build_vector_store(
        dataset_path=DATASET_PATH,
        persist_directory=VECTOR_STORE_PATH,
    )

    print("Chroma vector store created successfully.")
    print(f"Storage location: {VECTOR_STORE_PATH}")


if __name__ == "__main__":
    main()

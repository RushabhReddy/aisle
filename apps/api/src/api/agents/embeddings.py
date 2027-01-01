from functools import lru_cache

from fastembed import TextEmbedding
from langsmith import traceable


# Runs locally on CPU: no API key, cost or rate limit.
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
EMBEDDING_SIZE = 384
VECTOR_NAME = "bge-small-en-v1.5"

ITEMS_COLLECTION = "Amazon-items-collection-01-hybrid-search"
REVIEWS_COLLECTION = "Amazon-reviews-collection-01"


@lru_cache(maxsize=1)
def embedding_model():
    return TextEmbedding(EMBEDDING_MODEL)


@traceable(
    name="embed_query",
    run_type="embedding",
    metadata={"ls_provider": "fastembed", "ls_model_name": EMBEDDING_MODEL}
)
def get_embedding(text):
    return next(iter(embedding_model().query_embed(text))).tolist()

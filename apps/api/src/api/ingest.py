"""Load a sample of real Amazon products and reviews into Qdrant.

Streams the public Amazon Reviews 2023 files and stops early, so the full
downloads (about 8 GB) aren't needed. Running it again replaces the data.

    docker compose run --rm api python -m api.ingest
"""

import argparse
import gzip
import json
import time
import urllib.request

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, Document, Modifier, PayloadSchemaType, PointStruct, SparseVectorParams, VectorParams

from api.agents.embeddings import EMBEDDING_SIZE, ITEMS_COLLECTION, REVIEWS_COLLECTION, VECTOR_NAME, embedding_model
from api.core.config import config


BASE_URL = "https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw"

# Short texts keep agent prompts inside the free tier's tokens-per-minute limit.
MAX_ITEM_CHARS = 800
MAX_REVIEW_CHARS = 500
MAX_REVIEWS_PER_ITEM = 10


def stream_rows(path):
    with urllib.request.urlopen(f"{BASE_URL}/{path}", timeout=60) as response:
        for line in gzip.GzipFile(fileobj=response):
            yield json.loads(line)


def parse_price(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def collect_items(limit, min_ratings):
    items = {}
    for row in stream_rows("meta_categories/meta_Electronics.jsonl.gz"):
        price = parse_price(row.get("price"))
        image = next((i["large"] for i in row.get("images") or [] if i.get("large")), None)
        if (row.get("rating_number") or 0) < min_ratings or price is None or not image or not row.get("features"):
            continue

        items[row["parent_asin"]] = {
            "parent_asin": row["parent_asin"],
            "description": f"{row['title']} {' '.join(row['features'])}"[:MAX_ITEM_CHARS],
            "image": image,
            "price": price,
            "average_rating": row["average_rating"],
            "rating_number": row["rating_number"]
        }
        if len(items) >= limit:
            break
    return list(items.values())


def collect_reviews(item_ids, limit, max_seconds):
    reviews = []
    counts = dict.fromkeys(item_ids, 0)
    deadline = time.monotonic() + max_seconds
    for row in stream_rows("review_categories/Electronics.jsonl.gz"):
        if len(reviews) >= limit or time.monotonic() > deadline:
            break
        asin = row["parent_asin"]
        if asin not in counts or counts[asin] >= MAX_REVIEWS_PER_ITEM or not row["text"].strip():
            continue
        counts[asin] += 1
        reviews.append({
            "parent_asin": asin,
            "preprocessed_data": f"{row['title']} {row['text']}"[:MAX_REVIEW_CHARS],
            "rating": row["rating"]
        })
    return reviews


def load(client, collection, rows, text_key, hybrid):
    if client.collection_exists(collection):
        client.delete_collection(collection)
    client.create_collection(
        collection_name=collection,
        vectors_config={VECTOR_NAME: VectorParams(size=EMBEDDING_SIZE, distance=Distance.COSINE)},
        sparse_vectors_config={"bm25": SparseVectorParams(modifier=Modifier.IDF)} if hybrid else None
    )
    client.create_payload_index(collection, "parent_asin", PayloadSchemaType.KEYWORD)

    embeddings = embedding_model().embed([row[text_key] for row in rows], batch_size=32)
    points = []
    for i, (row, embedding) in enumerate(zip(rows, embeddings), start=1):
        vector = {VECTOR_NAME: embedding.tolist()}
        if hybrid:
            vector["bm25"] = Document(text=row[text_key], model="qdrant/bm25")
        points.append(PointStruct(id=i, vector=vector, payload=row))
    client.upload_points(collection, points, batch_size=64, wait=True)
    print(f"Loaded {client.count(collection).count} rows into {collection}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--items", type=int, default=500)
    parser.add_argument("--min-ratings", type=int, default=1000)
    parser.add_argument("--reviews", type=int, default=1500)
    parser.add_argument("--review-seconds", type=int, default=180, help="stop looking for reviews after this long")
    args = parser.parse_args()

    client = QdrantClient(url=config.QDRANT_URL, timeout=60)

    print("Streaming products...", flush=True)
    items = collect_items(args.items, args.min_ratings)
    load(client, ITEMS_COLLECTION, items, "description", hybrid=True)

    print("Streaming reviews...", flush=True)
    reviews = collect_reviews([item["parent_asin"] for item in items], args.reviews, args.review_seconds)
    load(client, REVIEWS_COLLECTION, reviews, "preprocessed_data", hybrid=False)


if __name__ == "__main__":
    main()

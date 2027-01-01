from qdrant_client import QdrantClient
from qdrant_client import models
from qdrant_client.models import Prefetch, Document, Filter, FieldCondition, MatchAny, FusionQuery
from langsmith import traceable
from langchain_core.tools import tool

from api.agents.embeddings import ITEMS_COLLECTION, REVIEWS_COLLECTION, VECTOR_NAME, get_embedding
from api.core.config import config


### Item Retrieval Tool

@traceable(
    name="retrieve_data",
    run_type="retriever"
)
def retrieve_data(query, k=5, max_price=None):

    qdrant_client = QdrantClient(
        url=config.QDRANT_URL
    )

    query_embedding = get_embedding(query)

    price_filter = Filter(must=[FieldCondition(key="price", range=models.Range(lte=max_price))]) if max_price else None

    results = qdrant_client.query_points(
        collection_name=ITEMS_COLLECTION,
        prefetch=[
            Prefetch(
                query=query_embedding,
                using=VECTOR_NAME,
                filter=price_filter,
                limit=20
            ),
            Prefetch(
                query=Document(
                    text=query,
                    model="qdrant/bm25"
                ),
                using="bm25",
                filter=price_filter,
                limit=20
            )
        ],
        query=models.RrfQuery(rrf=models.Rrf(weights=[1,1])),
        limit=k
    )

    retrieved_context_ids = []
    retieved_context = []
    similarity_scores = []
    retrieved_context_ratings = []
    retrieved_context_prices = []

    for result in results.points:
        retrieved_context_ids.append(result.payload["parent_asin"])
        retieved_context.append(result.payload["description"])
        similarity_scores.append(result.score)
        retrieved_context_ratings.append(result.payload["average_rating"])
        retrieved_context_prices.append(result.payload["price"])

    return {
        "retrieved_context_ids": retrieved_context_ids,
        "retrieved_context": retieved_context,
        "similarity_scores": similarity_scores,
        "retrieved_context_ratings": retrieved_context_ratings,
        "retrieved_context_prices": retrieved_context_prices
    }


@traceable(
    name="format_retrieved_context",
    run_type="prompt"
)
def process_context(context):

    formatted_context = ""

    for id, chunk, rating, price in zip(
        context["retrieved_context_ids"],
        context["retrieved_context"],
        context["retrieved_context_ratings"],
        context["retrieved_context_prices"]
    ):
        formatted_context += f"- ID: {id}, price: ${price:.2f}, rating: {rating}, description: {chunk}\n"

    return formatted_context


@tool
def get_formatted_item_context(query: str, top_k: int = 5, max_price: float | None = None) -> str:

    """Get the top k context, each representing an inventory item for a given query.
    
    Args:
        query: The query to get the top k context for
        top_k: The number of context chunks to retrieve, works best with 5 or more
        max_price: The customer's budget in US dollars, only if they gave one
    
    Returns:
        A string of the top k context chunks with IDs, prices and average ratings prepending each chunk, each representing an inventory item for a given query.
    """

    context = retrieve_data(query, top_k, max_price)
    formatted_context = process_context(context)

    return formatted_context


### Reviews Retrieval Tool

@traceable(
    name="retrieve_data",
    run_type="retriever"
)
def retrieve_prefiltered_reviews_data(query, item_list, k=5):

    query_embedding = get_embedding(query)

    qdrant_client = QdrantClient(url=config.QDRANT_URL)

    results = qdrant_client.query_points(
        collection_name=REVIEWS_COLLECTION,
        prefetch=[
            Prefetch(
                query=query_embedding,
                using=VECTOR_NAME,
                filter=Filter(
                    must=[
                        FieldCondition(
                            key="parent_asin",
                            match=MatchAny(
                                any=item_list
                            )
                        )
                    ]
                ),
                limit=20
            )
        ],
        query=FusionQuery(fusion="rrf"),
        limit=k
    )

    retrieved_context_ids = []
    retieved_context = []
    similarity_scores = []

    for result in results.points:
        retrieved_context_ids.append(result.payload["parent_asin"])
        retieved_context.append(result.payload["preprocessed_data"])
        similarity_scores.append(result.score)

    return {
        "retrieved_context_ids": retrieved_context_ids,
        "retrieved_context": retieved_context,
        "similarity_scores": similarity_scores
    }


@traceable(
    name="format_retrieved_context",
    run_type="prompt"
)
def process_reviews_context(context):

    formatted_context = ""

    for id, chunk in zip(context["retrieved_context_ids"], context["retrieved_context"]):
        formatted_context += f"- ID: {id}, description: {chunk}\n"

    return formatted_context


@tool
def get_formatted_reviews_context(query: str, item_list: list[str], top_k: int = 5) -> str:

    """Get the top k reviews matching a query for a list of prefiltered items.
    
    Args:
        query: The query to get the top k reviews for
        item_list: The list of item IDs to prefilter for before running the query
        top_k: The number of reviews to retrieve, this should be at least 20 if multipple items are prefiltered
    
    Returns:
        A string of the top k context chunks with IDs prepending each chunk, each representing a review for a given inventory item for a given query.
    """

    context = retrieve_prefiltered_reviews_data(query, item_list, top_k)
    formatted_context = process_reviews_context(context)

    return formatted_context
from pathlib import Path
from dotenv import dotenv_values
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure

# Load backend/.env
env = dotenv_values(Path(__file__).resolve().parents[1] / ".env")

weaviate_url = env["WEAVIATE_URL"]          # e.g. https://xyz.weaviate.network
weaviate_api_key = env["WEAVIATE_API_KEY"]  # your WCS API key

client = weaviate.connect_to_weaviate_cloud(
    cluster_url=weaviate_url,
    auth_credentials=Auth.api_key(weaviate_api_key),
)

questions = client.collections.create(
    name="Question",
    vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
    generative_config=Configure.Generative.cohere(),
)

client.close()
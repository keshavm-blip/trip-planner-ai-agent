import requests
import re
from typing import List
from bs4 import BeautifulSoup
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


HEADERS = {
    "User-Agent": "TripPlannerAI/1.0 (mirjapurkark07@gmail.com)"
}

WIKIVOYAGE_API = "https://en.wikivoyage.org/w/api.php"


class WikivoyageRAG:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.chunks = []
        self.vectors = None

    # ----------------------------------
    # 1️⃣ Fetch Article Content
    # ----------------------------------
    def fetch_article(self, city: str) -> str:
        params = {
            "action": "query",
            "prop": "extracts",
            "titles": city,
            "format": "json",
            "explaintext": False
        }

        response = requests.get(
            WIKIVOYAGE_API,
            params=params,
            headers=HEADERS,
            timeout=10
        )

        if response.status_code != 200:
            raise Exception(f"Wikivoyage API error: {response.status_code}")

        try:
            data = response.json()
        except Exception:
            raise Exception("Invalid JSON response from Wikivoyage API.")


        pages = data["query"]["pages"]
        page = next(iter(pages.values()))

        return page.get("extract", "")

    # ----------------------------------
    # 2️⃣ Clean HTML
    # ----------------------------------
    def clean_html(self, html_content: str) -> str:
        soup = BeautifulSoup(html_content, "html.parser")
        text = soup.get_text(separator="\n")

        # Remove excessive newlines
        text = re.sub(r"\n\s*\n", "\n", text)

        return text.strip()

    # ----------------------------------
    # 3️⃣ Chunk Text
    # ----------------------------------
    def chunk_text(self, text: str, chunk_size: int = 900) -> List[str]:
        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size
            chunks.append(text[start:end])
            start = end

        return chunks

    # ----------------------------------
    # 4️⃣ Build Embeddings
    # ----------------------------------
    def build_index(self, chunks: List[str]):
        self.chunks = chunks
        self.vectors = self.vectorizer.fit_transform(chunks)

    # ----------------------------------
    # 5️⃣ Retrieve Top Chunks
    # ----------------------------------
    def retrieve(self, query: str, top_k: int = 3) -> List[str]:
        if self.vectors is None:
            return []

        query_vec = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, self.vectors).flatten()

        top_indices = similarities.argsort()[-top_k:][::-1]

        return [self.chunks[i] for i in top_indices]

    # ----------------------------------
    # Main RAG Pipeline
    # ----------------------------------
    def get_relevant_context(self, city: str, query: str) -> List[str]:
        html = self.fetch_article(city)

        if not html:
            return []

        cleaned = self.clean_html(html)
        chunks = self.chunk_text(cleaned)

        self.build_index(chunks)

        return self.retrieve(query)

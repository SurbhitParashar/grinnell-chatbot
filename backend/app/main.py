from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.models.schemas import ChatRequest, ChatResponse, IngestRequest
from app.services.retriever import Retriever
from app.services.scraper import SiteScraper

app = FastAPI(title="College Grounded Chatbot", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

retriever = Retriever()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/ingest")
def ingest(payload: IngestRequest) -> dict:
    scraper = SiteScraper(allowed_domains=payload.allowed_domains)
    pages = scraper.scrape(seed_urls=payload.seed_urls, max_pages=payload.max_pages)
    indexed = retriever.build_index([{"url": p.url, "title": p.title, "text": p.text} for p in pages])
    return {"pages_scraped": len(pages), "chunks_indexed": indexed}


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    return ChatResponse(**retriever.compose_answer(payload.question))

"""
Knowledge base setup with Chroma vector database.
Embeds and queries soccer knowledge documents.
"""

import os
import sys
import logging
from typing import List, Dict
from pathlib import Path

# Add parent directory to path so imports work when run directly
sys.path.insert(0, str(Path(__file__).parent.parent))

import chromadb
from chromadb.config import Settings
from openai import OpenAI

from app.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class KnowledgeBase:
    """Soccer knowledge base using Chroma vector DB."""

    def __init__(self):
        """Initialize Chroma client and collection."""
        # Initialize Chroma client (persistent)
        # Ensure persist directory is in backend folder
        persist_dir = Path(__file__).parent.parent / "chroma_data"
        persist_dir.mkdir(parents=True, exist_ok=True)

        self.client = chromadb.Client(Settings(
            persist_directory=str(persist_dir),
            anonymized_telemetry=False
        ))

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="scout_ai_knowledge",
            metadata={"description": "Soccer scouting knowledge base"}
        )

        # Initialize OpenAI client for embeddings
        self.openai_client = OpenAI(api_key=settings.openai_api_key)

        logger.info(f"Knowledge base initialized. Documents in collection: {self.collection.count()}")

    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for text using OpenAI.

        Args:
            text: Text to embed

        Returns:
            Embedding vector
        """
        response = self.openai_client.embeddings.create(
            model="text-embedding-3-small",  # Cheaper, faster
            input=text
        )
        return response.data[0].embedding

    def load_documents(self, kb_path: str = "../knowledge_base") -> int:
        """
        Load all markdown documents from knowledge base directory.

        Args:
            kb_path: Path to knowledge base directory

        Returns:
            Number of documents loaded
        """
        kb_dir = Path(__file__).parent / kb_path

        if not kb_dir.exists():
            logger.error(f"Knowledge base directory not found: {kb_dir}")
            return 0

        documents = []
        metadatas = []
        ids = []

        doc_id = 0

        # Walk through all subdirectories
        for md_file in kb_dir.rglob("*.md"):
            try:
                with open(md_file, "r", encoding="utf-8") as f:
                    content = f.read()

                # Split into sections by ## headers
                sections = self._split_into_sections(content)

                for section_title, section_content in sections:
                    doc_id += 1

                    # Relative path from kb_dir
                    rel_path = md_file.relative_to(kb_dir)

                    # Determine category
                    category = rel_path.parts[0] if len(rel_path.parts) > 1 else "general"

                    documents.append(section_content)
                    metadatas.append({
                        "source_file": str(rel_path),
                        "section": section_title,
                        "category": category,
                        "full_path": str(md_file)
                    })
                    ids.append(f"doc_{doc_id}")

                logger.info(f"Loaded {len(sections)} sections from {md_file.name}")

            except Exception as e:
                logger.error(f"Error loading {md_file}: {e}")

        # Add to collection (Chroma handles embedding automatically if using default)
        # But we'll use OpenAI embeddings for better quality
        logger.info(f"Embedding {len(documents)} document sections...")

        # Batch embed (OpenAI allows up to 2048 texts per request)
        embeddings = []
        for doc in documents:
            # Truncate if too long (OpenAI limit is ~8191 tokens)
            truncated = doc[:6000]  # Rough token estimate
            embedding = self.embed_text(truncated)
            embeddings.append(embedding)

        # Add to Chroma
        self.collection.add(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )

        logger.info(f"Successfully loaded {len(documents)} sections into knowledge base")
        return len(documents)

    def _split_into_sections(self, content: str) -> List[tuple]:
        """
        Split document into sections by ## headers.

        Args:
            content: Markdown content

        Returns:
            List of (section_title, section_content) tuples
        """
        sections = []
        lines = content.split("\n")

        current_section_title = "Overview"
        current_section_content = []

        for line in lines:
            if line.startswith("## "):
                # Save previous section
                if current_section_content:
                    sections.append((
                        current_section_title,
                        "\n".join(current_section_content)
                    ))

                # Start new section
                current_section_title = line[3:].strip()
                current_section_content = []
            else:
                current_section_content.append(line)

        # Add final section
        if current_section_content:
            sections.append((
                current_section_title,
                "\n".join(current_section_content)
            ))

        return sections

    def query(
        self,
        query_text: str,
        n_results: int = 5,
        filter_category: str = None
    ) -> List[Dict]:
        """
        Query knowledge base for relevant information.

        Args:
            query_text: Natural language query
            n_results: Number of results to return
            filter_category: Optional category filter (positions, tactics, metrics)

        Returns:
            List of relevant document sections with metadata
        """
        # Generate embedding for query
        query_embedding = self.embed_text(query_text)

        # Build filter
        where_filter = None
        if filter_category:
            where_filter = {"category": filter_category}

        # Query Chroma
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_filter
        )

        # Format results
        formatted_results = []
        for i in range(len(results["documents"][0])):
            formatted_results.append({
                "content": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i] if "distances" in results else None
            })

        return formatted_results

    def clear_collection(self):
        """Clear all documents from collection (for re-indexing)."""
        self.client.delete_collection("scout_ai_knowledge")
        self.collection = self.client.get_or_create_collection(
            name="scout_ai_knowledge",
            metadata={"description": "Soccer scouting knowledge base"}
        )
        logger.info("Collection cleared")


def main():
    """Main function to initialize and load knowledge base."""
    print("="*60)
    print("ScoutAI Knowledge Base Setup")
    print("="*60)

    kb = KnowledgeBase()

    # Clear existing (for fresh start)
    if kb.collection.count() > 0:
        print(f"\nFound {kb.collection.count()} existing documents.")
        response = input("Clear and reload? (y/n): ")
        if response.lower() == "y":
            kb.clear_collection()

    # Load documents
    print("\nLoading knowledge base documents...")
    num_docs = kb.load_documents()

    print(f"\n✅ Knowledge base loaded: {num_docs} sections")

    # Test query
    print("\n" + "="*60)
    print("Testing Knowledge Base Query")
    print("="*60)

    test_query = "What are the key stats for a progressive fullback?"
    print(f"\nQuery: {test_query}")

    results = kb.query(test_query, n_results=3)

    print(f"\nTop {len(results)} Results:")
    for i, result in enumerate(results, 1):
        print(f"\n{i}. {result['metadata']['source_file']} - {result['metadata']['section']}")
        print(f"   Distance: {result['distance']:.3f}")
        print(f"   Preview: {result['content'][:200]}...")

    print("\n✅ Knowledge base is working!")


if __name__ == "__main__":
    main()

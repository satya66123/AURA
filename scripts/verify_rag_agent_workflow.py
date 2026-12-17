
from pathlib import Path

from aura.agents.agent import AIAgent, AgentConfig
from aura.config.settings import PROJECT_ROOT
from aura.knowledge.context_builder import ContextBuilder
from aura.knowledge.document_chunker import DocumentChunker
from aura.knowledge.document_text_extractor import DocumentTextExtractor
from aura.knowledge.document_validator import DocumentValidator
from aura.knowledge.embedding_model_manager import EmbeddingModelManager
from aura.knowledge.query_processor import QueryProcessor
from aura.knowledge.rag_response_generator import RAGResponseGenerator
from aura.knowledge.retrieval_ranker import RetrievalRanker
from aura.knowledge.source_attributor import SourceAttributor
from aura.knowledge.vector_search import VectorSearch
from aura.knowledge.vector_store import VectorStore


def main():
    print("=== AURA RAG Agent Workflow Demonstration ===")

    provider_name = "ollama"
    model_name = "qwen2.5:1.5b"

    documents_dir = PROJECT_ROOT / "docs"
    database_dir = PROJECT_ROOT / "data" / "rag_demo" / "chroma"

    document_names = [
        "PHASE_0_PROGRESS.md",
        "PHASE_1_PROGRESS.md",
        "PHASE_2_PROGRESS.md",
        "PHASE_3_PROGRESS.md",
        "PHASE_4_PROGRESS.md",
    ]

    validator = DocumentValidator()
    extractor = DocumentTextExtractor()
    chunker = DocumentChunker(
        chunk_size=1000,
        chunk_overlap=150,
    )

    embedding_manager = EmbeddingModelManager()
    embedding_generator = embedding_manager.create_generator()

    vector_store = VectorStore(database_dir)

    print("\n=== Document Ingestion ===")

    for filename in document_names:
        file_path = documents_dir / filename

        validation = validator.validate(file_path)

        if not validation.is_valid:
            raise ValueError(
                f"Invalid document {filename}: {validation.errors}"
            )

        document_text = extractor.extract(file_path)
        chunks = chunker.chunk(document_text)

        if not chunks:
            print(f"Skipped empty document: {filename}")
            continue

        embeddings = embedding_generator.generate_embeddings(
            [chunk.text for chunk in chunks]
        )

        document_id = f"aura-{file_path.stem.lower()}"

        vector_store.delete_document(document_id)

        stored_ids = vector_store.add_chunks(
            document_id=document_id,
            chunks=chunks,
            embeddings=embeddings,
            document_metadata={
                "original_filename": filename,
            },
        )

        print(f"Document: {filename}")
        print(f"Chunks created: {len(chunks)}")
        print(f"Chunks stored: {len(stored_ids)}")

    print("\nTotal stored chunks:", vector_store.count())

    print("\n=== RAG Component Initialization ===")

    vector_search = VectorSearch(
        vector_store=vector_store,
        embedding_generator=embedding_generator,
    )

    query_processor = QueryProcessor(
        vector_search=vector_search,
    )

    retrieval_ranker = RetrievalRanker()
    context_builder = ContextBuilder(
        max_context_length=20000,
    )

    agent = AIAgent(
        config=AgentConfig(
            name="AURA RAG Demonstration Agent",
            description=(
                "Demonstrates knowledge retrieval "
                "and context-aware response generation."
            ),
        ),
        query_processor=query_processor,
        retrieval_ranker=retrieval_ranker,
        context_builder=context_builder,
    )

    response_generator = RAGResponseGenerator()
    source_attributor = SourceAttributor()

    print("Agent:", agent.name)
    print("RAG configured:", agent.get_status()["rag_configured"])

    print("\n=== Context-Aware Agent Request ===")

    user_request = (
        "List the four TOP-LEVEL subphases of Phase 4 in the AURA roadmap, "
        "with their exact IDs and descriptions: 4.1, 4.2, 4.3, and 4.4. "
        "Do not list the four components of subphase 4.4. "
        "Use the Phase 4 planned-components section as the source of truth."
        "Important: 4.4 is the parent subphase named "
        "'Final Demonstration & Documentation'. "
        "'Complete Application Demonstration' is only component 4.4.1."
    )

    print("Question:", user_request)

    built_context = agent.retrieve_knowledge(
        query=(
            "Phase 4 planned components: "
            "4.1 Unified AI Assistant, "
            "4.2 Agentic Workflow Integration, "
            "4.3 Testing and Evaluation, "
            "4.4 Final Demonstration and Documentation"
        ),
        top_k=10,
    )

    print("\n=== RAG Response Generation ===")

    response = response_generator.generate(
        query=user_request,
        built_context=built_context,
        provider_name=provider_name,
        model_name=model_name,
    )

    attributed_response = source_attributor.attribute(
        response=response,
        built_context=built_context,
    )

    print("\n=== Generated Answer ===")
    print(attributed_response.answer)

    print("\n=== Retrieved Source Attribution ===")

    print("Retrieved chunks:", built_context.chunk_count)

    for source in attributed_response.sources:
        print(f"\nSource {source.source_number}")
        print("Document:", source.original_filename)
        print("Document ID:", source.document_id)
        print("Chunk ID:", source.chunk_id)
        print("Similarity:", round(source.similarity, 4))

    print("\n=== Demonstration Summary ===")
    print("Provider:", provider_name)
    print("Model:", model_name)
    print("Stored chunks:", vector_store.count())
    print("\n=== Retrieved Context ===")
    print(built_context.context)
    print("Retrieved chunks:", built_context.chunk_count)
    print("Response generated:", bool(attributed_response.answer.strip()))
    print("Sources attributed:", len(attributed_response.sources))
    print("Workflow completed successfully.")


if __name__ == "__main__":
    main()

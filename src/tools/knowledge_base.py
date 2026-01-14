"""PDF Knowledge Base with RAG capabilities using ChromaDB."""

from pathlib import Path
from typing import List, Optional
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma


class PDFKnowledgeBase:
    """
    Knowledge base built from PDF documents.
    Uses ChromaDB for vector storage and retrieval.
    """
    
    def __init__(
        self,
        persist_directory: str = "./chroma_db",
        collection_name: str = "tamtam_knowledge"
    ):
        self.persist_directory = persist_directory
        self.collection_name = collection_name
        self.embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        self.vectorstore: Optional[Chroma] = None
        self._is_initialized = False
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract all text from a PDF file."""
        reader = PdfReader(pdf_path)
        text_parts = []
        
        for page_num, page in enumerate(reader.pages):
            page_text = page.extract_text()
            if page_text:
                # Add page marker for reference
                text_parts.append(f"\n--- Page {page_num + 1} ---\n{page_text}")
        
        return "\n".join(text_parts)
    
    def chunk_text(
        self,
        text: str,
        chunk_size: int = 500,
        chunk_overlap: int = 50
    ) -> List[str]:
        """Split text into chunks for embedding."""
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ".", " ", ""]
        )
        return splitter.split_text(text)
    
    def ingest_pdf(
        self,
        pdf_path: str,
        chunk_size: int = 500,
        chunk_overlap: int = 50
    ) -> int:
        """
        Ingest a PDF file into the knowledge base.
        
        Args:
            pdf_path: Path to the PDF file
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
            
        Returns:
            Number of chunks ingested
        """
        print(f"📄 Extracting text from {pdf_path}...")
        text = self.extract_text_from_pdf(pdf_path)
        
        print(f"✂️  Chunking text (size={chunk_size}, overlap={chunk_overlap})...")
        chunks = self.chunk_text(text, chunk_size, chunk_overlap)
        
        print(f"🔢 Creating embeddings for {len(chunks)} chunks...")
        
        # Create or update the vectorstore
        self.vectorstore = Chroma.from_texts(
            texts=chunks,
            embedding=self.embeddings,
            collection_name=self.collection_name,
            persist_directory=self.persist_directory,
            metadatas=[{"source": pdf_path, "chunk_index": i} for i in range(len(chunks))]
        )
        
        self._is_initialized = True
        print(f"✅ Knowledge base ready with {len(chunks)} chunks")
        
        return len(chunks)
    
    def load_existing(self) -> bool:
        """Load an existing vectorstore from disk."""
        try:
            self.vectorstore = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
                persist_directory=self.persist_directory
            )
            # Check if collection has documents
            count = self.vectorstore._collection.count()
            if count > 0:
                self._is_initialized = True
                print(f"✅ Loaded existing knowledge base with {count} chunks")
                return True
            return False
        except Exception as e:
            print(f"⚠️  Could not load existing knowledge base: {e}")
            return False
    
    def retrieve(
        self,
        query: str,
        k: int = 3
    ) -> List[str]:
        """
        Retrieve relevant chunks for a query.
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of relevant text chunks
        """
        if not self._is_initialized or self.vectorstore is None:
            raise RuntimeError("Knowledge base not initialized. Call ingest_pdf() first.")
        
        results = self.vectorstore.similarity_search(query, k=k)
        return [doc.page_content for doc in results]
    
    def retrieve_strategy(self, company_name: str) -> str:
        """
        Retrieve strategic context for a specific company.
        
        Args:
            company_name: Name of the company to search for
            
        Returns:
            Combined relevant context as a single string
        """
        queries = [
            f"What is the strategy for {company_name}?",
            f"{company_name} strategic initiatives and goals",
            f"{company_name} business challenges and opportunities"
        ]
        
        all_chunks = []
        seen = set()
        
        for query in queries:
            chunks = self.retrieve(query, k=2)
            for chunk in chunks:
                # Deduplicate
                chunk_hash = hash(chunk[:100])
                if chunk_hash not in seen:
                    seen.add(chunk_hash)
                    all_chunks.append(chunk)
        
        return "\n\n---\n\n".join(all_chunks[:5])  # Limit to 5 chunks
    
    def retrieve_with_scores(
        self,
        query: str,
        k: int = 3
    ) -> List[tuple]:
        """Retrieve chunks with relevance scores."""
        if not self._is_initialized or self.vectorstore is None:
            raise RuntimeError("Knowledge base not initialized.")
        
        results = self.vectorstore.similarity_search_with_score(query, k=k)
        return [(doc.page_content, score) for doc, score in results]


def ingest_pdf_knowledge(
    pdf_path: str,
    persist_directory: str = "./chroma_db",
    chunk_size: int = 500,
    chunk_overlap: int = 50
) -> PDFKnowledgeBase:
    """
    Convenience function to create and populate a knowledge base.
    
    Args:
        pdf_path: Path to the PDF file
        persist_directory: Where to store the vector database
        chunk_size: Size of text chunks
        chunk_overlap: Overlap between chunks
        
    Returns:
        Initialized PDFKnowledgeBase instance
    """
    kb = PDFKnowledgeBase(persist_directory=persist_directory)
    
    # Try to load existing first
    if kb.load_existing():
        return kb
    
    # Otherwise ingest the PDF
    kb.ingest_pdf(pdf_path, chunk_size, chunk_overlap)
    return kb

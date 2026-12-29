"""Vector database management for research content."""
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
from datetime import datetime
import json


class VectorStoreManager:
    """Manages ChromaDB for storing and retrieving research content."""

    # None uses Chroma's default local model (all-MiniLM-L6-v2). Tests swap it.
    embedding_function = None
    chunk_size = 1000
    chunk_overlap = 150
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        self.persist_directory = persist_directory
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )
        self.collection = None
        
    def initialize_collection(self, collection_name: str = "research_content"):
        """Initialize or get the collection."""
        try:
            kwargs = {}
            if self.embedding_function is not None:
                kwargs["embedding_function"] = self.embedding_function
            self.collection = self.client.get_or_create_collection(
                name=collection_name,
                metadata={"description": "Research content and citations"},
                **kwargs
            )
            return True
        except Exception as e:
            print(f"Error initializing collection: {e}")
            return False
    
    def chunk_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks small enough to embed."""
        text = (text or "").strip()
        step = self.chunk_size - self.chunk_overlap
        chunks = []
        for start in range(0, len(text), step):
            chunks.append(text[start:start + self.chunk_size])
            if start + self.chunk_size >= len(text):
                break
        return chunks

    def add_documents(self, documents: List[Dict], run_id: str) -> bool:
        """Chunk documents and add them to the vector store.
        
        Args:
            documents: List of dicts with 'content', 'url', 'title', 'metadata'
            run_id: Research run the chunks belong to, so runs never mix
        """
        if not self.collection:
            self.initialize_collection()
        
        try:
            ids = []
            texts = []
            metadatas = []
            
            for doc_index, doc in enumerate(documents):
                for chunk_index, chunk in enumerate(self.chunk_text(doc.get('content', ''))):
                    ids.append(f"{run_id}:{doc_index}:{chunk_index}")
                    texts.append(chunk)
                    metadatas.append({
                        'url': doc.get('url', ''),
                        'title': doc.get('title', ''),
                        'run_id': run_id,
                        'added_at': datetime.now().isoformat(),
                        **doc.get('metadata', {})
                    })
            
            if not ids:
                return False
            self.collection.add(ids=ids, documents=texts, metadatas=metadatas)
            return True
        except Exception as e:
            print(f"Error adding documents: {e}")
            return False
    
    def search(self, query: str, run_id: str, n_results: int = 5,
               exclude_url: Optional[str] = None) -> List[Dict]:
        """Return the chunks of one research run closest to the query.
        
        Args:
            query: Search query
            run_id: Only return chunks stored by this research run
            n_results: Number of results to return
            exclude_url: Leave out chunks from this page
            
        Returns:
            List of relevant chunks with metadata
        """
        if not self.collection:
            self.initialize_collection()
        
        where = {"run_id": run_id}
        if exclude_url:
            where = {"$and": [where, {"url": {"$ne": exclude_url}}]}
        
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where
            )
            
            documents = []
            if results and results['documents']:
                for i, doc in enumerate(results['documents'][0]):
                    metadata = results['metadatas'][0][i] if results['metadatas'] else {}
                    distance = results['distances'][0][i] if results['distances'] else 1.0
                    
                    documents.append({
                        'content': doc,
                        'metadata': metadata,
                        'relevance_score': 1 - distance,  # Convert distance to similarity
                        'url': metadata.get('url', ''),
                        'title': metadata.get('title', '')
                    })
            
            return documents
        except Exception as e:
            print(f"Error searching documents: {e}")
            return []
    
    def get_all_documents(self) -> List[Dict]:
        """Get all documents from the collection."""
        if not self.collection:
            return []
        
        try:
            results = self.collection.get()
            documents = []
            
            if results and results['documents']:
                for i, doc in enumerate(results['documents']):
                    metadata = results['metadatas'][i] if results['metadatas'] else {}
                    documents.append({
                        'id': results['ids'][i],
                        'content': doc,
                        'metadata': metadata
                    })
            
            return documents
        except Exception as e:
            print(f"Error getting documents: {e}")
            return []
    
    def clear_collection(self):
        """Clear all documents from the collection."""
        if self.collection:
            try:
                self.client.delete_collection(self.collection.name)
                self.initialize_collection()
                return True
            except Exception as e:
                print(f"Error clearing collection: {e}")
                return False
    
    def get_collection_stats(self) -> Dict:
        """Get statistics about the collection."""
        if not self.collection:
            return {'count': 0}
        
        try:
            count = self.collection.count()
            return {
                'count': count,
                'name': self.collection.name,
                'metadata': self.collection.metadata
            }
        except Exception as e:
            print(f"Error getting stats: {e}")
            return {'count': 0, 'error': str(e)}

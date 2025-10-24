"""Vector database management for research content."""
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
from datetime import datetime
import hashlib
import json


class VectorStoreManager:
    """Manages ChromaDB for storing and retrieving research content."""
    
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
            self.collection = self.client.get_or_create_collection(
                name=collection_name,
                metadata={"description": "Research content and citations"}
            )
            return True
        except Exception as e:
            print(f"Error initializing collection: {e}")
            return False
    
    def add_documents(self, documents: List[Dict]) -> bool:
        """Add documents to the vector store.
        
        Args:
            documents: List of dicts with 'content', 'url', 'title', 'metadata'
        """
        if not self.collection:
            self.initialize_collection()
        
        try:
            ids = []
            texts = []
            metadatas = []
            
            for doc in documents:
                # Create unique ID
                doc_id = hashlib.md5(
                    f"{doc.get('url', '')}_{doc.get('content', '')[:100]}".encode()
                ).hexdigest()
                
                ids.append(doc_id)
                texts.append(doc.get('content', ''))
                metadatas.append({
                    'url': doc.get('url', ''),
                    'title': doc.get('title', ''),
                    'added_at': datetime.now().isoformat(),
                    **doc.get('metadata', {})
                })
            
            # Add to collection
            self.collection.add(
                ids=ids,
                documents=texts,
                metadatas=metadatas
            )
            
            return True
        except Exception as e:
            print(f"Error adding documents: {e}")
            return False
    
    def search(self, query: str, n_results: int = 5) -> List[Dict]:
        """Search for relevant documents.
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            List of relevant documents with metadata
        """
        if not self.collection:
            self.initialize_collection()
        
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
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

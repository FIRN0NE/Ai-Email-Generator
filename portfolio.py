import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import streamlit as st
from typing import List, Optional
import requests
from io import StringIO
import re

class Portfolio:
    def __init__(self, file_path: Optional[str] = None):
        self.data = self._load_data(file_path)
        self.vectorizer = TfidfVectorizer(stop_words='english')
        self._initialize_vectors()
        
    def _load_data(self, file_path: Optional[str]) -> pd.DataFrame:
        """Load portfolio data from various sources"""
        try:
            if file_path and file_path.startswith('http'):
                # Load from URL
                response = requests.get(file_path)
                response.raise_for_status()
                return pd.read_csv(StringIO(response.text))
            elif file_path and os.path.exists(file_path):
                # Load from local file path
                return pd.read_csv(file_path)
            else:
                # Try default locations
                base_dir = os.path.dirname(os.path.abspath(__file__))
                default_path = os.path.join(base_dir, "resource", "my_portfolio.csv")
                
                if os.path.exists(default_path):
                    return pd.read_csv(default_path)
                else:
                    # Create a sample portfolio if none exists
                    st.warning("Portfolio CSV not found. Creating sample portfolio.")
                    return self._create_sample_portfolio()
        except Exception as e:
            st.error(f"Error loading portfolio data: {str(e)}")
            return self._create_sample_portfolio()

    def _create_sample_portfolio(self) -> pd.DataFrame:
        """Create a sample portfolio dataframe"""
        sample_data = {
            'Techstack': ['Python Machine Learning AI', 
                         'React JavaScript Web Development',
                         'Cloud AWS DevOps',
                         'Data Analysis SQL Python',
                         'Mobile Development React Native iOS'],
            'Links': ['https://example.com/ai-project', 
                     'https://example.com/react-project',
                     'https://example.com/cloud-project',
                     'https://example.com/data-project',
                     'https://example.com/mobile-project']
        }
        return pd.DataFrame(sample_data)

    def _initialize_vectors(self):
        """Initialize TF-IDF vectors"""
        try:
            self.tfidf_matrix = self.vectorizer.fit_transform(self.data['Techstack'])
        except Exception as e:
            st.error(f"Error initializing vectors: {str(e)}")
            # Fallback to empty matrix
            self.tfidf_matrix = None

    def query_links(self, skills: List[str], top_k: int = 2) -> List[str]:
        """Query for relevant portfolio links based on skills using cosine similarity"""
        if self.tfidf_matrix is None:
            return ["https://example.com/portfolio"]  # Fallback link
            
        if isinstance(skills, list):
            query_text = " ".join(skills)
        else:
            query_text = str(skills)
        
        try:
            # Vectorize query
            query_vec = self.vectorizer.transform([query_text])
            
            # Calculate cosine similarity
            if self.tfidf_matrix.shape[0] > 0:
                similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
                
                # Get top k most similar items
                top_indices = similarities.argsort()[-top_k:][::-1]
                
                # Return corresponding links
                links = []
                for idx in top_indices:
                    if idx < len(self.data):
                        links.append(self.data.iloc[idx]['Links'])
                
                return links if links else ["https://example.com/portfolio"]
            else:
                return ["https://example.com/portfolio"]
                
        except Exception as e:
            st.error(f"Error querying portfolio: {str(e)}")
            return ["https://example.com/portfolio"]  # Fallback link

    def get_all_links(self) -> List[str]:
        """Get all portfolio links"""
        return self.data['Links'].tolist() if not self.data.empty else []

# Fallback untuk import yang gagal
try:
    import chromadb
    HAS_CHROMADB = True
except ImportError:
    HAS_CHROMADB = False
except RuntimeError:
    HAS_CHROMADB = False
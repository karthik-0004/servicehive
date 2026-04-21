import json
import os
import re

class RAGEngine:
    def __init__(self, kb_path: str = None):
        if kb_path is None:
            # Default to the known relative path
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            kb_path = os.path.join(base_dir, 'knowledge_base', 'autostream_kb.json')
            
        self.kb_path = kb_path
        self.kb_data = {}
        self.documents = []
        self._load_kb()

    def _load_kb(self):
        try:
            with open(self.kb_path, 'r', encoding='utf-8') as f:
                self.kb_data = json.load(f)
        except Exception as e:
            print(f"Error loading Knowledge Base: {e}")
            return

        # Prepare simple text chunks from the JSON
        for plan_name, plan_details in self.kb_data.get('pricing', {}).items():
            features = plan_details.get('features', [])
            if isinstance(features, list):
                features_str = ', '.join(features)
            else:
                features_str = str(features)
                
            content = f"Pricing Plan: {plan_name}. Cost: {plan_details.get('price', '')}. Features: {features_str}."
            self.documents.append(content)
            
        for policy_name, policy_desc in self.kb_data.get('policies', {}).items():
            content = f"Policy: {policy_name.replace('_', ' ').title()}. Details: {policy_desc}"
            self.documents.append(content)

    def retrieve(self, query: str, top_k: int = 1) -> str:
        """
        Given a user query, returns the most relevant information
        using simple keyword matches.
        """
        if not self.documents:
            return "No knowledge base information available."
            
        query_words = set(re.findall(r'\w+', query.lower()))
        
        scores = []
        for doc in self.documents:
            doc_words = set(re.findall(r'\w+', doc.lower()))
            intersection_count = len(query_words.intersection(doc_words))
            scores.append((intersection_count, doc))
            
        # Sort documents by highest match score
        scores.sort(key=lambda x: x[0], reverse=True)
        
        # If no words matched, return the first one or everything as fallback
        if scores[0][0] == 0:
            return "\n".join(self.documents)
            
        results = [doc for score, doc in scores[:top_k]]
        return "\n".join(results)

import spacy
import re
from typing import List, Dict

class FoodDataProcessor:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            print("Warning: spacy model not loaded. Run: python -m spacy download en_core_web_sm")
            self.nlp = None
    
    def extract_ingredients(self, text):
        if not self.nlp:
            return self._extract_ingredients_regex(text)
        doc = self.nlp(text)
        ingredients = []
        for chunk in doc.noun_chunks:
            if any(token.pos_ == "NOUN" for token in chunk):
                ingredients.append(chunk.text.lower().strip())
        return list(set(ingredients[:20]))
    
    def _extract_ingredients_regex(self, text):
        patterns = [
            r'(\d+\s*(?:cup|tbsp|tsp|oz|lb|kg|g|ml|l)\s+of\s+([a-z\s]+))',
            r'(\d+\s+([a-z\s]+?)(?:,|\s+for|\s+and))',
        ]
        ingredients = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            ingredients.extend([m[1] if isinstance(m, tuple) else m for m in matches])
        return ingredients[:20]
    
    def normalize_cuisine_name(self, name):
        mapping = {
            'indian': 'Indian', 'chinese': 'Chinese', 'western': 'Western',
            'arabic': 'Arabic', 'australian': 'Australian', 'continental': 'Continental',
            'italian': 'Italian', 'mexican': 'Mexican', 'thai': 'Thai', 'japanese': 'Japanese'
        }
        return mapping.get(name.lower(), name.title())
    
    def parse_dish_info(self, raw_data):
        return {
            'name': raw_data.get('name', '').title(),
            'cuisine': self.normalize_cuisine_name(raw_data.get('cuisine', '')),
            'ingredients': self.extract_ingredients(raw_data.get('text', '')),
            'description': raw_data.get('summary', '')[:500],
            'source_url': raw_data.get('url', '')
        }

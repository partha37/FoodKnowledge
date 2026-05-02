import wikipediaapi
from src.utils.base_scraper import BaseScraper
import json
import os
import re

class WikipediaFoodScraper(BaseScraper):
    def __init__(self):
        super().__init__()
        self.wiki = wikipediaapi.Wikipedia(
            language='en',
            user_agent=os.getenv('USER_AGENT', 'FoodKnowledgeBot/1.0')
        )
        self.source_name = "wikipedia"
    
    def get_cuisine_info(self, cuisine_name):
        page = self.wiki.page(f"{cuisine_name}_cuisine")
        if not page.exists():
            page = self.wiki.page(cuisine_name)
        
        if not page.exists():
            return None
        
        return {
            'title': page.title,
            'summary': page.summary,
            'url': page.fullurl,
            'text': page.text[:5000]
        }
    
    def get_dishes_from_cuisine(self, cuisine_name):
        """Extract dish names from Wikipedia cuisine page"""
        dishes = []
        
        # Try "List of X dishes" page first
        page = self.wiki.page(f"List_of_{cuisine_name}_dishes")
        if not page.exists():
            page = self.wiki.page(f"{cuisine_name}_cuisine")
        
        if not page.exists():
            return dishes
        
        # Extract dishes from page text - look for bullet points with dish names
        text = page.text
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            # Look for dish names in various formats
            if line.startswith('*') or line.startswith('-') or line.startswith('•'):
                dish = re.sub(r'^[*•\-\s]+', '', line).strip()
                # Clean up dish name
                dish = re.split(r'[,(\[\]]', dish)[0].strip()
                if dish and len(dish) > 2 and not dish.startswith('List'):
                    dishes.append(dish)
        
        # If no dishes found, try extracting from summary
        if len(dishes) < 5:
            summary = page.summary
            # Look for capitalized words that might be dish names
            words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', summary)
            dishes.extend([w for w in words if len(w) > 3][:20])
        
        return list(set(dishes))[:50]
    
    def get_dish_details(self, dish_name):
        page = self.wiki.page(dish_name)
        if not page.exists():
            # Try with "dish" suffix
            page = self.wiki.page(f"{dish_name} (dish)")
        if not page.exists():
            return None
        return {
            'name': page.title,
            'summary': page.summary,
            'url': page.fullurl,
            'text': page.text[:3000],
            'categories': list(page.categories.keys()) if page.categories else []
        }

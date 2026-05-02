from src.scrapers.wikipedia_scraper import WikipediaFoodScraper
from src.scrapers.cuisine_scraper import CuisineScraper
from src.kg.rdf_builder import FoodRDFBuilder
from src.utils.processor import FoodDataProcessor
import time
import json
from dotenv import load_dotenv
from rdflib import URIRef

load_dotenv()

class FoodKnowledgePipeline:
    def __init__(self):
        self.wiki_scraper = WikipediaFoodScraper()
        self.cuisine_scraper = CuisineScraper()
        self.rdf_builder = FoodRDFBuilder()
        self.processor = FoodDataProcessor()
        self.cuisines = ['indian', 'chinese', 'western', 'arabic', 'australian', 'continental']
        
    def run(self):
        print("Starting Food Knowledge Graph Pipeline with GraphDB RDF...")
        
        for cuisine in self.cuisines:
            print(f"\nProcessing {cuisine} cuisine...")
            self.process_cuisine(cuisine)
            time.sleep(2)
        
        print("\nSaving RDF data...")
        self.rdf_builder.save_to_file()
        
        print("\nLoading data to GraphDB...")
        if self.rdf_builder.load_to_graphdb():
            print("Successfully loaded RDF triples to GraphDB!")
        else:
            print("Warning: Could not load to GraphDB. Check if GraphDB is running.")
        
        print("\nPipeline completed!")
    
    def process_cuisine(self, cuisine_name):
        normalized_name = self.processor.normalize_cuisine_name(cuisine_name)
        
        # Add cuisine to RDF graph
        cuisine_uri = self.rdf_builder.add_cuisine(
            name=normalized_name,
            properties={'source': 'wikipedia', 'type': 'cuisine'}
        )
        
        # Get cuisine info from Wikipedia
        cuisine_info = self.wiki_scraper.get_cuisine_info(cuisine_name)
        if cuisine_info:
            print(f"  - Found cuisine info: {cuisine_info['title']}")
        
        # Get dishes from cuisine
        dishes = self.wiki_scraper.get_dishes_from_cuisine(cuisine_name)
        print(f"  - Found {len(dishes)} dishes")
        
        for dish_name in dishes[:10]:  # Limit to 10 dishes per cuisine for initial run
            self.process_dish(dish_name, cuisine_uri, cuisine_name)
            time.sleep(1)
    
    def process_dish(self, dish_name, cuisine_uri, cuisine_name):
        # Get dish details from Wikipedia
        dish_info = self.wiki_scraper.get_dish_details(dish_name)
        if not dish_info:
            return
        
        # Process dish info
        processed = self.processor.parse_dish_info({**dish_info, 'cuisine': cuisine_name})
        
        # Add dish to RDF graph
        dish_uri = self.rdf_builder.add_dish(
            name=processed['name'],
            cuisine_uri=cuisine_uri,
            properties={
                'description': processed['description'],
                'source_url': processed['source_url']
            }
        )
        
        # Add ingredients
        for ingredient in processed['ingredients'][:10]:
            ingredient_uri = self.rdf_builder.add_ingredient(name=ingredient)
            self.rdf_builder.link_dish_ingredient(dish_uri, ingredient_uri)
        
        print(f"    - Added dish: {processed['name']}")
    
    def query_sample(self):
        """Run sample SPARQL queries to verify data"""
        prefixes = self.rdf_builder.config.PREFIXES
        
        queries = [
            f"{prefixes}\nSELECT ?dish ?cuisine WHERE {{ ?dish rdf:type foodon:00001463 ; fk:belongsTo ?cuisine . ?cuisine rdfs:label ?cuisineLabel . ?dish rdfs:label ?dishLabel . BIND(?dishLabel AS ?dish) . BIND(?cuisineLabel AS ?cuisine) }} LIMIT 10",
            f"{prefixes}\nSELECT ?dish (COUNT(?ingredient) AS ?ingredientCount) WHERE {{ ?dish foodon:00001311 ?ingredient . ?dish rdfs:label ?dishLabel . BIND(?dishLabel AS ?dish) }} GROUP BY ?dish LIMIT 5"
        ]
        
        for q in queries:
            print(f"\nSPARQL Query Result:")
            results = self.rdf_builder.conn.query(q)
            if results and 'results' in results:
                for binding in results['results']['bindings']:
                    print(f"  {binding}")
    
    def close(self):
        self.rdf_builder.close()

if __name__ == "__main__":
    pipeline = FoodKnowledgePipeline()
    pipeline.run()
    pipeline.query_sample()

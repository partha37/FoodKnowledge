from src.pipeline import FoodKnowledgePipeline
from src.query_interface import FoodKGQueryInterface
import sys
from dotenv import load_dotenv

load_dotenv()

def print_menu():
    print("\n" + "="*50)
    print("Food Knowledge Graph (GraphDB + RDF)")
    print("="*50)
    print("1. Run Full Pipeline (scrape + build RDF KG)")
    print("2. Query Interface")
    print("3. Add Custom Cuisine")
    print("4. Export RDF Data")
    print("5. Check GraphDB Status")
    print("6. Exit")
    print("="*50)

def main():
    while True:
        print_menu()
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == "1":
            print("\nRunning full pipeline with GraphDB...")
            pipeline = FoodKnowledgePipeline()
            pipeline.run()
            pipeline.query_sample()
            
        elif choice == "2":
            query_interface()
            
        elif choice == "3":
            add_custom_cuisine()
            
        elif choice == "4":
            export_rdf()
            
        elif choice == "5":
            check_graphdb_status()
            
        elif choice == "6":
            print("Goodbye!")
            sys.exit(0)
            
        else:
            print("Invalid choice. Please try again.")

def query_interface():
    q = FoodKGQueryInterface()
    print("\n--- Query Interface (SPARQL) ---")
    print("1. Find dishes by cuisine")
    print("2. Find dishes with ingredient")
    print("3. Show cuisine statistics")
    print("4. Find related dishes")
    print("5. Find ingredients for dish")
    
    sub_choice = input("Choice: ").strip()
    
    if sub_choice == "1":
        cuisine = input("Enter cuisine name: ").strip()
        results = q.find_dishes_by_cuisine(cuisine)
        if results and 'results' in results:
            for binding in results['results']['bindings']:
                name = binding.get('dishName', {}).get('value', 'Unknown')
                desc = binding.get('description', {}).get('value', 'No description')
                print(f"  - {name}: {desc[:100]}...")
            
    elif sub_choice == "2":
        ingredient = input("Enter ingredient: ").strip()
        results = q.find_dishes_with_ingredient(ingredient)
        if results and 'results' in results:
            for binding in results['results']['bindings']:
                dish = binding.get('dishName', {}).get('value', 'Unknown')
                ings = binding.get('ingredients', {}).get('value', '')
                print(f"  - {dish}: {ings}")
            
    elif sub_choice == "3":
        results = q.get_cuisine_stats()
        if results and 'results' in results:
            for binding in results['results']['bindings']:
                cuisine = binding.get('cuisineName', {}).get('value', 'Unknown')
                count = binding.get('dishCount', {}).get('value', '0')
                print(f"  {cuisine}: {count} dishes")
            
    elif sub_choice == "4":
        dish = input("Enter dish name: ").strip()
        results = q.find_related_dishes(dish)
        if results and 'results' in results:
            for binding in results['results']['bindings']:
                related = binding.get('relatedDish', {}).get('value', 'Unknown')
                shared = binding.get('sharedCount', {}).get('value', '0')
                print(f"  - {related}: {shared} shared ingredients")
    
    elif sub_choice == "5":
        dish = input("Enter dish name: ").strip()
        results = q.find_ingredients_for_dish(dish)
        if results and 'results' in results:
            print(f"Ingredients for {dish}:")
            for binding in results['results']['bindings']:
                ing = binding.get('ingredientName', {}).get('value', 'Unknown')
                print(f"  - {ing}")
    
    q.close()

def add_custom_cuisine():
    print("Custom cuisine addition - coming soon!")

def export_rdf():
    print("Exporting RDF data to Turtle format...")
    from src.kg.rdf_builder import FoodRDFBuilder
    builder = FoodRDFBuilder()
    filename = builder.save_to_file()
    print(f"Data exported to: data/processed/{filename}")

def check_graphdb_status():
    print("\nChecking GraphDB status...")
    from config.rdf_config import GraphDBConnection
    conn = GraphDBConnection()
    
    try:
        result = conn.query("SELECT (COUNT(*) AS ?count) WHERE { ?s ?p ?o }")
        if result and 'results' in result:
            for binding in result['results']['bindings']:
                count = binding.get('count', {}).get('value', '0')
                print(f"  GraphDB is running! Total triples: {count}")
        else:
            print("  GraphDB is not responding correctly")
    except Exception as e:
        print(f"  GraphDB connection error: {e}")
        print("  Make sure GraphDB is running on http://localhost:7200")

if __name__ == "__main__":
    main()

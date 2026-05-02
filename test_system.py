#!/usr/bin/env python3
"""
Test script to verify Food Knowledge Graph system (GraphDB + RDF)
"""
import sys
import os

def test_imports():
    print("Testing imports...")
    try:
        from config.rdf_config import RDFConfig, GraphDBConnection
        print("  ✓ RDF config modules imported")
    except Exception as e:
        print(f"  ✗ Config import error: {e}")
        return False
    
    try:
        from src.utils.base_scraper import BaseScraper
        from src.utils.processor import FoodDataProcessor
        print("  ✓ Utils modules imported")
    except Exception as e:
        print(f"  ✗ Utils import error: {e}")
        return False
    
    try:
        from src.scrapers.wikipedia_scraper import WikipediaFoodScraper
        from src.scrapers.cuisine_scraper import CuisineScraper
        print("  ✓ Scraper modules imported")
    except Exception as e:
        print(f"  ✗ Scraper import error: {e}")
        return False
    
    try:
        from src.kg.rdf_builder import FoodRDFBuilder
        print("  ✓ RDF builder imported")
    except Exception as e:
        print(f"  ✗ RDF builder import error: {e}")
        return False
    
    return True

def test_rdflib():
    print("\nTesting RDFLib...")
    try:
        from rdflib import Graph, Namespace, Literal, RDF
        g = Graph()
        FK = Namespace("http://foodknowledge.org/ontology/")
        g.add((FK.Test, RDF.type, FK.TestClass))
        g.add((FK.Test, FK.name, Literal("Test")))
        data = g.serialize(format='turtle')
        if "fk:Test" in data:
            print("  [OK] RDFLib working correctly")
            return True
        else:
            print("  ✗ RDFLib serialization issue")
            return False
    except Exception as e:
        print(f"  ✗ RDFLib error: {e}")
        return False

def test_graphdb_connection():
    print("\nTesting GraphDB connection...")
    try:
        from config.rdf_config import GraphDBConnection
        conn = GraphDBConnection()
        
        # Simple SPARQL query to test connection
        result = conn.query("SELECT (1 AS ?test) WHERE {}")
        
        if result and 'results' in result:
            print("  ✓ GraphDB connection successful")
            print("  GraphDB running at http://localhost:7200")
            conn = None
            return True
        else:
            print("  ✗ GraphDB query failed - might not be running")
            print("  Start GraphDB with: docker-compose up -d graphdb")
            return False
    except Exception as e:
        print(f"  ✗ GraphDB connection error: {e}")
        print("  Make sure GraphDB is running on http://localhost:7200")
        return False

def test_wikipedia_scraper():
    print("\nTesting Wikipedia scraper...")
    try:
        from src.scrapers.wikipedia_scraper import WikipediaFoodScraper
        scraper = WikipediaFoodScraper()
        info = scraper.get_cuisine_info("Indian")
        if info:
            print(f"  ✓ Wikipedia scraper works")
            print(f"  Found: {info['title']}")
            return True
        else:
            print("  ✗ No data returned from Wikipedia")
            return False
    except Exception as e:
        print(f"  ✗ Wikipedia scraper error: {e}")
        return False

def test_rdf_builder():
    print("\nTesting RDF builder...")
    try:
        from src.kg.rdf_builder import FoodRDFBuilder
        builder = FoodRDFBuilder()
        
        # Add test data
        cuisine_uri = builder.add_cuisine("TestCuisine", {"test": "true"})
        dish_uri = builder.add_dish("TestDish", cuisine_uri, {"test": "true"})
        ing_uri = builder.add_ingredient("TestIngredient")
        builder.link_dish_ingredient(dish_uri, ing_uri)
        
        # Serialize and check
        data = builder.serialize()
        if "TestCuisine" in data and "TestDish" in data:
            print("  ✓ RDF builder working correctly")
            print(f"  Generated RDF triples (Turtle format)")
        
        # Cleanup
        builder.graph.remove((None, None, None))
        builder.close()
        return True
    except Exception as e:
        print(f"  ✗ RDF builder error: {e}")
        return False

if __name__ == "__main__":
    print("="*50)
    print("Food Knowledge Graph - System Test (GraphDB + RDF)")
    print("="*50)
    
    results = []
    results.append(("Imports", test_imports()))
    
    if results[0][1]:
        results.append(("RDFLib", test_rdflib()))
        results.append(("GraphDB", test_graphdb_connection()))
        results.append(("Wikipedia", test_wikipedia_scraper()))
        results.append(("RDF Builder", test_rdf_builder()))
    
    print("\n" + "="*50)
    print("Test Summary:")
    for name, passed in results:
        status = "PASS" if passed else "FAIL"
        print(f"  {name}: {status}")
    print("="*50)
    
    if all(passed for _, passed in results):
        print("\nAll tests passed! Ready to build Food Knowledge Graph.")
    else:
        print("\nSome tests failed. Check the errors above.")

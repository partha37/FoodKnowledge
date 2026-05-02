from config.rdf_config import GraphDBConnection, RDFConfig
from dotenv import load_dotenv

load_dotenv()

class FoodKGQueryInterface:
    def __init__(self):
        self.conn = GraphDBConnection()
        self.prefixes = RDFConfig.PREFIXES
    
    def find_dishes_by_cuisine(self, cuisine_name):
        query = f"""
        {self.prefixes}
        SELECT ?dishName ?description WHERE {{
            ?cuisine rdfs:label "{cuisine_name}" .
            ?dish rdf:type foodon:00001463 ;
                  fk:belongsTo ?cuisine ;
                  rdfs:label ?dishName ;
                  schema:description ?description .
        }}
        LIMIT 20
        """
        return self.conn.query(query)
    
    def find_dishes_with_ingredient(self, ingredient_name):
        query = f"""
        {self.prefixes}
        SELECT ?dishName (GROUP_CONCAT(?ingName; separator=", ") AS ?ingredients) WHERE {{
            ?ingredient rdfs:label ?ingName .
            FILTER(CONTAINS(LCASE(?ingName), LCASE("{ingredient_name}")))
            ?dish foodon:00001311 ?ingredient ;
                  rdfs:label ?dishName .
        }}
        GROUP BY ?dish ?dishName
        LIMIT 10
        """
        return self.conn.query(query)
    
    def get_cuisine_stats(self):
        query = f"""
        {self.prefixes}
        SELECT ?cuisineName (COUNT(?dish) AS ?dishCount) WHERE {{
            ?cuisine rdf:type fk:Cuisine ;
                     rdfs:label ?cuisineName .
            ?dish rdf:type foodon:00001463 ;
                  fk:belongsTo ?cuisine .
        }}
        GROUP BY ?cuisine ?cuisineName
        ORDER BY DESC(?dishCount)
        """
        return self.conn.query(query)
    
    def find_related_dishes(self, dish_name):
        query = f"""
        {self.prefixes}
        SELECT ?relatedDish (COUNT(?sharedIng) AS ?sharedCount) WHERE {{
            ?dish rdfs:label "{dish_name}" .
            ?dish foodon:00001311 ?sharedIng .
            ?related rdf:type foodon:00001463 ;
                     foodon:00001311 ?sharedIng ;
                     rdfs:label ?relatedDish .
            FILTER(?related != ?dish)
        }}
        GROUP BY ?related ?relatedDish
        ORDER BY DESC(?sharedCount)
        LIMIT 5
        """
        return self.conn.query(query)
    
    def find_ingredients_for_dish(self, dish_name):
        query = f"""
        {self.prefixes}
        SELECT ?ingredientName WHERE {{
            ?dish rdfs:label "{dish_name}" .
            ?dish foodon:00001311 ?ingredient .
            ?ingredient rdfs:label ?ingredientName .
        }}
        """
        return self.conn.query(query)
    
    def close(self):
        self.conn = None

if __name__ == "__main__":
    q = FoodKGQueryInterface()
    print("\nCuisine Statistics:")
    results = q.get_cuisine_stats()
    if results and 'results' in results:
        for binding in results['results']['bindings']:
            cuisine = binding.get('cuisineName', {}).get('value', 'Unknown')
            count = binding.get('dishCount', {}).get('value', '0')
            print(f"  {cuisine}: {count} dishes")
    q.close()

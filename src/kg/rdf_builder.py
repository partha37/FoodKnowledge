from rdflib import Graph, Namespace, Literal, URIRef, RDF, RDFS, OWL
from config.rdf_config import RDFConfig, GraphDBConnection
from config.schema import FoodKnowledgeGraphSchemaRDF
import uuid

class FoodRDFBuilder:
    def __init__(self, connection=None):
        self.config = RDFConfig()
        self.conn = connection or GraphDBConnection()
        self.graph = self.conn.graph
        self._init_ontology()
    
    def _init_ontology(self):
        """Initialize with FOODON-aligned food ontology classes and properties"""
        # Core classes aligned with FOODON
        self.CUISINE_CLASS = self.config.FK.Cuisine
        # FOODON URIs need to be constructed properly
        self.DISH_CLASS = URIRef("http://purl.obolibrary.org/obo/FOODON_00001463")
        self.INGREDIENT_CLASS = URIRef("http://purl.obolibrary.org/obo/FOODON_00001002")
        self.REGION_CLASS = self.config.FK.Region
        
        # Properties
        self.BELONGS_TO = self.config.FK.belongsTo
        self.HAS_INGREDIENT = URIRef("http://purl.obolibrary.org/obo/FOODON_00001311")
        self.HAS_ORIGIN = self.config.FK.hasOrigin
        self.HAS_COURSE = self.config.FK.hasCourse
        self.HAS_DIETARY = self.config.FK.hasDietary
        self.HAS_SPICE_LEVEL = self.config.FK.hasSpiceLevel
        self.HAS_METHOD = self.config.FK.hasMethod
        
        # Add schema labels
        self.graph.add((self.config.FK.Cuisine, RDFS.label, Literal("Cuisine")))
        self.graph.add((self.DISH_CLASS, RDFS.label, Literal("Dish")))
        self.graph.add((self.INGREDIENT_CLASS, RDFS.label, Literal("Ingredient")))
        self.graph.add((self.config.FK.Region, RDFS.label, Literal("Region")))
    
    def _uri(self, base, name):
        """Create a safe URI for an entity"""
        safe_name = "".join(c for c in name.title() if c.isalnum())
        return URIRef(f"{base}{safe_name}")
    
    def add_cuisine(self, name, properties=None):
        uri = self._uri(str(self.config.FK), f"Cuisine_{name}")
        self.graph.add((uri, RDF.type, self.config.FK.Cuisine))
        self.graph.add((uri, RDFS.label, Literal(name)))
        self.graph.add((uri, self.config.SCHEMA.name, Literal(name)))
        
        if properties:
            for key, value in properties.items():
                self.graph.add((uri, self.config.FK[key], Literal(value)))
        return uri
    
    def add_dish(self, name, cuisine_uri=None, properties=None):
        uri = self._uri(str(self.config.FK), f"Dish_{name}")
        self.graph.add((uri, RDF.type, self.DISH_CLASS))
        self.graph.add((uri, RDFS.label, Literal(name)))
        self.graph.add((uri, self.config.SCHEMA.name, Literal(name)))
        
        if cuisine_uri:
            self.graph.add((uri, self.BELONGS_TO, cuisine_uri))
        
        if properties:
            for key, value in properties.items():
                if key == 'description':
                    self.graph.add((uri, self.config.SCHEMA.description, Literal(value)))
                elif key == 'source_url':
                    self.graph.add((uri, self.config.SCHEMA.url, Literal(value)))
        return uri
    
    def add_ingredient(self, name, properties=None):
        uri = self._uri(str(self.config.FK), f"Ingredient_{name}")
        self.graph.add((uri, RDF.type, self.INGREDIENT_CLASS))
        self.graph.add((uri, RDFS.label, Literal(name)))
        self.graph.add((uri, self.config.SCHEMA.name, Literal(name)))
        
        if properties:
            for key, value in properties.items():
                self.graph.add((uri, self.config.FK[key], Literal(value)))
        return uri
    
    def add_region(self, name, properties=None):
        uri = self._uri(str(self.config.FK), f"Region_{name}")
        self.graph.add((uri, RDF.type, self.config.FK.Region))
        self.graph.add((uri, RDFS.label, Literal(name)))
        return uri
    
    def link_dish_ingredient(self, dish_uri, ingredient_uri, quantity=None):
        self.graph.add((dish_uri, self.HAS_INGREDIENT, ingredient_uri))
        if quantity:
            self.graph.add((dish_uri, self.config.FK.quantity, Literal(quantity)))
    
    def link_dish_cuisine(self, dish_uri, cuisine_uri):
        self.graph.add((dish_uri, self.BELONGS_TO, cuisine_uri))
    
    def link_dish_region(self, dish_uri, region_uri):
        self.graph.add((dish_uri, self.HAS_ORIGIN, region_uri))
    
    def serialize(self, format='turtle'):
        return self.graph.serialize(format=format)
    
    def save_to_file(self, filename='food_knowledge.ttl'):
        data = self.serialize()
        with open(f"data/processed/{filename}", 'w') as f:
            f.write(data)
        return filename
    
    def load_to_graphdb(self):
        return self.conn.load_graph_to_graphdb(self.graph)
    
    def clear(self):
        self.graph = Graph()
        self.conn.clear_graph()
        self._init_ontology()
    
    def close(self):
        self.conn = None

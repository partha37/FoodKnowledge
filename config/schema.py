from rdflib import Namespace, RDF, RDFS, Literal, URIRef

class FoodKnowledgeGraphSchemaRDF:
    """RDF Schema using FOODON ontology alignment"""
    
    # Namespaces
    FOODON = Namespace("http://purl.obolibrary.org/obo/FOODON_")
    FK = Namespace("http://foodknowledge.org/ontology/")
    SCHEMA = Namespace("http://schema.org/")
    DCT = Namespace("http://purl.org/dc/terms/")
    
    # RDF Classes (aligned with FOODON)
    CLASSES = {
        "Cuisine": FK.Cuisine,
        "Dish": URIRef("http://purl.obolibrary.org/obo/FOODON_00001463"),
        "Ingredient": URIRef("http://purl.obolibrary.org/obo/FOODON_00001002"),
        "Region": FK.Region,
        "CookingMethod": FK.CookingMethod,
        "Course": FK.Course,
        "DietaryRestriction": FK.DietaryRestriction,
        "SpiceLevel": FK.SpiceLevel,
        "FlavorProfile": FK.FlavorProfile
    }
    
    # RDF Properties
    PROPERTIES = {
        "belongsTo": FK.belongsTo,
        "hasIngredient": URIRef("http://purl.obolibrary.org/obo/FOODON_00001311"),
        "hasOrigin": FK.hasOrigin,
        "hasCourse": FK.hasCourse,
        "hasDietary": FK.hasDietary,
        "hasSpiceLevel": FK.hasSpiceLevel,
        "hasFlavor": FK.hasFlavor,
        "hasMethod": FK.hasMethod,
        "requiresEquipment": FK.requiresEquipment,
        "pairsWith": FK.pairsWith,
        "similarTo": FK.similarTo
    }
    
    # SPARQL Index Creation Queries (GraphDB doesn't use CREATE INDEX like Neo4j)
    INDEX_QUERIES = [
        # GraphDB automatically indexes, but we can add explicit statements
        """PREFIX fk: <http://foodknowledge.org/ontology/>
        PREFIX foodon: <http://purl.obolibrary.org/obo/FOODON_>
        INSERT DATA {
            fk:Cuisine rdfs:label "Cuisine" .
            foodon:00001463 rdfs:label "Dish" .
            foodon:00001002 rdfs:label "Ingredient" .
            fk:Region rdfs:label "Region" .
        }"""
    ]
    
    @classmethod
    def get_class_uri(cls, class_name):
        return cls.CLASSES.get(class_name)
    
    @classmethod
    def get_property_uri(cls, property_name):
        return cls.PROPERTIES.get(property_name)

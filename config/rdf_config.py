from rdflib import Graph, Namespace, Literal, URIRef, RDF, RDFS
import os
from dotenv import load_dotenv
from SPARQLWrapper import SPARQLWrapper, JSON
import requests

load_dotenv()

class RDFConfig:
    # FOODON ontology namespace
    FOODON = Namespace("http://purl.obolibrary.org/obo/FOODON_")
    
    # Custom namespace for our food knowledge graph
    FK = Namespace("http://foodknowledge.org/ontology/")
    
    # Common vocabularies
    SCHEMA = Namespace("http://schema.org/")
    DCT = Namespace("http://purl.org/dc/terms/")
    
    # Prefixes for SPARQL queries
    PREFIXES = """
    PREFIX foodon: <http://purl.obolibrary.org/obo/FOODON_>
    PREFIX fk: <http://foodknowledge.org/ontology/>
    PREFIX schema: <http://schema.org/>
    PREFIX dct: <http://purl.org/dc/terms/>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    """

class GraphDBConnection:
    def __init__(self, endpoint=None, repo_name="foodkg"):
        self.base_url = endpoint or os.getenv("GRAPHDB_URL", "http://localhost:7200")
        self.repo_name = repo_name
        self.query_endpoint = f"{self.base_url}/repositories/{repo_name}/sparql"
        self.update_endpoint = f"{self.base_url}/repositories/{repo_name}/sparql"
        self.statements_endpoint = f"{self.base_url}/repositories/{repo_name}/statements"
        
        self.sparql = SPARQLWrapper(self.query_endpoint)
        self.sparql.setReturnFormat(JSON)
        
        # For local RDF graph operations
        self.graph = Graph()
        self._bind_namespaces()
    
    def _bind_namespaces(self):
        self.graph.bind("foodon", RDFConfig.FOODON)
        self.graph.bind("fk", RDFConfig.FK)
        self.graph.bind("schema", RDFConfig.SCHEMA)
        self.graph.bind("dct", RDFConfig.DCT)
    
    def query(self, sparql_query):
        try:
            self.sparql.setQuery(sparql_query)
            results = self.sparql.query()
            return results.convert()
        except Exception as e:
            print(f"SPARQL query error: {e}")
            return None
    
    def update(self, sparql_update):
        try:
            response = requests.post(
                self.update_endpoint,
                data={"update": sparql_update},
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            return response.status_code == 200
        except Exception as e:
            print(f"SPARQL update error: {e}")
            return False
    
    def load_graph_to_graphdb(self, graph_data=None, format='turtle'):
        g = graph_data or self.graph
        try:
            data = g.serialize(format=format)
            response = requests.post(
                self.statements_endpoint,
                data=data,
                headers={"Content-Type": "text/turtle"}
            )
            return response.status_code in [200, 201, 204]
        except Exception as e:
            print(f"Load graph error: {e}")
            return False
    
    def clear_graph(self):
        query = "CLEAR DEFAULT"
        return self.update(query)
    
    def create_repository(self):
        """Create repository in GraphDB if not exists"""
        # GraphDB repository creation via REST API
        config = f"""
        @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
        @prefix rep: <http://www.openrdf.org/config/repository#>.
        @prefix sail: <http://www.openrdf.org/config/sail#>.
        @prefix grph: <http://www.openrdf.org/config/sail/graphdb#>.
        
        [] a rep:Repository;
            rep:repositoryID "{self.repo_name}";
            rep:repositoryImpl [
                rep:repositoryType "graphdb:FreeSail";
                sail:sailType "graphdb:FreeSail";
            ].
        """
        try:
            response = requests.put(
                f"{self.base_url}/rest/repositories/{self.repo_name}",
                data=config,
                headers={"Content-Type": "text/turtle"}
            )
            return response.status_code in [200, 201, 204]
        except Exception as e:
            print(f"Repository creation error: {e}")
            return False

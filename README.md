# Food Knowledge Graph (GraphDB + RDF)

A comprehensive knowledge graph system for extracting and organizing food knowledge from multiple cuisine types using **GraphDB** (RDF triple store) and **FOODON ontology** alignment.

## Architecture

- **Knowledge Graph**: GraphDB (RDF/Semantic Web)
- **Ontology**: FOODON (Food Ontology) + custom OWL
- **Data Sources**: Wikipedia, recipe websites, cuisine-specific sources
- **Processing**: NLP-based ingredient extraction, RDF/OWL entity normalization
- **Query Language**: SPARQL

## Why GraphDB + RDF?

- **Semantic Interoperability**: RDF is a W3C standard for linked data
- **FOODON Alignment**: Compatible with the Food Ontology (http://purl.obolibrary.org/obo/FOODON_)
- **OWL Reasoning**: GraphDB supports OWL 2 RL reasoning for semantic inference
- **Linked Data**: Easy integration with DBpedia, Wikidata, and other RDF datasets
- **Free Version**: GraphDB Free edition available for development

## Schema (RDF/OWL)

### Classes (aligned with FOODON)
- `foodon:00001463` - Food Product (Dish)
- `foodon:00001002` - Food Ingredient
- `fk:Cuisine` - Cuisine type
- `fk:Region` - Geographic origin
- `fk:CookingMethod`, `fk:Course`, `fk:DietaryRestriction`

### Properties
- `foodon:00001311` - has ingredient
- `fk:belongsTo` - dish to cuisine
- `fk:hasOrigin` - dish/ingredient to region
- `fk:hasCourse`, `fk:hasDietary`, `fk:hasSpiceLevel`

## Setup

### 1. Install Prerequisites
- Python 3.8+
- Docker Desktop (for GraphDB)

### 2. Install Python Dependencies
```bash
python install.py
```
Or manually:
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 3. Start GraphDB
```bash
docker-compose up -d graphdb
```
GraphDB will be available at http://localhost:7200

### 4. Create Repository
The `install.py` script will create a repository named `foodkg`. 
Or manually in GraphDB Workbench: Create new repository → name: `foodkg`

### 5. Run the Application
```bash
python main.py
```
Choose option 1 to run the full pipeline (scrape + build RDF KG)

## Usage

### Interactive Menu
1. **Run Full Pipeline** - Scrapes Wikipedia for cuisine data and builds RDF triples
2. **Query Interface** - SPARQL queries for dishes, ingredients, cuisines
3. **Export RDF Data** - Save to Turtle format
4. **Check GraphDB Status** - Verify connection

### Sample SPARQL Queries
```sparql
# Find all Indian dishes
PREFIX foodon: <http://purl.obolibrary.org/obo/FOODON_>
PREFIX fk: <http://foodknowledge.org/ontology/>
SELECT ?dish WHERE {
    ?cuisine rdfs:label "Indian" .
    ?dish rdf:type foodon:00001463 ;
          fk:belongsTo ?cuisine .
}

# Find dishes with specific ingredient
PREFIX foodon: <http://purl.obolibrary.org/obo/FOODON_>
SELECT ?dish WHERE {
    ?ingredient rdfs:label "rice" .
    ?dish foodon:00001311 ?ingredient .
}
```

## Project Structure
```
src/
  scrapers/          - Wikipedia and cuisine-specific scrapers
  kg/
    rdf_builder.py   - RDF triple generation with FOODON alignment
  utils/
    base_scraper.py  - Base scraper class
    processor.py     - NLP processing (spaCy)
  pipeline.py       - Main orchestration
  query_interface.py - SPARQL query tools
config/
  rdf_config.py     - GraphDB connection + RDF namespaces
  schema.py         - RDF/OWL schema definitions
```

## Supported Cuisines
- Indian
- Chinese
- Western
- Arabic
- Australian
- Continental
- (Extensible to any cuisine)

## Output Formats
- **Turtle (.ttl)** - Human-readable RDF format
- **GraphDB Repository** - Queryable via SPARQL endpoint
- **Linked Data** - Compatible with semantic web standards

## Future Enhancements
- Add more data sources (recipe sites, food blogs)
- Integrate with DBpedia/Wikidata for richer entity linking
- Add OWL reasoning rules for dietary inference
- Build web UI for KG exploration
- Add support for more food ontologies (LanguaL, FoodWiki)

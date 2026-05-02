import os
import sys
import subprocess
import platform

def check_python():
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("ERROR: Python 3.8+ required")
        return False
    return True

def install_dependencies():
    print("\nInstalling Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        return False

def download_spacy_model():
    print("\nDownloading spaCy model...")
    try:
        subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
        print("spaCy model downloaded!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error downloading spaCy model: {e}")
        return False

def check_docker():
    print("\nChecking Docker installation...")
    try:
        result = subprocess.run(["docker", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  ✓ Docker installed: {result.stdout.strip()}")
            return True
        else:
            print("  ✗ Docker not found")
            return False
    except FileNotFoundError:
        print("  ✗ Docker not installed")
        print("  Install Docker Desktop from: https://www.docker.com/products/docker-desktop/")
        return False

def start_graphdb():
    print("\nStarting GraphDB with Docker...")
    try:
        # Check if already running
        result = subprocess.run(["docker", "ps", "-q", "-f", "name=food-kg-graphdb"], capture_output=True, text=True)
        if result.stdout.strip():
            print("  GraphDB container already running!")
            return True
        
        # Start with docker-compose
        print("  Starting GraphDB via docker-compose...")
        subprocess.check_call(["docker-compose", "up", "-d", "graphdb"])
        print("  ✓ GraphDB starting at http://localhost:7200")
        print("  Waiting for GraphDB to be ready...")
        
        # Wait for GraphDB to be ready
        import time
        for i in range(30):
            try:
                import requests
                r = requests.get("http://localhost:7200/rest/repositories", timeout=2)
                if r.status_code == 200:
                    print("  ✓ GraphDB is ready!")
                    return True
            except:
                pass
            time.sleep(2)
            print(f"    Waiting... ({i+1}/30)")
        
        print("  ⚠ GraphDB may still be starting. Check http://localhost:7200")
        return True
    except Exception as e:
        print(f"  ✗ Error starting GraphDB: {e}")
        return False

def create_graphdb_repo():
    print("\nCreating GraphDB repository 'foodkg'...")
    try:
        import requests
        config = """@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix rep: <http://www.openrdf.org/config/repository#>.
@prefix sail: <http://www.openrdf.org/config/sail#>.
@prefix grph: <http://www.openrdf.org/config/sail/graphdb#>.

[] a rep:Repository;
    rep:repositoryID "foodkg";
    rep:repositoryImpl [
        rep:repositoryType "graphdb:FreeSail";
        sail:sailType "graphdb:FreeSail";
    ]."""
        
        response = requests.put(
            "http://localhost:7200/rest/repositories/foodkg",
            data=config,
            headers={"Content-Type": "text/turtle"}
        )
        if response.status_code in [200, 201, 204]:
            print("  ✓ Repository 'foodkg' created!")
            return True
        else:
            print(f"  ⚠ Repository may already exist (status: {response.status_code})")
            return True
    except Exception as e:
        print(f"  ✗ Error creating repository: {e}")
        return False

def main():
    print("="*50)
    print("Food Knowledge Graph (GraphDB + RDF) - Setup")
    print("="*50)
    
    if not check_python():
        sys.exit(1)
    
    if not install_dependencies():
        print("\nTrying alternative installation method...")
        os.system("pip install rdflib SPARQLWrapper requests beautifulsoup4 lxml pandas python-dotenv wikipedia-api")
    
    download_spacy_model()
    
    docker_available = check_docker()
    if docker_available:
        start_graphdb()
        create_graphdb_repo()
    
    print("\n" + "="*50)
    print("Setup complete!")
    print("="*50)
    print("\nNext steps:")
    if not docker_available:
        print("1. Install Docker Desktop: https://www.docker.com/products/docker-desktop/")
        print("2. Run: docker-compose up -d graphdb")
    else:
        print("1. GraphDB should be running at http://localhost:7200")
    print("2. Run: python main.py")
    print("3. Choose option 1 to build the Knowledge Graph")
    print("="*50)

if __name__ == "__main__":
    main()

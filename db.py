import chromadb
from chromadb import Collection

client = chromadb.Client()

class DB:
    def __init__(self, collection_key: str):
        self.collection = client.create_collection(collection_key)
    
    def store_content(self, content:str, id:str):
        if not (content and id):
            print("WARNING: tried storing to db with missing content, id or name")
            return
        try:
            self.collection.add(
                ids=[id],
                documents=[content],
            )
        except Exception as error:
            # capture the exception object correctly and log it
            print(f"ERROR: Unexpected error trying to store content with id: {id}: {error}")

    def query(self, query_texts:list[str], n_results:int=3) -> list[str]:
        try:
            return self.collection.query(
                query_texts=query_texts, # Chroma will embed this for you
                n_results=n_results # how many results to return
            )
        except Exception as error:
            print(f"ERROR: Unexpected error trying to query db with query: ", query_texts, error)
            return {"ids": [], "documents": []}

        

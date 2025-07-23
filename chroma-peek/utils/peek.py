import chromadb 
import pandas as pd

class ChromaPeek:
    def __init__(self, path):
        self.client = chromadb.PersistentClient(path)

    ## function that returs all collection's name
    def get_collections(self):
        collections = []

        for i in self.client.list_collections():
            collections.append(i.name)
        
        return collections
    
    ## function to return documents/ data inside the collection
    def get_collection_data(self, collection_name, dataframe=False):
        data = self.client.get_collection(name=collection_name).get()
        if dataframe:
            # Handle different array lengths by normalizing the data
            normalized_data = {}
            max_length = 0
            
            # Find the maximum length among all arrays
            for key, value in data.items():
                if value is not None and isinstance(value, list):
                    max_length = max(max_length, len(value))
            
            # Normalize all arrays to the same length
            for key, value in data.items():
                if value is None:
                    normalized_data[key] = [None] * max_length
                elif isinstance(value, list):
                    # Pad shorter lists with None values
                    padded_list = value + [None] * (max_length - len(value))
                    normalized_data[key] = padded_list
                else:
                    normalized_data[key] = [value] * max_length
            
            return pd.DataFrame(normalized_data)
        return data
    
    ## function to query the selected collection
    def query(self, query_str, collection_name, k=3, dataframe=False):
        collection = self.client.get_collection(collection_name)
        res = collection.query(
            query_texts=[query_str], n_results=min(k, len(collection.get()))
        )
        out = {}
        for key, value in res.items():
            if value:
                out[key] = value[0]
            else:
                out[key] = value
        if dataframe:
            # Apply the same normalization logic for query results
            normalized_data = {}
            max_length = 0
            
            # Find the maximum length among all arrays
            for key, value in out.items():
                if value is not None and isinstance(value, list):
                    max_length = max(max_length, len(value))
            
            # Normalize all arrays to the same length
            for key, value in out.items():
                if value is None:
                    normalized_data[key] = [None] * max_length
                elif isinstance(value, list):
                    # Pad shorter lists with None values
                    padded_list = value + [None] * (max_length - len(value))
                    normalized_data[key] = padded_list
                else:
                    normalized_data[key] = [value] * max_length
            
            return pd.DataFrame(normalized_data)
        return out
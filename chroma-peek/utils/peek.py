import chromadb
import pandas as pd


class ChromaPeek:
    def __init__(self, path):
        self.client = chromadb.PersistentClient(path)

    def get_collections(self):
        return [
            c.name for c in self.client.list_collections() if getattr(c, "name", None)
        ]

    def get_collection_data(
        self, collection_name, dataframe=False, include_embeddings=False
    ):
        collection = self.client.get_collection(name=collection_name)

        include = ["documents", "metadatas", "uris"]
        if include_embeddings:
            include.append("embeddings")

        payload = collection.get(include=include)

        if not dataframe:
            return payload

        records = []
        ids = payload.get("ids", [])
        for i, id_ in enumerate(ids):
            row = {
                "id": id_,
                "document": payload.get("documents", [None] * len(ids))[i]
                if i < len(payload.get("documents", []))
                else None,
                "uri": payload.get("uris", [None] * len(ids))[i]
                if i < len(payload.get("uris", []))
                else None,
            }
            if include_embeddings:
                row["embedding"] = (
                    payload.get("embeddings", [None] * len(ids))[i]
                    if i < len(payload.get("embeddings", []))
                    else None
                )

            meta = (
                payload.get("metadatas", [None] * len(ids))[i]
                if i < len(payload.get("metadatas", []))
                else None
            )
            if isinstance(meta, dict):
                for k, v in meta.items():
                    row[f"meta.{k}"] = v

            records.append(row)

        return pd.json_normalize(records)

    def query(self, query_str, collection_name, k=3, dataframe=False):
        collection = self.client.get_collection(collection_name)

        try:
            total = collection.count()
        except Exception:
            ids_only = collection.get(include=["ids"]).get("ids", [])
            total = len(ids_only)

        n_results = max(1, min(int(k), int(total)))

        res = collection.query(query_texts=[query_str], n_results=n_results)

        out = {}
        for key, value in res.items():
            out[key] = value[0] if isinstance(value, list) and value else value

        if dataframe:
            return pd.DataFrame(out)
        return out

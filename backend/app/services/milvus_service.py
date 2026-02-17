from pymilvus import connections, FieldSchema, CollectionSchema, DataType, Collection, utility
from app.core.config import settings
import dashscope
from dashscope import TextEmbedding
from typing import List, Dict, Any

class MilvusService:
    def __init__(self):
        self.host = settings.MILVUS_HOST
        self.port = settings.MILVUS_PORT
        self.collection_name = settings.MILVUS_COLLECTION
        self.dim = 1536  # Qwen embedding dimension is usually 1536 for text-embedding-v2
        self._connect()

    def _connect(self):
        try:
            connections.connect("default", host=self.host, port=self.port)
            if not utility.has_collection(self.collection_name):
                self._create_collection()
        except Exception as e:
            print(f"Failed to connect to Milvus: {e}")

    def _create_collection(self):
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="kb_id", dtype=DataType.INT64),
            FieldSchema(name="doc_id", dtype=DataType.INT64),
            FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=65535),
            FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=self.dim)
        ]
        schema = CollectionSchema(fields, "Knowledge base collection")
        collection = Collection(self.collection_name, schema)
        
        # Create index
        index_params = {
            "metric_type": "L2",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 1024}
        }
        collection.create_index(field_name="vector", index_params=index_params)

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        dashscope.api_key = settings.DASHSCOPE_API_KEY
        resp = TextEmbedding.call(
            model=TextEmbedding.Models.text_embedding_v2,
            input=texts
        )
        if resp.status_code == 200:
            return [item['embedding'] for item in resp.output['embeddings']]
        else:
            raise Exception(f"Failed to get embeddings: {resp.message}")

    def insert_chunks(self, kb_id: int, doc_id: int, chunks: List[str]):
        embeddings = self.get_embeddings(chunks)
        collection = Collection(self.collection_name)
        data = [
            [kb_id] * len(chunks),
            [doc_id] * len(chunks),
            chunks,
            embeddings
        ]
        collection.insert(data)
        collection.flush()

    def search(self, kb_ids: List[int], query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        query_vector = self.get_embeddings([query])[0]
        collection = Collection(self.collection_name)
        collection.load()
        
        expr = f"kb_id in {kb_ids}"
        search_params = {"metric_type": "L2", "params": {"nprobe": 10}}
        
        results = collection.search(
            data=[query_vector],
            anns_field="vector",
            param=search_params,
            limit=top_k,
            expr=expr,
            output_fields=["text", "kb_id", "doc_id"]
        )
        
        hits = []
        for hit in results[0]:
            hits.append({
                "text": hit.entity.get("text"),
                "kb_id": hit.entity.get("kb_id"),
                "doc_id": hit.entity.get("doc_id"),
                "score": hit.score
            })
        return hits

    def delete_by_doc_id(self, doc_id: int):
        collection = Collection(self.collection_name)
        collection.delete(f"doc_id == {doc_id}")

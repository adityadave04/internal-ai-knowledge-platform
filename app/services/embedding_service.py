from sentence_transformers import SentenceTransformer


class EmbeddingService:

    _model = None

    @classmethod
    def get_model(cls):

        if cls._model is None:

            print("loading embedding model...")

            cls._model = SentenceTransformer(
                "sentence-transformers/all-MiniLM-L6-v2"
            )

        return cls._model


    @classmethod
    def generate_embedding(cls, text: str):

        model = cls.get_model()

        embedding = model.encode(text)

        return embedding.tolist()
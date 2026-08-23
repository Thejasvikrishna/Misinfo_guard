import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

def create_initial_index():
    news_data = [
        "ಬೆಂಗಳೂರಿನಲ್ಲಿ ಕುಡಿಯುವ ನೀರಿನ ಅಭಾವವಿಲ್ಲ ಎಂದು ಸರ್ಕಾರ ಘೋಷಿಸಿದೆ.",
        "The viral video of the building collapse is from 2019, not today.",
        "Weather department confirms no official holiday for Bengaluru this week.",
        "ಬೆಂಗಳೂರು ಮಳೆಯ ಬಗ್ಗೆ ಸುಳ್ಳು ಸುದ್ದಿ ಹರಡಬೇಡಿ, ಯಾವುದೇ ರಜೆ ಘೋಷಿಸಿಲ್ಲ."
    ]
    embeddings = model.encode(news_data)
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(np.array(embeddings).astype('float32'))
    faiss.write_index(index, "misinfo_index.bin")
    print("✅ Index Created!")

if __name__ == "__main__":
    create_initial_index()
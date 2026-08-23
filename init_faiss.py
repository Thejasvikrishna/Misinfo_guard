# pyrefly: ignore [missing-import]
import faiss
import numpy as np
# pyrefly: ignore [missing-import]
from sentence_transformers import SentenceTransformer

print("--- Loading Model... ---")
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

# ──────────────────────────────────────────────────
# This MUST match the knowledge_base in ai_engine.py
# ──────────────────────────────────────────────────
sentences = [
    "Government sources confirm no military conflict between India and Iran as of 2026.",
    "ಬೆಂಗಳೂರಿನಲ್ಲಿ ಕುಡಿಯುವ ನೀರಿನ ಅಭಾವವಿಲ್ಲ ಎಂದು ಜಲಮಂಡಳಿ ಸ್ಪಷ್ಟಪಡಿಸಿದೆ.",
    "बेंगलुरु में भारी बारिश के कारण स्कूलों में छुट्टी की कोई आधिकारिक घोषणा नहीं हुई है।",
    "Viral videos claiming a bridge collapse in Mumbai are identified as old footage from 2019."
]

print(f"--- Encoding {len(sentences)} sentences... ---")
embeddings = model.encode(sentences)

# Get vector dimension
dimension = embeddings.shape[1]
print(f"--- Index Dimension: {dimension} ---")

# Create FAISS index
try:
    index = faiss.IndexFlatL2(dimension)
    embeddings = np.array(embeddings).astype('float32')
    index.add(embeddings)

    faiss.write_index(index, "misinfo_index.bin")
    print(f"✅ Successfully created misinfo_index.bin with {index.ntotal} vectors!")

except Exception as e:
    print(f"❌ Failed to create index: {e}")
"""python rag.py "error text"   -> show the most relevant runbooks"""
import glob
import sys

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def retrieve(query, k=2):
    paths = sorted(glob.glob("runbooks/*.md"))
    documents = []
    for path in paths:
        with open(path, encoding="utf-8") as file:
            documents.append(file.read())

    vectorizer = TfidfVectorizer()
    matrix = vectorizer.fit_transform(documents)
    scores = cosine_similarity(vectorizer.transform([query]), matrix)[0]
    ranked = sorted(zip(scores, paths, documents), reverse=True)
    return ranked[:k]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    for score, path, _ in retrieve(sys.argv[1]):
        print(f"{score:.2f}  {path}")

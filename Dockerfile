# QuranLLM — image de déploiement
#
# Deux partis pris, tous deux dictés par la machine cible : le VPS Qalam tourne
# déjà à ~1,8x sa capacité CPU (voir BACKLOG central du 2026-09-10).
#
#   1. PyTorch est installé depuis l'index CPU. Les roues par défaut embarquent
#      les bibliothèques CUDA — près de 2 Go inutiles sur un serveur sans GPU.
#   2. Aucun modèle n'est téléchargé à la construction. Le RAG s'appuie sur la
#      base ChromaDB déjà versionnée (Git LFS), et la page « réflexion » appelle
#      un Ollama distant. L'image reste donc légère et démarre vite.

FROM python:3.11-slim

# libgomp1 : requis par PyTorch. libsndfile1 et ffmpeg : requis par librosa et
# torchaudio pour la récitation et l'analyse du tajwid.
RUN apt-get update && apt-get install -y --no-install-recommends \
        libgomp1 \
        libsndfile1 \
        ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Les dépendances d'abord : cette couche est mise en cache tant que
# requirements.txt ne bouge pas, ce qui évite de retélécharger PyTorch à chaque
# modification du code.
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir \
        --extra-index-url https://download.pytorch.org/whl/cpu \
        -r requirements.txt

COPY . .

# Streamlit écrit ses métriques d'usage et son cache ici ; sans HOME défini il
# tente d'écrire dans /, ce qui échoue en conteneur non-root.
ENV HOME=/app \
    STREAMLIT_SERVER_PORT=8501 \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

EXPOSE 8501

# Le healthcheck vise l'endpoint interne de Streamlit, pas la page d'accueil :
# celle-ci charge les modèles et mettrait plusieurs secondes à répondre.
HEALTHCHECK --interval=30s --timeout=5s --start-period=90s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=4).status==200 else 1)"

CMD ["streamlit", "run", "app.py"]

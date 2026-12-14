# Stage 1: build POS-tagged word lists (Scrabble lists + WordNet)
FROM python:3.12-alpine AS words
RUN pip install --no-cache-dir nltk==3.9.1 \
 && python -m nltk.downloader -d /nltk_data wordnet \
 && cd /nltk_data/corpora && unzip -q wordnet.zip
COPY data/ /build/data/
COPY tools/fetch_lists.py tools/build_words.py /build/
# the Scrabble lists are copyrighted, so they are downloaded here rather than kept in the repo
RUN python /build/fetch_lists.py /build/data \
 && mkdir /build/lists && NLTK_DATA=/nltk_data python /build/build_words.py /build/data /build/lists

# Stage 2: the app
FROM python:3.12-alpine
RUN pip install --no-cache-dir fastapi==0.115.6 "uvicorn[standard]==0.34.0" numpy==2.2.1
WORKDIR /app
COPY --from=words /build/lists /app/lists
COPY app/ /app/
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]

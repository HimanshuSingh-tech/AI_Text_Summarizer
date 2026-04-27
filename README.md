# AI Text Summarizer

An extractive text summarizer built with Python and NLTK.
No machine-learning models needed.

## Install dependency

```
pip install nltk
```

NLTK data (`punkt_tab`, `stopwords`) is downloaded automatically on first run.

## Usage

```bash
# Interactive paste mode
python summarizer.py

# Summarise a file (default: 3 sentences)
python summarizer.py --file sample.txt

# Choose summary length
python summarizer.py --file sample.txt --sentences 2
```

## How it works

| Step | Action |
|------|--------|
| 1 | Accept text from stdin or `--file` argument |
| 2 | Preprocess: lowercase, strip punctuation, drop stopwords |
| 3 | Tokenise into sentences and words with NLTK |
| 4 | Compute normalised word frequencies |
| 5 | Score each sentence (sum of word frequencies, capped at 40 words) |
| 6 | Select top-N highest-scoring sentences |
| 7 | Output original text + summary |

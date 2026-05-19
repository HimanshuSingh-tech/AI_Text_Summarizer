import sys, argparse
import string
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize

import os

def _ensure_nltk_resources():
    nltk_data_dir = os.environ.get('NLTK_DATA', '/tmp/nltk_data')
    if not os.path.exists(nltk_data_dir):
        os.makedirs(nltk_data_dir)
    nltk.data.path.append(nltk_data_dir)
    try:
        nltk.data.find('tokenizers/punkt_tab')
    except LookupError:
        nltk.download('punkt_tab', download_dir=nltk_data_dir)
    try:
        nltk.data.find('corpora/stopwords')
    except LookupError:
        nltk.download('stopwords', download_dir=nltk_data_dir)

def summarise(text, n=3):
    """
    Generate an extractive summary using NLTK.
    """
    if not text.strip():
        return ""
        
    _ensure_nltk_resources()
    
    stop_words = set(stopwords.words("english"))
    words = word_tokenize(text)
    
    # Compute normalized word frequencies
    freq_table = dict()
    for word in words:
        word = word.lower()
        if word in stop_words or word in string.punctuation:
            continue
        if word in freq_table:
            freq_table[word] += 1
        else:
            freq_table[word] = 1
            
    # Normalize frequencies
    if freq_table:
        max_freq = max(freq_table.values())
        for word in freq_table:
            freq_table[word] = freq_table[word] / max_freq
            
    sentences = sent_tokenize(text)
    
    # Score sentences
    sentence_scores = dict()
    for sentence in sentences:
        words_in_sentence = word_tokenize(sentence.lower())
        if len(words_in_sentence) > 40:
            continue
            
        for word in words_in_sentence:
            if word in freq_table:
                if sentence in sentence_scores:
                    sentence_scores[sentence] += freq_table[word]
                else:
                    sentence_scores[sentence] = freq_table[word]
                    
    # Select top N sentences
    top_sentences = sorted(sentence_scores, key=sentence_scores.get, reverse=True)[:n]
    
    # Keep the original order by checking against original text sentences
    summary = []
    for sentence in sentences:
        if sentence in top_sentences:
            summary.append(sentence)
            
    return " ".join(summary)


# Step 1: I/O helpers
def main():
    ap = argparse.ArgumentParser(description="NLP Text Summariser (NLTK)",
        epilog="Examples:\n  python summarizer.py\n  python summarizer.py --file sample.txt\n  python summarizer.py --file sample.txt --sentences 2")
    ap.add_argument("--file", "-f", metavar="PATH", help="Path to a plain-text file.")
    ap.add_argument("--sentences", "-s", type=int, default=3, metavar="N",
                    help="Sentences in the summary (default 3).")
    args = ap.parse_args()

    # Step 1: obtain the input text
    if args.file:
        try:
            text = open(args.file, encoding="utf-8-sig").read().strip()
        except FileNotFoundError:
            print("File not found: " + args.file)
            sys.exit(1)
    else:
        print("Paste your paragraph below. Press Enter twice when done:")
        print()
        lines = []
        while True:
            try:
                ln = input()
            except EOFError:
                break
            if ln == "" and lines and lines[-1] == "":
                break
            lines.append(ln)
        text = chr(10).join(lines).strip()

    if not text:
        print("No text provided. Exiting.")
        sys.exit(1)

    summary = summarise(text, n=args.sentences)

    bar = "-" * 65
    print()
    print(bar)
    print("  ORIGINAL TEXT")
    print(bar)
    print(text)
    print()
    print(bar)
    print("  SUMMARY (%d sentence(s) selected)" % args.sentences)
    print(bar)
    print(summary)
    print(bar)
    print()


if __name__ == "__main__":
    main()

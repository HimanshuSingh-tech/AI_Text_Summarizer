import sys, argparse

# Dummy function to maintain compatibility with app.py and server.py
def _ensure_nltk_resources():
    pass

_summarizer_pipeline = None

def get_pipeline():
    global _summarizer_pipeline
    if _summarizer_pipeline is None:
        from transformers import pipeline
        import logging
        import warnings
        warnings.filterwarnings("ignore")
        logging.getLogger("transformers").setLevel(logging.ERROR)
        print("Loading AI model for the first time. This may take a moment...", flush=True)
        # We use distilbart for a good balance of speed and quality
        _summarizer_pipeline = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")
    return _summarizer_pipeline

def summarise(text, n=3):
    """
    Generate an abstractive summary using Hugging Face Transformers.
    """
    if not text.strip():
        return ""
    
    # We map the UI "sentences" parameter (n) to max length in tokens.
    # Typically 1 sentence ~ 20 tokens.
    target_max = max(30, n * 25)
    target_min = max(5, n * 10)
    
    # Count words safely to prevent model from crashing on tiny texts
    input_length = len(text.split())
    if input_length < target_min:
        return text 
    
    target_max = min(target_max, input_length)
    target_min = min(target_min, int(input_length * 0.5))

    pipe = get_pipeline()
    try:
        result = pipe(text, max_length=target_max, min_length=target_min, do_sample=False)
        summary = result[0]['summary_text'].strip()
        # Ensure first letter is capitalized
        if summary:
            summary = summary[0].upper() + summary[1:]
        return summary
    except Exception as e:
        return f"Error computing summary: {str(e)}"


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

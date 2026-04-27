"""
app.py  -  NLP Text Summarizer  (Tkinter UI)
============================================
A modern desktop UI wrapping the summariser pipeline from summarizer.py.
Run with:  python app.py
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading

# ── Reuse the core summarisation logic from summarizer.py ────────────────
from summarizer import summarise, _ensure_nltk_resources

_ensure_nltk_resources()

# ── Colour palette (dark theme) ────────────────────────────────────────────
BG        = "#0f1117"   # main background
PANEL     = "#1a1d27"   # card / panel background
ACCENT    = "#6c63ff"   # purple accent
ACCENT2   = "#a78bfa"   # lighter purple for hover
TEXT      = "#e2e8f0"   # primary text
MUTED     = "#8892a4"   # muted / label text
INPUT_BG  = "#252836"   # text-area background
BORDER    = "#2e3248"   # border / separator
SUCCESS   = "#34d399"   # green for the summary panel
BTN_FG    = "#ffffff"

FONT_TITLE = ("Segoe UI", 18, "bold")
FONT_LABEL = ("Segoe UI", 10)
FONT_BODY  = ("Segoe UI", 11)
FONT_MONO  = ("Consolas", 10)
FONT_BTN   = ("Segoe UI", 11, "bold")


class SummarizerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("AI Text Summarizer")
        self.geometry("960x700")
        self.minsize(800, 580)
        self.configure(bg=BG)
        self._build_ui()

    # ── Layout ────────────────────────────────────────────────────────────
    def _build_ui(self):
        # ── Header ──
        header = tk.Frame(self, bg=PANEL, pady=14)
        header.pack(fill="x", padx=0)
        tk.Label(header, text="  AI Text Summarizer",
                 font=FONT_TITLE, bg=PANEL, fg=ACCENT).pack(side="left")
        tk.Label(header, text="Powered by NLTK  ",
                 font=FONT_LABEL, bg=PANEL, fg=MUTED).pack(side="right", padx=8)
        tk.Frame(self, bg=ACCENT, height=2).pack(fill="x")

        # ── Main content area ──
        content = tk.Frame(self, bg=BG)
        content.pack(fill="both", expand=True, padx=20, pady=16)
        content.columnconfigure(0, weight=1)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(1, weight=1)

        # Left column: input
        tk.Label(content, text="Input Text", font=FONT_LABEL,
                 bg=BG, fg=MUTED).grid(row=0, column=0, sticky="w", padx=4, pady=(0,4))
        self.input_text = tk.Text(content, font=FONT_BODY, bg=INPUT_BG, fg=TEXT,
                                  insertbackground=ACCENT, relief="flat",
                                  wrap="word", padx=10, pady=10,
                                  selectbackground=ACCENT,
                                  highlightbackground=BORDER, highlightthickness=1)
        self.input_text.grid(row=1, column=0, sticky="nsew", padx=(4, 8))
        self._add_scrollbar(content, self.input_text, row=1, col=0)

        # Right column: output
        tk.Label(content, text="Summary", font=FONT_LABEL,
                 bg=BG, fg=MUTED).grid(row=0, column=1, sticky="w", padx=4, pady=(0,4))
        self.output_text = tk.Text(content, font=FONT_BODY, bg=INPUT_BG, fg=SUCCESS,
                                   insertbackground=ACCENT, relief="flat",
                                   wrap="word", padx=10, pady=10, state="disabled",
                                   selectbackground=ACCENT,
                                   highlightbackground=BORDER, highlightthickness=1)
        self.output_text.grid(row=1, column=1, sticky="nsew", padx=(8, 4))
        self._add_scrollbar(content, self.output_text, row=1, col=1)

        # ── Control bar ──
        bar = tk.Frame(self, bg=PANEL, pady=12)
        bar.pack(fill="x", padx=20, pady=(4, 12))

        # Sentence count control
        tk.Label(bar, text="Sentences:", font=FONT_LABEL, bg=PANEL, fg=MUTED).pack(side="left", padx=(6, 4))
        self.sentences_var = tk.IntVar(value=3)
        spin = tk.Spinbox(bar, from_=1, to=10, textvariable=self.sentences_var,
                          width=3, font=FONT_BODY, bg=INPUT_BG, fg=TEXT,
                          buttonbackground=PANEL, relief="flat",
                          insertbackground=ACCENT,
                          highlightbackground=BORDER, highlightthickness=1)
        spin.pack(side="left", padx=(0, 16))

        # Status label
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(bar, textvariable=self.status_var, font=FONT_LABEL,
                 bg=PANEL, fg=MUTED).pack(side="left", padx=8)

        # Buttons (right-aligned)
        self._btn(bar, "Clear", self._clear, bg=BORDER).pack(side="right", padx=4)
        self._btn(bar, "Open File", self._open_file, bg=INPUT_BG).pack(side="right", padx=4)
        self._btn(bar, "Summarize", self._on_summarize, bg=ACCENT).pack(side="right", padx=(16, 4))

    # ── Helpers ───────────────────────────────────────────────────────────
    def _add_scrollbar(self, parent, widget, row, col):
        sb = tk.Scrollbar(parent, command=widget.yview, bg=PANEL,
                          troughcolor=BG, relief="flat")
        # We overlay the scrollbar inside the text widget column
        widget.configure(yscrollcommand=sb.set)

    def _btn(self, parent, text, cmd, bg=ACCENT):
        b = tk.Button(parent, text=text, command=cmd,
                      font=FONT_BTN, bg=bg, fg=BTN_FG,
                      activebackground=ACCENT2, activeforeground=BTN_FG,
                      relief="flat", padx=16, pady=7, cursor="hand2",
                      bd=0, highlightthickness=0)
        b.bind("<Enter>", lambda e: b.config(bg=ACCENT2 if bg == ACCENT else ACCENT))
        b.bind("<Leave>", lambda e: b.config(bg=bg))
        return b

    # ── Actions ───────────────────────────────────────────────────────────
    def _on_summarize(self):
        text = self.input_text.get("1.0", "end").strip()
        if not text:
            messagebox.showwarning("No Input", "Please paste or load some text first.")
            return
        n = self.sentences_var.get()
        self.status_var.set("Summarizing...")
        self.update_idletasks()
        # Run in background thread so UI stays responsive
        threading.Thread(target=self._run_summary, args=(text, n), daemon=True).start()

    def _run_summary(self, text, n):
        try:
            result = summarise(text, n=n)
            self.after(0, self._show_result, result, n)
        except Exception as exc:
            self.after(0, self._show_error, str(exc))

    def _show_result(self, result, n):
        self.output_text.config(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", result)
        self.output_text.config(state="disabled")
        self.status_var.set("Done  |  Length setting: %d" % n)

    def _show_error(self, msg):
        self.status_var.set("Error: " + msg)

    def _open_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if not path:
            return
        try:
            content = open(path, encoding="utf-8").read()
            self.input_text.delete("1.0", "end")
            self.input_text.insert("1.0", content)
            self.status_var.set("Loaded: " + path.split("/")[-1].split(chr(92))[-1])
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _clear(self):
        self.input_text.delete("1.0", "end")
        self.output_text.config(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.config(state="disabled")
        self.status_var.set("Cleared")


if __name__ == "__main__":
    app = SummarizerApp()
    app.mainloop()


import json, os, webbrowser, urllib.parse
import tkinter as tk
from tkinter import ttk

STATE_FILE = "state.json"
BOOK_FILE = "book.txt"

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"index": "1.0"}

def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

class Reader(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("E-Book")
        self.geometry("700x500")
        self.search_var = tk.StringVar()

        top = ttk.Frame(self); top.pack(fill="x", padx=8, pady=6)
        ttk.Label(top, text="Поиск:").pack(side="left")
        ttk.Entry(top, textvariable=self.search_var, width=30).pack(side="left", padx=6)
        ttk.Button(top, text="Найти далее", command=self.find_next).pack(side="left")
        ttk.Button(top, text="Mailto", command=self.mailto).pack(side="right")

        self.text = tk.Text(self, wrap="word")
        self.text.pack(fill="both", expand=True)

        with open(BOOK_FILE, "r", encoding="utf-8") as f:
            self.text.insert("1.0", f.read())

        state = load_state()
        try:
            self.text.mark_set("insert", state.get("index", "1.0"))
            self.text.see("insert")
        except Exception:
            pass

        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def find_next(self):
        self.text.tag_remove("sel", "1.0", "end")
        q = self.search_var.get()
        if not q:
            return
        start = self.text.index("insert")
        idx = self.text.search(q, start, nocase=True, stopindex="end")
        if not idx:
            # по кругу
            idx = self.text.search(q, "1.0", nocase=True, stopindex="end")
            if not idx:
                return
        end = f"{idx}+{len(q)}c"
        self.text.tag_add("sel", idx, end)
        self.text.mark_set("insert", end)
        self.text.see(idx)

    def mailto(self):
        pos = self.text.index("insert")
        subject = "E-Book position"
        body = f"Моя текущая позиция в книге: {pos}"
        url = f"mailto:?subject={urllib.parse.quote(subject)}&body={urllib.parse.quote(body)}"
        webbrowser.open(url)

    def on_close(self):
        pos = self.text.index("insert")
        save_state({"index": pos})
        self.destroy()

if __name__ == "__main__":
    Reader().mainloop()

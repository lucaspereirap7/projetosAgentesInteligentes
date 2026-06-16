import argparse
import json
import time
import urllib.parse
import urllib.request
from typing import Callable, List
import requests

def tool(func: Callable):
    setattr(func, "_is_tool", True)
    return func

@tool
def wiki_search(query: str, lang: str = "pt", max_chars: int = 2000) -> str:
    if not query or query.strip() == "":
        return ""
    q = urllib.parse.quote(query)
    url = f"https://{lang}.wikipedia.org/w/api.php?action=query&prop=extracts&explaintext=1&exintro=1&redirects=1&format=json&titles={q}"
    req = urllib.request.Request(url, headers={
        "User-Agent": "TP06-Agent/0.1 (student@example.com)",
        "Accept-Language": lang
    })
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.load(resp)
            pages = data.get("query", {}).get("pages", {})
            for _, page in pages.items():
                extract = page.get("extract", "")
                if extract:
                    if len(extract) > max_chars:
                        extract = extract[:max_chars]
                    return extract
    except Exception as e:
        return f"[ERRO WIKI: {e}]"
    return ""

class ResearchAgent:
    def __init__(self, name: str = "Researcher", lang: str = "pt"):
        self.name = name
        self.lang = lang

    def research(self, topic: str) -> str:
        print(f"[{self.name}] pesquisando: {topic}")
        txt = wiki_search(topic, lang=self.lang)
        time.sleep(0.5)
        return txt

class SummarizerAgent:
    def __init__(self, name: str = "Summarizer", model: str = "smollm2:135m"):
        self.name = name
        self.model = model

    def summarize(self, text: str, method: str = "heuristic", max_sentences: int = 3) -> str:
        if not text:
            return ""
        if method == "heuristic":
            sents = _split_into_sentences(text)
            sents = [s for s in sents if len(s.strip()) > 10]
            return " ".join(sents[:max_sentences]) if sents else text[:300]
        if method == "llm":
            prompt = (
                f"Resuma o texto abaixo em no máximo {max_sentences} frases. "
                "Responda em português.\n\n"
                f"Texto:\n{text}\n\nResumo:"
            )
            out = self._call_ollama(prompt, max_sentences)
            if out:
                return out
            return self.summarize(text, method="heuristic", max_sentences=max_sentences)
        return ""

    def _call_ollama(self, prompt: str, expected_sentences: int) -> str:
        url = "http://localhost:11434/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.12, "top_p": 0.9, "num_predict": 400, "seed": 42}
        }
        try:
            resp = requests.post(url, json=payload, timeout=60)
            resp.raise_for_status()
            data = resp.json()
            out = data.get("response", "").strip()
            if out:
                s = _clean_simple(out, expected_sentences)
                return s
        except Exception as e:
            print(f"[{self.name}] erro Ollama: {e}")
        return ""

def _clean_simple(out: str, expected_sentences: int) -> str:
    import re
    if not out:
        return ""
    lines = [l.strip() for l in out.splitlines() if l.strip()]
    lines = [l for l in lines if not re.match(r'(?i)^(texto:|resumo:|instru[cç][ãa]o:|responda)', l)]
    text = " ".join(lines)
    sents = _split_into_sentences(text)
    sents = [s.strip() for s in sents if len(s.strip()) > 8]
    if not sents:
        return ""
    return " ".join(sents[:expected_sentences])

class Coordinator:
    def __init__(self, researcher: ResearchAgent, summarizer: SummarizerAgent):
        self.researcher = researcher
        self.summarizer = summarizer

    def run(self, topics: List[str], method: str = "heuristic", save: bool = False):
        results = []
        for t in topics:
            raw = self.researcher.research(t)
            summary = self.summarizer.summarize(raw, method=method, max_sentences=3)
            results.append({"topic": t, "raw": raw, "summary": summary})
            print("\n--- Resultado ---")
            print(f"Tópico: {t}")
            print("Resumo:")
            print(summary if summary else "[sem resumo disponível]")
            print("-----------------\n")
            if save:
                fname = f"resumo_{t.replace(' ', '_')}.txt"
                try:
                    with open(fname, "w", encoding="utf-8") as f:
                        f.write(f"*** Tópico: {t}\n\n")
                        f.write("=== Texto (parcial) ===\n")
                        f.write(raw + "\n\n")
                        f.write("=== Resumo ===\n")
                        f.write(summary + "\n")
                except Exception as e:
                    print(f"[Coordinator] erro salvar {fname}: {e}")
        return results

def _split_into_sentences(text: str):
    seps = ".!?"
    out = []
    buf = ""
    for ch in text:
        buf += ch
        if ch in seps:
            out.append(buf.strip())
            buf = ""
    if buf.strip():
        out.append(buf.strip())
    return out

def _parse_args():
    p = argparse.ArgumentParser(description="TP06 - Agentes Inteligentes (versão aluno)")
    p.add_argument("--topic", type=str, nargs="+", required=True)
    p.add_argument("--lang", type=str, default="pt")
    p.add_argument("--method", type=str, choices=["heuristic", "llm"], default="heuristic")
    p.add_argument("--save", action="store_true")
    return p.parse_args()

def main():
    args = _parse_args()
    topics = args.topic
    researcher = ResearchAgent(lang=args.lang)
    summarizer = SummarizerAgent()
    coord = Coordinator(researcher, summarizer)
    coord.run(topics, method=args.method, save=args.save)

if __name__ == "__main__":
    main()
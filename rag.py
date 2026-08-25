from __future__ import annotations
import math, re
from dataclasses import dataclass
from pathlib import Path

TOKEN_RE = re.compile(r"[a-z0-9]+(?:[-'][a-z0-9]+)?")

@dataclass
class Document:
    filename: str
    metadata: dict
    heading: str
    text: str

@dataclass
class Hit:
    doc: Document
    score: float


def tokens(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def parse_md(path: Path) -> list[Document]:
    raw = path.read_text(encoding="utf-8")
    meta = {}
    body = raw
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        front = parts[1].strip()
        body = parts[2]
        for line in front.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
    lines = body.splitlines()
    current = path.stem
    buf = []
    out = []
    for line in lines:
        if line.startswith("## ") or line.startswith("# "):
            if buf:
                out.append(Document(path.name, meta.copy(), current, "\n".join(buf).strip()))
                buf = []
            current = line.lstrip("# ").strip()
        elif line.strip():
            buf.append(line)
    if buf:
        out.append(Document(path.name, meta.copy(), current, "\n".join(buf).strip()))
    return out


class Retriever:
    def __init__(self, kb_dir="knowledge-base"):
        self.docs = []
        kb_path = Path(kb_dir)
        if not kb_path.exists() and not kb_path.is_absolute():
            kb_path = Path(__file__).resolve().parent / kb_dir
        for p in sorted(kb_path.glob("*.md")):
            self.docs.extend(parse_md(p))
        self.df = {}
        self.doc_tf = []
        for d in self.docs:
            counts = {}
            for t in tokens(d.heading + " " + d.text): counts[t] = counts.get(t, 0) + 1
            self.doc_tf.append(counts)
            for t in counts: self.df[t] = self.df.get(t, 0) + 1

    def _score(self, query, i):
        q = tokens(query)
        if not q: return 0.0
        counts = self.doc_tf[i]
        dl = sum(counts.values()) or 1
        qcounts = {}
        for t in q: qcounts[t] = qcounts.get(t, 0) + 1
        score = 0.0
        for t, qtf in qcounts.items():
            if t not in counts: continue
            idf = math.log((1 + len(self.docs)) / (1 + self.df[t])) + 1
            score += (counts[t] / dl) * idf * (1 + math.log(qtf))
        d = self.docs[i]
        # Metadata is deliberately a ranking signal, not an instruction.
        if d.metadata.get("status") == "active": score *= 1.35
        if d.metadata.get("policy_authority") == "official": score *= 1.20
        if d.metadata.get("audience") == "customer": score *= 1.10
        if d.metadata.get("status") == "superseded": score *= 0.25
        if d.metadata.get("status") == "draft": score *= 0.10
        if d.metadata.get("customer_answering") == "false": score *= 0.05
        return score

    def search(self, query, k=6):
        hits = [Hit(d, self._score(query, i)) for i, d in enumerate(self.docs)]
        return sorted([h for h in hits if h.score > 0], key=lambda h: h.score, reverse=True)[:k]

    def authoritative_hits(self, query, k=6):
        return [h for h in self.search(query, k * 2)
                if h.doc.metadata.get("status") == "active"
                and h.doc.metadata.get("policy_authority") == "official"
                and h.doc.metadata.get("audience") == "customer"][:k]


def format_sources(hits):
    seen = set(); lines=[]
    for h in hits:
        key=(h.doc.filename,h.doc.heading)
        if key in seen: continue
        seen.add(key); lines.append(f"- {h.doc.filename} — {h.doc.heading}")
    return "\n".join(lines)

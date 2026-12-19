import re, hashlib, sqlite3
from pathlib import Path
from collections import Counter
from pypdf import PdfReader
from docx import Document
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from database import DB_PATH, add_document, replace_chunks, get_active_chunks

SUPPORTED_EXTENSIONS=["pdf","docx","txt"]

def extract_file(path):
    ext=path.suffix.lower()
    if ext==".pdf":
        reader=PdfReader(str(path))
        return [(p.extract_text() or "",i+1) for i,p in enumerate(reader.pages)]
    if ext==".docx":
        doc=Document(str(path))
        text="\n".join(p.text for p in doc.paragraphs)
        return [(text,1)]
    if ext==".txt":
        return [(path.read_text(encoding="utf-8",errors="ignore"),1)]
    raise ValueError("Supported formats: PDF, DOCX, TXT")

def clean_text(text):
    text=text.replace("\x00"," ")
    return re.sub(r"\s+"," ",text).strip()

def split_chunks(pages, max_words=180, overlap=30):
    chunks=[]
    for text,page in pages:
        words=clean_text(text).split()
        if not words: continue
        start=0
        while start<len(words):
            end=min(start+max_words,len(words))
            piece=" ".join(words[start:end])
            if len(piece)>30: chunks.append({"text":piece,"page":page})
            if end==len(words): break
            start=max(start+1,end-overlap)
    return chunks

def ingest_upload(upload, kb_dir):
    name=Path(upload.name).name
    ext=Path(name).suffix.lower()
    if ext not in [".pdf",".docx",".txt"]: raise ValueError("Unsupported file type.")
    raw=upload.getvalue()
    digest=hashlib.sha256(raw).hexdigest()
    target=Path(kb_dir)/(digest[:16]+ext)
    target.write_bytes(raw)
    pages=extract_file(target)
    chunks=split_chunks(pages)
    if not chunks: raise ValueError("No readable text found. Scanned PDFs may require OCR.")
    doc_id=add_document(name,str(target),ext[1:],digest,len(chunks))
    replace_chunks(doc_id,chunks)
    return {"document_id":doc_id,"chunks":len(chunks)}

def tokenize(s):
    return re.findall(r"\w+",s.lower(),flags=re.UNICODE)

def retrieve(query,top_k=5):
    rows=get_active_chunks()
    if not rows: return []
    texts=[r["text"] for r in rows]
    # TF-IDF cosine similarity provides the vector-space baseline.
    try:
        vec=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True,token_pattern=r"(?u)\b\w+\b")
        matrix=vec.fit_transform(texts+[query])
        semantic=cosine_similarity(matrix[-1],matrix[:-1]).ravel()
    except ValueError:
        semantic=[0.0]*len(rows)
    qtokens=tokenize(query)
    # BM25-style lexical score.
    docs=[tokenize(t) for t in texts]
    avgdl=sum(map(len,docs))/max(1,len(docs))
    df=Counter(t for d in docs for t in set(d))
    N=len(docs); bm=[]
    for d in docs:
        counts=Counter(d); score=0.0; dl=len(d)
        for term in set(qtokens):
            if term not in counts: continue
            idf=max(0.0, __import__("math").log(1+(N-df[term]+0.5)/(df[term]+0.5)))
            tf=counts[term]
            score+=idf*(tf*2.5)/(tf+1.5*(1-0.75+0.75*dl/max(avgdl,1)))
        bm.append(score)
    def ranks(scores):
        order=sorted(range(len(scores)),key=lambda i:scores[i],reverse=True)
        return {idx:rank+1 for rank,idx in enumerate(order)}
    sr,br=ranks(semantic),ranks(bm)
    fused=[1/(60+sr[i])+1/(60+br[i]) for i in range(N)]
    order=sorted(range(N),key=lambda i:fused[i],reverse=True)[:top_k]
    out=[]
    for i in order:
        item=dict(rows[i]); item["score"]=fused[i]; item["semantic_score"]=float(semantic[i]); item["keyword_score"]=float(bm[i])
        out.append(item)
    return out

def build_grounded_answer(question,hits,language="English"):
    if not hits:
        messages={"English":"The indexed knowledge base does not contain enough relevant evidence to answer this question reliably. Please upload a trusted agricultural guide or consult your local KVK/agriculture officer.",
                  "বাংলা":"এই প্রশ্নের নির্ভরযোগ্য উত্তর দেওয়ার মতো প্রাসঙ্গিক তথ্য বর্তমানে নলেজ বেসে নেই। একটি নির্ভরযোগ্য কৃষি নির্দেশিকা যোগ করুন অথবা স্থানীয় কৃষি বিশেষজ্ঞের পরামর্শ নিন।",
                  "हिन्दी":"इस प्रश्न का विश्वसनीय उत्तर देने के लिए ज्ञान आधार में पर्याप्त प्रासंगिक साक्ष्य नहीं हैं। कृपया विश्वसनीय कृषि दस्तावेज़ जोड़ें या स्थानीय कृषि विशेषज्ञ से सलाह लें।"}
        return messages.get(language,messages["English"]),"Low","No relevant evidence retrieved."
    # Evidence score is a ranking signal, not a calibrated probability.
    best=hits[0]["score"]
    band="Moderate" if best>0.025 else "Low"
    if band=="Low":
        return "Retrieved evidence is weak. I cannot provide a reliable recommendation from the indexed sources. Please refine the question or consult a local agricultural expert.","Low","Weak retrieval evidence."
    lines=["Based on the retrieved agricultural reference material:"]
    for i,h in enumerate(hits[:3],1):
        lines.append(f"\n{i}. {h['text']}\n   Source: {h['title']} (page {h['page']}).")
    lines.append("\nThis response summarizes retrieved passages; it is not a diagnosis or a substitute for local expert advice.")
    # The retrieved text remains in its original language; do not claim translation.
    if language!="English":
        lines.insert(1,f"Selected interface language: {language}. Source passages are shown in their original language.")
    return "\n".join(lines),band,"Evidence level is based on retrieval ranking only."


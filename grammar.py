from functools import lru_cache
import re
import pymorphy3

@lru_cache(maxsize=1)
def morph():
    return pymorphy3.MorphAnalyzer()

SKIP=set("не ни да бы ж же вот просто его её ее тебе меня тебя это так совсем уже вчера тут там тоже ещё еще только даже всегда никогда сегодня блять бля вообще и потом очень снова опять всё все чуть почти вечно ничего никого как раз тебе теперь ведь тогда сразу больше ему им вам их раньше сначала немного действительно давно сейчас щас туда сама ладно ну".split())
DIRECT={"сам":"сама","один":"одна","такой":"такая","какой":"какая","маленький":"маленькая","злой":"злая","глупый":"глупая","усталый":"усталая","дурак":"дура","кот":"кошка","мужик":"кошка","мальчик":"кошка","парень":"кошка"}
@lru_cache(maxsize=4096)
def feminine(w):
    if w in DIRECT:
        return DIRECT[w]
    for p in morph().parse(w):
        if p.tag.POS in ("VERB","ADJS","PRTS") and "masc" in p.tag:
            if p.tag.POS=="VERB" and "past" not in p.tag:
                continue
            f=p.inflect({"femn"})
            if f:
                return f.word
    return None

def voice(text,question=""):
    if any(c in text for c in '«»"@'):
        return text
    # Without an explicit subject, only accept a bare reply to a question addressed to her.
    directed=bool(re.search(r"\bты\b",question,re.I))
    active=directed
    explicit=False
    edits=[]
    oblique=False
    for token in re.finditer(r"[а-яё]+|[^\s]",text,re.I):
        w=token[0].lower()
        if w=="я":
            active=explicit=True
            oblique=False
            continue
        if w in ".!?":
            active=directed
            explicit=oblique=False
            continue
        if not active or w in SKIP:
            continue
        if w in {"к","в","на","из","о","с","по","за","под","для","у","от","про","об","до"}:
            oblique=True
            continue
        if oblique:
            oblique=False
            if re.fullmatch(r"[а-яё]+",w):
                continue
        if w in {"ты","мы","вы","он","она","они","оно","кто","который","мне","мой","моя","мой","твой","мои"}:
            active=False
            continue
        if w in DIRECT and re.search(r"\bне\s+$",text[:token.start()],re.I) and w in {"мужик","кот","мальчик","парень"}:
            active=False
            continue
        f=feminine(w)
        if f and (explicit or w not in {"кот","парень","мужик","мальчик","дурак","один","такой","какой"}):
            if token[0].isupper():
                f=f.upper()
            elif token[0][0].isupper():
                f=f.capitalize()
            edits.append((token.start(),token.end(),f))
            active=w in {"сам","был","стал","такой","один"} or bool(re.search(r"^[^.,!?]{0,40}\sи\s",text[token.end():]))
            continue
        active=False
    for start,end,value in reversed(edits):
        text=text[:start]+value+text[end:]
    return text

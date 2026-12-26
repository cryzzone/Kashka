import re

# The script detector's default is for incoming messages, never evidence
# that generated text is readable. Keep numbers, punctuation and emoji.
BROKEN = re.compile(r"[\u0250-\u02af\u0780-\u07bf\u1d00-\u1d7f\ufffd]|[\u0300-\u036f]{3,}")

def readable(text,lang):
    if not text.strip() or BROKEN.search(text):
        return False
    detected=script(text)
    if detected is None:
        return not any(c.isalpha() for c in text) and bool(re.search(r"[0-9\U0001f300-\U0001faff]",text))
    return detected==lang and not re.search(r"[^\W\d_a-zA-Zа-яА-ЯёЁіїєґІЇЄҐўЎÀ-ÖØ-öø-ÿĀ-ž]",text)

def script(text,default=None):
    ru=len(re.findall("[а-яёіїєґ]",text.lower()))
    en=len(re.findall("[a-z]",text.lower()))
    if ru or en:
        return "ru" if ru>=en or ru>=3 and en<2*ru else "en"
    return default

def requested(text,default="ru"):
    if re.search(r"\b(?:на русском|на русский|по[- ]русски|(?:in|to) russian)\b",text,re.I):
        return "ru"
    if re.search(r"\b(?:на английском|на английский|по[- ]английски|(?:in|to) english)\b",text,re.I):
        return "en"
    return script(text,default)

def recent(history,lang):
    for i,(q,a) in enumerate(reversed(history)):
        if not readable(a,lang) or requested(q,lang)!=lang:
            return history[len(history)-i:]
    return history

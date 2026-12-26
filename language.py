import re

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
        if script(a,lang)!=lang or requested(q,lang)!=lang:
            return history[len(history)-i:]
    return history

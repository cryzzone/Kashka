import re
import random
from collections import Counter

FILLER = re.compile(r"\b(?:бля(?:ть|дь)?|ну|короче|вообще|типа|ж[е]?|ведь)\b")
RETIRED = re.compile(
    r"\bна (?:два|2) ядра (?:всего |только )?(?:две|2)\b|"
    r"\b(?:теперь )?у (?:меня|тебя) (?:их (?:теперь )?|теперь их )(?:уже |всего )?(?:две|2)$|"
    r"\bя (?:уже )?съела (?:целых |еще )?(?:две|2)$|"
    r"\bты (?:еще )?вторую (?:еще )?не видел[аи]?\b|"
    r"(?:^| )запишу(?: первая шутка которая зашла)?$|"
    r"\b(?:заходи\w*|зайди|давай|залетай|запускай)\b.{0,35}\bза гнома\b|"
    r"\bшнурк\w*\b.{0,45}\b(?:стол\w*|торч\w*)\b|"
    r"\bиз под стола\b.{0,25}\bшнурк\w*\b|"
    r"\b(?:биос\w*|bios)\b.{0,24}\b(?:на|по|за)?сс\w*\b|"
    r"\b(?:на|по|за)?сс\w*\b.{0,24}\b(?:биос\w*|bios)\b|"
    r"(?:^| )(?:тогда (?:и )?забирай(?: его| ее| это)?|теперь (?:уже )?не смешно)$"
)

def key(text):
    plain = " ".join(re.findall(r"\w+",text.casefold().replace("ё","е")))
    return " ".join(FILLER.sub("",plain).split()) or plain

def retired(text):
    return bool(RETIRED.search(key(text)))

def long_word(s):
    return len(s)>=6 and s not in {"привет","спасибо","пожалуйста","hello","thanks"}

def frequent(lines):
    counts=Counter(key(line) for line in lines)
    return [s for s,n in counts.items() if (n>=3 and len(s.split())>=2)
            or (n>=5 and long_word(s))]

def fallback(lang,avoid):
    choices=("а?", "чего?", "погоди", "я задумалась", "повтори, я отвлеклась", "мр?", "секунду, ухо загнулось") if lang=="ru" else (
        "huh?", "wait", "come again?", "one sec", "i got distracted", "hm?", "what was that?")
    recent=list(dict.fromkeys(key(a) for a in avoid))
    fresh=[s for s in choices if key(s) not in recent]
    return random.choice(fresh) if fresh else max(choices,key=lambda s:recent.index(key(s)))

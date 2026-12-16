
import re
from spellchecker import SpellChecker

spell = SpellChecker()
CUSTOM_WORDS = {"nlp", "fastapi", "python", "github", "api", "uvicorn", "grammarlens"}
spell.word_frequency.load_words(CUSTOM_WORDS)

WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")

MISSPELLINGS = {
    "teh": "the", "thiss": "this", "speling": "spelling",
    "definately": "definitely", "seperate": "separate",
    "occured": "occurred", "recieve": "receive", "untill": "until",
    "wierd": "weird", "beleive": "believe", "accomodate": "accommodate",
    "tommorow": "tomorrow", "goverment": "government",
    "enviroment": "environment", "necesary": "necessary",
    "embarass": "embarrass", "begining": "beginning",
    "freind": "friend", "truely": "truly", "publically": "publicly",
    "adress": "address", "calender": "calendar",
    "concious": "conscious", "occurence": "occurrence",
    "tomorow": "tomorrow",
}

COMMON_MISTAKES = {
    "alot": "a lot", "could of": "could have",
    "should of": "should have", "would of": "would have",
    "must of": "must have", "might of": "might have",
    "dont": "don't", "cant": "can't", "wont": "won't",
    "didnt": "didn't", "doesnt": "doesn't",
    "isnt": "isn't", "arent": "aren't",
    "wasnt": "wasn't", "werent": "weren't",
    "havent": "haven't", "hasnt": "hasn't",
    "hadnt": "hadn't", "wouldnt": "wouldn't",
    "couldnt": "couldn't", "shouldnt": "shouldn't",
    "im": "I'm", "ive": "I've", "youre": "you're",
    "theyre": "they're", "thats": "that's",
    "your welcome": "you're welcome",
    "less people": "fewer people",
    "irregardless": "regardless",
    "for all intensive purposes": "for all intents and purposes",
    "could care less": "couldn't care less",
    "more better": "better", "more easier": "easier",
    "most easiest": "easiest", "a part from": "apart from",
    "suppose to": "supposed to", "infact": "in fact",
    "atleast": "at least", "discuss about": "discuss",
    "discussed about": "discussed",
    "discussing about": "discussing",
    "married with": "married to", "depend of": "depend on",
    "depends of": "depends on", "return back": "return",
    "piece of mind": "peace of mind",
}

THIRD_PERSON = {
    "go": "goes", "do": "does", "have": "has",
    "want": "wants", "need": "needs", "like": "likes",
    "know": "knows", "think": "thinks", "make": "makes",
    "take": "takes", "come": "comes", "get": "gets",
    "say": "says", "see": "sees", "work": "works",
    "play": "plays", "live": "lives", "love": "loves",
    "look": "looks", "use": "uses", "try": "tries",
    "feel": "feels",
}

BASE_FORM = {
    "goes": "go", "does": "do", "has": "have",
    "comes": "come", "makes": "make", "takes": "take",
    "gets": "get", "says": "say", "sees": "see",
    "went": "go", "came": "come", "saw": "see",
    "took": "take", "gave": "give", "ate": "eat",
    "wrote": "write", "ran": "run", "writes": "write",
    "eats": "eat", "plays": "play", "works": "work",
    "runs": "run",
}

PERFECT_PARTICIPLE = {
    "went": "gone", "ate": "eaten", "saw": "seen",
    "did": "done", "took": "taken", "gave": "given",
    "wrote": "written", "broke": "broken", "spoke": "spoken",
    "chose": "chosen", "drove": "driven", "forgot": "forgotten",
    "began": "begun", "drank": "drunk", "sang": "sung",
    "ran": "run", "came": "come", "fell": "fallen",
    "knew": "known", "threw": "thrown", "wore": "worn",
    "rode": "ridden", "grew": "grown", "flew": "flown",
    "shook": "shaken", "stole": "stolen", "froze": "frozen",
    "hid": "hidden", "bit": "bitten",
}

DAYS_MONTHS = [
    "monday", "tuesday", "wednesday", "thursday", "friday",
    "saturday", "sunday", "january", "february", "march",
    "april", "may", "june", "july", "august", "september",
    "october", "november", "december",
]


def issue(kind, start, end, text, suggestion, message):
    return {
        "type": kind,
        "start": start,
        "end": end,
        "text": text,
        "suggestion": suggestion,
        "message": message,
    }


def match_case(src, repl):
    if src[:1].isupper():
        return repl[:1].upper() + repl[1:]
    return repl


def starts_with_vowel_sound(word):
    w = word.lower()
    if w.startswith(("hour", "honest", "honor", "honour", "heir")):
        return True
    if w.startswith(("uni", "use", "usu", "eu", "one", "once")):
        return False
    return w[:1] in "aeiou"


def check_spelling(text):
    issues = []
    for m in WORD_RE.finditer(text):
        word = m.group()
        low = word.lower()

        if "'" in word or len(word) < 2 or low in CUSTOM_WORDS:
            continue
        if word.isupper():
            continue

        if low in MISSPELLINGS:
            issues.append(issue(
                "spelling", m.start(), m.end(), word,
                match_case(word, MISSPELLINGS[low]),
                f"Possible spelling mistake: '{word}'"
            ))
            continue

        if word[0].isupper() and m.start() > 0:
            if text[m.start()-1] not in ".!?":
                continue

        if low in spell.unknown([low]):
            fix = spell.correction(low)
            if fix and fix != low:
                issues.append(issue(
                    "spelling", m.start(), m.end(), word,
                    match_case(word, fix),
                    f"Possible spelling mistake: '{word}'"
                ))
    return issues


def check_grammar(text):
    issues = []

    for m in re.finditer(r"\b(a|an)\s+([A-Za-z]+)", text, re.I):
        article, nxt = m.group(1), m.group(2)
        if len(nxt) > 1 and nxt.isupper():
            continue
        vowel = starts_with_vowel_sound(nxt)
        if article.lower() == "a" and vowel:
            right = "an"
        elif article.lower() == "an" and not vowel:
            right = "a"
        else:
            continue
        issues.append(issue(
            "grammar", m.start(1), m.end(1), article,
            match_case(article, right), f"Use '{right}' before '{nxt}'"
        ))

    for m in re.finditer(r"\b([A-Za-z]+)\s+\1\b", text, re.I):
        if m.group(1).lower() in ("had", "that"):
            continue
        issues.append(issue(
            "grammar", m.start(), m.end(), m.group(),
            m.group(1), "Repeated word"
        ))

    for m in re.finditer(r"(?<![.\w])i(?![.\w])", text):
        issues.append(issue(
            "grammar", m.start(), m.end(), "i", "I",
            "Capitalize the pronoun 'I'"
        ))

    # Common mistakes, including the three previously missed phrases
    for wrong, right in COMMON_MISTAKES.items():
        if wrong == "dont":
            continue
        pattern = r"\b" + re.escape(wrong).replace(r"\ ", r"\s+") + r"\b"
        for m in re.finditer(pattern, text, re.I):
            issues.append(issue(
                "grammar", m.start(), m.end(), m.group(),
                match_case(m.group(), right),
                f"Common mistake: use '{right}'"
            ))

    phrase_rules = [
        (r"\b(?:she|he|it)\s+dont\b", "doesn't"),
        (r"\b(?:she|he|it)\s+doesnt\b", "doesn't"),
        (r"\b(?:she|he|it)\s+do\s+not\b", "does not"),
        (r"\b(?:everyone|everybody|someone|somebody|nobody|everything)\s+are\b", "is"),
        (r"\b(?:everyone|everybody|someone|somebody|nobody|everything)\s+were\b", "was"),
        (r"\b(?:everyone|everybody|someone|somebody|nobody|everything)\s+have\b", "has"),
        (r"\b(?:everyone|everybody|someone|somebody|nobody|everything)\s+do\b", "does"),
    ]
    for pattern, right in phrase_rules:
        for m in re.finditer(pattern, text, re.I):
            subj = m.group().split()[0]
            issues.append(issue(
                "grammar", m.start(), m.end(), m.group(),
                f"{subj} {right}", "Subject-verb agreement"
            ))

    for m in re.finditer(
        r"\b(he|she|it)\s+(go|do|have|want|need|like|know|think|make|take|come|get|say|see|work|play|live|love|look|use|try|feel)\b",
        text, re.I
    ):
        subj, verb = m.group(1), m.group(2).lower()
        issues.append(issue(
            "grammar", m.start(), m.end(), m.group(),
            f"{subj} {THIRD_PERSON[verb]}", "Subject-verb agreement"
        ))

    for m in re.finditer(r"\b(I)\s+(is|has|does|goes|was)\b", text, re.I):
        wrong = m.group(2).lower()
        right = {
            "is": "am", "has": "have", "does": "do",
            "goes": "go", "was": "was"
        }[wrong]
        issues.append(issue(
            "grammar", m.start(), m.end(), m.group(),
            f"I {right}", "Subject-verb agreement"
        ))

    for m in re.finditer(r"\b(we|you|they)\s+(is|was|has|does|goes)\b", text, re.I):
        subj, wrong = m.group(1), m.group(2).lower()
        right = {
            "is": "are", "was": "were", "has": "have",
            "does": "do", "goes": "go"
        }[wrong]
        issues.append(issue(
            "grammar", m.start(), m.end(), m.group(),
            f"{subj} {right}", "Subject-verb agreement"
        ))

    for m in re.finditer(r"\b(these|those)\s+(is|was)\b", text, re.I):
        right = "are" if m.group(2).lower() == "is" else "were"
        issues.append(issue(
            "grammar", m.start(), m.end(), m.group(),
            f"{m.group(1)} {right}", "Subject-verb agreement"
        ))

    confused_rules = [
        (r"\b(?P<w>there)\s+(?=(?:own|best|house|home|car|friends?|team|work|job|family|school|books?|money|life)\b)", "their"),
        (r"\b(?P<w>their)\s+(?=(?:is|are|was|were)\b)", "there"),
        (r"\b(?P<w>Its)\s+(?=(?:a|an|the|not|been|going|very|so|too|time)\b)", "It's"),
        (r"\b(?P<w>its)\s+(?=(?:a|an|the|not|been|going|very|so|too|time)\b)", "it's"),
        (r"\b(?P<w>your)\s+(?=(?:not|really|so|a|an|ready)\b)", "you're"),
        (r"\b(?P<w>then)\b(?=\s+(?:me|him|her|us|them)\b)", "than"),
        (r"\b(?P<w>affect)\b", "effect"),
        (r"\b(?P<w>to)\s+(?=(?:much|tired|busy|expensive|cheap|hot|cold)\b)", "too"),
    ]
    for pattern, right in confused_rules:
        for m in re.finditer(pattern, text, re.I):
            wrong = m.group("w")
            issues.append(issue(
                "grammar", m.start("w"), m.end("w"), wrong,
                match_case(wrong, right), "Possible confused word"
            ))

    for m in re.finditer(
        r"\b(?:don't|dont|doesn't|doesnt|didn't|didnt|can't|cant|won't|wont)\s+(?:\w+\s+)?(?P<w>nothing|nobody|nowhere)\b",
        text, re.I
    ):
        wrong = m.group("w")
        right = {
            "nothing": "anything", "nobody": "anybody",
            "nowhere": "anywhere"
        }[wrong.lower()]
        issues.append(issue(
            "grammar", m.start("w"), m.end("w"), wrong,
            right, "Avoid double negatives"
        ))

    for m in re.finditer(r"\b(?:I|he|she|we|they|you)\s+(?P<w>seen|done)\b", text, re.I):
        wrong = m.group("w")
        right = {"seen": "saw", "done": "did"}[wrong.lower()]
        issues.append(issue(
            "grammar", m.start("w"), m.end("w"), wrong,
            right, "Use the correct past tense"
        ))

    for m in re.finditer(
        r"\b(?:have|has|had)\s+(?P<w>" +
        "|".join(PERFECT_PARTICIPLE.keys()) + r")\b", text, re.I
    ):
        wrong = m.group("w")
        right = PERFECT_PARTICIPLE[wrong.lower()]
        issues.append(issue(
            "grammar", m.start("w"), m.end("w"), wrong,
            match_case(wrong, right), "Use the past participle"
        ))

    for m in re.finditer(
        r"\b(?:can|could|should|would|will|must|might|did|do|does)\s+(?P<w>" +
        "|".join(BASE_FORM.keys()) + r")\b", text, re.I
    ):
        wrong = m.group("w")
        right = BASE_FORM[wrong.lower()]
        issues.append(issue(
            "grammar", m.start("w"), m.end("w"), wrong,
            match_case(wrong, right), "Use the base verb"
        ))

    verbs = "go eat write read play work run walk sleep talk study make come swim"
    for aux in ("am", "is", "are", "was", "were"):
        for m in re.finditer(
            r"\b" + aux + r"\s+(?P<w>" + verbs.replace(" ", "|") + r")\b",
            text, re.I
        ):
            wrong = m.group("w")
            right = wrong[:-1] + "ing" if wrong.endswith("e") else wrong + "ing"
            issues.append(issue(
                "grammar", m.start("w"), m.end("w"), wrong,
                match_case(wrong, right), "Use the -ing form"
            ))

    for m in re.finditer(r"\b(he|she|it)\s+(?P<w>have)\b", text, re.I):
        issues.append(issue(
            "grammar", m.start("w"), m.end("w"), m.group("w"),
            "has", "Use has after he/she/it"
        ))

    for m in re.finditer(r"\b(he|she|it)\s+(?P<w>were)\b", text, re.I):
        issues.append(issue(
            "grammar", m.start("w"), m.end("w"), m.group("w"),
            "was", "Use was after he/she/it"
        ))

    uncountable = "water money time information advice rice milk homework furniture traffic news"
    countable = "people friends books students things cars children problems questions ideas"

    for m in re.finditer(r"\bmany\s+(?P<w>" + uncountable.replace(" ", "|") + r")\b", text, re.I):
        issues.append(issue(
            "grammar", m.start(), m.start() + 4, "many",
            "much", "Use much with uncountable nouns"
        ))

    for m in re.finditer(r"\bmuch\s+(?P<w>" + countable.replace(" ", "|") + r")\b", text, re.I):
        issues.append(issue(
            "grammar", m.start(), m.start() + 4, "much",
            "many", "Use many with countable nouns"
        ))

    for m in re.finditer(
        r"\bmore\s+(?P<w>faster|better|bigger|smaller|easier|harder|larger|stronger|older|younger|taller|best|worst)\b",
        text, re.I
    ):
        issues.append(issue(
            "grammar", m.start(), m.end(), m.group(),
            m.group("w"), "Avoid double comparatives"
        ))

    for m in re.finditer(
        r"\b(?:what|why|how|where|who|which|when)\s+(?:is|are|was|were|do|does|did|can|could|will|would|should|has|have)\b[^.!?\n]*\.",
        text, re.I
    ):
        p = m.end() - 1
        issues.append(issue("grammar", p, p + 1, ".", "?", "Use a question mark"))

    for m in re.finditer(
        r"\b(However|Moreover|Furthermore|Therefore|Meanwhile|Additionally|Unfortunately|Nevertheless|Consequently)\s+(?=[A-Za-z])",
        text
    ):
        w = m.group(1)
        issues.append(issue(
            "grammar", m.start(1), m.end(1), w,
            w + ",", "Add a comma after introductory word"
        ))

    for m in re.finditer(r"(?:^|[.!?]\s+)([a-z])", text):
        issues.append(issue(
            "grammar", m.start(1), m.end(1), m.group(1),
            m.group(1).upper(), "Capitalize the sentence"
        ))

    for m in re.finditer(r"\b(" + "|".join(DAYS_MONTHS) + r")\b", text, re.I):
        if m.group().islower():
            issues.append(issue(
                "grammar", m.start(), m.end(), m.group(),
                m.group().capitalize(), "Capitalize day or month"
            ))

    for m in re.finditer(r"(?<=\S)[ ]{2,}(?=\S)", text):
        issues.append(issue(
            "grammar", m.start(), m.end(), m.group(),
            " ", "Extra spaces"
        ))

    for m in re.finditer(r"(?<=\S) +([,.!?;:])", text):
        issues.append(issue(
            "grammar", m.start(), m.end(), m.group(),
            m.group(1), "No space before punctuation"
        ))

    for m in re.finditer(r"(?<=[A-Za-z])([,;])(?=[A-Za-z])", text):
        issues.append(issue(
            "grammar", m.start(), m.end(), m.group(),
            m.group() + " ", "Add space after punctuation"
        ))

    for m in re.finditer(r"([,;:])\1+", text):
        issues.append(issue(
            "grammar", m.start(), m.end(), m.group(),
            m.group(1), "Repeated punctuation"
        ))

    for m in re.finditer(r"[^.!?]+[.!?]*", text):
        words = list(WORD_RE.finditer(m.group()))
        if len(words) > 40:
            w = words[39]
            issues.append(issue(
                "grammar", m.start() + w.start(), m.start() + w.end(),
                w.group(), None, "Very long sentence. Consider splitting it."
            ))

    stripped = text.rstrip()
    if stripped and stripped[-1].isalnum():
        last = re.split(r"[.!?]\s*", stripped)[-1]
        if len(WORD_RE.findall(last)) >= 3:
            n = len(stripped)
            issues.append(issue(
                "grammar", n, n, "", ".",
                "Sentence should end with punctuation"
            ))

    for m in re.finditer(
        r"\bbetween\s+(?P<w>three|four|five|six|several|many)\b", text, re.I
    ):
        issues.append(issue(
            "grammar", m.start("w"), m.end("w"), m.group("w"),
            "among", "Use among for more than two"
        ))

    for m in re.finditer(
        r"\bthere\s+(?P<w>is|are)\s+(?:many|several|numerous)\s+(?:people|books|students|cars|problems|questions)\b",
        text, re.I
    ):
        wrong = m.group("w")
        right = "are" if wrong.lower() == "is" else "is"
        issues.append(issue(
            "grammar", m.start("w"), m.end("w"), wrong,
            right, "Check there is / there are"
        ))

    for m in re.finditer(
        r"\b(?:each|every|neither|either)\s+\w+\s+(?P<w>are|were|have|do)\b",
        text, re.I
    ):
        wrong = m.group("w")
        right = {
            "are": "is", "were": "was",
            "have": "has", "do": "does"
        }[wrong.lower()]
        issues.append(issue(
            "grammar", m.start("w"), m.end("w"), wrong,
            right, "Use singular agreement"
        ))

    for m in re.finditer(
        r"\bsince\s+(?:two|three|four|five|six|seven|eight|nine|ten|many|several)\s+(?:years?|months?|weeks?|days?|hours?)\b",
        text, re.I
    ):
        issues.append(issue(
            "grammar", m.start(), m.start() + 5,
            m.group()[:5], "for", "Use for with a duration"
        ))

    time_patterns = [
        r"\bin\s+(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b",
        r"\bin\s+\d{1,2}(?::\d{2})?\s*(?:am|pm)\b",
        r"\bin\s+\d{1,2}(?:st|nd|rd|th)?\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\b",
    ]
    for pattern in time_patterns:
        for m in re.finditer(pattern, text, re.I):
            issues.append(issue(
                "grammar", m.start(), m.start() + 2,
                m.group()[:2], "on", "Check time preposition"
            ))

    for m in re.finditer(
        r"\b(?P<w>good)\s+(?:runs?|works?|speaks?|writes?|drives?|sings?|plays?)\b",
        text, re.I
    ):
        issues.append(issue(
            "grammar", m.start("w"), m.end("w"),
            m.group("w"), "well", "Use an adverb"
        ))

    return issues


def check_style(text):
    out = []

    for m in re.finditer(r"\b(very|really|basically|literally|actually|honestly)\b", text, re.I):
        out.append(issue(
            "style", m.start(), m.end(), m.group(), None,
            f"Filler word: '{m.group()}' can often be removed"
        ))

    wordy = {
        "in order to": "to",
        "due to the fact that": "because",
        "at this point in time": "now",
        "in the event that": "if",
        "has the ability to": "can",
        "for the purpose of": "for",
        "in spite of the fact that": "although",
    }

    for wrong, right in wordy.items():
        pattern = r"\b" + re.escape(wrong).replace(r"\ ", r"\s+") + r"\b"
        for m in re.finditer(pattern, text, re.I):
            out.append(issue(
                "style", m.start(), m.end(), m.group(),
                match_case(m.group(), right),
                f"Wordy phrase: use '{right}'"
            ))

    for m in re.finditer(
        r"\b(at the end of the day|think outside the box|low hanging fruit|needless to say|last but not least)\b",
        text, re.I
    ):
        out.append(issue(
            "style", m.start(), m.end(), m.group(), None,
            "Cliche: try fresher wording"
        ))

    for m in re.finditer(r"\b(?:was|were|is|are|been|being)\s+\w+ed\s+by\b", text, re.I):
        out.append(issue(
            "style", m.start(), m.end(), m.group(), None,
            "Possible passive voice: consider active voice"
        ))

    return out


def count_syllables(word):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def readability(text):
    words = WORD_RE.findall(text)
    if not words:
        return {
            "reading_ease": 0,
            "grade_level": 0,
            "label": "-",
            "sentences": 0
        }

    sentences = max(1, len(re.findall(r"[.!?]+", text)))
    syll = sum(count_syllables(w) for w in words)
    wps = len(words) / sentences
    spw = syll / len(words)

    ease = 206.835 - 1.015 * wps - 84.6 * spw
    grade = 0.39 * wps + 11.8 * spw - 15.59
    ease = max(0, min(100, ease))

    if ease >= 80:
        label = "Easy"
    elif ease >= 60:
        label = "Standard"
    elif ease >= 40:
        label = "Fairly difficult"
    else:
        label = "Difficult"

    return {
        "reading_ease": round(ease, 1),
        "grade_level": round(max(0, grade), 1),
        "label": label,
        "sentences": sentences,
    }


def analyze(text):
    grammar = check_grammar(text)
    grammar_spans = [(g["start"], g["end"]) for g in grammar]

    spelling = [
        s for s in check_spelling(text)
        if not any(
            gs <= s["start"] and s["end"] <= ge
            for gs, ge in grammar_spans
        )
    ]

    combined = spelling + grammar + check_style(text)
    seen = set()
    issues = []

    for item in sorted(combined, key=lambda x: (x["start"], x["end"])):
        key = (item["start"], item["end"])
        if key in seen:
            continue
        seen.add(key)
        issues.append(item)

    return {
        "issues": issues,
        "stats": {
            "words": len(WORD_RE.findall(text)),
            "spelling": sum(i["type"] == "spelling" for i in issues),
            "grammar": sum(i["type"] == "grammar" for i in issues),
            "style": sum(i["type"] == "style" for i in issues),
            "total": len(issues),
        },
        "readability": readability(text),
    }

"""Supplementary scanner policy. Published baseline fields keep their original meaning."""
import re

WINDOW = 3200
POLICY = "pemeriksaan-konteks-v2"
QUOTES = re.compile(r'“[^”\n]{1,1500}”|‘[^’\n]{1,1500}’|"[^"\n]{1,1500}"|(?<!\w)\'[^\'\n]{1,1500}\'(?!\w)')
CAUTION = re.compile(r"\b(?:waspadai|hindari|jauhi|peringatan|penipuan|jangan ikuti|literasi digital)\b", re.I)
ATTRIBUTION = re.compile(r"\b(?:pesan|iklan|slogan|kutipan|contoh|iming-iming)\b", re.I)
ACTION = re.compile(r"\b(?:daftar|klaim|pasang|mainkan|bergabung|cairkan)\b", re.I)
GAMBLING = re.compile(r"\b(?:judi|slot|taruhan|togel|jackpot)\b", re.I)

WAGER_TERMS = re.compile(r"\b(?:judi|perjudian|slot|taruhan|bertaruh|togel|jackpot|kasino|casino|betting|sportsbook|gacor|bandar)\b", re.I)
COMMERCIAL = re.compile(r"\b(?:daftar|bonus|diskon|pesan|beli|kupon|promo)\b", re.I)
SPORT = re.compile(r"\b(?:skor|pertandingan|tim|bola|laga)\b", re.I)
STAKE = re.compile(r"\b(?:uang asli|setor(?:kan)? saldo|pasang saldo|modal uang)\b", re.I)
PICK = re.compile(r"\b(?:tebak|pilih|prediksi)\b", re.I)

def candidates(text):
    """(start, end, model input, basis). Offsets count Unicode code points."""
    for start in range(0, len(text), WINDOW):
        end = min(start + WINDOW, len(text))
        yield start, end, text[start:end], "baseline" if not start else "bagian_lanjutan"
    if len(text) > WINDOW:
        for m in re.finditer(r"[^.!?\n]+[.!?]*", text):
            sentence = m.group().strip()
            if m.end() > WINDOW and 0 < len(sentence) <= WINDOW and ACTION.search(sentence) and GAMBLING.search(sentence):
                yield m.start(), m.end(), sentence, "kalimat_lanjutan"

def warning_quotes(text):
    """Resolve attribution before splitting the page, using nearby author text."""
    found = list(QUOTES.finditer(text))
    narrative = list(text)
    for quote in found:
        narrative[quote.start():quote.end()] = " " * len(quote.group())
    narrative = "".join(narrative)
    marked = []
    for quote in found:
        if not (GAMBLING.search(quote.group()) and ACTION.search(quote.group())):
            continue
        before = narrative[max(0, quote.start()-240):quote.start()]
        after = narrative[quote.end():quote.end()+240]
        # Bound attribution to the same paragraph and adjacent sentences.
        nearby = " ".join(re.split(r"[.!?]", before.split("\n")[-1])[-2:] +
                          re.split(r"[.!?]", after.split("\n")[0])[:2])
        if CAUTION.search(nearby) and ATTRIBUTION.search(nearby):
            marked.append(quote)
    return marked

def inspect(text, vectorizer, classifier, threshold, baseline_score):
    spans = list(candidates(text))
    inputs = [span[2] for span in spans]
    contexts = {}
    marked = warning_quotes(text)
    if marked:
        masked = list(text)
        for quote in marked:
            masked[quote.start():quote.end()] = " " * len(quote.group())
        masked = "".join(masked)
        for i, (start, end, _, _) in enumerate(spans):
            if any(q.start() < end and q.end() > start for q in marked):
                outside = masked[start:end].strip()
                if ACTION.search(outside) and GAMBLING.search(outside):
                    continue
                contexts[i] = len(inputs)
                inputs.append(outside)
    scores = [baseline_score]
    if len(inputs) > 1:
        scores.extend(classifier.decision_function(vectorizer.transform(inputs[1:])))
    effective = []
    for i, span in enumerate(spans):
        context = contexts.get(i)
        adjusted = scores[i] >= threshold and context is not None and scores[context] < threshold
        effective.append((float(scores[context if adjusted else i]), adjusted))
    # Prefer direct promotional evidence; retain a changed quote verdict for explanation.
    best = max(range(len(spans)), key=lambda i: effective[i][0])
    if effective[best][0] < threshold:
        best = next((i for i, (_, adjusted) in enumerate(effective) if adjusted), best)
    start, end, _, basis = spans[best]
    decision, adjusted = effective[best]
    label = "promosi" if decision >= threshold else "nonpromosi"
    if len(re.findall(r"[^\W_]+", text, re.UNICODE)) < 2:
        label, basis = "konteks belum cukup", "teks_singkat"
    elif label == "promosi" and COMMERCIAL.search(text[start:end]) and not WAGER_TERMS.search(text[start:end]):
        label, basis = "perlu verifikasi", "objek_promosi"
    elif label == "nonpromosi":
        for segment in re.finditer(r"[^\n]+", text):
            # Keep hints close together; distant sports and finance articles can coexist.
            for pick in PICK.finditer(segment.group()):
                pos = segment.start() + pick.start()
                a, b = max(segment.start(), pos-120), min(segment.end(), pos+160)
                if SPORT.search(text[a:b]) and STAKE.search(text[a:b]):
                    label, basis = "perlu verifikasi", "taruhan_tersirat"
                    start, end = a, b
                    decision = float(classifier.decision_function(vectorizer.transform([text[a:b]]))[0])
                    break
            if basis == "taruhan_tersirat":
                break
    return dict(policy=POLICY, label=label,
                basis="konteks_peringatan" if adjusted else basis, decision=decision,
                start=start, end=end, covered=len(text), passages=len(spans))

"""Supplementary scanner policy. Published baseline fields keep their original meaning."""
import re

WINDOW = 3200
POLICY = "pemeriksaan-konteks-v1"
QUOTES = re.compile(r'“[^”\n]{1,1500}”|‘[^’\n]{1,1500}’|"[^"\n]{1,1500}"|(?<!\w)\'[^\'\n]{1,1500}\'(?!\w)')
CAUTION = re.compile(r"\b(?:waspadai|hindari|jauhi|peringatan|penipuan|jangan ikuti|literasi digital)\b", re.I)
ATTRIBUTION = re.compile(r"\b(?:pesan|iklan|slogan|kutipan|contoh|iming-iming)\b", re.I)
ACTION = re.compile(r"\b(?:daftar|klaim|pasang|mainkan|bergabung|cairkan)\b", re.I)
GAMBLING = re.compile(r"\b(?:judi|slot|taruhan|togel|jackpot)\b", re.I)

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

def author_context(passage):
    quotes = QUOTES.findall(passage)
    if not any(GAMBLING.search(q) and ACTION.search(q) for q in quotes):
        return None
    outside = QUOTES.sub(" ", passage).strip()
    if CAUTION.search(outside) and ATTRIBUTION.search(outside) and not ACTION.search(outside):
        return outside
    return None

def inspect(text, vectorizer, classifier, threshold, baseline_score):
    spans = list(candidates(text))
    inputs = [span[2] for span in spans]
    contexts = {}
    for i, passage in enumerate(inputs.copy()):
        outside = author_context(passage)
        if outside:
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
    if len(text.split()) < 2:
        label, basis = "konteks belum cukup", "teks_singkat"
    return dict(policy=POLICY, label=label,
                basis="konteks_peringatan" if adjusted else basis, decision=decision,
                start=start, end=end, covered=len(text), passages=len(spans))

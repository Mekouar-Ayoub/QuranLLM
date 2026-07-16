"""
Islamic Q&A business logic — LLM cascade, verse search, theme detection.
Imported by pages/1_qa_system.py which keeps only the Streamlit UI.
"""
import os
import re
import pickle
import unicodedata
import streamlit as st
import numpy as np

# ── Model paths ───────────────────────────────────────────────────────────────
BASE_DIR          = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GPT2_QA_PATH      = os.path.join(BASE_DIR, "models", "gpt2_quran")
LLAMA_MODEL_PATH  = os.path.join(BASE_DIR, "models", "llama_quran")


# Special tokens used during fine-tuning (must match train_gpt2_qa.py)
_QA_CTX = "<|context|>"
_QA_BOS = "<|question|>"
_QA_SEP = "<|answer|>"
_QA_EOS = "<|endoftext|>"

# ── Safety filter — never generate violent Quranic phrases out of context ─────
UNSAFE_PATTERNS = [
    "kill", "slay", "fight", "slaughter", "polytheist", "disbeliever",
    "infidel", "strike", "smite", "wage war", "sacred months",
]

# ── English stop words (too generic to be useful search keywords) ─────────────
EN_STOP_WORDS = {
    "what", "does", "this", "that", "have", "with", "from", "they", "their",
    "there", "when", "where", "which", "should", "person", "during", "about",
    "would", "could", "will", "shall", "make", "made", "come", "came", "take",
    "been", "being", "were", "while", "after", "before", "into", "onto",
    "over", "under", "again", "then", "than", "more", "most", "some",
    "such", "each", "both", "other", "same", "also", "only", "just", "very",
    "much", "many", "like", "said", "says", "tell", "told", "does", "upon",
    "even", "else", "must", "need", "done", "used",
    "normally", "usually", "generally", "typically", "areas", "things",
    "someone", "something", "anything", "everything", "nothing",
    "pass", "passed", "passing",
    "pray",
    "quran", "islam", "islamic", "tell", "mean", "says", "regarding",
    "call", "called", "calling",
    "feel", "feels", "feeling",
    "seek", "seeks", "seeking",
    "find", "finds", "finding",
    "know", "knows", "knowing",
    "want", "wants", "wanting",
    "keep", "keeps", "keeping",
    "show", "shows", "showing",
    "read", "reads", "reading",
    "send", "sends", "sending",
    "puts", "putting",
    "gets", "getting",
    "goes", "going",
    "left", "leaving",
    "give", "gives", "giving",
    "live", "lives", "living",
    "start", "starts", "starting",
}

# ── French → English keyword mapping ─────────────────────────────────────────
FR_TO_EN = {
    "priere": "prayer", "prieres": "prayer", "salat": "salah",
    "ablutions": "ablution", "woudou": "wudu",
    "jeune": "fasting", "ramadan": "ramadan",
    "aumone": "charity", "charite": "charity",
    "pelerinage": "pilgrimage", "hajj": "hajj",
    "foi": "faith", "croyance": "belief",
    "pardon": "forgiveness", "repentir": "repentance",
    "misericorde": "mercy", "clemence": "mercy",
    "connaissance": "knowledge", "sagesse": "wisdom",
    "famille": "family", "mere": "mother", "pere": "father",
    "orphelin": "orphan", "orphelins": "orphan", "enfants": "children",
    "verite": "truth", "peche": "sin", "peches": "sin", "mensonge": "lying",
    "creation": "creation", "paradis": "paradise", "enfer": "hell",
    "resurrection": "resurrection", "jugement": "judgment",
    "prophete": "prophet", "messager": "messenger",
    "musulman": "muslim", "mosquee": "mosque",
    "dieu": "allah", "seigneur": "lord",
    "sincerite": "sincerity", "humilite": "humility",
    "patience": "patience",
    "gratitude": "gratitude",
    "justice": "justice",
    "remercier": "gratitude", "remercie": "gratitude", "remerciement": "gratitude",
    "merci": "gratitude",
    "mort": "death", "mourir": "death", "deces": "death",
    "supplication": "supplication", "invocation": "supplication",
    "dhikr": "dhikr", "rappel": "dhikr",
    "taqwa": "taqwa", "crainte": "taqwa",
    "parents": "parents",
    "createur": "creator", "univers": "universe",
    "pillier": "pillar", "pilier": "pillar",
}

# ── French stop words ─────────────────────────────────────────────────────────
FR_STOP_WORDS = {
    "quoi", "quel", "quelle", "quels", "quelles", "pour", "dans", "avec",
    "sont", "cette", "votre", "notre", "vous", "nous", "leur", "leurs",
    "aussi", "plus", "mais", "donc", "alors", "comme", "faire", "fait",
    "tout", "tous", "toute", "toutes", "bien", "tres", "plus", "peut",
    "doit", "dire", "dit", "vrai", "fois", "apres", "avant", "selon",
    "vers", "cela", "ceci", "faut",
    "comment", "pourquoi", "quand", "combien", "depuis", "entre",
    "dont", "lequel", "laquelle", "lesquels", "lesquelles",
    "sera", "serait", "etait", "avoir", "etre", "avons", "avez",
    "suis", "sommes", "sujet", "propos",
}

# ── THEMES — structured Islamic topic knowledge ───────────────────────────────
THEMES = {
    "iqama_nature": {
        "keywords": ["iqama", "call of nature", "bathroom", "restroom", "toilet",
                     "nature", "urge", "relieved"],
        "qualities_en": ["Purity", "Mindfulness", "Ease", "Practicality"],
        "qualities_ar": "الطهارة، الوعي، التيسير، العملية",
        "action_en": (
            "According to the majority of Islamic scholars (jumhur), if the iqama is called "
            "and you feel a strong urge to use the bathroom, you should relieve yourself first. "
            "The Prophet ﷺ said: 'No prayer is valid when food is ready or when one urgently "
            "needs to answer the call of nature' (Muslim). After relieving yourself, perform "
            "wudu and join the prayer — even if you miss some rak'ahs, pray what you can and "
            "make up the rest. Islam prioritises khushu' (focus) in prayer over rushing."
        ),
        "action_fr": (
            "Selon la majorité des savants islamiques (jumhur), si l'iqama est appelée et que "
            "vous ressentez une envie pressante d'aller aux toilettes, vous devez d'abord vous soulager. "
            "Le Prophète ﷺ a dit : 'Il n'y a pas de prière valide quand la nourriture est prête "
            "ou quand on a une envie urgente de satisfaire un besoin naturel' (Muslim). "
            "Après, effectuez le wudu et rejoignez la prière — même si vous ratez des rak'ahs, "
            "priez ce que vous pouvez et rattrapez le reste."
        ),
        "action_ar": (
            "وفق جمهور العلماء، إذا أُقيمت الصلاة وأنت بحاجة ماسة لقضاء الحاجة، فيجب أن تقضي حاجتك أولاً. "
            "قال النبي ﷺ: 'لا صلاة بحضرة طعام ولا هو يدافعه الأخبثان' (رواه مسلم)."
        ),
    },
    "purification": {
        "keywords": [
            "wudu", "ablution", "wound", "wounded", "wash", "washed", "purif",
            "tayammum", "janabah", "ritual", "ghusl",
        ],
        "qualities_en": ["Purity", "Mindfulness", "Obedience", "Care"],
        "qualities_ar": "الطهارة، الوعي، الطاعة، الاهتمام",
        "action_en": (
            "Islamic jurisprudence (fiqh) permits wiping over a bandage or wound "
            "instead of washing it during wudu. If washing would cause harm, you may "
            "perform tayammum (dry ablution with clean earth/dust) for that area. "
            "Allah says: 'Allah does not burden a soul beyond that it can bear.' "
            "Consult a trusted Islamic scholar for your specific situation."
        ),
        "action_fr": (
            "Le fiqh islamique permet d'essuyer un bandage ou une blessure au lieu de le laver lors du wudu. "
            "Si le lavage est nuisible, vous pouvez effectuer le tayammum pour cette zone. "
            "Allah dit : 'Allah n'impose à une âme que ce qu'elle peut supporter.'"
        ),
        "action_ar": (
            "الفقه الإسلامي يجيز المسح على الجبيرة أو الجرح بدلاً من غسله في الوضوء. "
            "إن كان الغسل يضر، يجوز التيمم على ذلك الجزء."
        ),
    },
    "patience": {
        "keywords": ["patience", "patient", "persevere", "sabr", "endure",
                     "patienter", "epreuve", "difficulte"],
        "qualities_en": ["Patience", "Perseverance", "Resilience", "Hope"],
        "qualities_ar": "الصبر، المثابرة، الأمل، الرضا",
        "action_en": "When facing hardship, pause and remember that Allah is with the patient. Breathe, recite 'إِنَّ اللَّهَ مَعَ الصَّابِرِينَ' (Indeed, Allah is with the patient), and take one step at a time.",
        "action_fr": (
            "Le Coran nous enseigne de chercher l'aide d'Allah à travers la patience (sabr) et la prière. "
            "Face aux difficultés, rappelez-vous : 'Certes, Allah est avec les patients.' "
            "Prenez les choses une étape à la fois et faites confiance à la sagesse divine."
        ),
        "action_ar": "عند مواجهة المصاعب، توقف وتذكر أن الله مع الصابرين. اقرأ: 'إِنَّ اللَّهَ مَعَ الصَّابِرِينَ' وخذ الأمور خطوة بخطوة.",
    },
    "family": {
        "keywords": ["parents", "mother", "father", "orphan", "children", "bequest", "inherit",
                     "famille", "mere", "pere", "enfants", "orphelin"],
        "qualities_en": ["Love", "Respect", "Kindness", "Responsibility"],
        "qualities_ar": "المحبة، الاحترام، اللطف، المسؤولية",
        "action_en": "Honor your parents with kind words and deeds every day. Call them, help them, and make du'a for them — 'My Lord, have mercy on them as they raised me when I was small.' (17:24).",
        "action_fr": "Honorez vos parents par de bonnes paroles et actions chaque jour. Appelez-les, aidez-les et faites du du'a : 'Seigneur, fais-leur miséricorde comme ils m'ont élevé enfant.' (17:24).",
        "action_ar": "أكرم والديك بالكلمات والأفعال الطيبة كل يوم. اتصل بهم وساعدهم وادع لهم: 'رَبِّ ارْحَمْهُمَا كَمَا رَبَّيَانِي صَغِيرًا'.",
    },
    "knowledge": {
        "keywords": ["knowledge", "wisdom", "science",
                     "connaissance", "sagesse", "savoir"],
        "qualities_en": ["Curiosity", "Humility", "Wisdom", "Reflection"],
        "qualities_ar": "الفضول، التواضع، الحكمة، التأمل",
        "action_en": "Dedicate time each day to learning. Read the Quran with reflection (tadabur), seek knowledge in all fields, and remember: 'My Lord, increase me in knowledge.' (20:114).",
        "action_fr": "Consacrez du temps chaque jour à l'apprentissage. Lisez le Coran avec réflexion (tadabur), cherchez la connaissance dans tous les domaines : 'Seigneur, accroîs ma connaissance.' (20:114).",
        "action_ar": "خصص وقتاً يومياً للتعلم. اقرأ القرآن بتدبر، واطلب العلم في جميع المجالات، وتذكر دعاء: 'رَبِّ زِدْنِي عِلْمًا'.",
    },
    "gratitude": {
        "keywords": ["gratitude", "grateful", "thankful", "shukr", "remercier"],
        "qualities_en": ["Gratitude", "Contentment", "Generosity", "Joy"],
        "qualities_ar": "الشكر، القناعة، الكرم، الفرح",
        "action_en": "Each morning, list three blessings you are grateful for. Say 'الحمد لله' (All praise to Allah) and share goodness with others — gratitude multiplies when shared.",
        "action_fr": "Chaque matin, citez trois bénédictions pour lesquelles vous êtes reconnaissant. Dites 'الحمد لله' (Toute louange appartient à Allah) et partagez le bien avec les autres.",
        "action_ar": "كل صباح، اذكر ثلاث نعم تشكر عليها. قل 'الحمد لله' وشارك الخير مع الآخرين.",
    },
    "charity": {
        "keywords": ["charity", "sadaqa", "zakat", "alms", "orphan", "poor",
                     "aumone", "charite", "pauvres"],
        "qualities_en": ["Generosity", "Compassion", "Justice", "Brotherhood"],
        "qualities_ar": "الكرم، الرحمة، العدل، الأخوة",
        "action_en": "Give charity regularly, even a small amount. Smile at someone, share food, or help a neighbor — every act of goodness is sadaqa.",
        "action_fr": "Donnez l'aumône régulièrement, même un petit montant. Souriez, partagez votre nourriture ou aidez un voisin — chaque acte de bonté est une sadaqa.",
        "action_ar": "تصدق بانتظام، حتى بالقليل. ابتسم لشخص، شارك طعامك، أو ساعد جارك — كل عمل خير صدقة.",
    },
    "forgiveness": {
        "keywords": ["forgive", "mercy", "forgiveness", "repent", "pardon",
                     "pardonner", "misericorde", "repentir"],
        "qualities_en": ["Mercy", "Compassion", "Humility", "Purification"],
        "qualities_ar": "الرحمة، الرأفة، التواضع، التطهر",
        "action_en": "Seek forgiveness daily with sincerity. Say 'أَسْتَغْفِرُ اللَّهَ' and resolve to improve. Forgive others as you wish to be forgiven.",
        "action_fr": "Demandez pardon chaque jour avec sincérité. Dites 'أَسْتَغْفِرُ اللَّهَ' et résolvez-vous à vous améliorer. Pardonnez aux autres comme vous souhaitez être pardonné.",
        "action_ar": "اطلب المغفرة يومياً بصدق. قل 'أستغفر الله' وعزم على التحسين. اغفر للآخرين كما تتمنى أن يُغفر لك.",
    },
    "faith": {
        "keywords": ["faith", "belief", "iman", "foi", "croyance"],
        "qualities_en": ["Faith", "Sincerity", "Trust", "Steadfastness"],
        "qualities_ar": "الإيمان، الإخلاص، التوكل، الثبات",
        "action_en": "Strengthen your faith through daily remembrance (dhikr). Say 'لا إله إلا الله' with awareness of its meaning — it anchors the heart in times of doubt.",
        "action_fr": "Renforcez votre foi par le dhikr quotidien. Dites 'لا إله إلا الله' en comprenant sa signification — cela ancre le cœur dans les moments de doute.",
        "action_ar": "قوِّ إيمانك بالذكر اليومي. قل 'لا إله إلا الله' مع استحضار معناها.",
    },
    "justice": {
        "keywords": ["justice", "equity"],
        "qualities_en": ["Justice", "Integrity", "Courage", "Fairness"],
        "qualities_ar": "العدل، النزاهة، الشجاعة، الإنصاف",
        "action_en": "Stand for justice even when it is difficult. Speak the truth, fulfill your promises, and treat everyone fairly regardless of their background.",
        "action_fr": "Défendez la justice même lorsque c'est difficile. Dites la vérité, tenez vos promesses et traitez tout le monde équitablement.",
        "action_ar": "قف من أجل العدل حتى حين يكون صعباً. قل الحق وأوف بوعودك وعامل الجميع بإنصاف.",
    },
    "creation": {
        "keywords": ["creation", "universe", "heavens", "earth"],
        "qualities_en": ["Wonder", "Reflection", "Gratitude", "Humility"],
        "qualities_ar": "الدهشة، التأمل، الشكر، التواضع",
        "action_en": "Look around you at nature and reflect on the signs of Allah. Take a moment outdoors, observe the sky, and remember: 'In the creation of the heavens and the earth are signs for those of understanding.' (3:190).",
        "action_fr": "Regardez la nature autour de vous et méditez sur les signes d'Allah. 'Dans la création des cieux et de la terre il y a des signes pour les gens doués d'intelligence.' (3:190).",
        "action_ar": "انظر حولك في الطبيعة وتأمل في آيات الله. اقضِ لحظة في الهواء الطلق وتأمل السماء.",
    },
    "prayer": {
        "keywords": ["prayer", "salah", "priere", "prieres", "salat"],
        "qualities_en": ["Devotion", "Humility", "Gratitude", "Discipline"],
        "qualities_ar": "الخشوع، التواضع، الشكر، الانضباط",
        "action_en": "Establish your five daily prayers. Use each prayer as a moment to pause, reflect, and reconnect with your Creator. Even two minutes of sincere focus can transform your day.",
        "action_fr": "Établissez vos cinq prières quotidiennes. Utilisez chaque prière comme un moment de pause et de reconnexion avec votre Créateur.",
        "action_ar": "أقم الصلوات الخمس في أوقاتها. استخدم كل صلاة لحظة للتأمل والتواصل مع الخالق.",
    },
}

DEFAULT_THEME = {
    "qualities_en": ["Reflection", "Sincerity", "Wisdom", "Devotion"],
    "qualities_ar": "التأمل، الإخلاص، الحكمة، التفكر",
    "action_en": "Reflect deeply on the verse above. Recite it slowly, understand its meaning, and ask: how can this teaching guide my actions today?",
    "action_fr": "Méditez profondément sur ce verset. Récitez-le lentement, comprenez son sens et demandez-vous : comment cet enseignement peut-il guider mes actions aujourd'hui ?",
    "action_ar": "تأمل في الآية أعلاه. رددها ببطء، استوعب معناها، واسأل: كيف يمكن لهذا التعليم أن يوجه أفعالي اليوم؟",
}


# ─────────────────────────── Utility functions ───────────────────────────────

def detect_language(text: str) -> str:
    """Return 'ar' for Arabic, 'fr' for French, 'en' otherwise."""
    arabic_chars = sum(1 for c in text if '؀' <= c <= 'ۿ')
    if arabic_chars > len(text) * 0.2:
        return "ar"
    try:
        from langdetect import detect
        lang = detect(text)
        return lang if lang in ("ar", "fr", "en") else "en"
    except Exception:
        return "en"


def is_safe_output(text: str, question: str = "", context: str = "") -> bool:
    """Return False if generated text contains dangerous or useless content."""
    t = text.lower().strip()
    if any('؀' <= c <= 'ۿ' for c in text):
        return False
    if any(ord(c) < 32 or (127 <= ord(c) <= 159) for c in text):
        return False
    good = sum(1 for c in t if c.isalpha() or c.isspace() or c in '.,!?;:\'"()-')
    if len(t) > 0 and good / len(t) < 0.5:
        return False
    if any(pat in t for pat in UNSAFE_PATTERNS):
        return False
    if len(t) < 50:
        return False
    if question and question.lower()[:40] in t:
        return False
    if context and t in context.lower():
        return False
    if context:
        ctx_words = set(context.lower().split())
        out_words = t.split()
        if out_words and sum(1 for w in out_words if w in ctx_words) / len(out_words) > 0.8:
            return False
    _BAD_PREFIXES = [
        "a muslim asks:", "according to islamic", "islamic question:",
        "what does the quran say", "que dit le quran", "what does islam say",
        "based on the above", "quran says:", "the quran says:",
    ]
    for bad in _BAD_PREFIXES:
        if t.startswith(bad):
            return False
    # Reject looping: one content word (4+ chars) appearing > 20% of content words.
    # Using len > 3 excludes French/English function words ("les", "the", "que", "est")
    # that appear legitimately in every sentence and would false-positive at lower thresholds.
    words = [w for w in re.split(r'\W+', t) if len(w) > 3]
    if words:
        from collections import Counter
        top_freq = Counter(words).most_common(1)[0][1]
        if top_freq / len(words) > 0.20:
            return False
    return True


def strip_accents(text: str) -> str:
    """Remove diacritics so 'prière' matches 'priere', 'être' matches 'etre'."""
    return "".join(
        c for c in unicodedata.normalize("NFD", text)
        if unicodedata.category(c) != "Mn"
    )


# ─────────────────────────── Islamic question guard ──────────────────────────

_ISLAMIC_KEYWORDS = {
    "allah", "islam", "muslim", "muslims", "quran", "coran", "prophet", "prophete",
    "muhammad", "mohammed", "mosque", "mosquee", "prayer", "priere", "salah", "salat",
    "wudu", "ablution", "fasting", "jeune", "ramadan", "zakat", "hajj", "pelerinage",
    "iman", "faith", "foi", "belief", "croyance", "taqwa",
    "fiqh", "halal", "haram", "sunnah", "hadith", "qibla", "rakaa", "rakat",
    "iqama", "adhan", "tayammum", "ghusl", "janabah", "nifas", "tawaf", "ihram",
    "arafat", "mecca", "medine", "medina",
    "sadaqa", "charity", "aumone", "charite", "sabr", "patience", "shukr", "gratitude",
    "tawbah", "repentance", "repentir", "forgiveness", "pardon", "mercy", "misericorde",
    "dhikr", "dua", "supplication", "invocation",
    "paradise", "paradis", "hell", "enfer", "judgment", "jugement", "resurrection",
    "angel", "ange", "jinn", "shaytan", "iblis",
    "mufti", "imam", "sheikh", "scholar", "fatwa", "tafsir", "tajwid",
    "islamique", "coranique",
    "الله", "اسلام", "صلاة", "قرآن", "مسجد", "رمضان",
}

_ISLAMIC_THEMES_WORDS = {kw.lower() for _t in THEMES.values() for kw in _t["keywords"]}


def is_islamic_question(question: str) -> bool:
    """Return True if the question is about Islam/Quran/Islamic practice."""
    if sum(1 for c in question if '؀' <= c <= 'ۿ') > 2:
        return True
    q_lower = strip_accents(question.lower())
    words = set(re.split(r'\W+', q_lower))
    if words & _ISLAMIC_KEYWORDS:
        return True
    if words & _ISLAMIC_THEMES_WORDS:
        return True
    for kw in _ISLAMIC_KEYWORDS | _ISLAMIC_THEMES_WORDS:
        if len(kw) > 4 and kw in q_lower:
            return True
    return False


def build_keywords(question: str) -> list:
    """Extract search keywords; translate French terms to English equivalents."""
    q_lower = question.lower().replace("-", " ").replace("'", "").replace("’", "")
    raw = [w.strip(".,?!;:()[]{}") for w in q_lower.split()]
    keywords = set()
    for w in raw:
        w_norm = strip_accents(w)
        if w_norm in FR_TO_EN:
            mapped = FR_TO_EN[w_norm]
            if mapped:
                keywords.add(mapped)
            continue
        if len(w_norm) <= 3 or w_norm in EN_STOP_WORDS or w_norm in FR_STOP_WORDS:
            continue
        keywords.add(w_norm)
    return list(keywords)


def to_arabic_numerals(n: int) -> str:
    """Convert an integer to Arabic-Indic digit characters (٠١٢٣...)."""
    digits = "٠١٢٣٤٥٦٧٨٩"
    return "".join(digits[int(d)] for d in str(n))


def _kw_match(keyword: str, text: str) -> int:
    """Count whole-word occurrences of keyword in text (prevents 'faith' matching 'unfaithfully')."""
    return len(re.findall(r'\b' + re.escape(keyword) + r'\b', text))


def score_verse(translation: str, keywords: list) -> float:
    """Score a verse by keyword relevance with tie-breaking on total occurrences."""
    tr_lower = translation.lower()
    counts = {kw: _kw_match(kw, tr_lower) for kw in keywords}
    distinct = sum(1 for c in counts.values() if c > 0)
    if distinct == 0:
        return 0.0
    total = sum(counts.values())
    return distinct + min(total, 99) / 1000.0


# ─────────────────────────── Semantic verse search ───────────────────────────

_SBERT_MODEL = None          # loaded once, kept in memory
_VERSE_CORPUS: list = []     # list of verse dicts (flat, all surahs)
_VERSE_EMBEDDINGS = None     # np.ndarray shape (n_verses, emb_dim)

_SBERT_MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"
_EMB_CACHE = os.path.join(BASE_DIR, "data", "verse_embeddings.npy")
_CORPUS_CACHE = os.path.join(BASE_DIR, "data", "verse_corpus.pkl")
_SEMANTIC_THRESHOLD = 0.52   # below this → no verse returned

# Meta-question patterns: "que dit le Quran sur X" → extract X for cleaner embedding
_META_Q_PATTERNS = [
    r"que (?:dit|disent?)\s+(?:le\s+)?(?:quran|coran|allah|islam|dieu)\s+(?:sur|a\s+propos\s+de|concernant)\s+(.+)",
    r"qu(?:e|')\s*est.?ce que\s+(?:le\s+)?(?:quran|coran|islam)\s+dit\s+(?:sur|a\s+propos\s+de)\s+(.+)",
    r"what does (?:the\s+)?(?:quran|islam|allah)\s+say (?:about|on|regarding)\s+(.+)",
    r"what does (?:the\s+)?(?:quran|islam|allah)\s+(?:say|teach|mention)\s+(?:about|on|regarding)\s+(.+)",
    r"what (?:is|are) the (?:quran(?:ic)?|islamic?)\s+(?:view|position|ruling|teachings?)\s+(?:on|about)\s+(.+)",
]


def _topic_for_verse_search(question: str) -> str:
    """
    Derive a clean search query for verse retrieval:
    1. Strip meta-question framing ("que dit le Quran sur X" → "X")
    2. Translate key French words to English via FR_TO_EN mapping
    This prevents SBERT from matching "what does the Quran say" to meta-verses about revelation.
    """
    q = strip_accents(question.strip())
    for pat in _META_Q_PATTERNS:
        m = re.search(pat, q.lower())
        if m:
            candidate = m.group(1).strip()
            if len(candidate) > 2:
                q = candidate
                break
    words = q.lower().split()
    return " ".join(FR_TO_EN.get(w, w) for w in words)


def _load_sbert():
    global _SBERT_MODEL
    if _SBERT_MODEL is None:
        from sentence_transformers import SentenceTransformer
        _SBERT_MODEL = SentenceTransformer(_SBERT_MODEL_NAME)
    return _SBERT_MODEL


def _get_verse_embeddings(quran: list, quran_en_data: list, translations_en: dict):
    """Return (corpus, embeddings). Builds + caches on first call."""
    global _VERSE_CORPUS, _VERSE_EMBEDDINGS
    if _VERSE_EMBEDDINGS is not None:
        return _VERSE_CORPUS, _VERSE_EMBEDDINGS

    # Try loading from disk
    if os.path.exists(_EMB_CACHE) and os.path.exists(_CORPUS_CACHE):
        import pickle
        _VERSE_EMBEDDINGS = np.load(_EMB_CACHE)
        with open(_CORPUS_CACHE, "rb") as f:
            _VERSE_CORPUS = pickle.load(f)
        return _VERSE_CORPUS, _VERSE_EMBEDDINGS

    # Build corpus
    corpus = []
    ar_lookup = {s.get("id"): s for s in quran}
    for surah in quran_en_data:
        sid = surah.get("id")
        surah_ar = ar_lookup.get(sid, {})
        for verse in surah.get("verses", []):
            vid = verse.get("id")
            tr = verse.get("translation", "").strip()
            if not tr:
                continue
            ar_verse = next((v for v in surah_ar.get("verses", []) if v.get("id") == vid), {})
            corpus.append({
                "surah_id": sid,
                "surah_name": surah_ar.get("name", ""),
                "surah_tr": surah_ar.get("transliteration", ""),
                "verse_id": vid,
                "text": ar_verse.get("text", ""),
                "translation": tr,
            })

    # Compute embeddings
    model = _load_sbert()
    translations = [item["translation"] for item in corpus]
    embeddings = model.encode(translations, batch_size=128, show_progress_bar=False,
                              convert_to_numpy=True)

    # Cache to disk
    np.save(_EMB_CACHE, embeddings)
    import pickle
    with open(_CORPUS_CACHE, "wb") as f:
        pickle.dump(corpus, f)

    _VERSE_CORPUS = corpus
    _VERSE_EMBEDDINGS = embeddings
    return _VERSE_CORPUS, _VERSE_EMBEDDINGS


def _semantic_verse_search(question: str, quran: list, quran_en_data: list,
                            translations_en: dict) -> tuple[list, float]:
    """Return (results, best_score). results=[] if below threshold or on error."""
    try:
        corpus, embeddings = _get_verse_embeddings(quran, quran_en_data, translations_en)
        model = _load_sbert()
        search_query = _topic_for_verse_search(question)
        q_emb = model.encode([search_query], convert_to_numpy=True)
        from sklearn.metrics.pairwise import cosine_similarity
        scores = cosine_similarity(q_emb, embeddings)[0]
        best_idx = int(scores.argmax())
        best_score = float(scores[best_idx])
        if best_score < _SEMANTIC_THRESHOLD:
            return [], round(best_score, 3)
        # Block verses whose translations contain violent/war content out of context
        translation = corpus[best_idx].get("translation", "").lower()
        if any(pat in translation for pat in UNSAFE_PATTERNS):
            return [], round(best_score, 3)
        result = dict(corpus[best_idx])
        result["is_related"] = True
        result["semantic_score"] = round(best_score, 3)
        return [result], round(best_score, 3)
    except Exception:
        return [], 0.0


# ─────────────────────────── Quran search ────────────────────────────────────

def search_quran(question: str, quran: list, quran_en_data: list, translations_en: dict,
                 _score_out: list | None = None) -> list:
    """
    Search for the most relevant Quranic verse.
    Priority: surah name match → semantic similarity (SBERT) → keyword fallback.
    Returns at most one verse, or [] if nothing exceeds the relevance threshold.
    If _score_out is a list, appends the best SBERT score (float) to it for logging.
    """
    q_lower = question.lower().replace("-", " ").replace("’", "").replace("’", "")

    # 1. Surah name match — highest priority, return first verse(s) of that surah
    for surah in quran:
        name_tr = surah.get("transliteration", "").lower().replace("-", " ").replace("’", "")
        name_ar = surah.get("name", "")
        surah_mentioned = (
            name_tr in q_lower
            or name_ar in question
            or any(w in q_lower for w in name_tr.split() if len(w) > 4)
        )
        if surah_mentioned:
            results = []
            seen = set()
            for verse in surah.get("verses", [])[:5]:
                key = (surah.get("id"), verse.get("id"))
                if key not in seen:
                    seen.add(key)
                    results.append({
                        "surah_id": surah.get("id"),
                        "surah_name": surah.get("name"),
                        "surah_tr": surah.get("transliteration"),
                        "verse_id": verse.get("id"),
                        "text": verse.get("text", ""),
                        "translation": translations_en.get(key, ""),
                        "is_related": True,
                    })
            if results:
                return results

    # 2. Semantic search (SBERT) — primary retrieval method
    semantic, verse_score = _semantic_verse_search(question, quran, quran_en_data, translations_en)
    if _score_out is not None:
        _score_out.append(verse_score)
    if semantic:
        return semantic
    # If SBERT embeddings are loaded it means the search ran and found nothing above
    # the threshold — keyword fallback would only add noise, so skip it.
    if _VERSE_EMBEDDINGS is not None:
        return []

    # 3. Keyword fallback — only if sentence-transformers unavailable
    keywords = build_keywords(question)
    if not keywords:
        return []
    seen = set()
    scored = []
    ar_lookup = {s.get("id"): s for s in quran}
    for surah in quran_en_data:
        sid = surah.get("id")
        surah_ar = ar_lookup.get(sid, {})
        for verse in surah.get("verses", []):
            vid = verse.get("id")
            tr = verse.get("translation", "")
            s = score_verse(tr, keywords)
            if s >= 2:  # at least 2 distinct keywords must match
                key = (sid, vid)
                if key not in seen:
                    seen.add(key)
                    ar_verse = next(
                        (v for v in surah_ar.get("verses", []) if v.get("id") == vid), {}
                    )
                    scored.append((s, {
                        "surah_id": sid,
                        "surah_name": surah_ar.get("name", ""),
                        "surah_tr": surah_ar.get("transliteration", ""),
                        "verse_id": vid,
                        "text": ar_verse.get("text", ""),
                        "translation": tr,
                        "is_related": True,
                    }))
    if scored:
        scored.sort(key=lambda x: x[0], reverse=True)
        return [scored[0][1]]
    return []


# ─────────────────────────── Hadith search ───────────────────────────────────

_HADITH_CORPUS: list = []
_HADITH_EMBEDDINGS = None
_HADITH_EMB_CACHE  = os.path.join(BASE_DIR, "data", "hadith_embeddings.npy")
_HADITH_CRP_CACHE  = os.path.join(BASE_DIR, "data", "hadith_corpus.pkl")
_HADITH_THRESHOLD  = 0.55   # higher than verse threshold — hadiths are more specific


def _get_hadith_embeddings():
    """Load hadith corpus + embeddings from disk cache (built by download_hadiths.py)."""
    global _HADITH_CORPUS, _HADITH_EMBEDDINGS
    if _HADITH_EMBEDDINGS is not None:
        return _HADITH_CORPUS, _HADITH_EMBEDDINGS
    if not (os.path.exists(_HADITH_EMB_CACHE) and os.path.exists(_HADITH_CRP_CACHE)):
        return [], None
    _HADITH_EMBEDDINGS = np.load(_HADITH_EMB_CACHE)
    with open(_HADITH_CRP_CACHE, "rb") as f:
        _HADITH_CORPUS = pickle.load(f)
    return _HADITH_CORPUS, _HADITH_EMBEDDINGS


def search_hadiths(question: str) -> dict | None:
    """
    Return the best matching hadith for the question via semantic similarity,
    or None if below threshold or corpus not available.
    """
    try:
        import pickle as _pickle
        corpus, embeddings = _get_hadith_embeddings()
        if embeddings is None or len(corpus) == 0:
            return None
        model = _load_sbert()
        q_emb = model.encode([question], convert_to_numpy=True)
        from sklearn.metrics.pairwise import cosine_similarity
        scores = cosine_similarity(q_emb, embeddings)[0]
        best_idx = int(scores.argmax())
        best_score = float(scores[best_idx])
        if best_score < _HADITH_THRESHOLD:
            return None
        result = dict(corpus[best_idx])
        result["semantic_score"] = round(best_score, 3)
        return result
    except Exception:
        return None


# ─────────────────────────── Theme detection ─────────────────────────────────

def detect_theme(question: str, verse_translation: str = "") -> tuple:
    """Return (theme_name, theme_dict) for the best matching theme."""
    if verse_translation:
        tr_lower = verse_translation.lower()
        best_theme, best_score = None, 0
        for theme_name, theme in THEMES.items():
            s = sum(1 for kw in theme["keywords"] if kw in tr_lower)
            if s > best_score:
                best_score, best_theme = s, theme_name
        if best_score >= 1:
            return best_theme, THEMES[best_theme]

    q_lower = question.lower()
    for theme_name, theme in THEMES.items():
        matches = sum(1 for kw in theme["keywords"] if kw in q_lower)
        if matches >= 2:
            return theme_name, theme

    return "general", DEFAULT_THEME


def fallback_response(question: str, lang: str) -> str:
    """
    Always produce a useful Islamic response even when no DB/verse/theme matches.
    Builds an answer from the question keywords and general Islamic knowledge.
    """
    q_lower = strip_accents(question.lower())
    keywords = build_keywords(question)

    # Try single-keyword theme match (lower bar than detect_theme's >=2)
    for theme_name, theme in THEMES.items():
        for kw in theme["keywords"]:
            if kw in q_lower or kw in keywords:
                action = theme.get(f"action_{lang}", theme.get("action_en", ""))
                if action:
                    if lang == "fr":
                        return (
                            f"En islam, concernant votre question sur **{question}** :\n\n"
                            f"{action}\n\n"
                            "Pour une réponse plus précise ou une fatwa, consultez un savant islamique qualifié."
                        )
                    elif lang == "ar":
                        return (
                            f"بخصوص سؤالك: **{question}**\n\n"
                            f"{action}\n\n"
                            "للحصول على إجابة أكثر دقة أو فتوى، استشر عالماً إسلامياً مؤهلاً."
                        )
                    else:
                        return (
                            f"Regarding your question about **{question}**:\n\n"
                            f"{action}\n\n"
                            "For a more precise ruling (fatwa), please consult a qualified Islamic scholar."
                        )

    # No theme matched — give a general Islamic Q&A response
    if lang == "fr":
        return (
            f"Votre question : **{question}**\n\n"
            "En islam, toutes les questions de pratique et de croyance sont traitées par la jurisprudence islamique (fiqh), "
            "basée sur quatre sources principales : le Coran, la Sunnah du Prophète ﷺ, le consensus des savants (ijma') "
            "et le raisonnement analogique (qiyas).\n\n"
            "Pour cette question spécifique, nous vous recommandons de :\n"
            "• Consulter un imam ou un savant islamique qualifié\n"
            "• Rechercher dans les livres de fiqh classiques (Fiqh al-Sunnah, Al-Mughni, etc.)\n"
            "• Consulter des sites islamiques de référence (IslamQA, Islamweb)\n\n"
            "Allah dit : « Demandez aux gens du rappel si vous ne savez pas. » (Coran 16:43)"
        )
    elif lang == "ar":
        return (
            f"سؤالك : **{question}**\n\n"
            "في الإسلام، تُعالج جميع مسائل العقيدة والعمل بالفقه الإسلامي المستند إلى القرآن الكريم "
            "والسنة النبوية والإجماع والقياس.\n\n"
            "يُنصح بمراجعة عالم إسلامي متخصص للحصول على الإجابة الدقيقة. "
            "قال الله تعالى: ﴿فَاسْأَلُوا أَهْلَ الذِّكْرِ إِن كُنتُمْ لَا تَعْلَمُونَ﴾ (النحل: 43)"
        )
    else:
        return (
            f"Your question: **{question}**\n\n"
            "In Islam, all questions of practice and belief are addressed through Islamic jurisprudence (fiqh), "
            "based on four main sources: the Quran, the Sunnah of the Prophet ﷺ, scholarly consensus (ijma'), "
            "and analogical reasoning (qiyas).\n\n"
            "For this specific question, we recommend:\n"
            "• Consulting a qualified imam or Islamic scholar\n"
            "• Searching classical fiqh books (Fiqh al-Sunnah, Al-Mughni, etc.)\n"
            "• Visiting reference Islamic sites (IslamQA, Islamweb)\n\n"
            "Allah says: 'Ask the people of knowledge if you do not know.' (Quran 16:43)"
        )


def build_structured_answer(question: str, verse_results: list) -> dict | None:
    """Build a structured Islamic answer from verse results."""
    if not verse_results:
        return None
    best = verse_results[0]
    translation = best.get("translation", "")
    theme_name, theme = detect_theme(question, translation)
    sentences = re.split(r'(?<=[.!?])\s+', translation.strip())
    summary_en = sentences[0] if sentences else translation
    if len(summary_en) < 40 and len(sentences) > 1:
        summary_en = " ".join(sentences[:2])
    ref = f"Surah {best['surah_id']} ({best['surah_name']}), Verse {best['verse_id']}"
    return {
        "theme": theme_name,
        "summary_en": summary_en,
        "full_translation": translation,
        "arabic_verse": best["text"],
        "reference": ref,
        "qualities_en": theme["qualities_en"],
        "qualities_ar": theme["qualities_ar"],
        "action_en": theme["action_en"],
        "action_ar": theme["action_ar"],
    }


# ─────────────────────────── LLM cascade ─────────────────────────────────────

@st.cache_resource(show_spinner="Chargement GPT-2 Q&A islamique...")
def _load_gpt2_qa():
    """Load the fine-tuned Q&A model (trained by scripts/train_gpt2_qa.py)."""
    from transformers import GPT2LMHeadModel, GPT2TokenizerFast
    tok = GPT2TokenizerFast.from_pretrained(GPT2_QA_PATH)
    tok.pad_token = tok.eos_token
    mdl = GPT2LMHeadModel.from_pretrained(GPT2_QA_PATH)
    mdl.eval()
    return tok, mdl


@st.cache_resource(show_spinner="Chargement LLaMA islamique...")
def _load_llama():
    import torch
    from transformers import LlamaForCausalLM, GPT2TokenizerFast
    # Use GPT-2 tokenizer (retrained LLaMA uses GPT-2 vocab)
    tok = GPT2TokenizerFast.from_pretrained(LLAMA_MODEL_PATH)
    tok.pad_token = tok.eos_token
    mdl = LlamaForCausalLM.from_pretrained(LLAMA_MODEL_PATH)
    mdl.eval()
    return tok, mdl


def _build_prompt(question: str, verse_translation: str, db_answer_text: str) -> str:
    lang = detect_language(question)
    if lang == "ar":
        lang_instr = "أجب باللغة العربية بشكل كامل."
        structure = "1. إجابة مباشرة\n2. الحكم الشرعي ودليله\n3. توجيه عملي"
    elif lang == "fr":
        lang_instr = "Réponds entièrement en français."
        structure = "1. Réponse directe\n2. Explication islamique et justification\n3. Guide pratique"
    else:
        lang_instr = "Answer entirely in English."
        structure = "1. Direct answer\n2. Islamic ruling and its basis\n3. Practical guidance"

    parts = []
    if verse_translation:
        parts.append(f"Quranic reference: {verse_translation[:500]}")
    if db_answer_text:
        parts.append(f"Islamic knowledge base: {db_answer_text[:500]}")
    ctx = "\n\n".join(parts)

    system = (
        "You are a knowledgeable Islamic scholar assistant. "
        f"{lang_instr} "
        "Give clear explanations with Islamic rulings and practical guidance. "
        "Do not generate or quote Quranic Arabic text."
    )
    if ctx:
        user_msg = f"Sources:\n{ctx}\n\nQuestion: {question}\n\n{structure}"
    else:
        user_msg = f"Question about Islamic practice: {question}\n\n{structure}"
    return f"<s>[INST] {system}\n\n{user_msg} [/INST]"




def _call_gpt2_qa(question: str, verse: str = "", db_ans: str = "") -> str | None:
    """Use the fine-tuned Q&A GPT-2 model to generate an Islamic answer."""
    if not os.path.isdir(GPT2_QA_PATH):
        return None
    try:
        import torch
        tok, mdl = _load_gpt2_qa()

        # Build prompt matching the training format (with or without context)
        context_text = ""
        if db_ans:
            context_text = db_ans[:200]
        elif verse:
            context_text = verse[:200]

        if context_text:
            prompt = f"{_QA_CTX}{context_text}{_QA_BOS}{question}{_QA_SEP}"
        else:
            prompt = f"{_QA_BOS}{question}{_QA_SEP}"

        inputs = tok(prompt, return_tensors="pt", truncation=True, max_length=400)
        prompt_len = inputs["input_ids"].shape[1]

        with torch.no_grad():
            out = mdl.generate(
                **inputs,
                max_new_tokens=300,
                num_beams=4,
                no_repeat_ngram_size=3,
                repetition_penalty=1.3,
                length_penalty=1.2,
                early_stopping=True,
                do_sample=False,
                pad_token_id=tok.eos_token_id,
            )

        generated = tok.decode(out[0][prompt_len:], skip_special_tokens=False)
        # Stop at end-of-text or next question marker
        for stop in [_QA_EOS, _QA_BOS]:
            if stop in generated:
                generated = generated[:generated.index(stop)]
        result = generated.strip()

        full_ctx = " ".join(filter(None, [verse, db_ans]))
        return result if is_safe_output(result, question, full_ctx) else None
    except Exception:
        return None


def _call_local_llama(question: str, verse: str = "", db_ans: str = "") -> str | None:
    if not os.path.isdir(LLAMA_MODEL_PATH):
        return None
    try:
        import torch
        tok, mdl = _load_llama()

        # Build prompt matching the training format
        context_text = db_ans[:200] if db_ans else (verse[:200] if verse else "")
        if context_text:
            prompt = f"{_QA_CTX}{context_text}{_QA_BOS}{question}{_QA_SEP}"
        else:
            prompt = f"{_QA_BOS}{question}{_QA_SEP}"

        inputs = tok(prompt, return_tensors="pt", truncation=True, max_length=400)
        prompt_len = inputs["input_ids"].shape[1]

        with torch.no_grad():
            out = mdl.generate(
                **inputs,
                max_new_tokens=300,
                num_beams=4,
                no_repeat_ngram_size=3,
                repetition_penalty=1.3,
                length_penalty=1.2,
                early_stopping=True,
                do_sample=False,
                pad_token_id=tok.eos_token_id,
            )

        generated = tok.decode(out[0][prompt_len:], skip_special_tokens=False)
        for stop in [_QA_EOS, _QA_BOS, _QA_CTX]:
            if stop in generated:
                generated = generated[:generated.index(stop)]
        result = generated.strip()

        full_ctx = " ".join(filter(None, [verse, db_ans]))
        return result if is_safe_output(result, question, full_ctx) else None
    except Exception:
        return None


def generate_answer(question: str, verse_translation: str = "", db_answer_text: str = "") -> tuple | None:
    """
    LLM cascade: fine-tuned GPT-2 Q&A → GPT-2 Quran → LLaMA Quran.
    Returns (source_name, answer_text) or None.
    Never generates Quranic Arabic text.
    """
    if not question:
        return None

    # 1. GPT-2 fine-tuné sur les paires Q&A islamiques
    result = _call_gpt2_qa(question, verse_translation, db_answer_text)
    if result:
        return ("gpt2-quran", result)

    # 2. LLaMA entraîné from scratch (vocabulaire GPT-2)
    result = _call_local_llama(question, verse_translation, db_answer_text)
    if result:
        return ("llama-quran", result)

    return None

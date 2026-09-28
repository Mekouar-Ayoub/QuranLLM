import unicodedata
import re

ARABIC_LETTERS = set('ابتثجحخدذرزسشصضطظعغفقكلمنهويء')


def strip_tashkeel(text: str) -> str:
    normalized = unicodedata.normalize('NFKD', text)
    return ''.join(c for c in normalized if not unicodedata.combining(c))


def normalize(word: str) -> str:
    w = strip_tashkeel(word)
    w = w.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
    w = w.replace('ة', 'ه')
    w = w.replace('ى', 'ي')
    w = w.replace('ٰ', 'ا').replace('ٱ', 'ا')
    w = w.replace('ؤ', 'و').replace('ئ', 'ي')
    return w.strip()


def extract_root_arabic(word: str) -> str | None:
    """
    Extrait la racine trilitère probable d'un mot arabe.
    Étapes :
      1. Suppression des diacritiques et normalisation des lettres
      2. Suppression des préfixes : ال, أل, إل, و, ف, ب, ك, ل, س, أ
      3. Suppression du ا initial (pluriel brisé)
      4. Suppression des suffixes : ون, ين, ات, ان
      5. Retour des 3 premières lettres restantes
    """
    if not word or not word.strip():
        return None

    w = normalize(word)

    # 1) Remove definite article
    for p in ['ال', 'أل', 'إل']:
        if w.startswith(p):
            w = w[len(p):]
            break

    # 2) Remove single-letter prefixes (keep at least 3 chars)
    single_prefixes = ['و', 'ف', 'ب', 'ك', 'ل', 'س', 'أ']
    for p in single_prefixes:
        if w.startswith(p) and len(w) > 4:
            w = w[len(p):]
            break

    # 3) Remove leading alif (broken plural marker أَفْعِلاء / أَفْعَال)
    if w.startswith('ا') and len(w) > 3:
        w = w[1:]

    # 4) Remove common suffixes
    suffixes = ['ون', 'ين', 'ات', 'ان', 'اء']
    for s in suffixes:
        if w.endswith(s) and len(w) > len(s) + 2:
            w = w[:-len(s)]
            break

    # 5) Remove remaining weak letters (ا, ي, و) for cleaner roots
    cons_only = ''.join(c for c in w if c not in 'اوي')

    if len(cons_only) >= 3:
        return cons_only[:3]
    if len(w) >= 3:
        return w[:3]
    return None

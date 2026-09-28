import json
import os
import unicodedata
from collections import defaultdict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARABIC_LETTERS = set('ابتثجحخدذرزسشصضطظعغفقكلمنهويء')


def strip_tashkeel(text):
    return ''.join(c for c in unicodedata.normalize('NFKD', text) if not unicodedata.combining(c))


def normalize(word):
    w = strip_tashkeel(word)
    for a, b in [('أ','ا'),('إ','ا'),('آ','ا'),('ة','ه'),('ى','ي'),('ٰ','ا'),('ٱ','ا'),('ؤ','و'),('ئ','ي')]:
        w = w.replace(a, b)
    return w.strip()


def consonants(word):
    return ''.join(c for c in word if c in ARABIC_LETTERS)


# ── Load Quran corpus ─────────────────────────────────────────────────────────
with open(os.path.join(BASE_DIR, "data", "quran.json"), "r", encoding="utf-8") as f:
    quran = json.load(f)

freq = defaultdict(int)
norm_to_orig = defaultdict(set)
for surah in quran:
    for verse in surah.get("verses", []):
        for w in verse.get("text", "").split():
            w = w.strip()
            if not w:
                continue
            norm = normalize(w)
            if norm:
                freq[norm] += 1
                norm_to_orig[norm].add(w)

print(f"Mots uniques normalisés : {len(freq)}")

# ── Load existing root_meanings.json ──────────────────────────────────────────
with open(os.path.join(BASE_DIR, "data", "root_meanings.json"), "r", encoding="utf-8") as f:
    existing = json.load(f)

# ── Comprehensive manual root entries ─────────────────────────────────────────
MANUAL = {
    # ن ب أ (annoncer/informer)
    "انبياء": {"root": "ن ب أ", "meaning": "الأنبياء، رسل الله، المبلغون عن الله"},
    "نبي": {"root": "ن ب أ", "meaning": "النبي، الرسول، المخبر عن الله"},
    "نبا": {"root": "ن ب أ", "meaning": "الخبر العظيم، النبأ"},
    "نبى": {"root": "ن ب أ", "meaning": "النبي، المرسل من الله"},
    "انبانا": {"root": "ن ب أ", "meaning": "أنبأنا، أخبرنا"},
    "ينبي": {"root": "ن ب أ", "meaning": "ينبئ، يخبر"},
    "نباء": {"root": "ن ب أ", "meaning": "النبأ، الخبر"},
    "انبا": {"root": "ن ب أ", "meaning": "أنبأ، أخبر"},
    "تنبا": {"root": "ن ب أ", "meaning": "تنبأ، توقع"},
    # ر س ل (envoyer)
    "رسول": {"root": "ر س ل", "meaning": "المرسل، المبعوث برسالة"},
    "رسل": {"root": "ر س ل", "meaning": "الرسل، المرسلون"},
    "مرسل": {"root": "ر س ل", "meaning": "المرسل، المبعوث"},
    "مرسلون": {"root": "ر س ل", "meaning": "المرسلون، الرسل"},
    "ارسل": {"root": "ر س ل", "meaning": "أرسل، بعث"},
    "ارساله": {"root": "ر س ل", "meaning": "إرساله"},
    "ارسلك": {"root": "ر س ل", "meaning": "أرسلك"},
    "ارسلكم": {"root": "ر س ل", "meaning": "أرسلكم"},
    "ارسلنا": {"root": "ر س ل", "meaning": "أرسلنا"},
    "ارسلو": {"root": "ر س ل", "meaning": "أرسلوا"},
    "رسالة": {"root": "ر س ل", "meaning": "الرسالة، البلاغ"},
    "رسالات": {"root": "ر س ل", "meaning": "الرسالات"},
    # م ل ك (posséder/régner)
    "ملك": {"root": "م ل ك", "meaning": "الملك، المالك، المتصرف"},
    "ملكوت": {"root": "م ل ك", "meaning": "الملكوت، الملك العظيم"},
    "ملاك": {"root": "م ل ك", "meaning": "الملائكة"},
    "ملئكة": {"root": "م ل ك", "meaning": "الملائكة"},
    "ملائكة": {"root": "م ل ك", "meaning": "الملائكة"},
    "مالك": {"root": "م ل ك", "meaning": "المالك"},
    "تملك": {"root": "م ل ك", "meaning": "تملك"},
    "يملك": {"root": "م ل ك", "meaning": "يملك"},
    "املاك": {"root": "م ل ك", "meaning": "أملاك"},
    "مملوك": {"root": "م ل ك", "meaning": "المملوك"},
    # ش ط ن (dévier/être rebelle)
    "شيطان": {"root": "ش ط ن", "meaning": "الشيطان"},
    "شياطين": {"root": "ش ط ن", "meaning": "الشياطين"},
    # ق ر أ (lire/proclamer)
    "قرءان": {"root": "ق ر أ", "meaning": "القرآن"},
    "قران": {"root": "ق ر أ", "meaning": "القرآن"},
    # س ج د (se prosterner)
    "سجد": {"root": "س ج د", "meaning": "سجد، خرَّ"},
    "سجدة": {"root": "س ج د", "meaning": "السجود"},
    "ساجد": {"root": "س ج د", "meaning": "الساجد"},
    "ساجدون": {"root": "س ج د", "meaning": "الساجدون"},
    "سجدوا": {"root": "س ج د", "meaning": "سجدوا"},
    "مسجد": {"root": "س ج د", "meaning": "المسجد"},
    "مساجد": {"root": "س ج د", "meaning": "المساجد"},
    "يسجد": {"root": "س ج د", "meaning": "يسجد"},
    "اسجد": {"root": "س ج د", "meaning": "اسجد"},
    "اسجدوا": {"root": "س ج د", "meaning": "اسجدوا"},
    "تسجد": {"root": "س ج د", "meaning": "تسجد"},
    "نسجد": {"root": "س ج د", "meaning": "نسجد"},
    # ج ن ن (cacher/voiler)
    "جنة": {"root": "ج ن ن", "meaning": "الجنة، البستان، دار النعيم"},
    "جنان": {"root": "ج ن ن", "meaning": "الجنائن، البساتين"},
    "جنات": {"root": "ج ن ن", "meaning": "الجنات، البساتين"},
    "جنين": {"root": "ج ن ن", "meaning": "الجنين"},
    "مجنون": {"root": "ج ن ن", "meaning": "المجنون"},
    "مجنونه": {"root": "ج ن ن", "meaning": "المجنونة"},
    "جن": {"root": "ج ن ن", "meaning": "الجن، خلق مستتر عن الأبصار"},
    "اجنة": {"root": "ج ن ن", "meaning": "أجنة، ما في البطون"},
    # ن و ر / ن ا ر (lumière/feu)
    "نور": {"root": "ن و ر", "meaning": "النور، الضوء، الهدى"},
    "انار": {"root": "ن و ر", "meaning": "أنار، أضاء"},
    "منور": {"root": "ن و ر", "meaning": "المنير، المضيء"},
    "نار": {"root": "ن و ر", "meaning": "النار، جهنم"},
    "ناره": {"root": "ن و ر", "meaning": "ناره"},
    "ناركم": {"root": "ن و ر", "meaning": "ناركم"},
    # ظ ل م (opprimer)
    "ظلم": {"root": "ظ ل م", "meaning": "الظلم، الجور"},
    "ظالم": {"root": "ظ ل م", "meaning": "الظالم"},
    "ظالمون": {"root": "ظ ل م", "meaning": "الظالمون"},
    "ظالمين": {"root": "ظ ل م", "meaning": "الظالمين"},
    "مظلوم": {"root": "ظ ل م", "meaning": "المظلوم"},
    "ظلموا": {"root": "ظ ل م", "meaning": "ظلموا"},
    "يظلم": {"root": "ظ ل م", "meaning": "يظلم"},
    "يظلمون": {"root": "ظ ل م", "meaning": "يظلمون"},
    "نظلم": {"root": "ظ ل م", "meaning": "نظلم"},
    "اظلم": {"root": "ظ ل م", "meaning": "أظلم"},
    "ظلمة": {"root": "ظ ل م", "meaning": "الظلمة"},
    "ظلمات": {"root": "ظ ل م", "meaning": "الظلمات"},
    # ع ل م (savoir)
    "عالم": {"root": "ع ل م", "meaning": "العالم"},
    "عالمون": {"root": "ع ل م", "meaning": "العالمون"},
    "عالمين": {"root": "ع ل م", "meaning": "العالمين"},
    "علام": {"root": "ع ل م", "meaning": "العلامة"},
    "معلوم": {"root": "ع ل م", "meaning": "المعلوم"},
    "اعلم": {"root": "ع ل م", "meaning": "أعلم"},
    "يعلم": {"root": "ع ل م", "meaning": "يعلم"},
    "يعلمون": {"root": "ع ل م", "meaning": "يعلمون"},
    "تعلم": {"root": "ع ل م", "meaning": "تعلم"},
    "تعلمون": {"root": "ع ل م", "meaning": "تعلمون"},
    "نعلم": {"root": "ع ل م", "meaning": "نعلم"},
    "تعلموا": {"root": "ع ل م", "meaning": "تعلموا"},
    "اعلموا": {"root": "ع ل م", "meaning": "اعلموا"},
    "اعلمت": {"root": "ع ل م", "meaning": "اعلم، أبلغ"},
    "تعال": {"root": "ع ل و", "meaning": "تعال، ارتفع"},
    # ح م د (louer)
    "حمد": {"root": "ح م د", "meaning": "الحمد، الثناء"},
    "حامد": {"root": "ح م د", "meaning": "الحامد"},
    "محمد": {"root": "ح م د", "meaning": "المحمود"},
    "محمود": {"root": "ح م د", "meaning": "المحمود"},
    "احمد": {"root": "ح م د", "meaning": "أحمد"},
    "تحمد": {"root": "ح م د", "meaning": "تحمد"},
    "يحمده": {"root": "ح م د", "meaning": "يحمده"},
    "نحمد": {"root": "ح م د", "meaning": "نحمد"},
    # ص ب ر (patienter)
    "صبر": {"root": "ص ب ر", "meaning": "الصبر، الحبس"},
    "صابر": {"root": "ص ب ر", "meaning": "الصابر"},
    "صابرون": {"root": "ص ب ر", "meaning": "الصابرون"},
    "صابرين": {"root": "ص ب ر", "meaning": "الصابرين"},
    "صبار": {"root": "ص ب ر", "meaning": "الصبار"},
    "تصبر": {"root": "ص ب ر", "meaning": "تصبر"},
    "اصبر": {"root": "ص ب ر", "meaning": "اصبر"},
    "اصبروا": {"root": "ص ب ر", "meaning": "اصبروا"},
    "يصبر": {"root": "ص ب ر", "meaning": "يصبر"},
    "يصبرون": {"root": "ص ب ر", "meaning": "يصبرون"},
    "نصبر": {"root": "ص ب ر", "meaning": "نصبر"},
    "اصبار": {"root": "ص ب ر", "meaning": "إصبار"},
    # ش ك ر (remercier)
    "شكر": {"root": "ش ك ر", "meaning": "الشكر، الثناء"},
    "شاكر": {"root": "ش ك ر", "meaning": "الشاكر"},
    "شكور": {"root": "ش ك ر", "meaning": "الشكور"},
    "اشكر": {"root": "ش ك ر", "meaning": "اشكر"},
    "اشكروا": {"root": "ش ك ر", "meaning": "اشكروا"},
    "يشكر": {"root": "ش ك ر", "meaning": "يشكر"},
    "تشكر": {"root": "ش ك ر", "meaning": "تشكر"},
    "نشكر": {"root": "ش ك ر", "meaning": "نشكر"},
    # ك ف ر (couvrir/mécroire)
    "كفر": {"root": "ك ف ر", "meaning": "الكفر، الجحود"},
    "كافر": {"root": "ك ف ر", "meaning": "الكافر"},
    "كافرون": {"root": "ك ف ر", "meaning": "الكافرون"},
    "كافرين": {"root": "ك ف ر", "meaning": "الكافرين"},
    "كفار": {"root": "ك ف ر", "meaning": "الكفار"},
    "كفرة": {"root": "ك ف ر", "meaning": "الكفرة"},
    "كفرتم": {"root": "ك ف ر", "meaning": "كفرتم"},
    "كفروا": {"root": "ك ف ر", "meaning": "كفروا"},
    "كفرنا": {"root": "ك ف ر", "meaning": "كفرنا"},
    "يكفر": {"root": "ك ف ر", "meaning": "يكفر"},
    "يكفرون": {"root": "ك ف ر", "meaning": "يكفرون"},
    "تكفر": {"root": "ك ف ر", "meaning": "تكفر"},
    "تكفرون": {"root": "ك ف ر", "meaning": "تكفرون"},
    "اكفر": {"root": "ك ف ر", "meaning": "أكفر، أجحد"},
    "استكفر": {"root": "ك ف ر", "meaning": "استكبر، تكبر"},
    # أ م ن (croire/en sécurité)
    "امن": {"root": "أ م ن", "meaning": "الأمن، الطمأنينة"},
    "ايمان": {"root": "أ م ن", "meaning": "الإيمان"},
    "مؤمن": {"root": "أ م ن", "meaning": "المؤمن"},
    "مؤمنون": {"root": "أ م ن", "meaning": "المؤمنون"},
    "مؤمنين": {"root": "أ م ن", "meaning": "المؤمنين"},
    "امين": {"root": "أ م ن", "meaning": "الأمين"},
    "امنة": {"root": "أ م ن", "meaning": "آمنة"},
    "امنوا": {"root": "أ م ن", "meaning": "آمنوا"},
    "يومن": {"root": "أ م ن", "meaning": "يؤمن"},
    "يومنون": {"root": "أ م ن", "meaning": "يؤمنون"},
    "تومن": {"root": "أ م ن", "meaning": "تؤمن"},
    "تومنون": {"root": "أ م ن", "meaning": "تؤمنون"},
    "نومن": {"root": "أ م ن", "meaning": "نؤمن"},
    "امنا": {"root": "أ م ن", "meaning": "آمنا"},
    "امنتم": {"root": "أ م ن", "meaning": "آمنتم"},
    # ص د ق (vérité)
    "صدق": {"root": "ص د ق", "meaning": "الصدق، الحق"},
    "صادق": {"root": "ص د ق", "meaning": "الصادق"},
    "صادقون": {"root": "ص د ق", "meaning": "الصادقون"},
    "صادقين": {"root": "ص د ق", "meaning": "الصادقين"},
    "اصدق": {"root": "ص د ق", "meaning": "أصدق"},
    "صدقة": {"root": "ص د ق", "meaning": "الصدقة"},
    "صدقات": {"root": "ص د ق", "meaning": "الصدقات"},
    "صديق": {"root": "ص د ق", "meaning": "الصديق"},
    "صديقون": {"root": "ص د ق", "meaning": "الصديقون"},
    "صدقوا": {"root": "ص د ق", "meaning": "صدقوا"},
    "يصدق": {"root": "ص د ق", "meaning": "يصدق"},
    "يصدقون": {"root": "ص د ق", "meaning": "يصدقون"},
    "تصدق": {"root": "ص د ق", "meaning": "تصدق"},
    "تصدقوا": {"root": "ص د ق", "meaning": "تصدقوا"},
    "اصدقوا": {"root": "ص د ق", "meaning": "اصدقوا"},
    "مصدق": {"root": "ص د ق", "meaning": "المصدق"},
    # و ك ل (confier/représenter)
    "توكل": {"root": "و ك ل", "meaning": "التوكل"},
    "متوكل": {"root": "و ك ل", "meaning": "المتوكل"},
    "وكل": {"root": "و ك ل", "meaning": "وكل"},
    "وكيل": {"root": "و ك ل", "meaning": "الوكيل"},
    "يتوكل": {"root": "و ك ل", "meaning": "يتوكل"},
    "يتوكلون": {"root": "و ك ل", "meaning": "يتوكلون"},
    "توكلنا": {"root": "و ك ل", "meaning": "توكلنا"},
    "ايتكل": {"root": "و ك ل", "meaning": "إيتكل"},
    # ن ز ل (descendre)
    "نزل": {"root": "ن ز ل", "meaning": "النزول"},
    "انزل": {"root": "ن ز ل", "meaning": "أنزل، أوحى"},
    "تنزيل": {"root": "ن ز ل", "meaning": "التنزيل، الوحي"},
    "منزل": {"root": "ن ز ل", "meaning": "المنزل"},
    "نازل": {"root": "ن ز ل", "meaning": "النازل"},
    "ينزل": {"root": "ن ز ل", "meaning": "ينزل"},
    "انزال": {"root": "ن ز ل", "meaning": "الإنزال"},
    "انزلنا": {"root": "ن ز ل", "meaning": "أنزلنا"},
    "انزلناها": {"root": "ن ز ل", "meaning": "أنزلناها"},
    "انزلوا": {"root": "ن ز ل", "meaning": "أنزلوا"},
    "انزلت": {"root": "ن ز ل", "meaning": "أنزلت"},
    "انزله": {"root": "ن ز ل", "meaning": "أنزله"},
    "انزلنا": {"root": "ن ز ل", "meaning": "أنزلنا"},
    "انزلال": {"root": "ن ز ل", "meaning": "الإنزال"},
    # خ ل ق (créer)
    "خلق": {"root": "خ ل ق", "meaning": "الخلق، الإيجاد"},
    "خالق": {"root": "خ ل ق", "meaning": "الخالق"},
    "مخلوق": {"root": "خ ل ق", "meaning": "المخلوق"},
    "مخلوقات": {"root": "خ ل ق", "meaning": "المخلوقات"},
    "يخلق": {"root": "خ ل ق", "meaning": "يخلق"},
    "خلقنا": {"root": "خ ل ق", "meaning": "خلقنا"},
    "خلقكم": {"root": "خ ل ق", "meaning": "خلقكم"},
    "خلقهم": {"root": "خ ل ق", "meaning": "خلقهم"},
    "خلقته": {"root": "خ ل ق", "meaning": "خلقته"},
    "خلقنكم": {"root": "خ ل ق", "meaning": "خلقناكم"},
    "خلقاك": {"root": "خ ل ق", "meaning": "خلقاك"},
    "يخلق": {"root": "خ ل ق", "meaning": "يخلق"},
    "يخلقكم": {"root": "خ ل ق", "meaning": "يخلقكم"},
    "يخلقون": {"root": "خ ل ق", "meaning": "يخلقون"},
    "تخلق": {"root": "خ ل ق", "meaning": "تخلق"},
    "نخلق": {"root": "خ ل ق", "meaning": "نخلق"},
    "اخلق": {"root": "خ ل ق", "meaning": "أخلق"},
    "خليق": {"root": "خ ل ق", "meaning": "الخليق، الجدير"},
    # ق و ل (dire)
    "قال": {"root": "ق و ل", "meaning": "قال، تكلم"},
    "يقول": {"root": "ق و ل", "meaning": "يقول"},
    "قول": {"root": "ق و ل", "meaning": "القول"},
    "قيل": {"root": "ق و ل", "meaning": "قيل"},
    "اقول": {"root": "ق و ل", "meaning": "أقول"},
    "يقولون": {"root": "ق و ل", "meaning": "يقولون"},
    "قل": {"root": "ق و ل", "meaning": "قل"},
    "قالوا": {"root": "ق و ل", "meaning": "قالوا"},
    "قالت": {"root": "ق و ل", "meaning": "قالت"},
    "قوله": {"root": "ق و ل", "meaning": "قوله"},
    "قولهم": {"root": "ق و ل", "meaning": "قولهم"},
    "قولكم": {"root": "ق و ل", "meaning": "قولكم"},
    "تقول": {"root": "ق و ل", "meaning": "تقول"},
    "تقولون": {"root": "ق و ل", "meaning": "تقولون"},
    "نقول": {"root": "ق و ل", "meaning": "نقول"},
    "اقولن": {"root": "ق و ل", "meaning": "أقولن"},
    "قولوا": {"root": "ق و ل", "meaning": "قولوا"},
    "قولا": {"root": "ق و ل", "meaning": "قولا"},
    "تقل": {"root": "ق و ل", "meaning": "تقل"},
    "اقل": {"root": "ق و ل", "meaning": "أقل"},
    # ك و ن (être/exister)
    "كان": {"root": "ك و ن", "meaning": "كان، وجد"},
    "يكون": {"root": "ك و ن", "meaning": "يكون"},
    "كن": {"root": "ك و ن", "meaning": "كن"},
    "يكونوا": {"root": "ك و ن", "meaning": "يكونوا"},
    "تكون": {"root": "ك و ن", "meaning": "تكون"},
    "نكون": {"root": "ك و ن", "meaning": "نكون"},
    "كانوا": {"root": "ك و ن", "meaning": "كانوا"},
    "كانت": {"root": "ك و ن", "meaning": "كانت"},
    "كونا": {"root": "ك و ن", "meaning": "كونا"},
    "اكوان": {"root": "ك و ن", "meaning": "أكوان"},
    # ع ب د (adorer)
    "عبد": {"root": "ع ب د", "meaning": "العبد، الخادم"},
    "عابد": {"root": "ع ب د", "meaning": "العابد"},
    "عابدون": {"root": "ع ب د", "meaning": "العابدون"},
    "عابدين": {"root": "ع ب د", "meaning": "العابدين"},
    "يعبد": {"root": "ع ب د", "meaning": "يعبد"},
    "يعبدون": {"root": "ع ب د", "meaning": "يعبدون"},
    "اعبد": {"root": "ع ب د", "meaning": "أعبد"},
    "اعبدوا": {"root": "ع ب د", "meaning": "اعبدوا"},
    "نعبد": {"root": "ع ب د", "meaning": "نعبد"},
    "تعبد": {"root": "ع ب د", "meaning": "تعبد"},
    "عبادة": {"root": "ع ب د", "meaning": "العبادة"},
    "عباد": {"root": "ع ب د", "meaning": "العباد"},
    "عبيد": {"root": "ع ب د", "meaning": "العبيد"},
    "اعبدوه": {"root": "ع ب د", "meaning": "اعبدوه"},
    "معبود": {"root": "ع ب د", "meaning": "المعبود"},
    # ش ر ك (associer)
    "مشرك": {"root": "ش ر ك", "meaning": "المشرك"},
    "مشركون": {"root": "ش ر ك", "meaning": "المشركون"},
    "مشركين": {"root": "ش ر ك", "meaning": "المشركين"},
    "اشرك": {"root": "ش ر ك", "meaning": "أشرك"},
    "شرك": {"root": "ش ر ك", "meaning": "الشرك"},
    "شركاء": {"root": "ش ر ك", "meaning": "الشركاء"},
    "يشرك": {"root": "ش ر ك", "meaning": "يشرك"},
    "يشركون": {"root": "ش ر ك", "meaning": "يشركون"},
    "تشرك": {"root": "ش ر ك", "meaning": "تشرك"},
    "تشركون": {"root": "ش ر ك", "meaning": "تشركون"},
    "نشرك": {"root": "ش ر ك", "meaning": "نشرك"},
    "اشركوا": {"root": "ش ر ك", "meaning": "أشركوا"},
    "مشارك": {"root": "ش ر ك", "meaning": "المشارك"},
    # ق ت ل (tuer)
    "قتل": {"root": "ق ت ل", "meaning": "القتل"},
    "قاتل": {"root": "ق ت ل", "meaning": "القاتل"},
    "قاتلوا": {"root": "ق ت ل", "meaning": "قاتلوا"},
    "يقتل": {"root": "ق ت ل", "meaning": "يقتل"},
    "يقتلون": {"root": "ق ت ل", "meaning": "يقتلون"},
    "مقتول": {"root": "ق ت ل", "meaning": "المقتول"},
    "قتال": {"root": "ق ت ل", "meaning": "القتال"},
    "اقتل": {"root": "ق ت ل", "meaning": "اقتل"},
    "اقتلوا": {"root": "ق ت ل", "meaning": "اقتلوا"},
    "تقتل": {"root": "ق ت ل", "meaning": "تقتل"},
    "تقتلون": {"root": "ق ت ل", "meaning": "تقتلون"},
    "نقتل": {"root": "ق ت ل", "meaning": "نقتل"},
    "قتلوا": {"root": "ق ت ل", "meaning": "قتلوا"},
    "قتلتم": {"root": "ق ت ل", "meaning": "قتلتم"},
    "مقاتل": {"root": "ق ت ل", "meaning": "المقاتل"},
    # ع م ل (faire/travailler)
    "عمل": {"root": "ع م ل", "meaning": "العمل، الفعل"},
    "يعمل": {"root": "ع م ل", "meaning": "يعمل"},
    "يعملون": {"root": "ع م ل", "meaning": "يعملون"},
    "عملوا": {"root": "ع م ل", "meaning": "عملوا"},
    "عامل": {"root": "ع م ل", "meaning": "العامل"},
    "اعمال": {"root": "ع م ل", "meaning": "الأعمال"},
    "اعمل": {"root": "ع م ل", "meaning": "اعمل"},
    "اعملوا": {"root": "ع م ل", "meaning": "اعملوا"},
    "تعمل": {"root": "ع م ل", "meaning": "تعمل"},
    "تعملون": {"root": "ع م ل", "meaning": "تعملون"},
    "نعمل": {"root": "ع م ل", "meaning": "نعمل"},
    "عاملة": {"root": "ع م ل", "meaning": "عاملة"},
    "معمل": {"root": "ع م ل", "meaning": "المعمل"},
    # ح ر ب (guerre)
    "حرب": {"root": "ح ر ب", "meaning": "الحرب"},
    "حارب": {"root": "ح ر ب", "meaning": "حارب"},
    "محارب": {"root": "ح ر ب", "meaning": "المحارب"},
    "يحارب": {"root": "ح ر ب", "meaning": "يحارب"},
    "تحارب": {"root": "ح ر ب", "meaning": "تحارب"},
    "محاربة": {"root": "ح ر ب", "meaning": "المحاربة"},
    # ص و م (jeûner)
    "صوم": {"root": "ص و م", "meaning": "الصوم، الصيام"},
    "صيام": {"root": "ص و م", "meaning": "الصيام"},
    "صائم": {"root": "ص و م", "meaning": "الصائم"},
    "صائمين": {"root": "ص و م", "meaning": "الصائمين"},
    "يصوم": {"root": "ص و م", "meaning": "يصوم"},
    "يصوموا": {"root": "ص و م", "meaning": "يصوموا"},
    # ح ج ج (pèlerinage)
    "حج": {"root": "ح ج ج", "meaning": "الحج"},
    "يحج": {"root": "ح ج ج", "meaning": "يحج"},
    "حاج": {"root": "ح ج ج", "meaning": "الحاج"},
    "حجة": {"root": "ح ج ج", "meaning": "الحجة، البرهان"},
    "حجاج": {"root": "ح ج ج", "meaning": "الحجاج"},
    "حجج": {"root": "ح ج ج", "meaning": "حجج، براهين"},
    # ه د ي (guider)
    "هدى": {"root": "ه د ي", "meaning": "الهدى، الهداية"},
    "هاد": {"root": "ه د ي", "meaning": "الهادي"},
    "يهدي": {"root": "ه د ي", "meaning": "يهدي"},
    "يهديكم": {"root": "ه د ي", "meaning": "يهديكم"},
    "يهديني": {"root": "ه د ي", "meaning": "يهديني"},
    "اهدنا": {"root": "ه د ي", "meaning": "اهدنا"},
    "اهدي": {"root": "ه د ي", "meaning": "اهد"},
    "اهتدى": {"root": "ه د ي", "meaning": "اهتدى"},
    "مهتد": {"root": "ه د ي", "meaning": "المهتدي"},
    "مهتدون": {"root": "ه د ي", "meaning": "المهتدون"},
    "يضل": {"root": "ض ل ل", "meaning": "يضل"},
    "ضال": {"root": "ض ل ل", "meaning": "الضال"},
    "ضالون": {"root": "ض ل ل", "meaning": "الضالون"},
    "ضلال": {"root": "ض ل ل", "meaning": "الضلال"},
    "اضل": {"root": "ض ل ل", "meaning": "أضل"},
    "اضلال": {"root": "ض ل ل", "meaning": "الإضلال"},
    # س ل م (paix/soumission)
    "سلم": {"root": "س ل م", "meaning": "السلم، السلام"},
    "اسلم": {"root": "س ل م", "meaning": "أسلم، استسلم"},
    "اسلموا": {"root": "س ل م", "meaning": "أسلموا"},
    "اسلمت": {"root": "س ل م", "meaning": "أسلمت"},
    "يسلم": {"root": "س ل م", "meaning": "يسلم"},
    "يسلمون": {"root": "س ل م", "meaning": "يسلمون"},
    "نسلم": {"root": "س ل م", "meaning": "نسلم"},
    # ا ر ض
    "ارض": {"root": "أ ر ض", "meaning": "الأرض"},
    "ارضا": {"root": "أ ر ض", "meaning": "أرضاً"},
    "ارضهم": {"root": "أ ر ض", "meaning": "أرضهم"},
    "ارضكم": {"root": "أ ر ض", "meaning": "أرضكم"},
    "ارضه": {"root": "أ ر ض", "meaning": "أرضه"},
    "اراضي": {"root": "أ ر ض", "meaning": "أراضي"},
    # س م و / س م ا (ciel)
    "سماء": {"root": "س م و", "meaning": "السماء"},
    "سموت": {"root": "س م و", "meaning": "السماوات"},
    "سمي": {"root": "س م و", "meaning": "السمي، العالي"},
    # ح ي و (vie)
    "حي": {"root": "ح ي و", "meaning": "الحي، الحياة"},
    "حياة": {"root": "ح ي و", "meaning": "الحياة"},
    "يحيا": {"root": "ح ي و", "meaning": "يحيا، يعيش"},
    "يحي": {"root": "ح ي و", "meaning": "يحيي"},
    "احيا": {"root": "ح ي و", "meaning": "أحيا"},
    "احيي": {"root": "ح ي و", "meaning": "أحيي"},
    "احياهم": {"root": "ح ي و", "meaning": "أحياهم"},
    "احي": {"root": "ح ي و", "meaning": "أحي"},
    "نحي": {"root": "ح ي و", "meaning": "نحيي"},
    "محي": {"root": "ح ي و", "meaning": "المحيي"},
    "حيي": {"root": "ح ي و", "meaning": "حيي"},
    # م و ت (mort)
    "موت": {"root": "م و ت", "meaning": "الموت"},
    "مات": {"root": "م و ت", "meaning": "مات"},
    "يموت": {"root": "م و ت", "meaning": "يموت"},
    "يموتون": {"root": "م و ت", "meaning": "يموتون"},
    "ميت": {"root": "م و ت", "meaning": "الميت"},
    "اموات": {"root": "م و ت", "meaning": "أموات"},
    "ممات": {"root": "م و ت", "meaning": "الممات"},
    "امت": {"root": "م و ت", "meaning": "أمت"},
    "تموت": {"root": "م و ت", "meaning": "تموت"},
    # ج ع ل (faire/établir)
    "جعل": {"root": "ج ع ل", "meaning": "جعل، خلق، صيّر"},
    "يجعل": {"root": "ج ع ل", "meaning": "يجعل"},
    "نجعل": {"root": "ج ع ل", "meaning": "نجعل"},
    "اجعل": {"root": "ج ع ل", "meaning": "اجعل"},
    "جعلنا": {"root": "ج ع ل", "meaning": "جعلنا"},
    "جعلهم": {"root": "ج ع ل", "meaning": "جعلهم"},
    "جعلتم": {"root": "ج ع ل", "meaning": "جعلتم"},
    "جاعل": {"root": "ج ع ل", "meaning": "الجاعل"},
    # ك ت ب (écrire)
    "كتب": {"root": "ك ت ب", "meaning": "الكتابة، الفرض"},
    "كتاب": {"root": "ك ت ب", "meaning": "الكتاب"},
    "كتبنا": {"root": "ك ت ب", "meaning": "كتبنا"},
    "يكتب": {"root": "ك ت ب", "meaning": "يكتب"},
    "يكتبون": {"root": "ك ت ب", "meaning": "يكتبون"},
    "اكتب": {"root": "ك ت ب", "meaning": "اكتب"},
    "مكتوب": {"root": "ك ت ب", "meaning": "المكتوب"},
    "كتابة": {"root": "ك ت ب", "meaning": "الكتابة"},
    "كتابي": {"root": "ك ت ب", "meaning": "كتابي"},
    # ق د ر (pouvoir)
    "قدر": {"root": "ق د ر", "meaning": "القدرة، التقدير"},
    "قدير": {"root": "ق د ر", "meaning": "القدير"},
    "اقدر": {"root": "ق د ر", "meaning": "أقدر"},
    "يقدر": {"root": "ق د ر", "meaning": "يقدر"},
    "يقدروا": {"root": "ق د ر", "meaning": "يقدر"},
    "قادر": {"root": "ق د ر", "meaning": "القادر"},
    "مقدور": {"root": "ق د ر", "meaning": "المقدور"},
    "قدرنا": {"root": "ق د ر", "meaning": "قدرنا"},
    "قدره": {"root": "ق د ر", "meaning": "قدره"},
    "تقدير": {"root": "ق د ر", "meaning": "التقدير"},
    # س م ع (entendre)
    "سميع": {"root": "س م ع", "meaning": "السميع"},
    "سمع": {"root": "س م ع", "meaning": "السمع"},
    "يسمع": {"root": "س م ع", "meaning": "يسمع"},
    "يسمعون": {"root": "س م ع", "meaning": "يسمعون"},
    "اسمع": {"root": "س م ع", "meaning": "أسمع"},
    "اسمعوا": {"root": "س م ع", "meaning": "اسمعوا"},
    "سمعنا": {"root": "س م ع", "meaning": "سمعنا"},
    "سميع": {"root": "س م ع", "meaning": "السميع"},
    # ب ص ر (voir)
    "بصير": {"root": "ب ص ر", "meaning": "البصير"},
    "بصر": {"root": "ب ص ر", "meaning": "البصر"},
    "يبصر": {"root": "ب ص ر", "meaning": "يبصر"},
    "يبصرون": {"root": "ب ص ر", "meaning": "يبصرون"},
    "ابصار": {"root": "ب ص ر", "meaning": "الأبصار"},
    "تبصر": {"root": "ب ص ر", "meaning": "تبصر"},
    "تبصره": {"root": "ب ص ر", "meaning": "تبصرة"},
    # ف ت ح (ouvrir)
    "فتح": {"root": "ف ت ح", "meaning": "الفتح"},
    "فتاح": {"root": "ف ت ح", "meaning": "الفتاح"},
    "يفتح": {"root": "ف ت ح", "meaning": "يفتح"},
    "يفتحوا": {"root": "ف ت ح", "meaning": "يفتحوا"},
    "افتح": {"root": "ف ت ح", "meaning": "افتح"},
    "مفتوح": {"root": "ف ت ح", "meaning": "المفتوح"},
    "ف ت ح": {"root": "ف ت ح", "meaning": "الفتح، الفصل"},
    # غ ف ر (pardonner)
    "غفر": {"root": "غ ف ر", "meaning": "المغفرة"},
    "غفور": {"root": "غ ف ر", "meaning": "الغفور"},
    "غفار": {"root": "غ ف ر", "meaning": "الغفار"},
    "يغفر": {"root": "غ ف ر", "meaning": "يغفر"},
    "يغفرن": {"root": "غ ف ر", "meaning": "يغفرن"},
    "استغفر": {"root": "غ ف ر", "meaning": "استغفر"},
    "استغفار": {"root": "غ ف ر", "meaning": "الاستغفار"},
    "مغفرة": {"root": "غ ف ر", "meaning": "المغفرة"},
    # ر ز ق (pourvoir)
    "رزق": {"root": "ر ز ق", "meaning": "الرزق"},
    "رزاق": {"root": "ر ز ق", "meaning": "الرزاق"},
    "يرزق": {"root": "ر ز ق", "meaning": "يرزق"},
    "يرزقكم": {"root": "ر ز ق", "meaning": "يرزقكم"},
    "رزقنا": {"root": "ر ز ق", "meaning": "رزقنا"},
    "رزقهم": {"root": "ر ز ق", "meaning": "رزقهم"},
    "مرزوق": {"root": "ر ز ق", "meaning": "المرزوق"},
    # ح ك م (juger/gouverner)
    "حكم": {"root": "ح ك م", "meaning": "الحكم"},
    "حكيم": {"root": "ح ك م", "meaning": "الحكيم"},
    "احكم": {"root": "ح ك م", "meaning": "أحكم"},
    "يحكم": {"root": "ح ك م", "meaning": "يحكم"},
    "يحكمون": {"root": "ح ك م", "meaning": "يحكمون"},
    "حاكم": {"root": "ح ك م", "meaning": "الحاكم"},
    "حكمة": {"root": "ح ك م", "meaning": "الحكمة"},
    # ذ ك ر (se souvenir)
    "ذكر": {"root": "ذ ك ر", "meaning": "الذكر، التذكير"},
    "يذكر": {"root": "ذ ك ر", "meaning": "يذكر"},
    "يذكرون": {"root": "ذ ك ر", "meaning": "يذكرون"},
    "تذكر": {"root": "ذ ك ر", "meaning": "تذكر"},
    "اذكر": {"root": "ذ ك ر", "meaning": "اذكر"},
    "اذكروا": {"root": "ذ ك ر", "meaning": "اذكروا"},
    "ذكرة": {"root": "ذ ك ر", "meaning": "ذكرة، عظة"},
    "تذكرة": {"root": "ذ ك ر", "meaning": "التذكرة"},
    "مذكر": {"root": "ذ ك ر", "meaning": "مذكر"},
    # ن ف س (âme)
    "نفس": {"root": "ن ف س", "meaning": "النفس، الذات"},
    "انفس": {"root": "ن ف س", "meaning": "الأنفس"},
    "نفوس": {"root": "ن ف س", "meaning": "النفوس"},
    "نفسه": {"root": "ن ف س", "meaning": "نفسه"},
    "نفسهم": {"root": "ن ف س", "meaning": "نفسهم"},
    "نفسك": {"root": "ن ف س", "meaning": "نفسك"},
    "نفسي": {"root": "ن ف س", "meaning": "نفسي"},
    "نفسنا": {"root": "ن ف س", "meaning": "نفسنا"},
    # ق و م (se lever/peuple)
    "قوم": {"root": "ق و م", "meaning": "القوم، الجماعة"},
    "قيمة": {"root": "ق و م", "meaning": "القيمة"},
    "قوام": {"root": "ق و م", "meaning": "القوام، العماد"},
    "قيام": {"root": "ق و م", "meaning": "القيام"},
    "قام": {"root": "ق و م", "meaning": "قام"},
    "يقوم": {"root": "ق و م", "meaning": "يقوم"},
    "قيامة": {"root": "ق و م", "meaning": "القيامة"},
    "استقامة": {"root": "ق و م", "meaning": "الاستقامة"},
    "مستقيم": {"root": "ق و م", "meaning": "المستقيم"},
    "قيم": {"root": "ق و م", "meaning": "القيم"},
    # د ي ن (religion/jugement)
    "دين": {"root": "د ي ن", "meaning": "الدين، الجزاء"},
    "مدين": {"root": "د ي ن", "meaning": "مدين"},
    "داين": {"root": "د ي ن", "meaning": "داين"},
    "يدين": {"root": "د ي ن", "meaning": "يدين"},
    "دينة": {"root": "د ي ن", "meaning": "دينة"},
}

# ── Build reliable word_root_map ──────────────────────────────────────────────
word_root_map = {}
root_words = defaultdict(list)

# Phase 1: Add known entries
for norm, info in existing.items():
    nw = normalize(norm)
    root_clean = info["root"].replace(" ", "")
    word_root_map[nw] = {
        "root": info["root"],
        "meaning": info.get("meaning", ""),
        "original": norm,
    }
    root_words[root_clean].append(nw)

# Phase 2: Add manual entries
for norm, info in MANUAL.items():
    if norm not in word_root_map:
        word_root_map[norm] = info
        root_clean = info["root"].replace(" ", "")
        root_words[root_clean].append(norm)

# Phase 3: Affix stripping for remaining Quran words
PREFIXES = ['ال', 'أل', 'إل', 'بال', 'كال', 'فال', 'ول', 'بل',
            'ب', 'ف', 'ل', 'ك', 'س', 'ن', 'ي', 'ت', 'أ']

SUFFIXES = ['هم', 'كم', 'نا', 'ها', 'كما', 'كن', 'تن', 'تم',
            'تا', 'وا', 'ني', 'ه', 'ي', 'ك', 'ة', 'ات',
            'ون', 'ين', 'ان', 'اء', 'ون']

# Identify which normalized forms appear in the Quran
quran_norms = set()
for surah in quran:
    for verse in surah.get("verses", []):
        for w in verse.get("text", "").split():
            nw = normalize(w.strip())
            if nw:
                quran_norms.add(nw)

matched_affix = 0
for norm in quran_norms:
    if norm in word_root_map:
        continue

    cleaned = norm

    # Strip definite article
    for p in ['ال', 'أل', 'إل']:
        if cleaned.startswith(p):
            cleaned = cleaned[len(p):]
            if cleaned.startswith('ا'):
                cleaned = cleaned[1:]
            break

    # Strip verb prefixes
    for p in ['ن', 'ي', 'ت', 'أ', 'س', 'ب', 'ف', 'ل']:
        if cleaned.startswith(p) and len(cleaned) > 3:
            cleaned2 = cleaned[len(p):]
            if cleaned2 in word_root_map:
                word_root_map[norm] = word_root_map[cleaned2]
                root_clean = word_root_map[cleaned2]["root"].replace(" ", "")
                root_words[root_clean].append(norm)
                matched_affix += 1
                break
            cleaned = cleaned2
            break
    else:
        if cleaned in word_root_map:
            word_root_map[norm] = word_root_map[cleaned]
            root_clean = word_root_map[cleaned]["root"].replace(" ", "")
            root_words[root_clean].append(norm)
            matched_affix += 1
            continue

    # Strip suffixes
    for s in SUFFIXES:
        if cleaned.endswith(s) and len(cleaned) - len(s) >= 2:
            stem = cleaned[:-len(s)]
            if stem in word_root_map:
                word_root_map[norm] = word_root_map[stem]
                root_clean = word_root_map[stem]["root"].replace(" ", "")
                root_words[root_clean].append(norm)
                matched_affix += 1
                break

# Phase 4: Propagate within consonant groups (only if exact match)
consonant_groups = defaultdict(set)
for norm in quran_norms:
    cons = consonants(norm)
    if len(cons) >= 3:
        consonant_groups[cons].add(norm)

propagated = 0
for cons, members in consonant_groups.items():
    known_member = None
    for m in members:
        if m in word_root_map:
            known_member = m
            break
    if known_member:
        info = word_root_map[known_member]
        for m in members:
            if m not in word_root_map:
                word_root_map[m] = info
                root_clean = info["root"].replace(" ", "")
                root_words[root_clean].append(m)
                propagated += 1

# ── Build frequency table ─────────────────────────────────────────────────────
word_freq = {}
for norm, count in sorted(freq.items(), key=lambda x: -x[1])[:5000]:
    if norm in quran_norms:
        word_freq[norm] = {
            "count": count,
            "forms": list(norm_to_orig.get(norm, [])),
        }

# ── Statistics ────────────────────────────────────────────────────────────────
unmatched = quran_norms - set(word_root_map.keys())
matched_count = len(set(word_root_map.keys()) & quran_norms)
quran_words_matched = set(word_root_map.keys()) & quran_norms

print(f"Mots uniques dans le Coran : {len(quran_norms)}")
print(f"Mots avec racine (dont propagés) : {matched_count}")
print(f"  - dont par affixage : {matched_affix}")
print(f"  - dont par propagation consonantique : {propagated}")
print(f"Racines uniques : {len(root_words)}")
print(f"Mots non reconnus : {len(unmatched)}")

# ── Save ──────────────────────────────────────────────────────────────────────
output = {
    "metadata": {
        "total_quran_words": len(quran_norms),
        "total_with_roots": matched_count,
        "total_roots": len(root_words),
        "source": "root_meanings.json + manuel + affixage + propagation",
    },
    "words": {k: v for k, v in sorted(word_root_map.items())},
    "roots": {k: sorted(v) for k, v in sorted(root_words.items())},
    "frequency": dict(sorted(word_freq.items(), key=lambda x: -x[1]["count"])),
}

output_path = os.path.join(BASE_DIR, "data", "word_root_map.json")
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"\nSauvegardé : data/word_root_map.json ({os.path.getsize(output_path) // 1024} KB)")

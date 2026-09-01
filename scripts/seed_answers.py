"""
Seed the database with Islamic jurisprudence answers for existing questions.
Run once: python scripts/seed_answers.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import db

# question_id -> (answer_text, is_admin)
ANSWERS = {
    1: (
        "Scrubbing dirt from fingers during wudu does not disrupt the continuity of wudu. "
        "Removing an obstacle (like dirt) that prevents water from reaching the skin is required — "
        "it is part of completing the wudu correctly, not an action that breaks it. "
        "You should scrub it off so water can reach the skin, then continue without starting over.",
        True
    ),
    2: (
        "If an area normally washed during wudu is wounded, Islamic jurisprudence (fiqh) provides ease: "
        "1) If the wound can be washed without harm, wash it normally. "
        "2) If washing would harm it, wipe (mas-h) gently over the wound or its bandage. "
        "3) If even wiping would harm it, leave that area and the rest of the wudu is valid. "
        "Allah says: 'Allah does not burden a soul beyond that it can bear' (2:286).",
        True
    ),
    3: (
        "If a man finds signs of sexual impurity (janaba) on his clothes and is unsure when it occurred, "
        "he must perform ghusl (full ritual bath) immediately. "
        "As for the prayers he may have missed, he should make up (qada) all prayers since the last time "
        "he is certain he was in a state of purity. This is the cautious and correct approach according "
        "to the majority of scholars.",
        True
    ),
    5: (
        "If a woman has a miscarriage: if the fetus has recognizable human features (generally after 80-90 days), "
        "the bleeding is treated as nifas (post-natal bleeding) and she does not pray during this period. "
        "If the miscarriage is very early (before features form), the bleeding is treated as irregular bleeding (istihadah) "
        "and she should continue praying normally, performing wudu for each prayer.",
        True
    ),
    6: (
        "Insinuating thoughts (waswasah) during prayer come from Shaytan. The Prophet ﷺ said: "
        "'Seek refuge in Allah from him (Shaytan) and spit dryly to your left three times.' "
        "You should seek refuge (say 'a'udhu billah min al-Shaytan al-rajim') and continue your prayer. "
        "The prayer is still valid. Do not repeat the verse or restart — persevere and Shaytan will leave.",
        True
    ),
    7: (
        "According to the majority of Islamic scholars, if the iqama is called and a person urgently needs "
        "to answer the call of nature, they must relieve themselves first. "
        "The Prophet ﷺ said: 'No prayer is valid when food is ready or when one urgently needs to answer "
        "the call of nature.' (Sahih Muslim, 560). "
        "After relieving yourself, perform wudu if necessary, then join the congregation — even if you "
        "miss rak'ahs, pray what you can and make up the rest. "
        "Praying with an urge causes distraction and reduces khushu' (focus), which defeats the purpose of prayer.",
        True
    ),
    8: (
        "If someone speaks to you or approaches you while you are praying, do not respond verbally — "
        "speech invalidates the prayer. "
        "You may signal with your hand (for men) or by clapping (for women) to indicate you are praying. "
        "If it is urgent, you may gesture. Do not speak unless in a genuine emergency. "
        "Your prayer remains valid as long as you did not intentionally break it.",
        True
    ),
    9: (
        "The ruling on doubt during prayer about passing wind: "
        "The Prophet ﷺ said: 'Do not leave the prayer unless you hear a sound or notice a smell.' "
        "(Bukhari 137, Muslim 361). "
        "Mere doubt or feeling of movement does NOT break your wudu or invalidate your prayer. "
        "Only certainty breaks wudu. If you are certain wind passed, your wudu is broken and you must "
        "repeat the prayer. If in doubt, continue your prayer.",
        True
    ),
    10: (
        "If you are praying witr and the muadhdhin calls the adhan for Fajr, you should complete your witr prayer. "
        "If you have not yet prayed witr and Fajr time begins, scholars differ: "
        "The Hanbali and Shafi'i positions allow praying witr until just before the Fajr iqama. "
        "If you miss it, some scholars allow making it up after Fajr prayer as qada. "
        "It is best to pray witr before sleeping or before Fajr adhan to avoid this situation.",
        True
    ),
    11: (
        "If you missed Asr and arrived at the mosque when Maghrib prayer has started: "
        "You should join the Maghrib congregation with the imam. When the imam finishes, "
        "complete Maghrib (if you joined late and missed rak'ahs), then pray Asr as qada (make-up) after. "
        "The Hanbali school and many scholars say the missed prayer (Asr) must be prayed in order before "
        "the current prayer (Maghrib) if you remember it, unless joining the congregation — in that case "
        "join the congregation and make up Asr afterwards.",
        True
    ),
    13: (
        "If a praying person cannot stand for the remainder of the prayer due to illness or inability: "
        "They should sit down and complete the prayer seated. If they cannot sit, they may pray lying on "
        "their side facing the qibla. If they cannot do that, they may pray lying on their back. "
        "Allah says: 'Allah does not burden a soul beyond that it can bear.' (2:286). "
        "The prayer is still valid and complete in any of these positions.",
        True
    ),
    14: (
        "If distracted during prayer (noise, knocking, etc.): ignore it as much as possible and focus on "
        "your recitation and remembrance of Allah. "
        "You may signal with your hand if someone needs urgent assistance. "
        "Do not speak — speech invalidates the prayer. "
        "Seek refuge in Allah from Shaytan and return your focus to the meaning of what you recite.",
        True
    ),
    15: (
        "If someone says as-salaam (the Islamic greeting) to you while you are praying: "
        "Do not respond verbally — verbal response invalidates the prayer. "
        "You may respond with a hand gesture (pointing upward) to indicate you are praying. "
        "After finishing the prayer, you should return the greeting verbally.",
        True
    ),
    17: (
        "If prayer starts (iqama is called) and you are still on your way to the mosque: "
        "Walk calmly and with dignity — do not run. The Prophet ﷺ said: "
        "'When you hear the iqama, walk to the prayer with tranquility and dignity, do not rush.' "
        "(Bukhari 636, Muslim 602). Catch up with whatever rak'ahs remain, then make up what you missed "
        "after the imam finishes.",
        True
    ),
    18: (
        "Repentance (tawbah) for murder requires: "
        "1) Sincere regret and remorse for the sin. "
        "2) Turning to Allah with complete sincerity and asking for forgiveness. "
        "3) Submitting to the legal consequences (diyyah/blood money to the family, or qisas if applicable). "
        "Allah says: 'And whoever repents and does righteousness does indeed turn to Allah with accepted repentance.' (25:71). "
        "The door of repentance is open to all sins — Allah's mercy is vast.",
        True
    ),
    19: (
        "Repentance for theft requires: "
        "1) Sincere repentance to Allah with genuine remorse. "
        "2) Returning the stolen property to its owner if possible. "
        "3) If returning is not possible, give the equivalent value in charity (sadaqa) on behalf of the owner. "
        "4) Ask the victim for forgiveness if possible. "
        "Allah forgives all sins for those who sincerely repent.",
        True
    ),
    38: (
        "If you are praying a sunnah prayer in the mosque and the iqama for the obligatory prayer is called: "
        "According to the majority of scholars, if you have started the sunnah, complete it quickly "
        "(shorten the recitation). Do not break it unless it would cause you to miss most of the congregational prayer. "
        "The Prophet ﷺ said: 'When the iqama is called, there is no prayer except the obligatory one.' (Muslim 710). "
        "This means: do not start a new sunnah, but finish one already begun briefly.",
        True
    ),
    39: (
        "If you are informed about the correct qibla direction while in the middle of prayer: "
        "Turn toward the correct qibla immediately and continue your prayer — you do not need to restart. "
        "Your previous rak'ahs prayed in the wrong direction (due to honest mistake) are valid. "
        "The scholars agree that the prayer is not invalidated if you did your best to find the qibla.",
        True
    ),
    46: (
        "If you are unsure how many rak'ahs you have prayed: "
        "Build on certainty — assume the lesser number (e.g., if unsure between 3 and 4, assume 3). "
        "Complete what remains, then perform sajdat al-sahw (two prostrations of forgetfulness) before the final salam. "
        "The Prophet ﷺ said: 'If one of you is in doubt during prayer, let him build on certainty.' (Muslim 572).",
        True
    ),
    49: (
        "If you forget the first tashahhud (sitting after the second rak'ah): "
        "If you remember while still sitting, return to it. "
        "If you have already started rising and are closer to standing, continue to standing without returning. "
        "In both cases, perform sajdat al-sahw (two prostrations of forgetfulness) before the final salam "
        "to compensate for the forgotten element.",
        True
    ),
}

# Thematic Q&A pairs to add as new questions (for topic-based search)
THEMATIC_QA = [
    # Patience
    ("What does Islam say about patience (sabr)?", "fiqh",
     "Patience (sabr) is one of the most praised virtues in Islam. Allah says: 'And seek help through patience and prayer; indeed, Allah is with the patient.' (2:45). Sabr has three dimensions: patience in obeying Allah, patience in avoiding sin, and patience when afflicted with hardship. The Prophet ﷺ said: 'How wonderful is the affair of the believer, for his affairs are all good. If something good happens to him, he is thankful, and that is good for him. If something bad happens to him, he bears it with patience, and that is good for him.' (Muslim). In times of difficulty, remember that Allah tests those He loves."),
    ("Que dit le Coran sur la patience ?", "fiqh",
     "La patience (sabr) est l'une des vertus les plus louées dans l'islam. Allah dit : 'Et cherchez de l'aide dans la patience et la prière ; en vérité, Allah est avec les patients.' (2:45). Le sabr a trois dimensions : la patience dans l'obéissance à Allah, la patience pour éviter le péché, et la patience face aux épreuves. Le Prophète ﷺ a dit : 'Que la situation du croyant est admirable ! Tout ce qui lui arrive est bien.' (Muslim). Rappelez-vous : Allah éprouve ceux qu'Il aime le plus."),
    # Prayer
    ("What does the Quran say about prayer (salah)?", "fiqh",
     "Prayer (salah) is the second pillar of Islam and the most important act of worship after the testimony of faith. Allah says: 'Indeed, prayer has been decreed upon the believers a decree of specified times.' (4:103). The Prophet ﷺ said: 'The first thing a person will be held accountable for on the Day of Judgment is prayer.' Establish your five daily prayers: Fajr, Dhuhr, Asr, Maghrib, and Isha. Prayer purifies the soul, prevents evil, and connects you to Allah. 'Recite what has been revealed to you of the Book and establish prayer. Indeed, prayer prohibits immorality and wrongdoing.' (29:45)."),
    ("Que dit le Coran sur la prière ?", "fiqh",
     "La prière (salah) est le deuxième pilier de l'islam. Allah dit : 'Certes, la prière est, pour les croyants, une obligation à des temps déterminés.' (4:103). Le Prophète ﷺ a dit : 'La première chose dont le serviteur sera comptable le Jour du Jugement est la prière.' Établissez vos cinq prières quotidiennes. La prière purifie l'âme, protège contre le mal et vous connecte à Allah. 'La prière préserve de la turpitude et du blâmable.' (29:45)."),
    # Forgiveness
    ("How to repent and seek forgiveness in Islam?", "fiqh",
     "Repentance (tawbah) in Islam requires: 1) Stopping the sin immediately. 2) Feeling genuine remorse. 3) Making a firm resolution not to return to the sin. 4) If the sin involved the rights of others, return what was wrongfully taken or seek their forgiveness. Allah says: 'Say: O My servants who have transgressed against themselves, do not despair of the mercy of Allah. Indeed, Allah forgives all sins.' (39:53). The Prophet ﷺ said: 'All of the sons of Adam are sinners, but the best of sinners are those who repent.' (Tirmidhi)."),
    ("Comment se repentir et demander pardon en islam ?", "fiqh",
     "Le repentir (tawbah) en islam requiert : 1) Cesser immédiatement le péché. 2) Ressentir un vrai remords. 3) Prendre la ferme résolution de ne pas y revenir. 4) Si le péché implique les droits d'autrui, restituer ce qui a été pris injustement ou demander pardon. Allah dit : 'Dis : Ô Mes serviteurs qui avez commis des excès à votre propre détriment, ne désespérez pas de la miséricorde d'Allah.' (39:53). Le Prophète ﷺ a dit : 'Tous les fils d'Adam sont pécheurs, mais les meilleurs pécheurs sont ceux qui se repentent.' (Tirmidhi)."),
    # Faith
    ("What is iman (faith) in Islam?", "fiqh",
     "Iman (faith) in Islam has six pillars: belief in Allah, His angels, His books, His messengers, the Last Day, and divine decree (qadar). The Prophet ﷺ defined iman as 'to believe in Allah, His angels, His books, His messengers, the Last Day, and to believe in divine decree, both the good and the bad.' (Muslim). Faith is not just belief in the heart — it must be accompanied by declaration with the tongue and action with the limbs. Strengthen your iman through dhikr, Quran recitation, and acts of worship."),
    # Charity
    ("What does Islam say about charity (sadaqa and zakat)?", "fiqh",
     "Zakat is the third pillar of Islam — obligatory charity given annually (2.5% of savings held for one lunar year above the nisab threshold). Sadaqa is voluntary charity and is highly encouraged at all times. The Prophet ﷺ said: 'Protect yourself from hellfire even with half a date in charity.' (Bukhari). Allah says: 'Those who spend their wealth in the way of Allah and do not follow their spending with reminders of it or injury will have their reward with their Lord.' (2:262). Charity purifies wealth and benefits both the giver and receiver."),
    ("Que dit l'islam sur l'aumône (sadaqa et zakat) ?", "fiqh",
     "La zakat est le troisième pilier de l'islam — aumône obligatoire donnée annuellement (2,5% des économies détenues depuis une année lunaire au-dessus du nisab). La sadaqa est l'aumône volontaire, très encouragée en tout temps. Le Prophète ﷺ a dit : 'Protégez-vous du feu même avec la moitié d'une datte.' (Bukhari). Allah dit : 'Ceux qui dépensent leurs biens dans le chemin d'Allah... auront leur récompense auprès de leur Seigneur.' (2:262)."),
    # Knowledge
    ("What does Islam say about seeking knowledge?", "fiqh",
     "Seeking knowledge is obligatory in Islam. The Prophet ﷺ said: 'Seeking knowledge is an obligation upon every Muslim.' (Ibn Majah). Allah says: 'Are those who know equal to those who do not know?' (39:9). The Quran itself begins with 'Read!' (96:1). Muslims are encouraged to seek knowledge of both religious sciences and worldly sciences. The Prophet ﷺ also said: 'Whoever takes a path to seek knowledge, Allah will make easy for him the path to Paradise.' (Muslim). Never stop learning."),
    # Wudu
    ("What are the steps of wudu (ablution)?", "fiqh",
     "Wudu (ablution) has the following obligatory steps (fard): 1) Intention (niyyah) in the heart. 2) Wash the face completely once. 3) Wash both hands and forearms up to the elbows once. 4) Wipe (mas-h) the entire head once. 5) Wash both feet up to the ankles once. 6) Maintain the correct order. 7) Ensure continuity (perform steps without long breaks). The Sunnah (recommended) steps include: washing hands three times at the start, rinsing the mouth, cleaning the nose, repeating washes three times. Wudu is required before prayer, touching the Quran, and tawaf."),
    # Fasting
    ("What does Islam say about fasting (sawm)?", "fiqh",
     "Fasting (sawm) during Ramadan is the fourth pillar of Islam. Muslims abstain from food, drink, and marital relations from Fajr (dawn) until Maghrib (sunset) for the entire month of Ramadan. Allah says: 'O you who believe! Fasting is prescribed for you as it was prescribed for those before you, that you may become righteous.' (2:183). The Prophet ﷺ said: 'Whoever fasts Ramadan out of faith and seeking reward, his past sins will be forgiven.' (Bukhari/Muslim). Fasting develops taqwa (God-consciousness), self-discipline, and empathy for the poor."),
    # Hajj
    ("What is the pilgrimage (Hajj) in Islam?", "fiqh",
     "Hajj is the fifth pillar of Islam — an obligatory pilgrimage to Mecca once in a lifetime for every Muslim who is physically and financially able. It occurs in Dhul-Hijja (the 12th Islamic month). The rituals include: ihram (sacred state), tawaf around the Ka'bah, sa'i between Safa and Marwa, standing at Arafat, staying at Muzdalifah, symbolic stoning of the devil at Mina, and the sacrifice (udhiya). Allah says: 'Pilgrimage to the House is a duty people owe to Allah — those who can make the journey.' (3:97). Hajj expiates sins and the pilgrim returns spiritually renewed."),
    # Iqama + call of nature (the specific question that failed)
    ("If prayer starts and person feels call of nature what to do?", "fiqh",
     "According to the majority of Islamic scholars, if the iqama is called and you have an urgent need to answer the call of nature, you must relieve yourself first. The Prophet ﷺ said: 'No prayer is valid when food is ready or when one urgently needs to answer the call of nature.' (Sahih Muslim 560). After relieving yourself, perform wudu if your ablution was broken, then join the prayer — even if you miss rak'ahs. Islam prioritizes khushu' (focus and humility) in prayer, which is impossible when distracted by a physical need."),
    ("iqama called call of nature bathroom prayer", "fiqh",
     "If the iqama is called and you urgently need the bathroom: relieve yourself first, then perform wudu, then join the prayer. This is based on the hadith: 'No prayer while food is ready or when one has the urge to answer the call of nature.' (Muslim 560). You may miss some rak'ahs but make them up after. Never pray in discomfort — Islam is the religion of ease."),
    # ─── French variants of existing themes ────────────────────────────────────
    ("Qu'est-ce que l'iman (la foi) en islam ?", "fiqh",
     "L'iman (foi) en islam comporte six piliers : croire en Allah, Ses anges, Ses livres, Ses messagers, au Jour dernier, et au destin divin (qadar). Le Prophète ﷺ a défini l'iman comme 'croire en Allah, Ses anges, Ses livres, Ses messagers, au Jour dernier, et croire au destin, le bon et le mauvais.' (Muslim). La foi n'est pas seulement une croyance du cœur — elle doit s'accompagner de la déclaration par la langue et des actes par les membres. Renforcez votre iman par le dhikr, la récitation du Coran et les actes d'adoration."),
    ("Que dit l'islam sur la recherche du savoir ?", "fiqh",
     "La recherche du savoir est obligatoire en islam. Le Prophète ﷺ a dit : 'La recherche du savoir est une obligation pour tout musulman.' (Ibn Majah). Allah dit : 'Sont-ils égaux, ceux qui savent et ceux qui ne savent pas ?' (39:9). Le Coran lui-même commence par 'Lis !' (96:1). Les musulmans sont encouragés à chercher la connaissance dans les sciences religieuses comme dans les sciences mondaines. Le Prophète ﷺ a dit : 'Quiconque emprunte un chemin pour chercher le savoir, Allah lui facilite le chemin vers le Paradis.' (Muslim)."),
    ("Quelles sont les étapes du wudu (ablution) ?", "fiqh",
     "Le wudu (ablution) comporte les étapes obligatoires (fard) suivantes : 1) L'intention (niyyah) dans le cœur. 2) Laver le visage complètement une fois. 3) Laver les deux mains et avant-bras jusqu'aux coudes une fois. 4) Essuyer (mas-h) la tête entière une fois. 5) Laver les deux pieds jusqu'aux chevilles une fois. 6) Respecter l'ordre. 7) Assurer la continuité (sans longues pauses). Les étapes sunnah incluent : laver les mains trois fois au début, se rincer la bouche, nettoyer le nez, répéter les lavages trois fois. Le wudu est requis avant la prière, toucher le Coran et le tawaf."),
    ("Que dit le Coran sur le jeûne (sawm) ?", "fiqh",
     "Le jeûne (sawm) pendant le Ramadan est le quatrième pilier de l'islam. Les musulmans s'abstiennent de nourriture, de boisson et de relations conjugales du Fajr (aube) au Maghrib (coucher du soleil) pendant tout le mois de Ramadan. Allah dit : 'Ô vous qui croyez ! Le jeûne vous a été prescrit comme il l'a été à ceux d'avant vous, afin que vous soyez pieux.' (2:183). Le Prophète ﷺ a dit : 'Quiconque jeûne le Ramadan avec foi et espérant la récompense, ses péchés passés lui seront pardonnés.' (Bukhari/Muslim). Le jeûne développe la taqwa, la discipline et l'empathie envers les pauvres."),
    ("Qu'est-ce que le pèlerinage (Hajj) en islam ?", "fiqh",
     "Le Hajj est le cinquième pilier de l'islam — un pèlerinage obligatoire à La Mecque une fois dans la vie pour tout musulman physiquement et financièrement capable. Il se déroule en Dhul-Hijja (12ème mois islamique). Les rituels incluent : l'ihram (état sacré), le tawaf autour de la Ka'bah, le sa'i entre Safa et Marwa, le séjour à Arafat, la nuit à Muzdalifa, la lapidation symbolique du diable à Mina, et le sacrifice (udhiya). Allah dit : 'Le pèlerinage à la Maison est un devoir envers Allah pour ceux qui en ont la capacité.' (3:97). Le Hajj expie les péchés."),
    ("Si la prière commence (iqama) et que j'ai envie d'aller aux toilettes ?", "fiqh",
     "Selon la majorité des savants islamiques, si l'iqama est appelée et que vous avez une envie urgente d'aller aux toilettes, vous devez d'abord vous soulager. Le Prophète ﷺ a dit : 'Il n'y a pas de prière valide quand la nourriture est prête ou quand on a une envie urgente de satisfaire un besoin naturel.' (Sahih Muslim 560). Après, effectuez le wudu si nécessaire, puis rejoignez la prière — même si vous ratez des rak'ahs. L'islam prioritise le khushou' (concentration) dans la prière, ce qui est impossible quand on est distrait par un besoin physique."),
    # ─── New themes ────────────────────────────────────────────────────────────
    ("What does the Quran say about honoring parents?", "fiqh",
     "Honoring parents is one of the greatest duties in Islam, second only to worshipping Allah. Allah says: 'Your Lord has decreed that you worship none but Him, and that you be kind to parents. Whether one or both of them reach old age in your life, say not a word of contempt to them, nor repel them, but address them in terms of honor.' (17:23). The Prophet ﷺ placed pleasing parents among the best deeds: 'The pleasure of Allah is in the pleasure of parents, and the anger of Allah is in the anger of parents.' (Tirmidhi). Serve them, speak gently, and make du'a for them: 'My Lord, have mercy on them as they raised me when I was small.' (17:24)."),
    ("Que dit le Coran sur le respect des parents ?", "fiqh",
     "Honorer les parents est l'un des plus grands devoirs en islam, juste après l'adoration d'Allah. Allah dit : 'Ton Seigneur a décrété que vous n'adoriez que Lui et que vous soyez bons envers les parents. Qu'un seul ou tous deux atteignent la vieillesse auprès de toi, ne leur dis pas 'uf' (soupir d'impatience) et ne les rudoie pas, mais parle-leur avec respect.' (17:23). Le Prophète ﷺ a dit : 'La satisfaction d'Allah est dans la satisfaction des parents, et la colère d'Allah est dans leur colère.' (Tirmidhi). Servez-les, parlez-leur doucement et faites du du'a : 'Seigneur, fais-leur miséricorde comme ils m'ont élevé enfant.' (17:24)."),
    ("What does Islam say about gratitude (shukr)?", "fiqh",
     "Gratitude (shukr) is a fundamental virtue in Islam. Allah says: 'If you are grateful, I will surely increase you in favor.' (14:7). The Prophet ﷺ said: 'Whoever does not thank people has not thanked Allah.' (Abu Dawud). Shukr has three forms: gratitude of the heart (acknowledging blessings), gratitude of the tongue (saying Alhamdulillah), and gratitude of the limbs (using blessings in obedience to Allah). Start each day by listing Allah's blessings: health, faith, family, provision. The Prophet ﷺ would pray: 'O Allah, help me to remember You, to thank You, and to worship You in the best manner.'"),
    ("Que dit l'islam sur la gratitude (shukr) ?", "fiqh",
     "La gratitude (shukr) est une vertu fondamentale en islam. Allah dit : 'Si vous êtes reconnaissants, Je vous accorderai davantage.' (14:7). Le Prophète ﷺ a dit : 'Celui qui ne remercie pas les gens n'a pas remercié Allah.' (Abu Dawud). Le shukr a trois formes : la gratitude du cœur (reconnaître les bienfaits), la gratitude de la langue (dire Alhamdulillah), et la gratitude des membres (utiliser les bienfaits dans l'obéissance à Allah). Commencez chaque jour en énumérant les bienfaits d'Allah : la santé, la foi, la famille, la subsistance."),
    ("What does the Quran say about justice?", "fiqh",
     "Justice ('adl) is a core value in Islam. Allah says: 'O you who believe, be persistently standing firm in justice, witnesses for Allah, even if it be against yourselves or parents and relatives.' (4:135). The Quran also says: 'Verily, Allah commands justice and good conduct.' (16:90). The Prophet ﷺ said: 'The just people will be on pulpits of light before Allah — those who were just in their rulings, with their families and in what they were entrusted with.' (Muslim). Justice applies to all aspects: legal rulings, family relations, business dealings, and treatment of others regardless of religion."),
    ("Que dit le Coran sur la justice ?", "fiqh",
     "La justice ('adl) est une valeur centrale en islam. Allah dit : 'Ô vous qui croyez ! Soyez fermement attachés à la justice, témoignant pour Allah, même si c'est contre vous-mêmes ou vos parents et proches.' (4:135). Le Coran dit aussi : 'Certes, Allah ordonne la justice et le bienfait.' (16:90). Le Prophète ﷺ a dit : 'Les gens justes seront sur des minbars de lumière devant Allah — ceux qui ont été justes dans leurs jugements, avec leurs familles et dans ce qui leur a été confié.' (Muslim). La justice s'applique dans tous les domaines."),
    ("What does the Quran say about the creation of the universe?", "fiqh",
     "The Quran frequently invites reflection on the creation of the heavens and earth as signs of Allah's power and wisdom. Allah says: 'Indeed, in the creation of the heavens and the earth and the alternation of the night and the day are signs for those of understanding.' (3:190). The Quran teaches that Allah created the universe in six periods (57:4), that the heavens and earth were joined and He separated them (21:30), and that He created everything from water (21:30). Creation points to the Creator — observing nature is an act of worship. 'Do they not look at the sky above them, how We have built it and adorned it?' (50:6)."),
    ("Que dit le Coran sur la création de l'univers ?", "fiqh",
     "Le Coran invite fréquemment à réfléchir sur la création des cieux et de la terre comme signes de la puissance et de la sagesse d'Allah. Allah dit : 'Certes, dans la création des cieux et de la terre et dans l'alternance de la nuit et du jour, il y a des signes pour les gens doués d'intelligence.' (3:190). Le Coran enseigne qu'Allah a créé l'univers en six périodes (57:4), que les cieux et la terre étaient joints et qu'Il les a séparés (21:30). La création pointe vers le Créateur — observer la nature est un acte d'adoration."),
    ("What does Islam say about dhikr (remembrance of Allah)?", "fiqh",
     "Dhikr (remembrance of Allah) is the nourishment of the heart. Allah says: 'Verily, in the remembrance of Allah do hearts find rest.' (13:28). The Prophet ﷺ said: 'The best of deeds is that you die while your tongue is moist with the remembrance of Allah.' (Ibn Majah). Key phrases of dhikr include: SubhanAllah (Glory be to Allah), Alhamdulillah (Praise be to Allah), Allahu Akbar (Allah is the Greatest), La ilaha illa Allah (There is no god but Allah), and Astaghfirullah (I seek Allah's forgiveness). Make dhikr after every prayer, in the morning and evening, and throughout your day."),
    ("Que dit l'islam sur le dhikr (rappel d'Allah) ?", "fiqh",
     "Le dhikr (rappel d'Allah) est la nourriture du cœur. Allah dit : 'C'est par le rappel d'Allah que les cœurs trouvent la quiétude.' (13:28). Le Prophète ﷺ a dit : 'La meilleure des actions est de mourir avec la langue humide du rappel d'Allah.' (Ibn Majah). Les phrases clés du dhikr incluent : SubhanAllah, Alhamdulillah, Allahu Akbar, La ilaha illa Allah, et Astaghfirullah. Pratiquez le dhikr après chaque prière, le matin et le soir, et tout au long de votre journée."),
    ("What does the Quran say about supplication (du'a)?", "fiqh",
     "Du'a (supplication) is the essence of worship. Allah says: 'Call upon Me, I will respond to you.' (40:60). The Prophet ﷺ said: 'Du'a is worship.' (Abu Dawud). Allah says: 'When My servants ask you about Me, I am near. I respond to the call of the caller when he calls upon Me.' (2:186). The best times for du'a are: the last third of the night, between the adhan and iqama, during prostration (sujud), on Fridays, when fasting, and in times of rain. Begin with praise of Allah, send blessings on the Prophet ﷺ, then make your du'a, and end with praise. Be sincere, humble, and persistent."),
    ("Que dit le Coran sur la supplication (du'a) ?", "fiqh",
     "Le du'a (supplication) est l'essence de l'adoration. Allah dit : 'Invoquez-Moi, Je vous répondrai.' (40:60). Le Prophète ﷺ a dit : 'Le du'a est l'adoration.' (Abu Dawud). Allah dit : 'Quand Mes serviteurs t'interrogent sur Moi, Je suis proche. Je réponds à l'appel de celui qui M'appelle.' (2:186). Les meilleurs moments pour le du'a : le dernier tiers de la nuit, entre l'adhan et l'iqama, en prosternation (sujud), le vendredi, lors du jeûne, et sous la pluie. Commencez par louer Allah, envoyez des bénédictions sur le Prophète ﷺ, puis faites votre du'a."),
    ("What does the Quran say about death and the afterlife?", "fiqh",
     "The Quran teaches that death is a certainty and the afterlife is the true life. Allah says: 'Every soul shall taste death, and you will be paid your full compensation only on the Day of Resurrection.' (3:185). After death comes the life in the grave (barzakh), then the Day of Resurrection, then the Bridge (Sirat), then Paradise or Hellfire. Allah says: 'But the hereafter is better and more enduring.' (87:17). The Prophet ﷺ said: 'Remember often the destroyer of pleasures' — meaning death — so that you live consciously. Prepare for death through righteous deeds, repentance, and leaving a lasting legacy (sadaqa jariyah)."),
    ("Que dit le Coran sur la mort et l'au-delà ?", "fiqh",
     "Le Coran enseigne que la mort est une certitude et que l'au-delà est la vraie vie. Allah dit : 'Toute âme goûtera la mort, et vous ne recevrez vos rétributions complètes que le Jour de la Résurrection.' (3:185). Après la mort vient la vie dans la tombe (barzakh), puis le Jour de la Résurrection, puis le Pont (Sirat), puis le Paradis ou l'Enfer. Allah dit : 'Et l'au-delà est meilleur et plus durable.' (87:17). Le Prophète ﷺ a dit : 'Rappelez souvent le destructeur des plaisirs' — la mort — pour vivre consciemment. Préparez-vous par les bonnes actions, le repentir et les œuvres durables."),
    ("What does the Quran say about orphans?", "fiqh",
     "The Quran gives special emphasis to caring for orphans. Allah says: 'Therefore treat not the orphan with harshness.' (93:9). He also says: 'They ask you what they should spend. Say: Whatever you spend of good must be for parents and kindred and orphans.' (2:215). The Prophet ﷺ said: 'I and the person who looks after an orphan and provides for him will be in Paradise like this' — and he put his index and middle fingers together. (Bukhari). Islam strongly condemns those who mistreat orphans or usurp their wealth. Sponsoring an orphan is one of the highest acts of charity."),
    ("Que dit le Coran sur les orphelins ?", "fiqh",
     "Le Coran accorde une importance particulière à la prise en charge des orphelins. Allah dit : 'Ne maltraite donc pas l'orphelin.' (93:9). Il dit aussi : 'Ils te demandent ce qu'ils doivent dépenser. Dis : Ce que vous dépensez en bien doit aller aux parents, aux proches, aux orphelins.' (2:215). Le Prophète ﷺ a dit : 'Moi et celui qui prend soin d'un orphelin serons au Paradis ainsi' — et il joignit son index et son majeur. (Bukhari). L'islam condamne fortement ceux qui maltraitent les orphelins ou usurpent leurs biens."),
    ("What is taqwa (God-consciousness) in Islam?", "fiqh",
     "Taqwa is one of the most important concepts in Islam — it means God-consciousness, piety, and mindfulness of Allah in all actions. Allah says: 'O you who believe, fear Allah as He should be feared.' (3:102). Taqwa has three levels: protecting oneself from eternal punishment through belief, avoiding all prohibited things, and freeing the heart from everything other than Allah. The Prophet ﷺ said: 'Taqwa is here' — and pointed to his chest three times. (Muslim). Taqwa leads to success in this life and the next: 'Whoever fears Allah, He will make for him a way out and provide for him from where he does not expect.' (65:2-3)."),
    ("Qu'est-ce que la taqwa (crainte d'Allah) en islam ?", "fiqh",
     "La taqwa est l'un des concepts les plus importants en islam — elle signifie la conscience de Dieu, la piété et l'attention à Allah dans toutes les actions. Allah dit : 'Ô vous qui croyez ! Craignez Allah comme Il doit être craint.' (3:102). La taqwa a trois niveaux : se protéger du châtiment éternel par la foi, éviter tout ce qui est interdit, et libérer le cœur de tout ce qui n'est pas Allah. Le Prophète ﷺ a dit : 'La taqwa est là' — en pointant sa poitrine trois fois. (Muslim). 'Quiconque craint Allah, Il lui préparera une issue et le pourvoira d'où il ne s'y attend pas.' (65:2-3)."),

    # ─── Rakaat counts for each prayer ─────────────────────────────────────────
    ("How many rakaat in Maghrib prayer?", "fiqh",
     "Maghrib prayer has 3 rakaat: all 3 are obligatory (fard). The structure is: 2 rakaat with audible recitation, then 1 rakaat with audible recitation. After the 2nd rakaat you sit for the first tashahhud, then stand for the 3rd rakaat and recite only Al-Fatiha. After the 3rd rakaat you sit for the final tashahhud and make salam. Maghrib is prayed just after sunset and its time lasts until the red twilight disappears."),
    ("Combien de rakaat dans la prière du Maghrib ?", "fiqh",
     "La prière du Maghrib comporte 3 rakaat obligatoires (fard). Structure : 2 rakaat avec récitation à voix haute, puis 1 rakaat avec récitation à voix haute. Après la 2ème rakaat on s'assoit pour le premier tashahhud, puis on se lève pour la 3ème rakaat en récitant uniquement Al-Fatiha. Après la 3ème rakaat on s'assoit pour le tashahhud final et on fait le salam. Le Maghrib se prie juste après le coucher du soleil."),
    ("How many rakaat in Fajr prayer?", "fiqh",
     "Fajr prayer has 2 obligatory rakaat (fard). It is the shortest of the five daily prayers. Both rakaat have audible recitation (jahr). Before the fard, it is strongly recommended (sunnah mu'akkadah) to pray 2 sunnah rakaat. The Prophet ﷺ said: 'The two rakaat of Fajr are better than the world and everything in it.' (Muslim). Fajr time begins at true dawn and ends at sunrise."),
    ("Combien de rakaat dans la prière du Fajr ?", "fiqh",
     "La prière du Fajr comporte 2 rakaat obligatoires (fard). C'est la plus courte des cinq prières quotidiennes. Les deux rakaat comportent une récitation à voix haute. Avant le fard, il est fortement recommandé de prier 2 rakaat sunnah. Le Prophète ﷺ a dit : 'Les deux rakaat du Fajr valent mieux que le monde et tout ce qu'il contient.' (Muslim). Le temps du Fajr commence à l'aube véritable et se termine au lever du soleil."),
    ("How many rakaat in Dhuhr prayer?", "fiqh",
     "Dhuhr prayer has 4 obligatory rakaat (fard) with silent recitation (sirr). It is the midday prayer, prayed after the sun passes its zenith. The sunnah for Dhuhr includes 4 rakaat before the fard and 2 rakaat after. The total with sunnah is 10 rakaat. Dhuhr time begins when the sun starts to decline from its zenith and ends when an object's shadow equals its length (the start of Asr time)."),
    ("Combien de rakaat dans la prière du Dhuhr ?", "fiqh",
     "La prière du Dhuhr comporte 4 rakaat obligatoires (fard) avec récitation silencieuse (sirr). C'est la prière de midi. Les sunnah du Dhuhr comprennent 4 rakaat avant le fard et 2 après. Au total avec les sunnah : 10 rakaat. Le temps du Dhuhr commence quand le soleil commence à décliner de son zénith."),
    ("How many rakaat in Asr prayer?", "fiqh",
     "Asr prayer has 4 obligatory rakaat (fard) with silent recitation. It is the afternoon prayer. There are 4 optional sunnah rakaat before the fard. Asr time begins when the shadow of an object equals its height (after Dhuhr ends) and lasts until sunset. The Prophet ﷺ warned strongly against missing Asr: 'Whoever misses Asr prayer, it is as if he lost his family and his wealth.' (Bukhari/Muslim)."),
    ("Combien de rakaat dans la prière de l'Asr ?", "fiqh",
     "La prière de l'Asr comporte 4 rakaat obligatoires (fard) avec récitation silencieuse. C'est la prière de l'après-midi. Il y a 4 rakaat sunnah optionnelles avant le fard. Le Prophète ﷺ a fortement mis en garde contre l'abandon de l'Asr : 'Celui qui manque la prière de l'Asr, c'est comme s'il avait perdu sa famille et ses biens.' (Bukhari/Muslim)."),
    ("How many rakaat in Isha prayer?", "fiqh",
     "Isha prayer has 4 obligatory rakaat (fard) with silent recitation. It is the night prayer. Additional recommended prayers include: 2 sunnah rakaat after the fard, and witr (minimum 1 rakaat, typically 3). The total with sunnah and witr is 9-11 rakaat. Isha time begins when the red twilight disappears (about 1.5 hours after sunset) and lasts until just before Fajr. The Prophet ﷺ said: 'If people knew the reward for Isha and Fajr prayers they would come even if they had to crawl.' (Bukhari)."),
    ("Combien de rakaat dans la prière de l'Isha ?", "fiqh",
     "La prière de l'Isha comporte 4 rakaat obligatoires (fard) avec récitation silencieuse. Prières supplémentaires recommandées : 2 rakaat sunnah après le fard, et le witr (minimum 1 rakaat, généralement 3). Le temps de l'Isha commence quand le crépuscule rouge disparaît (environ 1h30 après le coucher du soleil) et dure jusqu'avant le Fajr."),

    # ─── Five pillars and six pillars of iman ──────────────────────────────────
    ("What are the five pillars of Islam?", "fiqh",
     "The five pillars of Islam are: 1) Shahada (testimony of faith): 'I bear witness that there is no god but Allah, and Muhammad is His messenger.' 2) Salah (prayer): five daily prayers at set times. 3) Zakat (charity): 2.5% of savings given annually to those in need. 4) Sawm (fasting): fasting during the month of Ramadan. 5) Hajj (pilgrimage): pilgrimage to Mecca once in a lifetime for those who are able. The Prophet ﷺ said: 'Islam is built on five pillars.' (Bukhari/Muslim)."),
    ("Quels sont les cinq piliers de l'islam ?", "fiqh",
     "Les cinq piliers de l'islam sont : 1) La Shahada (témoignage de foi) : 'Je témoigne qu'il n'y a pas de divinité sauf Allah, et que Muhammad est Son messager.' 2) La Salah (prière) : cinq prières quotidiennes. 3) La Zakat (aumône) : 2,5% des économies données annuellement. 4) Le Sawm (jeûne) : jeûner pendant le mois de Ramadan. 5) Le Hajj (pèlerinage) : se rendre à La Mecque une fois dans sa vie pour ceux qui en ont la capacité."),
    ("What are the six pillars of iman (faith)?", "fiqh",
     "The six pillars of iman (faith) are: 1) Belief in Allah — His existence, oneness, names and attributes. 2) Belief in the Angels — they are created from light and worship Allah ceaselessly. 3) Belief in the revealed Books — Torah, Psalms, Gospel, and the Quran (the final and preserved scripture). 4) Belief in the Prophets and Messengers — from Adam to Muhammad ﷺ (the seal of prophets). 5) Belief in the Last Day — resurrection, judgment, paradise and hellfire. 6) Belief in divine decree (qadar) — that Allah has decreed all things, both good and bad."),
    ("Quels sont les six piliers de l'iman (foi) ?", "fiqh",
     "Les six piliers de l'iman (foi) sont : 1) La croyance en Allah — Son existence, Son unicité, Ses noms et attributs. 2) La croyance en les Anges — créés de lumière, ils adorent Allah sans cesse. 3) La croyance en les Livres révélés — la Torah, les Psaumes, l'Évangile et le Coran (l'écriture finale et préservée). 4) La croyance en les Prophètes et Messagers — d'Adam à Muhammad ﷺ (le sceau des prophètes). 5) La croyance au Jour dernier. 6) La croyance au destin divin (qadar)."),

    # ─── What breaks wudu / prayer / fast ─────────────────────────────────────
    ("What breaks wudu (ablution)?", "fiqh",
     "The following actions invalidate wudu: 1) Any discharge from the private parts (urine, stool, gas, prostatic fluid, pre-seminal fluid). 2) Deep sleep (where one loses consciousness and control). 3) Loss of consciousness (fainting, madness, intoxication). 4) Touching the private parts directly (according to the majority of scholars). 5) Eating camel meat (Hanbali school). Actions that do NOT break wudu: vomiting a little, bleeding from the body, laughing during prayer (only invalidates prayer, not wudu), kissing, or eating cooked food according to most scholars."),
    ("Qu'est-ce qui rompt le wudu (ablution) ?", "fiqh",
     "Les actions qui invalident le wudu : 1) Tout écoulement des parties intimes (urine, selles, gaz, liquide prostatique). 2) Le sommeil profond (perte de conscience et de contrôle). 3) La perte de conscience (évanouissement, folie, ivresse). 4) Toucher les parties intimes directement (selon la majorité des savants). 5) La viande de chameau (école hanbalite). Ce qui NE rompt PAS le wudu : vomir un peu, saigner, rire pendant la prière (invalide seulement la prière, pas le wudu), manger de la nourriture cuite selon la plupart des savants."),
    ("What breaks the fast in Ramadan?", "fiqh",
     "The following actions break the fast and require making it up (qada): 1) Eating or drinking intentionally. 2) Intentional vomiting. 3) Sexual intercourse (also requires kaffarah — major expiation). 4) Intentional ejaculation (other than intercourse). 5) Injections that provide nutrition. The following do NOT break the fast: eating or drinking by mistake (forgetfulness), involuntary vomiting, rinsing the mouth (without swallowing), injections that don't provide nutrition, donating blood, tasting food without swallowing. Intention (niyyah) at night is required for obligatory fasting."),
    ("Qu'est-ce qui rompt le jeûne du Ramadan ?", "fiqh",
     "Ce qui rompt le jeûne et nécessite un rattrapage (qada) : 1) Manger ou boire intentionnellement. 2) Vomir intentionnellement. 3) Les rapports sexuels (nécessitent aussi une kaffarah — expiation majeure). 4) L'éjaculation intentionnelle. 5) Les injections nutritives. Ce qui NE rompt PAS le jeûne : manger ou boire par oubli, vomir involontairement, se rincer la bouche sans avaler, les injections non nutritives, donner du sang, goûter sans avaler."),

    # ─── Basic Islamic facts ────────────────────────────────────────────────────
    ("What is the shahada (testimony of faith)?", "fiqh",
     "The Shahada is the Islamic declaration of faith: 'Ashhadu an la ilaha illa Allah wa ashhadu anna Muhammadan rasul Allah' — 'I bear witness that there is no god but Allah, and I bear witness that Muhammad is the Messenger of Allah.' The Shahada is the first pillar of Islam. Pronouncing it sincerely with understanding and conviction is the entry point into Islam. It has two parts: negating all false deities (la ilaha) and affirming Allah alone (illa Allah), then affirming the prophethood of Muhammad ﷺ."),
    ("Qu'est-ce que la Shahada (témoignage de foi) ?", "fiqh",
     "La Shahada est la déclaration de foi islamique : 'Achhadu an la ilaha illa Allah wa achhadu anna Muhammadan rasul Allah' — 'Je témoigne qu'il n'y a pas de divinité sauf Allah, et je témoigne que Muhammad est le Messager d'Allah.' La Shahada est le premier pilier de l'islam. La prononcer sincèrement avec compréhension et conviction est l'entrée dans l'islam. Elle a deux parties : nier toutes les fausses divinités (la ilaha) et affirmer Allah seul (illa Allah), puis affirmer la prophétie de Muhammad ﷺ."),
    ("How many surahs are in the Quran?", "fiqh",
     "The Quran contains 114 surahs (chapters), ranging from the longest — Surah Al-Baqarah (286 verses) — to the shortest — Surah Al-Kawthar (3 verses). The Quran has 6,236 verses (ayat) in total, divided into 30 equal parts (juz) for ease of recitation. The first surah is Al-Fatiha (The Opening) which is recited in every rakaat of prayer. The Quran was revealed to the Prophet Muhammad ﷺ over approximately 23 years, completed in 632 CE."),
    ("Combien de sourates y a-t-il dans le Coran ?", "fiqh",
     "Le Coran contient 114 sourates (chapitres), allant de la plus longue — la sourate Al-Baqarah (286 versets) — à la plus courte — la sourate Al-Kawthar (3 versets). Le Coran compte 6 236 versets (ayat) au total, divisés en 30 parties égales (juz) pour faciliter la récitation. La première sourate est Al-Fatiha (L'Ouverture) qui est récitée dans chaque rakaat de la prière. Le Coran a été révélé au Prophète Muhammad ﷺ sur environ 23 ans."),
    ("What is the night of power (Laylat al-Qadr)?", "fiqh",
     "Laylat al-Qadr (the Night of Power or Decree) is the most blessed night of the year, occurring in the last 10 nights of Ramadan — most likely on the 27th night. Allah says: 'The Night of Power is better than a thousand months.' (97:3). The Prophet ﷺ said: 'Seek it in the odd nights of the last ten days of Ramadan.' (Bukhari). Worshipping on this night equals more than 83 years of worship. Recommended acts: prayer (qiyam), du'a, reciting Quran, and saying: 'Allahumma innaka afuwwun tuhibbul afwa fa'fu anni' — 'O Allah, You are forgiving and love forgiveness, so forgive me.'"),
    ("Qu'est-ce que la nuit du destin (Laylat al-Qadr) ?", "fiqh",
     "Laylat al-Qadr (la Nuit du Destin ou de la Puissance) est la nuit la plus bénie de l'année, survenant dans les 10 dernières nuits du Ramadan — très probablement la 27ème nuit. Allah dit : 'La Nuit du Destin est meilleure que mille mois.' (97:3). Le Prophète ﷺ a dit : 'Cherchez-la dans les nuits impaires des dix derniers jours du Ramadan.' (Bukhari). Adorer cette nuit vaut plus de 83 ans d'adoration. Actes recommandés : prière (qiyam), du'a, récitation du Coran."),
    ("What is the difference between fard and sunnah in prayer?", "fiqh",
     "In Islamic prayer: Fard (obligatory) prayers are the 5 daily prayers — Fajr, Dhuhr, Asr, Maghrib, Isha. Missing a fard prayer intentionally is a major sin; it must be made up (qada). Sunnah prayers are voluntary prayers the Prophet ﷺ regularly performed. They are of two types: Sunnah mu'akkadah (emphasized sunnah) — like 2 rakaat before Fajr, 2 after Maghrib, 2 after Isha, which the Prophet ﷺ rarely missed; and Sunnah ghair mu'akkadah (non-emphasized) like 4 before Dhuhr. Missing sunnah is not sinful but missing it regularly loses its reward."),
    ("Quelle est la différence entre fard et sunnah dans la prière ?", "fiqh",
     "Dans la prière islamique : Les prières Fard (obligatoires) sont les 5 prières quotidiennes — Fajr, Dhuhr, Asr, Maghrib, Isha. Manquer une prière fard intentionnellement est un péché majeur ; elle doit être rattrapée (qada). Les prières Sunnah sont des prières volontaires que le Prophète ﷺ accomplissait régulièrement. Il y a deux types : Sunnah mu'akkadah (sunnah accentuée) — comme 2 rakaat avant le Fajr, 2 après le Maghrib, 2 après l'Isha ; et Sunnah ghair mu'akkadah (non accentuée)."),
    ("What time are the five daily prayers?", "fiqh",
     "The five daily prayers and their times: 1) Fajr — from true dawn until just before sunrise (approximately 1.5 hours). 2) Dhuhr — from when the sun starts to decline from its zenith until an object's shadow equals its height. 3) Asr — from when an object's shadow equals its height until sunset (though it is disliked to delay past when shadow = 2x height). 4) Maghrib — from sunset until the red twilight disappears (approximately 1-1.5 hours). 5) Isha — from when red twilight disappears until midnight (it is disliked to delay past midnight). Prayer times vary by location and season — use a prayer time app for accuracy."),
    ("Quels sont les horaires des cinq prières quotidiennes ?", "fiqh",
     "Les cinq prières quotidiennes et leurs horaires : 1) Fajr — de l'aube véritable jusqu'au lever du soleil. 2) Dhuhr — quand le soleil commence à décliner du zénith jusqu'à ce que l'ombre d'un objet égale sa hauteur. 3) Asr — de ce moment jusqu'au coucher du soleil. 4) Maghrib — du coucher du soleil jusqu'à la disparition du crépuscule rouge (environ 1h-1h30). 5) Isha — de la disparition du crépuscule rouge jusqu'à minuit. Les horaires varient selon le lieu et la saison — utilisez une application de prière pour plus de précision."),

    # ─── Islamic character and ethics ──────────────────────────────────────────
    ("What does Islam say about honesty and truthfulness?", "fiqh",
     "Honesty (sidq) is a cornerstone of Islamic character. The Prophet ﷺ said: 'Adhere to truthfulness, for truthfulness leads to righteousness, and righteousness leads to Paradise.' (Bukhari/Muslim). The opposite — lying — is strictly forbidden. Allah says: 'O you who believe, fear Allah and be with the truthful.' (9:119). Honesty must be practiced in speech, business, and all dealings. The Prophet ﷺ was known as 'Al-Amin' (the trustworthy) before prophethood. A Muslim should be honest even when it is against their own interest."),
    ("Que dit l'islam sur l'honnêteté et la véracité ?", "fiqh",
     "L'honnêteté (sidq) est une pierre angulaire du caractère islamique. Le Prophète ﷺ a dit : 'Soyez véridiques, car la véracité mène à la piété, et la piété mène au Paradis.' (Bukhari/Muslim). Le mensonge est strictement interdit. Allah dit : 'Ô vous qui croyez ! Craignez Allah et soyez avec les véridiques.' (9:119). L'honnêteté doit être pratiquée dans la parole, les affaires et toutes les relations. Le Prophète ﷺ était connu comme 'Al-Amin' (le digne de confiance) avant la prophétie."),
    ("What does Islam say about backbiting (gheeba)?", "fiqh",
     "Backbiting (gheeba) — speaking about a person in their absence in a way they would dislike — is forbidden in Islam. Allah says: 'And do not backbite one another. Would one of you like to eat the flesh of his dead brother? You would detest it.' (49:12). The Prophet ﷺ defined gheeba: 'Do you know what backbiting is? It is your mention of your brother with what he would dislike.' (Muslim). If someone tells you true information about a person that they would dislike, it is still gheeba. Permitted exceptions include: seeking advice about someone for marriage/business, warning others about harm, or seeking legal redress."),
    ("Que dit l'islam sur la médisance (gheeba) ?", "fiqh",
     "La médisance (gheeba) — parler d'une personne en son absence d'une manière qu'elle n'aimerait pas — est interdite en islam. Allah dit : 'Ne vous calomniez pas les uns les autres. L'un de vous aimerait-il manger la chair de son frère mort ? Vous en auriez de la répugnance.' (49:12). Le Prophète ﷺ a défini la gheeba : 'Savez-vous ce qu'est la médisance ? C'est mentionner votre frère avec ce qu'il n'aimerait pas.' (Muslim). Même si ce que vous dites est vrai, c'est de la médisance. Exceptions permises : demander conseil pour un mariage ou une affaire, mettre en garde contre un préjudice."),
    ("What does Islam say about anger management?", "fiqh",
     "Controlling anger is a great virtue in Islam. The Prophet ﷺ said: 'The strong man is not the one who overcomes others by force; the strong man is the one who controls himself when he is angry.' (Bukhari/Muslim). Practical remedies for anger from the Sunnah: 1) Say 'A'udhu billahi min al-Shaytan al-rajim' (I seek refuge in Allah from Shaytan). 2) Change your position — if standing, sit down; if sitting, lie down. 3) Perform wudu — water cools the fire of anger. 4) Remain silent. Allah says: 'Those who control their anger and are forgiving toward people — Allah loves those who do good.' (3:134)."),
    ("Que dit l'islam sur la gestion de la colère ?", "fiqh",
     "Contrôler sa colère est une grande vertu en islam. Le Prophète ﷺ a dit : 'Le fort n'est pas celui qui terrase les autres ; le fort est celui qui se contrôle quand il est en colère.' (Bukhari/Muslim). Remèdes pratiques de la Sunna : 1) Dire 'A'udhu billahi min al-Shaytan al-rajim'. 2) Changer de position — si debout, s'asseoir ; si assis, s'allonger. 3) Faire le wudu — l'eau refroidit le feu de la colère. 4) Garder le silence. Allah dit : 'Ceux qui maîtrisent leur colère et pardonnent aux gens — Allah aime ceux qui font le bien.' (3:134)."),
    ("What does Islam say about envy (hasad)?", "fiqh",
     "Envy (hasad) — wishing that the blessing of another be taken away — is forbidden in Islam. The Prophet ﷺ said: 'Beware of envy, for envy consumes good deeds just as fire consumes wood.' (Abu Dawud). Islam distinguishes between hasad (destructive envy — wishing the blessing removed) and ghibtah (positive emulation — wishing to have the same blessing without harming the other). Ghibtah is permitted for two things: a person given wealth who spends it righteously, and a person given knowledge who acts on it and teaches it. Protect yourself from hasad through gratitude (shukr) and du'a."),
    ("Que dit l'islam sur l'envie (hasad) ?", "fiqh",
     "L'envie (hasad) — souhaiter que la bénédiction d'une autre personne disparaisse — est interdite en islam. Le Prophète ﷺ a dit : 'Méfiez-vous de l'envie, car l'envie dévore les bonnes actions comme le feu dévore le bois.' (Abu Dawud). L'islam distingue entre le hasad (envie destructrice) et la ghibtah (émulation positive — vouloir la même bénédiction sans nuire à l'autre). La ghibtah est permise pour : une personne riche qui dépense ses biens avec piété, et une personne savante qui agit selon son savoir. Protégez-vous du hasad par la gratitude et le du'a."),
    ("What is the Islamic ruling on pride (kibr)?", "fiqh",
     "Pride (kibr) is one of the most serious spiritual diseases in Islam. The Prophet ﷺ said: 'No one who has even a mustard seed's weight of pride in his heart will enter Paradise.' (Muslim). He defined kibr as: 'Rejecting the truth and looking down on people.' The Quran says about Iblis: 'He refused and was arrogant — he was of the disbelievers.' (2:34). Arrogance is the root of many sins. The cure is remembering your origin (created from clay), the transience of this world, and cultivating humility (tawadu') — serving others, smiling, greeting first."),
    ("Quel est le jugement islamique sur l'orgueil (kibr) ?", "fiqh",
     "L'orgueil (kibr) est l'une des maladies spirituelles les plus graves en islam. Le Prophète ﷺ a dit : 'Quiconque a dans le cœur un atome d'orgueil n'entrera pas au Paradis.' (Muslim). Il a défini le kibr comme : 'Rejeter la vérité et mépriser les gens.' Le Coran dit d'Iblis : 'Il refusa et s'enorgueillit — il était parmi les mécréants.' (2:34). Le remède est de se rappeler son origine (créé d'argile), la fugacité de ce monde, et de cultiver l'humilité (tawadu')."),

    # ─── Islamic worship details ────────────────────────────────────────────────
    ("How to perform ghusl (ritual bath) in Islam?", "fiqh",
     "Ghusl (ritual bath) is required after: sexual intercourse, ejaculation, menses end, postnatal bleeding end, and death (done by others). The obligatory acts of ghusl: 1) Intention (niyyah). 2) Washing the entire body with water, ensuring water reaches every part. 3) Rinsing the mouth. 4) Cleaning the inside of the nose. The Sunnah method: start with washing hands and private parts, then make wudu, then pour water over the head three times ensuring the roots are wet, then wash the right side then left, then wash the entire body. After ghusl, wudu is not required separately."),
    ("Comment faire le ghusl (bain rituel) en islam ?", "fiqh",
     "Le ghusl (bain rituel) est requis après : les rapports sexuels, l'éjaculation, la fin des règles, la fin des lochies, et la mort (effectué par d'autres). Actes obligatoires du ghusl : 1) L'intention (niyyah). 2) Laver tout le corps avec de l'eau, en s'assurant que l'eau atteint toutes les parties. 3) Se rincer la bouche. 4) Nettoyer l'intérieur du nez. La méthode sunnah : commencer par laver les mains et les parties intimes, puis faire le wudu, puis verser de l'eau sur la tête trois fois, puis laver le côté droit puis gauche, puis tout le corps."),
    ("What is tayammum (dry ablution) and when is it allowed?", "fiqh",
     "Tayammum is the Islamic substitute for wudu or ghusl when water is unavailable or its use would cause harm. Allah says: 'If you are ill or on a journey, or one of you has come from the place of answering nature's call, or you have had contact with women and find no water, then perform tayammum with clean earth.' (4:43). Conditions allowing tayammum: no water available within a reasonable distance, water is insufficient, using water would worsen an illness, extremely cold weather without means to heat water. Method: 1) Intention. 2) Strike clean earth/sand/dust with open hands. 3) Wipe the face once. 4) Wipe the backs of the hands to the wrists."),
    ("Qu'est-ce que le tayammum et quand est-il permis ?", "fiqh",
     "Le tayammum est le substitut islamique du wudu ou du ghusl quand l'eau est indisponible ou que son utilisation causerait un préjudice. Allah dit : 'Si vous êtes malades, en voyage, ou si l'un de vous revient des lieux d'aisances, ou si vous avez eu des rapports avec des femmes et ne trouvez pas d'eau, alors faites le tayammum avec une terre purifiée.' (4:43). Conditions permettant le tayammum : pas d'eau disponible à distance raisonnable, eau insuffisante, utilisation de l'eau aggraverait une maladie, froid extrême sans moyen de chauffer l'eau. Méthode : 1) Intention. 2) Frapper la terre propre des deux mains. 3) Essuyer le visage une fois. 4) Essuyer le dos des mains jusqu'aux poignets."),
    ("What is the adhan (call to prayer) and what does it mean?", "fiqh",
     "The adhan is the Islamic call to prayer announced five times daily to invite Muslims to pray. The words and their meanings: 1) 'Allahu Akbar' (4x) — Allah is the Greatest. 2) 'Ashhadu an la ilaha illa Allah' (2x) — I bear witness there is no god but Allah. 3) 'Ashhadu anna Muhammadan rasul Allah' (2x) — I bear witness Muhammad is Allah's Messenger. 4) 'Hayya 'ala al-salah' (2x) — Come to prayer. 5) 'Hayya 'ala al-falah' (2x) — Come to success. 6) 'Allahu Akbar' (2x) — Allah is the Greatest. 7) 'La ilaha illa Allah' (1x) — There is no god but Allah. For Fajr, 'Al-salatu khayrun min al-nawm' (Prayer is better than sleep) is added."),
    ("Qu'est-ce que l'adhan (appel à la prière) et que signifie-t-il ?", "fiqh",
     "L'adhan est l'appel islamique à la prière annoncé cinq fois par jour. Les paroles et leurs significations : 1) 'Allahu Akbar' (4x) — Allah est le Plus Grand. 2) 'Ashhadu an la ilaha illa Allah' (2x) — Je témoigne qu'il n'y a pas de divinité sauf Allah. 3) 'Ashhadu anna Muhammadan rasul Allah' (2x) — Je témoigne que Muhammad est le Messager d'Allah. 4) 'Hayya 'ala al-salah' (2x) — Venez à la prière. 5) 'Hayya 'ala al-falah' (2x) — Venez au succès. 6) 'Allahu Akbar' (2x). 7) 'La ilaha illa Allah' (1x). Pour le Fajr, on ajoute 'Al-salatu khayrun min al-nawm' (La prière vaut mieux que le sommeil)."),
    ("What is the witr prayer?", "fiqh",
     "Witr is a highly emphasized voluntary (wajib according to Hanafi school, sunnah mu'akkadah according to others) prayer prayed at night after Isha. It has an odd number of rakaat — minimum 1, maximum 11, typically 3. It should be the last prayer of the night. The Prophet ﷺ said: 'Make witr your last prayer of the night.' (Bukhari/Muslim). In the last rakaat of witr, after bowing back up from ruku, a special du'a called Qunut is recited. The Prophet ﷺ never abandoned witr even while traveling. If you fear you will not wake for tahajjud, pray witr before sleeping."),
    ("Qu'est-ce que la prière du witr ?", "fiqh",
     "Le witr est une prière nocturne très accentuée (wajib selon l'école hanafite, sunnah mu'akkadah selon les autres) priée après l'Isha. Elle comporte un nombre impair de rakaat — minimum 1, maximum 11, généralement 3. Elle doit être la dernière prière de la nuit. Le Prophète ﷺ a dit : 'Faites du witr votre dernière prière de la nuit.' (Bukhari/Muslim). Dans la dernière rakaat du witr, après être revenu du ruku, on récite un du'a spécial appelé Qunut. Si vous craignez de ne pas vous réveiller pour le tahajjud, priez le witr avant de dormir."),
    ("What is Friday (Jumu'ah) prayer in Islam?", "fiqh",
     "Jumu'ah (Friday prayer) is the most important weekly congregational prayer in Islam. It is obligatory (fard) for adult Muslim men. Allah says: 'O you who believe, when the call to prayer is made on Friday, hasten to the remembrance of Allah and leave off trade.' (62:9). It replaces the Dhuhr prayer on Fridays. The imam delivers two khutbahs (sermons) before the prayer, then leads 2 rakaat of prayer. Recommended acts on Friday: ghusl, wearing good clothes, applying perfume (for men), reading Surah Al-Kahf, sending many salawat on the Prophet ﷺ, and making abundant du'a — especially in the last hour before Maghrib."),
    ("Qu'est-ce que la prière du vendredi (Jumu'ah) en islam ?", "fiqh",
     "La Jumu'ah (prière du vendredi) est la prière collective hebdomadaire la plus importante en islam. Elle est obligatoire (fard) pour les hommes musulmans adultes. Allah dit : 'Ô vous qui croyez ! Quand l'appel à la prière est lancé le vendredi, hâtez-vous vers le rappel d'Allah et abandonnez tout commerce.' (62:9). Elle remplace la prière du Dhuhr le vendredi. L'imam prononce deux khutbah avant la prière, puis dirige 2 rakaat de prière. Actes recommandés le vendredi : ghusl, beaux vêtements, parfum (pour les hommes), lecture de la sourate Al-Kahf, bénédictions sur le Prophète ﷺ, et du'a abondant."),
    ("What is tahajjud prayer?", "fiqh",
     "Tahajjud is the voluntary night prayer (qiyam al-layl) prayed in the last third of the night, after sleeping and waking. It is the most virtuous of voluntary prayers. Allah says: 'And in some parts of the night, pray tahajjud as an extra prayer for you; it may be that your Lord will raise you to a praised station.' (17:79). The Prophet ﷺ never missed tahajjud. Minimum is 2 rakaat, but 8-11 is more common. The best time is after midnight and especially in the last third of the night. During this time, Allah descends to the lowest heaven and calls: 'Who is asking? I shall give. Who is seeking forgiveness? I shall forgive.' (Bukhari)."),
    ("Qu'est-ce que la prière de tahajjud ?", "fiqh",
     "Le tahajjud est la prière nocturne volontaire (qiyam al-layl) priée dans le dernier tiers de la nuit, après le sommeil. C'est la plus méritoire des prières volontaires. Allah dit : 'Et veille pendant une partie de la nuit pour prier en plus — c'est une obligation supplémentaire pour toi.' (17:79). Le Prophète ﷺ ne manquait jamais le tahajjud. Le minimum est 2 rakaat, mais 8 à 11 est plus courant. Le meilleur moment est après minuit. Allah descend au ciel le plus bas et appelle : 'Qui demande ? Je donnerai. Qui cherche le pardon ? Je pardonnerai.' (Bukhari)."),

    # ─── Zakat and financial matters ────────────────────────────────────────────
    ("How is zakat calculated?", "fiqh",
     "Zakat is calculated as 2.5% of total savings and wealth held for one complete lunar year (hawl) above the nisab threshold. The nisab is the minimum amount of wealth one must possess to be obligated to pay zakat. Currently, nisab is equivalent to 87.48 grams of gold or 612.36 grams of silver. Calculate your net assets: cash, gold, silver, investments, trade goods (after deducting immediate debts). If your total exceeds nisab and has been held for one lunar year, pay 2.5%. Zakat is due on gold, silver, cash, business inventory, agricultural produce, and livestock — not on personal property like house, car, clothes."),
    ("Comment calculer la zakat ?", "fiqh",
     "La zakat est calculée à 2,5% du total des économies et richesses détenues pendant une année lunaire complète (hawl) au-dessus du seuil du nisab. Le nisab équivaut actuellement à 87,48 grammes d'or ou 612,36 grammes d'argent. Calculez vos actifs nets : argent liquide, or, argent, investissements, marchandises (après déduction des dettes immédiates). Si votre total dépasse le nisab et a été détenu pendant une année lunaire, payez 2,5%. La zakat est due sur l'or, l'argent, les espèces, l'inventaire commercial, les produits agricoles et le bétail — pas sur les biens personnels comme la maison, la voiture, les vêtements."),
    ("Who is eligible to receive zakat?", "fiqh",
     "Zakat can only be given to eight categories of recipients as defined in the Quran (9:60): 1) The poor (fuqara) — those with little or no income. 2) The needy (masakin) — those with some income but still insufficient. 3) Zakat collectors (amil) — those employed to collect and distribute zakat. 4) Those whose hearts are to be reconciled — new Muslims or those being invited to Islam. 5) Those in slavery (to free them). 6) Those in debt (gharimin) who cannot repay. 7) In the way of Allah (fi sabilillah) — for religious causes. 8) Travelers (ibn al-sabil) who are stranded. Zakat cannot be given to parents, children, spouses, or non-Muslims (with some exceptions)."),
    ("Qui peut recevoir la zakat ?", "fiqh",
     "La zakat ne peut être donnée qu'à huit catégories de bénéficiaires définis dans le Coran (9:60) : 1) Les pauvres (fuqara). 2) Les nécessiteux (masakin). 3) Les collecteurs de zakat (amil). 4) Ceux dont les cœurs doivent être réconciliés — nouveaux musulmans. 5) Ceux en esclavage (pour les libérer). 6) Ceux endettés (gharimin) qui ne peuvent rembourser. 7) Dans la voie d'Allah (fi sabilillah). 8) Les voyageurs bloqués (ibn al-sabil). La zakat ne peut pas être donnée aux parents, enfants, conjoints, ni aux non-musulmans (avec quelques exceptions)."),
    ("What is zakat al-fitr (sadaqat al-fitr)?", "fiqh",
     "Zakat al-fitr is a special obligatory charity paid at the end of Ramadan, before the Eid prayer. It is due on every Muslim who has food in excess of their needs for that day. The head of the household pays on behalf of all dependents. The amount is approximately 2.5-3 kg of staple food (wheat, barley, dates, rice) per person, or its monetary equivalent. The Prophet ﷺ made it obligatory 'to purify the fasting person from idle talk and obscenities, and to feed the poor.' (Abu Dawud). It must be paid before the Eid prayer — paying it afterward counts only as regular sadaqa."),
    ("Qu'est-ce que la zakat al-fitr (sadaqat al-fitr) ?", "fiqh",
     "La zakat al-fitr est une aumône obligatoire spéciale payée à la fin du Ramadan, avant la prière de l'Aïd. Elle est due pour tout musulman qui a de la nourriture en excès de ses besoins ce jour-là. Le chef de famille paye pour tous les membres à sa charge. Le montant est approximativement 2,5 à 3 kg d'aliment de base (blé, orge, dattes, riz) par personne, ou son équivalent monétaire. Elle doit être payée avant la prière de l'Aïd. Le Prophète ﷺ l'a rendue obligatoire 'pour purifier le jeûneur des paroles inutiles et obscènes, et pour nourrir les pauvres.' (Abu Dawud)."),
    ("What does Islam say about interest (riba)?", "fiqh",
     "Riba (interest/usury) is strictly forbidden in Islam. Allah says: 'Allah has permitted trade and forbidden riba.' (2:275). He also says: 'O you who believe, fear Allah and give up what remains of riba, if you are true believers.' (2:278). The Prophet ﷺ cursed the one who takes riba, gives it, records it, and witnesses it — considering all four equally sinful. (Muslim). This applies to bank interest (both received and paid), loan sharks, and any transaction where money is exchanged for more money over time. Islamic alternatives include profit-sharing (mudarabah), partnership (musharakah), and cost-plus financing (murabahah)."),
    ("Que dit l'islam sur l'intérêt (riba) ?", "fiqh",
     "Le riba (intérêt/usure) est strictement interdit en islam. Allah dit : 'Allah a rendu licite le commerce et illicite le riba.' (2:275). Il dit aussi : 'Ô vous qui croyez ! Craignez Allah et abandonnez ce qui reste du riba.' (2:278). Le Prophète ﷺ a maudit celui qui prend le riba, celui qui le donne, celui qui l'écrit et celui qui en est témoin — les considérant tous également pécheurs. (Muslim). Alternatives islamiques : partage des bénéfices (mudarabah), partenariat (musharakah), financement au coût majoré (murabahah)."),

    # ─── Islamic family law ─────────────────────────────────────────────────────
    ("What does Islam say about marriage (nikah)?", "fiqh",
     "Marriage (nikah) is a sacred contract in Islam and half of one's religion according to some hadith. The Prophet ﷺ said: 'O young men, whoever among you can afford to get married, let him do so.' (Bukhari). The pillars of a valid marriage: 1) Offer and acceptance (ijab and qabul) between the spouses. 2) The presence of the wali (guardian) of the bride. 3) Two Muslim witnesses. 4) The mahr (dowry) agreed upon by both parties. The marriage is announced publicly. Both spouses must consent freely. Islam encourages choosing a spouse based primarily on religious character: 'A woman is married for four things: her wealth, her family status, her beauty, or her piety — choose the one with piety.' (Bukhari/Muslim)."),
    ("Que dit l'islam sur le mariage (nikah) ?", "fiqh",
     "Le mariage (nikah) est un contrat sacré en islam et la moitié de la religion selon certains hadiths. Le Prophète ﷺ a dit : 'Ô jeunes gens, que celui d'entre vous qui peut se marier le fasse.' (Bukhari). Les piliers d'un mariage valide : 1) L'offre et l'acceptation (ijab et qabul) entre les époux. 2) La présence du wali (tuteur) de la mariée. 3) Deux témoins musulmans. 4) La mahr (dot) convenue. Le mariage est annoncé publiquement. Le Prophète ﷺ a dit : 'Une femme est épousée pour quatre raisons : sa richesse, son statut familial, sa beauté ou sa piété — choisis celle qui a la piété.' (Bukhari/Muslim)."),
    ("What is the mahr (dowry) in Islamic marriage?", "fiqh",
     "The mahr (also called sadaq) is a mandatory gift from the groom to the bride upon marriage. It is the bride's exclusive right and must be given to her directly, not to her family. There is no fixed amount — it can be any agreed-upon sum (money, gold, property, or even teaching the Quran). Allah says: 'And give women their mahr as a free gift.' (4:4). The mahr cannot be taken back after marriage except if the wife willingly returns it. If the husband dies or divorces before consummation, the bride receives half the agreed mahr (or full mahr if death occurs). The Prophet ﷺ said: 'The best mahr is the simplest.' (Abu Dawud)."),
    ("Qu'est-ce que la mahr (dot) dans le mariage islamique ?", "fiqh",
     "La mahr (aussi appelée sadaq) est un don obligatoire du marié à la mariée lors du mariage. C'est le droit exclusif de la mariée et doit lui être donné directement, pas à sa famille. Il n'y a pas de montant fixe — ce peut être n'importe quelle somme convenue (argent, or, propriété ou même l'enseignement du Coran). Allah dit : 'Donnez aux femmes leurs dots comme cadeau.' (4:4). La mahr ne peut pas être reprise après le mariage sauf si la femme la rend volontairement. Le Prophète ﷺ a dit : 'La meilleure dot est la plus simple.' (Abu Dawud)."),
    ("What does Islam say about divorce (talaq)?", "fiqh",
     "Divorce (talaq) is permitted in Islam but is described as the most disliked of permitted things to Allah. It should be a last resort after all efforts at reconciliation have failed. The proper process: 1) The husband pronounces one talaq during a period of purity (not during menses). 2) The wife observes iddah (waiting period) — 3 menstrual cycles if not pregnant, full term if pregnant, 3 lunar months if not menstruating. 3) During iddah, the husband can revoke the divorce and reconcile. If he pronounces a third talaq, it becomes irrevocable (bayin). Allah encourages reconciliation: 'And if you fear a breach between the two, appoint an arbitrator from his family and one from her family.' (4:35)."),
    ("Que dit l'islam sur le divorce (talaq) ?", "fiqh",
     "Le divorce (talaq) est permis en islam mais est décrit comme la chose licite la plus détestée d'Allah. Ce doit être un dernier recours après l'échec de toutes les tentatives de réconciliation. La procédure correcte : 1) Le mari prononce un talaq pendant une période de pureté (pas pendant les règles). 2) La femme observe l'iddah (période d'attente) — 3 cycles menstruels si elle n'est pas enceinte, plein terme si enceinte. 3) Pendant l'iddah, le mari peut révoquer le divorce et se réconcilier. S'il prononce un troisième talaq, il devient irrévocable. Allah encourage la réconciliation : 'Si vous craignez une rupture entre les deux époux, désignez un arbitre de sa famille et un de la sienne.' (4:35)."),

    # ─── Islamic diet and halal/haram ──────────────────────────────────────────
    ("What foods are haram (forbidden) in Islam?", "fiqh",
     "Foods forbidden in Islam include: 1) Pork and all its by-products. 2) Blood (except what remains in the veins after halal slaughter). 3) Carrion (meat of an animal that died without proper slaughter). 4) Animals slaughtered in the name of other than Allah. 5) Alcohol and all intoxicants. 6) Predatory animals with fangs (lions, wolves, etc.) and birds of prey with talons. 7) Donkeys. 8) Any animal not slaughtered according to Islamic rites (with the knife cutting the jugular, carotid, and windpipe, while saying Bismillah). The Quran says: 'He has only forbidden you dead animals, blood, the flesh of swine, and that over which other than Allah has been invoked.' (2:173)."),
    ("Quels aliments sont haram (interdits) en islam ?", "fiqh",
     "Les aliments interdits en islam comprennent : 1) Le porc et tous ses sous-produits. 2) Le sang (sauf ce qui reste dans les veines après l'abattage halal). 3) La charogne (viande d'un animal mort sans abattage correct). 4) Les animaux abattus au nom d'autre qu'Allah. 5) L'alcool et tous les intoxicants. 6) Les animaux de proie avec crocs (lions, loups, etc.) et les oiseaux de proie. 7) Les ânes. 8) Tout animal non abattu selon les rites islamiques (en coupant la jugulaire, la carotide et la trachée en disant Bismillah). Le Coran dit : 'Il vous a seulement interdit la bête morte, le sang, la viande de porc, et ce sur quoi on a invoqué un autre qu'Allah.' (2:173)."),
    ("Is seafood halal in Islam?", "fiqh",
     "All seafood is halal according to the majority of scholars. The Prophet ﷺ said: 'Two types of dead meat and two types of blood are permitted for us: fish and locusts, liver and spleen.' (Ibn Majah). The Quran says: 'Permitted to you is game from the sea and its food, as provision for you and for travelers.' (5:96). The Hanafi school is more restrictive and limits seafood to fish only (not shrimp, crab, etc.), while Maliki, Shafi'i, and Hanbali scholars permit all sea creatures. When in doubt, follow your school of thought or the ruling of a trustworthy scholar."),
    ("Les fruits de mer sont-ils halal en islam ?", "fiqh",
     "Tous les fruits de mer sont halal selon la majorité des savants. Le Prophète ﷺ a dit : 'Deux types de viande morte et deux types de sang nous sont permis : le poisson et les criquets, le foie et la rate.' (Ibn Majah). Le Coran dit : 'Il vous est permis de chasser en mer et d'en manger.' (5:96). L'école hanafite est plus restrictive et limite les fruits de mer au seul poisson (pas les crevettes, crabes, etc.), tandis que les savants malikites, chaféites et hanbalites permettent toutes les créatures marines."),
    ("What does Islam say about alcohol and intoxicants?", "fiqh",
     "Alcohol and all intoxicants are strictly forbidden (haram) in Islam. Allah says: 'O you who believe, indeed, intoxicants, gambling, sacrificing on stone altars, and divining arrows are but defilement from the work of Shaytan, so avoid them that you may be successful.' (5:90). The Prophet ﷺ said: 'Every intoxicant is khamr, and every khamr is forbidden.' (Muslim). The prohibition covers not just drinking but producing, selling, transporting, and gifting alcohol. Even a small amount is forbidden — 'Whatever intoxicates in large amounts, a small amount of it is also forbidden.' (Tirmidhi). This includes all drugs, not just alcohol."),
    ("Que dit l'islam sur l'alcool et les substances intoxicantes ?", "fiqh",
     "L'alcool et toutes les substances intoxicantes sont strictement interdits (haram) en islam. Allah dit : 'Ô vous qui croyez ! L'alcool, le jeu, les idoles et les flèches divinatoires ne sont qu'une abomination, œuvre du Diable. Évitez-les afin que vous réussissiez.' (5:90). Le Prophète ﷺ a dit : 'Toute substance intoxicante est khamr, et tout khamr est interdit.' (Muslim). L'interdiction couvre non seulement la consommation mais aussi la production, la vente, le transport et le don d'alcool. Même une petite quantité est interdite — 'Ce qui enivre en grande quantité, une petite quantité en est aussi interdite.' (Tirmidhi)."),

    # ─── Prophets and Islamic history ──────────────────────────────────────────
    ("Who was Prophet Muhammad ﷺ?", "fiqh",
     "Prophet Muhammad ﷺ (peace be upon him) was born in Mecca around 570 CE in the tribe of Quraysh. He was known even before prophethood for his honesty (Al-Amin). He received the first revelation at age 40 in the Cave of Hira during Ramadan: 'Read! In the name of your Lord who created.' (96:1). He preached Islam for 23 years, migrating to Medina (Hijra) in 622 CE. He passed away in Medina in 632 CE at approximately 63 years old. He is the Seal of Prophets (Khatam al-Nabiyyin) — the last and final messenger. His life (seerah) and teachings (sunnah) are the second source of Islamic law after the Quran. Muslims send salawat (blessings) on him: 'Allahu yusalli alayhi wa sallam'."),
    ("Qui était le Prophète Muhammad ﷺ ?", "fiqh",
     "Le Prophète Muhammad ﷺ (paix soit sur lui) est né à La Mecque vers 570 apr. J.-C. dans la tribu Quraysh. Il était connu même avant la prophétie pour son honnêteté (Al-Amin). Il reçut la première révélation à 40 ans dans la Grotte de Hira pendant le Ramadan : 'Lis ! Au nom de ton Seigneur qui a créé.' (96:1). Il prêcha l'islam pendant 23 ans, migrant vers Médine (Hégire) en 622 apr. J.-C. Il décéda à Médine en 632 apr. J.-C. à environ 63 ans. Il est le Sceau des Prophètes (Khatam al-Nabiyyin) — le dernier et final messager."),
    ("Who was Prophet Ibrahim (Abraham) in Islam?", "fiqh",
     "Prophet Ibrahim (Abraham) عليه السلام is one of the most honored prophets in Islam — called 'Khalilullah' (the close friend of Allah). Allah says: 'And Allah took Ibrahim as a close friend.' (4:125). He was born in Iraq and called his people away from idol worship to the worship of the One God. He was thrown into fire by Nimrod but Allah made it cool and safe for him. (21:69). He built the Ka'bah in Mecca with his son Ismail: 'And when Ibrahim and Ismail were raising the foundations of the House...' (2:127). His willingness to sacrifice his son (Ismail in Islamic tradition) showed ultimate submission. This is commemorated annually in Eid al-Adha and the Hajj rituals."),
    ("Qui était le Prophète Ibrahim (Abraham) en islam ?", "fiqh",
     "Le Prophète Ibrahim (Abraham) عليه السلام est l'un des prophètes les plus honorés en islam — appelé 'Khalilullah' (l'ami proche d'Allah). Allah dit : 'Et Allah a pris Ibrahim pour ami intime.' (4:125). Il est né en Irak et a appelé son peuple à abandonner l'idolâtrie pour adorer le Dieu Unique. Il fut jeté dans le feu par Nimrod mais Allah le rendit frais et sûr pour lui. (21:69). Il construisit la Ka'bah à La Mecque avec son fils Ismail. Sa volonté de sacrifier son fils a montré la soumission ultime. Cela est commémoré chaque année lors de l'Aïd al-Adha et des rituels du Hajj."),
    ("Who was Prophet Musa (Moses) in Islam?", "fiqh",
     "Prophet Musa (Moses) عليه السلام is one of the greatest prophets mentioned most frequently in the Quran. He was born in Egypt when Pharaoh was killing newborn Israelite boys. Allah inspired his mother to place him in the river, and he was found and raised by Pharaoh's family. As an adult, he received prophethood at Mount Sinai: 'O Musa, indeed I am Allah, Lord of the worlds.' (28:30). He confronted Pharaoh: 'Let the Children of Israel go.' He performed many miracles including parting the Red Sea. He received the Torah (Tawrah). The Prophet Muhammad ﷺ said Musa عليه السلام was the one who greeted him most in the heavens during Isra and Mi'raj."),
    ("Qui était le Prophète Moussa (Moïse) en islam ?", "fiqh",
     "Le Prophète Moussa (Moïse) عليه السلام est l'un des plus grands prophètes mentionné le plus fréquemment dans le Coran. Il est né en Égypte lorsque Pharaon tuait les nouveau-nés israélites. Allah inspira sa mère à le mettre dans le fleuve, et il fut trouvé et élevé par la famille de Pharaon. Adulte, il reçut la prophétie au Mont Sinaï : 'Ô Moussa, Je suis Allah, le Seigneur des mondes.' (28:30). Il affronta Pharaon : 'Laisse partir les fils d'Israël.' Il accomplit de nombreux miracles dont la séparation de la mer Rouge. Il reçut la Torah (Tawrah)."),
    ("Who was Prophet Isa (Jesus) in Islam?", "fiqh",
     "Prophet Isa (Jesus) عليه السلام is one of the greatest prophets in Islam — born miraculously to the Virgin Maryam (Mary). Allah says: 'The similitude of Jesus before Allah is as that of Adam; He created him from dust, then said to him: Be! And he was.' (3:59). He was given the Injil (Gospel). He performed miracles by Allah's permission: healing the blind, the leper, and raising the dead. Islam rejects the doctrine of divinity of Jesus — he was a human prophet, not the Son of God. Allah says: 'The Messiah, son of Mary, was no more than a Messenger.' (5:75). He was raised to the heavens (not crucified) and will return before the Day of Judgment."),
    ("Qui était le Prophète Issa (Jésus) en islam ?", "fiqh",
     "Le Prophète Issa (Jésus) عليه السلام est l'un des plus grands prophètes en islam — né miraculeusement de la Vierge Maryam (Marie). Allah dit : 'La ressemblance de Jésus est auprès d'Allah comme celle d'Adam : Il l'a créé de terre, puis Il lui a dit : Sois ! et il fut.' (3:59). Il a reçu l'Injil (Évangile) et a accompli des miracles avec la permission d'Allah. L'islam rejette la doctrine de la divinité de Jésus — il était un prophète humain. Allah dit : 'Le Messie, fils de Marie, n'était qu'un Messager.' (5:75). Il fut élevé vers les cieux (non crucifié) et reviendra avant le Jour du Jugement."),

    # ─── Death, burial, and afterlife ──────────────────────────────────────────
    ("What are the Islamic burial rites?", "fiqh",
     "Islamic burial rites: 1) Ghusl — wash the deceased body (obligatory). 2) Kafan — wrap in white shroud (men: 3 cloths, women: 5 cloths). 3) Salat al-Janazah — funeral prayer (fard kifayah — communal obligation). 4) Burial — bury in the ground, on the right side facing the qibla, without a coffin if possible. The Prophet ﷺ said: 'Hasten the burial, for if he was righteous you are sending him to good, and if otherwise you are putting an evil off your necks.' (Bukhari/Muslim). Cremation is forbidden in Islam. The grave should be raised a hand-span above the ground. Crying at a funeral is permitted; wailing (lamenting loudly) is forbidden."),
    ("Quels sont les rites funéraires islamiques ?", "fiqh",
     "Les rites funéraires islamiques : 1) Ghusl — laver le corps du défunt (obligatoire). 2) Kafan — envelopper dans un linceul blanc (hommes : 3 pièces, femmes : 5 pièces). 3) Salat al-Janazah — prière funèbre (fard kifayah — obligation collective). 4) Inhumation — enterrer dans la terre, sur le côté droit face à la qibla, sans cercueil si possible. Le Prophète ﷺ a dit : 'Hâtez l'enterrement.' (Bukhari/Muslim). La crémation est interdite en islam. La tombe doit être surélevée d'un empan. Pleurer lors d'un enterrement est permis ; gémir bruyamment est interdit."),
    ("What happens after death in Islam (barzakh)?", "fiqh",
     "According to Islamic belief, after death the soul enters the barzakh — an intermediate realm between death and resurrection. In the grave, two angels (Munkar and Nakir) question the deceased: 'Who is your Lord? What is your religion? Who is your prophet?' The righteous answer correctly and their grave is expanded and filled with light. For others, the grave becomes constricted. The Prophet ﷺ said: 'The grave is the first stage of the Hereafter.' Then on the Day of Resurrection, all are resurrected, judgment occurs, and people cross the Bridge (Sirat) to either Paradise (Jannah) or Hellfire (Jahannam). Allah is ultimately Just and Merciful in His judgment."),
    ("Que se passe-t-il après la mort en islam (barzakh) ?", "fiqh",
     "Selon la croyance islamique, après la mort l'âme entre dans le barzakh — un royaume intermédiaire entre la mort et la résurrection. Dans la tombe, deux anges (Munkar et Nakir) interrogent le défunt : 'Qui est ton Seigneur ? Quelle est ta religion ? Qui est ton prophète ?' Les justes répondent correctement et leur tombe est agrandie et remplie de lumière. Le Prophète ﷺ a dit : 'La tombe est la première étape de l'Au-delà.' Puis au Jour de la Résurrection, tous ressuscitent, le jugement a lieu, et les gens traversent le Pont (Sirat) vers le Paradis (Jannah) ou le Feu (Jahannam)."),

    # ─── Quran study ────────────────────────────────────────────────────────────
    ("What are the virtues of reading the Quran?", "fiqh",
     "Reading the Quran is one of the most rewarding acts in Islam. The Prophet ﷺ said: 'Whoever reads a letter from the Book of Allah will receive a reward, and that reward will be multiplied by ten. I am not saying Alif Lam Mim is a letter; rather Alif is a letter, Lam is a letter and Mim is a letter.' (Tirmidhi). He also said: 'The best of you is he who learns the Quran and teaches it.' (Bukhari). The Quran will intercede for its companions on the Day of Judgment. Reading it in Arabic brings full reward even if you don't understand — then seeking understanding through tafsir adds more reward. Recite daily even if only a few verses."),
    ("Quelles sont les vertus de la lecture du Coran ?", "fiqh",
     "La lecture du Coran est l'un des actes les plus méritoires en islam. Le Prophète ﷺ a dit : 'Quiconque lit une lettre du Livre d'Allah reçoit une récompense, et cette récompense est multipliée par dix. Je ne dis pas qu'Alif Lam Mim est une lettre ; plutôt Alif est une lettre, Lam est une lettre et Mim est une lettre.' (Tirmidhi). Il a aussi dit : 'Le meilleur d'entre vous est celui qui apprend le Coran et l'enseigne.' (Bukhari). Le Coran intercédera pour ses compagnons le Jour du Jugement. Récitez quotidiennement même quelques versets."),
    ("What is Surah Al-Fatiha and why is it important?", "fiqh",
     "Surah Al-Fatiha (The Opening) is the first chapter of the Quran with 7 verses. It is called 'Umm al-Quran' (the Mother of the Quran) and 'Al-Sab' al-Mathani' (the Seven Oft-Repeated verses). The Prophet ﷺ said: 'The prayer of whoever does not recite Al-Fatiha is invalid.' (Bukhari). Its recitation is obligatory in every rakaat of prayer. It is a comprehensive prayer: praise of Allah, acknowledgment of His sovereignty, request for guidance to the straight path. Allah says in a hadith qudsi: 'I have divided the prayer between Myself and My servant into two halves — when the servant says Alhamdulillahi rabbil alameen, Allah says: My servant has praised Me.' (Muslim)."),
    ("Qu'est-ce que la Sourate Al-Fatiha et pourquoi est-elle importante ?", "fiqh",
     "La Sourate Al-Fatiha (L'Ouverture) est le premier chapitre du Coran avec 7 versets. Elle est appelée 'Umm al-Quran' (la Mère du Coran) et 'Al-Sab' al-Mathani' (les Sept Versets répétés). Le Prophète ﷺ a dit : 'La prière de celui qui ne récite pas Al-Fatiha est invalide.' (Bukhari). Sa récitation est obligatoire dans chaque rakaat de la prière. C'est une prière complète : louange d'Allah, reconnaissance de Sa souveraineté, demande de guidance vers le droit chemin. Allah dit dans un hadith qudsi : 'J'ai partagé la prière entre Moi et Mon serviteur en deux moitiés.' (Muslim)."),
    ("What is Ayat al-Kursi and its significance?", "fiqh",
     "Ayat al-Kursi (Quran 2:255) is described as the greatest verse of the Quran. The Prophet ﷺ said: 'Do you know which verse of Allah's Book is the greatest? He who reads it after every prayer — nothing prevents him from entering Paradise except death.' (Bukhari). Its meaning: 'Allah — there is no deity except Him, the Ever-Living, the Sustainer of existence. Neither drowsiness overtakes Him nor sleep. To Him belongs whatever is in the heavens and whatever is on the earth...' It contains eight attributes of Allah's greatness. Reading it before sleep provides protection, and after each prayer is the path to Paradise."),
    ("Qu'est-ce que l'Ayat al-Kursi et sa signification ?", "fiqh",
     "L'Ayat al-Kursi (Coran 2:255) est décrite comme le plus grand verset du Coran. Le Prophète ﷺ a dit : 'Savez-vous quel verset du Livre d'Allah est le plus grand ? Celui qui le lit après chaque prière — rien ne l'empêche d'entrer au Paradis sauf la mort.' (Bukhari). Sa signification : 'Allah — il n'y a pas de divinité sauf Lui, le Vivant, le Subsistant par Lui-même. Ni somnolence ni sommeil ne Le surprennent. À Lui appartient tout ce qui est dans les cieux et sur la terre...' Elle contient huit attributs de la grandeur d'Allah."),
    ("What is the importance of Surah Al-Kahf on Fridays?", "fiqh",
     "Reading Surah Al-Kahf on Fridays carries great reward. The Prophet ﷺ said: 'Whoever reads Surah Al-Kahf on Friday, a light will shine for him between two Fridays.' (Hakim, Bayhaqi). Another narration says: 'Whoever memorizes the first ten verses of Surah Al-Kahf will be protected from the Dajjal (Antichrist).' (Muslim). The surah contains four great stories: the People of the Cave, the Two Men and their Gardens, Musa and Khidr, and Dhul-Qarnayn. Its themes include trials of faith, materialism, knowledge, and power. Read it on Fridays — from sunset Thursday to sunset Friday — or at any time on Friday itself."),
    ("Quelle est l'importance de la Sourate Al-Kahf le vendredi ?", "fiqh",
     "La lecture de la Sourate Al-Kahf le vendredi porte une grande récompense. Le Prophète ﷺ a dit : 'Quiconque lit la Sourate Al-Kahf le vendredi, une lumière brillera pour lui entre deux vendredis.' (Hakim, Bayhaqi). Une autre narration dit : 'Quiconque mémorise les dix premiers versets de la Sourate Al-Kahf sera protégé du Dajjal.' (Muslim). La sourate contient quatre grandes histoires : les Gens de la Caverne, les Deux Hommes et leurs Jardins, Moussa et Khidr, et Dhul-Qarnayn. Lisez-la le vendredi — du coucher du soleil jeudi au coucher du soleil vendredi."),

    # ─── Ramadan ────────────────────────────────────────────────────────────────
    ("How to observe Ramadan properly?", "fiqh",
     "Ramadan is the month of fasting, Quran, and increased worship. Key practices: 1) Fasting from Fajr to Maghrib — abstaining from food, drink, and marital relations. 2) Suhoor (pre-dawn meal) — the Prophet ﷺ said: 'Have suhoor, for there is blessing in suhoor.' (Bukhari). 3) Breaking fast at Maghrib — ideally with dates and water, as the Prophet ﷺ did. 4) Increased Quran recitation — aim to complete one full reading in the month. 5) Tarawih prayer — 8 or 20 rakaat of night prayer after Isha. 6) Sadaqa (charity) — increase generosity. 7) Laylat al-Qadr — seek it in the last 10 nights, especially the odd nights. 8) I'tikaf — seclusion in the mosque in the last 10 days."),
    ("Comment bien observer le Ramadan ?", "fiqh",
     "Le Ramadan est le mois du jeûne, du Coran et de l'adoration accrue. Pratiques clés : 1) Jeûner du Fajr au Maghrib — s'abstenir de nourriture, boisson et relations conjugales. 2) Suhoor (repas avant l'aube) — le Prophète ﷺ a dit : 'Prenez le suhoor, car il y a une bénédiction dedans.' (Bukhari). 3) Rompre le jeûne au Maghrib — idéalement avec des dattes et de l'eau. 4) Récitation accrue du Coran. 5) Prière du Tarawih — 8 ou 20 rakaat de prière nocturne après l'Isha. 6) Sadaqa — augmenter la générosité. 7) Laylat al-Qadr — la chercher dans les 10 dernières nuits. 8) I'tikaf — retraite dans la mosquée les 10 derniers jours."),
    ("What is the tarawih prayer?", "fiqh",
     "Tarawih is a special night prayer performed during Ramadan, after the Isha prayer. It is a sunnah mu'akkadah (strongly emphasized voluntary prayer). The Prophet ﷺ prayed it and said: 'Whoever prays Ramadan with faith and seeking reward, his past sins will be forgiven.' (Bukhari). It consists of 8 or 20 rakaat (scholars differ, both are valid). It is prayed in sets of 2 rakaat, with a short rest between each set (hence 'tarawih' from 'raha' meaning rest). After every 4 rakaat, a longer rest is taken. During tarawih, the full Quran is typically recited over the course of the month. It can be prayed at home, but congregation in the mosque is more rewarding."),
    ("Qu'est-ce que la prière du tarawih ?", "fiqh",
     "Le tarawih est une prière nocturne spéciale effectuée pendant le Ramadan, après la prière de l'Isha. C'est une sunnah mu'akkadah. Le Prophète ﷺ a dit : 'Quiconque prie le Ramadan avec foi et cherchant la récompense, ses péchés passés lui seront pardonnés.' (Bukhari). Il se compose de 8 ou 20 rakaat (les savants divergent, les deux sont valides). Il est prié par groupes de 2 rakaat, avec un court repos entre chaque groupe (d'où 'tarawih' de 'raha' signifiant repos). Pendant le tarawih, le Coran entier est généralement récité au cours du mois."),
    ("What is Eid al-Fitr?", "fiqh",
     "Eid al-Fitr (Festival of Breaking the Fast) is celebrated on the 1st of Shawwal, the day after Ramadan ends. It is one of the two major Islamic celebrations. Key practices: 1) Perform ghusl and dress in best clothes. 2) Eat something sweet (dates) before going to the Eid prayer. 3) Pay zakat al-fitr before the Eid prayer. 4) Go to the Eid prayer (2 rakaat with extra takbirat — 7 in first rakaat, 5 in second). 5) Listen to the two khutbah after prayer. 6) Exchange greetings: 'Taqabbal Allahu minna wa minkum' (May Allah accept from us and from you). 7) Visit family. It is haram to fast on Eid day."),
    ("Qu'est-ce que l'Aïd al-Fitr ?", "fiqh",
     "L'Aïd al-Fitr (Fête de la Rupture du Jeûne) est célébré le 1er Chawwal, le jour après la fin du Ramadan. C'est l'une des deux grandes célébrations islamiques. Pratiques clés : 1) Faire le ghusl et mettre de beaux vêtements. 2) Manger quelque chose de sucré (dattes) avant la prière de l'Aïd. 3) Payer la zakat al-fitr avant la prière de l'Aïd. 4) Aller à la prière de l'Aïd (2 rakaat avec des takbirat supplémentaires). 5) Écouter les deux khutbah après la prière. 6) Échanger les salutations : 'Taqabbal Allahu minna wa minkum'. Il est interdit de jeûner le jour de l'Aïd."),
    ("What is Eid al-Adha?", "fiqh",
     "Eid al-Adha (Festival of Sacrifice) is the greater of the two Islamic Eids, celebrated on the 10th of Dhul-Hijja — the day of Hajj completion at Mount Arafat. It commemorates Prophet Ibrahim's عليه السلام willingness to sacrifice his son Ismail, and Allah's mercy in replacing him with a ram. Key practices: 1) Perform ghusl and best clothes. 2) Go to Eid prayer (do not eat before prayer, unlike Eid al-Fitr). 3) After prayer: perform udhiya (animal sacrifice) — a sheep, goat, cow, or camel. The sacrifice should be divided in thirds: one for yourself, one for family/neighbors, one for the poor. 4) This is the best of days: the Prophet ﷺ said the 10th of Dhul-Hijja is the greatest day of the year."),
    ("Qu'est-ce que l'Aïd al-Adha ?", "fiqh",
     "L'Aïd al-Adha (Fête du Sacrifice) est la plus grande des deux Aïd islamiques, célébrée le 10 Dhul-Hijja. Elle commémore la volonté du Prophète Ibrahim عليه السلام de sacrifier son fils Ismail, et la miséricorde d'Allah en le remplaçant par un bélier. Pratiques clés : 1) Ghusl et beaux vêtements. 2) Prière de l'Aïd (ne pas manger avant, contrairement à l'Aïd al-Fitr). 3) Après la prière : effectuer l'udhiya (sacrifice animal) — un mouton, une chèvre, une vache ou un chameau. Le sacrifice se divise en tiers : un pour soi, un pour la famille/voisins, un pour les pauvres."),

    # ─── Social duties ──────────────────────────────────────────────────────────
    ("What does Islam say about the rights of neighbors?", "fiqh",
     "Islam gives great importance to treating neighbors well. The Prophet ﷺ said: 'Jibril kept advising me to treat neighbors well until I thought he would make them heirs.' (Bukhari/Muslim). The neighbor's rights include: greeting them, visiting when sick, helping in need, not disturbing them with noise or smell, sharing food, attending their funerals, offering congratulations and condolences. The Prophet ﷺ said: 'He is not a believer who eats his fill while his neighbor is hungry.' (Bukhari — some scholars classify as weak, but the principle is confirmed). The neighbor who is also a Muslim and relative has three rights: neighbor's rights, Muslim's rights, and relative's rights."),
    ("Que dit l'islam sur les droits des voisins ?", "fiqh",
     "L'islam accorde une grande importance au bon traitement des voisins. Le Prophète ﷺ a dit : 'Jibril n'a cessé de me recommander le bon traitement des voisins au point que j'ai cru qu'il allait en faire des héritiers.' (Bukhari/Muslim). Les droits du voisin comprennent : le saluer, lui rendre visite quand il est malade, l'aider dans le besoin, ne pas le déranger avec du bruit ou des odeurs, partager la nourriture, assister à ses funérailles. Le voisin qui est aussi musulman et parent a trois droits : droits de voisin, droits de musulman et droits de parent."),
    ("What does Islam say about the importance of community (ummah)?", "fiqh",
     "The concept of ummah (community of believers) is central to Islam. Allah says: 'And hold firmly to the rope of Allah all together and do not become divided.' (3:103). The Prophet ﷺ described the Muslim community as one body: 'The believers in their mutual love, mercy, and compassion are like one body — when one limb suffers, the rest of the body responds with sleeplessness and fever.' (Bukhari/Muslim). Obligations to the Muslim community include: praying in congregation, paying zakat, giving charity, helping the oppressed, speaking truthfully, enjoining good and forbidding evil (amr bil ma'ruf wa nahy 'an al-munkar). Strengthening the ummah is a collective duty."),
    ("Que dit l'islam sur l'importance de la communauté (oumma) ?", "fiqh",
     "Le concept d'oumma (communauté des croyants) est central en islam. Allah dit : 'Et attachez-vous tous ensemble au câble d'Allah, et ne vous divisez pas.' (3:103). Le Prophète ﷺ a décrit la communauté musulmane comme un corps : 'Les croyants dans leur amour mutuel, leur miséricorde et leur compassion sont comme un seul corps — quand un membre souffre, le reste du corps répond par l'insomnie et la fièvre.' (Bukhari/Muslim). Les obligations envers la communauté incluent : prier en congrégation, payer la zakat, donner la charité, aider les opprimés, parler avec vérité."),
    ("What does Islam say about seeking medical treatment?", "fiqh",
     "Seeking medical treatment is generally recommended (mandub) and sometimes obligatory in Islam. The Prophet ﷺ said: 'Seek treatment, O servants of Allah, for Allah has not created a disease except that He has also created its cure.' (Abu Dawud, Tirmidhi). He also said: 'Make use of medical treatment, for Allah has not made a disease without appointing a remedy for it.' Islam does not encourage refusing treatment on the basis that it is 'Allah's will.' Preserving life (hifz al-nafs) is one of the five objectives (maqasid) of Islamic law. Medical necessity (darura) can permit otherwise forbidden things, such as using medicine containing alcohol if no alternative exists."),
    ("Que dit l'islam sur la recherche de traitements médicaux ?", "fiqh",
     "La recherche de traitements médicaux est généralement recommandée (mandub) et parfois obligatoire en islam. Le Prophète ﷺ a dit : 'Cherchez un traitement, ô serviteurs d'Allah, car Allah n'a pas créé de maladie sans en créer aussi le remède.' (Abu Dawud, Tirmidhi). L'islam n'encourage pas le refus de traitement sous prétexte que c'est 'la volonté d'Allah.' La préservation de la vie (hifz al-nafs) est l'un des cinq objectifs (maqasid) de la loi islamique. La nécessité médicale (darura) peut permettre des choses autrement interdites."),

    # ─── Spiritual diseases and cures ──────────────────────────────────────────
    ("How to deal with whispers (waswasa) and doubts in Islam?", "fiqh",
     "Waswasa (whispering doubts) is a test from Shaytan. The Companions reported to the Prophet ﷺ that they experienced waswasa so bad they would rather be reduced to coal than utter it. He ﷺ said: 'That is pure faith!' — meaning the feeling of revulsion at such thoughts proves one's faith. (Muslim). Practical remedies: 1) Seek refuge in Allah: 'A'udhu billahi min al-Shaytan al-rajim.' 2) Say 'Amana billah' — I believe in Allah. 3) Immediately stop focusing on the thought — do not engage or analyze it. 4) Engage in dhikr and busying yourself with worship. 5) Know that the mere thought is not a sin — only acting on it is."),
    ("Comment faire face aux murmures (waswasa) et aux doutes en islam ?", "fiqh",
     "Le waswasa (murmures de doutes) est une épreuve de Shaytan. Les Compagnons rapportèrent au Prophète ﷺ qu'ils éprouvaient un waswasa si grave qu'ils préféreraient être réduits en charbon plutôt que de le prononcer. Il ﷺ dit : 'C'est la foi pure !' — signifiant que le sentiment de répulsion face à ces pensées prouve sa foi. (Muslim). Remèdes pratiques : 1) Chercher refuge auprès d'Allah. 2) Dire 'Amana billah'. 3) Arrêter immédiatement de se concentrer sur la pensée. 4) Pratiquer le dhikr. 5) Savoir que la seule pensée n'est pas un péché — seulement agir dessus l'est."),
    ("What does Islam say about depression and mental health?", "fiqh",
     "Islam acknowledges emotional and mental suffering and provides guidance and comfort. The Prophet ﷺ himself experienced periods of grief and anxiety, including after the death of his wife Khadijah and uncle Abu Talib (the Year of Grief). Allah says: 'And We know that your breast is constrained by what they say, so glorify the praises of your Lord and be of those who prostrate.' (15:97-98). Practical Islamic remedies for depression: 1) Prayer and connection to Allah. 2) Dhikr — especially 'La ilaha illa Allah' and 'Subhanallah wa bihamdihi.' 3) Gratitude practice. 4) Sadaqa and helping others. 5) Seeking professional mental health support — this is permitted and encouraged. Mental illness is not a sign of weak faith."),
    ("Que dit l'islam sur la dépression et la santé mentale ?", "fiqh",
     "L'islam reconnaît la souffrance émotionnelle et mentale et fournit des conseils et du réconfort. Le Prophète ﷺ lui-même a vécu des périodes de chagrin et d'anxiété, notamment après la mort de sa femme Khadijah (l'Année du Chagrin). Allah dit : 'Nous savons que ta poitrine est oppressée par ce qu'ils disent, alors glorifie les louanges de ton Seigneur.' (15:97-98). Remèdes islamiques pratiques : 1) La prière et la connexion à Allah. 2) Le dhikr. 3) La pratique de la gratitude. 4) La sadaqa et l'aide aux autres. 5) Consulter un professionnel de la santé mentale — cela est permis et encouragé. La maladie mentale n'est pas un signe de foi faible."),

    # ─── Du'a and morning/evening adhkar ───────────────────────────────────────
    ("What are the morning adhkar (remembrances) in Islam?", "fiqh",
     "Morning adhkar (after Fajr prayer until the sun rises) are highly recommended. Key morning adhkar: 1) Ayat al-Kursi (2:255) — recite once. 2) Surah Al-Ikhlas, Al-Falaq, An-Nas — 3 times each. 3) 'Asbahna wa asbaha al-mulku lillah' — 'We have entered the morning and the entire dominion belongs to Allah.' 4) 'Allahumma bika asbahna wa bika amsayna' — 'O Allah, by You we enter the morning and by You we enter the evening.' 5) 'Radi-tu billahi rabban wa bil-Islam deenan wa bi-Muhammadin ﷺ nabiyyan' — 3 times. 6) Sayyid al-Istighfar (master du'a for forgiveness). 7) 'Subhanallah wa bihamdihi' — 100 times. Regular morning adhkar provides spiritual protection throughout the day."),
    ("Quels sont les adhkars du matin en islam ?", "fiqh",
     "Les adhkars du matin (après la prière du Fajr jusqu'au lever du soleil) sont fortement recommandés. Adhkars du matin clés : 1) L'Ayat al-Kursi (2:255) — une fois. 2) Les Sourates Al-Ikhlas, Al-Falaq, An-Nas — 3 fois chacune. 3) 'Asbahna wa asbaha al-mulku lillah' — 'Nous avons accueilli le matin et toute la royauté appartient à Allah.' 4) 'Allahumma bika asbahna wa bika amsayna' — 'Ô Allah, par Toi nous accueillons le matin et le soir.' 5) 'Radi-tu billahi rabban' — 3 fois. 6) Sayyid al-Istighfar. 7) 'Subhanallah wa bihamdihi' — 100 fois."),
    ("What are some important Islamic du'as (supplications)?", "fiqh",
     "Important Islamic du'as to memorize: 1) Before eating: 'Bismillah' — In the name of Allah. 2) After eating: 'Alhamdulillah alladhi at'amana wa saqana wa ja'alana muslimin' — Praise be to Allah who fed us and gave us drink and made us Muslims. 3) Before sleeping: 'Bismika Allahumma amutu wa ahya' — In Your name, O Allah, I die and I live. 4) Upon waking: 'Alhamdulillah alladhi ahyana ba'da ma amatana wa ilayhi al-nushur.' 5) Entering mosque: 'Allahumma iftah li abwaba rahmatik.' 6) Leaving mosque: 'Allahumma inni as'aluka min fadlika.' 7) During hardship: 'Inna lillahi wa inna ilayhi raji'un' — Indeed we belong to Allah and to Him we shall return. (2:156)."),
    ("Quelles sont quelques du'as islamiques importantes ?", "fiqh",
     "Du'as islamiques importantes à mémoriser : 1) Avant de manger : 'Bismillah'. 2) Après avoir mangé : 'Alhamdulillah alladhi at'amana wa saqana wa ja'alana muslimin'. 3) Avant de dormir : 'Bismika Allahumma amutu wa ahya'. 4) Au réveil : 'Alhamdulillah alladhi ahyana ba'da ma amatana'. 5) En entrant à la mosquée : 'Allahumma iftah li abwaba rahmatik'. 6) En partant de la mosquée : 'Allahumma inni as'aluka min fadlika'. 7) En cas d'épreuve : 'Inna lillahi wa inna ilayhi raji'un' — 'En vérité nous appartenons à Allah et en vérité nous retournerons à Lui.' (2:156)."),

    # ─── Islamic manners ────────────────────────────────────────────────────────
    ("What is the Islamic greeting and its meaning?", "fiqh",
     "'As-salamu alaykum wa rahmatullahi wa barakatuh' means 'Peace be upon you, and the mercy of Allah, and His blessings.' It is the greeting of Islam — both a prayer and an acknowledgment. The Prophet ﷺ said: 'You will not enter Paradise until you believe, and you will not believe until you love each other. Shall I tell you of something that if you do it you will love each other? Spread the salaam amongst yourselves.' (Muslim). Returning the greeting is obligatory (fard kifayah for groups, fard ayn individually). Adding to the greeting gains more reward: 10 for 'As-salamu alaykum', 20 for adding 'wa rahmatullah', 30 for the full greeting. Start with salaam even before speaking."),
    ("Quelle est la salutation islamique et sa signification ?", "fiqh",
     "'As-salamu alaykum wa rahmatullahi wa barakatuh' signifie 'Que la paix, la miséricorde d'Allah et Ses bénédictions soient sur vous.' C'est la salutation de l'islam — à la fois une prière et une reconnaissance. Le Prophète ﷺ a dit : 'Vous n'entrerez pas au Paradis jusqu'à ce que vous croyiez, et vous ne croirez pas jusqu'à ce que vous vous aimiez. Vous indiquerai-je quelque chose qui, si vous le faites, vous fera vous aimer ? Répandez le salam parmi vous.' (Muslim). Rendre la salutation est obligatoire. 10 récompenses pour 'As-salamu alaykum', 20 pour y ajouter 'wa rahmatullah', 30 pour la salutation complète."),
    ("What is the Islamic etiquette of eating?", "fiqh",
     "Islamic etiquette (adab) of eating: 1) Wash hands before and after eating. 2) Say 'Bismillah' before starting. 3) Eat with the right hand. 4) Eat from what is in front of you. 5) Do not blow on hot food or breathe into a vessel. 6) Do not eat lying down. 7) Eat together — 'Gather together for your food and mention the name of Allah.' (Abu Dawud). 8) Do not overeat: 'No human filled a vessel worse than his stomach. A few bites are sufficient for a person. If one must eat more, then one-third for food, one-third for drink, and one-third for air.' (Tirmidhi). 9) Say 'Alhamdulillah' after eating. 10) Do not criticize food."),
    ("Quelle est l'étiquette islamique à table ?", "fiqh",
     "L'étiquette islamique (adab) à table : 1) Se laver les mains avant et après manger. 2) Dire 'Bismillah' avant de commencer. 3) Manger de la main droite. 4) Manger de ce qui est devant soi. 5) Ne pas souffler sur la nourriture chaude. 6) Ne pas manger allongé. 7) Manger ensemble — 'Rassemblez-vous pour votre nourriture et mentionnez le nom d'Allah.' 8) Ne pas trop manger : 'Aucun être humain n'a rempli un récipient pire que son estomac. Quelques bouchées suffisent.' (Tirmidhi). 9) Dire 'Alhamdulillah' après manger. 10) Ne pas critiquer la nourriture."),

    # ─── Aqeedah (Islamic creed) ────────────────────────────────────────────────
    ("What are the 99 names of Allah (Asma al-Husna)?", "fiqh",
     "Allah has 99 beautiful names (Al-Asma al-Husna). The Prophet ﷺ said: 'Allah has 99 names — 100 minus one — and whoever memorizes them will enter Paradise.' (Bukhari). Key names and meanings: Allah (The God), Al-Rahman (The Most Merciful), Al-Raheem (The Especially Merciful), Al-Malik (The King), Al-Quddus (The Most Pure), Al-Salam (The Source of Peace), Al-Mu'min (The Granter of Security), Al-Wahhab (The Bestower), Al-Razzaq (The Provider), Al-Fattah (The Opener), Al-Alim (The All-Knowing), Al-Qadir (The Able), Al-Hayy (The Living), Al-Qayyum (The Self-Sustaining). Allah says: 'And to Allah belong the best names, so invoke Him by them.' (7:180). Memorize and reflect on these names to deepen your connection to Allah."),
    ("Que sont les 99 noms d'Allah (Asma al-Husna) ?", "fiqh",
     "Allah possède 99 beaux noms (Al-Asma al-Husna). Le Prophète ﷺ a dit : 'Allah a 99 noms — 100 moins un — et quiconque les mémorise entrera au Paradis.' (Bukhari). Noms clés et leurs significations : Allah (Le Dieu), Al-Rahman (Le Tout-Miséricordieux), Al-Raheem (Le Très-Miséricordieux), Al-Malik (Le Roi), Al-Quddus (Le Très-Saint), Al-Salam (La Source de Paix), Al-Razzaq (Le Pourvoyeur), Al-Alim (L'Omniscient), Al-Qadir (L'Omnipotent), Al-Hayy (Le Vivant), Al-Qayyum (Le Subsistant). Allah dit : 'À Allah appartiennent les plus beaux noms — invoquez-Le par eux.' (7:180)."),
    ("What does Islam say about the angels?", "fiqh",
     "Belief in angels is one of the six pillars of iman (faith). Angels are created from light and worship Allah ceaselessly. Allah says: 'They glorify His praises night and day, they never slacken.' (21:20). Key angels: Jibril (Gabriel) — the angel of revelation, who brought the Quran to the Prophet ﷺ. Mikail (Michael) — responsible for rain and provisions. Israfil — will blow the Trumpet on the Day of Judgment. Azrael (Malak al-Mawt) — angel of death. Munkar and Nakir — question the deceased in the grave. Kiraman Katibin — two angels recording every deed (right side: good, left side: bad). Angels have no free will — they can only obey Allah."),
    ("Que dit l'islam sur les anges ?", "fiqh",
     "Croire aux anges est l'un des six piliers de l'iman (foi). Les anges sont créés de lumière et adorent Allah sans cesse. Allah dit : 'Ils Le glorifient nuit et jour, sans jamais se relâcher.' (21:20). Anges clés : Jibril (Gabriel) — l'ange de la révélation. Mikail (Michel) — responsable de la pluie et des provisions. Israfil — soufflera dans la Trompette au Jour du Jugement. Azraël (Malak al-Mawt) — ange de la mort. Munkar et Nakir — interrogent le défunt dans la tombe. Kiraman Katibin — deux anges enregistrant chaque acte. Les anges n'ont pas de libre arbitre — ils ne peuvent qu'obéir à Allah."),
    ("What does Islam say about paradise (jannah)?", "fiqh",
     "Jannah (Paradise) is described in the Quran and Sunnah as an eternal abode of bliss beyond human imagination. Allah says: 'And no soul knows what has been hidden for it of comfort for eyes as reward for what it used to do.' (32:17). The Prophet ﷺ said: 'Allah said: I have prepared for my righteous servants what no eye has seen, no ear has heard, and no human heart can conceive.' (Bukhari). Jannah has multiple levels — the highest is Al-Firdaws. Its rivers flow with water, milk, honey and wine (not intoxicating). The greatest blessing: seeing Allah's face. Entry requires: belief, righteous deeds, repentance, and Allah's mercy. Strive for it by fulfilling obligations and doing extra worship."),
    ("Que dit l'islam sur le paradis (jannah) ?", "fiqh",
     "La Jannah (Paradis) est décrite dans le Coran et la Sunna comme une demeure éternelle de bonheur au-delà de l'imagination humaine. Allah dit : 'Aucune âme ne sait ce qui lui est caché comme délices pour les yeux, en récompense de ce qu'elle faisait.' (32:17). Le Prophète ﷺ a dit : 'Allah dit : J'ai préparé pour Mes serviteurs vertueux ce qu'aucun œil n'a vu, aucune oreille n'a entendu, et aucun cœur humain ne peut concevoir.' (Bukhari). La Jannah a de multiples niveaux — le plus élevé est Al-Firdaws. La plus grande bénédiction : voir le visage d'Allah."),
    ("What does Islam say about hellfire (jahannam)?", "fiqh",
     "Jahannam (Hellfire) is the place of punishment in Islamic belief — a warning and deterrent for believers. Allah says: 'Fear the fire whose fuel is people and stones, prepared for the disbelievers.' (2:24). It has seven gates and various levels of punishment based on the severity of sins. However, most Islamic scholars teach that Muslims who die with iman (faith) — even if they sinned greatly — will eventually leave hellfire through Allah's mercy and the intercession of the Prophet ﷺ. Only those who die in kufr (disbelief/rejection of Allah) remain forever. This belief in hellfire is meant to motivate repentance and righteous deeds, not despair. Allah is Al-Rahman, Al-Raheem (the Most Merciful)."),
    ("Que dit l'islam sur l'enfer (jahannam) ?", "fiqh",
     "La Jahannam (l'Enfer) est le lieu de châtiment dans la croyance islamique — un avertissement et un frein pour les croyants. Allah dit : 'Craignez le feu dont le combustible est les hommes et les pierres, préparé pour les mécréants.' (2:24). Il a sept portes et divers niveaux de châtiment. Cependant, la plupart des savants islamiques enseignent que les musulmans qui meurent avec l'iman — même s'ils ont beaucoup péché — finiront par quitter l'enfer par la miséricorde d'Allah. Seuls ceux qui meurent dans le kufr y restent éternellement. Cette croyance en l'enfer vise à motiver le repentir et les bonnes actions, non le désespoir."),

    # ─── Medical wudu exceptions (fiqh edge cases) ─────────────────────────────
    # Case: colostomy bag / continuous involuntary discharge (ma'dhur)
    ("colostomy bag wudu prayer continuous discharge ma'dhur",  "fiqh",
     "A person with a colostomy bag falls under the Islamic ruling of al-ma'dhur (the excused person) "
     "— someone who has a continuous involuntary discharge and cannot maintain purity for the full "
     "duration between two prayer times. The ruling, agreed upon by the four Sunni schools, is: "
     "1) Perform wudu at the beginning of each prayer time. "
     "2) Pray with that wudu even if the discharge occurs during prayer. "
     "3) The wudu remains valid for that prayer time — it is only invalidated when the prayer time ends. "
     "The colostomy bag itself is treated as a container; change or seal it before wudu if possible. "
     "Allah says: 'Allah does not burden a soul beyond that it can bear.' (2:286). "
     "This ruling applies equally to those with urinary catheters, chronic bladder leakage, or any "
     "other continuous involuntary discharge. Consult a qualified scholar for your specific situation."),

    ("père colostomie sac wudu prière écoulement continu ma'dhur",  "fiqh",
     "Une personne avec un sac de colostomie relève de la règle islamique de al-ma'dhur (la personne excusée) "
     "— quelqu'un qui a un écoulement involontaire continu et ne peut pas maintenir la pureté entre deux temps de prière. "
     "La règle, acceptée par les quatre écoles sunnites, est : "
     "1) Faire le wudu au début de chaque temps de prière. "
     "2) Prier avec ce wudu même si l'écoulement se produit pendant la prière. "
     "3) Le wudu reste valide pour ce temps de prière — il n'est invalidé que lorsque le temps de prière se termine. "
     "Le sac de colostomie est traité comme un contenant ; changez-le ou scellez-le avant le wudu si possible. "
     "Allah dit : 'Allah n'impose à aucune âme une charge supérieure à sa capacité.' (2:286). "
     "Cette règle s'applique également aux porteurs de cathéters urinaires ou à tout écoulement involontaire continu."),

    # Case: contact lenses and wudu (the eye is not a washed area)
    ("contact lenses wudu do I need to remove them eye",  "fiqh",
     "You do not need to remove contact lenses before performing wudu. "
     "The reason: the eye itself is not one of the four obligatory (fard) areas washed during wudu "
     "(face, forearms, head, feet). Washing the face in wudu means the outer surface of the face — "
     "the eyeball and under the eyelid are not required to be reached by water. "
     "All four major Sunni schools (Hanafi, Maliki, Shafi'i, Hanbali) agree that the eye is not "
     "washed during wudu. Contact lenses sitting on the eyeball are therefore not an obstacle to "
     "valid wudu, and you do not need to remove them. Your wudu and prayer are both valid. "
     "Source: consensus of classical fiqh scholars on the limits of obligatory wudu areas."),

    ("lentilles de contact wudu dois-je les enlever",  "fiqh",
     "Vous n'avez pas besoin d'enlever vos lentilles de contact avant de faire le wudu. "
     "L'œil lui-même n'est pas l'une des quatre zones obligatoires (fard) lavées pendant le wudu "
     "(visage, avant-bras, tête, pieds). Laver le visage pendant le wudu signifie la surface extérieure du visage — "
     "le globe oculaire et sous la paupière n'ont pas besoin d'être atteints par l'eau. "
     "Les quatre grandes écoles sunnites (Hanafi, Maliki, Shafi'i, Hanbali) s'accordent à dire que "
     "l'œil n'est pas lavé pendant le wudu. Les lentilles de contact posées sur l'œil ne constituent "
     "donc pas un obstacle à un wudu valide. Votre wudu et votre prière sont tous deux valides."),

    # Case: IV cannula / medical tape (jabira ruling)
    ("IV drip cannula medical tape forearm wudu jabira bandage",  "fiqh",
     "Medical tape holding an IV cannula is treated under the Islamic ruling of mas-h 'ala al-jabira "
     "(wiping over a splint or bandage). The ruling: "
     "1) You do not need to remove the tape or the cannula for wudu. "
     "2) Wipe (mas-h) over the taped area with a wet hand — passing the wet hand over the dressing once is sufficient. "
     "3) The presence of a tube going into the vein does not change this ruling — the tape/dressing "
     "is still treated as a jabira (medical covering over an injury site). "
     "4) Some scholars say it is recommended to perform tayammum (dry ablution) in addition to wiping, "
     "as a precaution, if removing the tape would cause harm. "
     "The key principle: 'Necessity makes forbidden things permissible' (al-darura tubih al-mahzurat). "
     "Allah says: 'He has chosen you and has not placed upon you in the religion any difficulty.' (22:78)."),

    ("perfusion intraveineuse cathéter ruban adhésif wudu jabira pansement",  "fiqh",
     "Le ruban médical maintenant une canule intraveineuse est traité selon la règle islamique du "
     "mas-h 'ala al-jabira (essuyage sur une attelle ou un pansement). La règle : "
     "1) Vous n'avez pas besoin d'enlever le ruban ou la canule pour le wudu. "
     "2) Essuyez (mas-h) la zone avec une main mouillée — passer la main mouillée sur le pansement une fois suffit. "
     "3) La présence d'un tube allant dans la veine ne change pas cette règle — le ruban/pansement "
     "est toujours traité comme une jabira (couverture médicale sur un site de blessure). "
     "4) Certains savants recommandent également de faire le tayammum par précaution. "
     "Allah dit : 'Il vous a choisis et ne vous a imposé aucune gêne dans la religion.' (22:78)."),

    # Case: waterproof dressing vs scab — two different rulings
    ("waterproof medical dressing arm wudu scab heel difference jabira",  "fiqh",
     "There is indeed a fiqh difference between these two cases: "
     "1) WATERPROOF MEDICAL DRESSING (doctor said do not remove): This is a jabira (medical covering). "
     "You must wipe (mas-h) over it with a wet hand — you cannot wash beneath it. "
     "The wipe over the jabira replaces washing that area. This is obligatory (fard), not optional. "
     "If you skip the wipe, that part of wudu is incomplete. "
     "2) LIGHTLY SCABBED HEEL CUT: If the scab is stable and water can reach the surrounding skin "
     "without dislodging the scab, wash the area normally and allow water to reach the skin around it. "
     "Do not scrub to remove the scab. If washing would harm the scab or the skin, wipe gently over it. "
     "Key principle: 'Islam is the religion of ease — Allah intends for you ease and does not intend "
     "hardship.' (2:185). Consult a scholar if unsure about your specific dressing type."),

    ("pansement imperméable bras wudu croûte talon différence jabira",  "fiqh",
     "Il y a une différence fiqh entre ces deux cas : "
     "1) PANSEMENT IMPERMÉABLE (médecin dit de ne pas enlever) : C'est une jabira (couverture médicale). "
     "Vous devez essuyer (mas-h) dessus avec une main mouillée — vous ne pouvez pas laver dessous. "
     "L'essuyage sur la jabira remplace le lavage de cette zone. C'est obligatoire (fard). "
     "Si vous sautez l'essuyage, cette partie du wudu est incomplète. "
     "2) CROÛTE LÉGÈRE AU TALON : Si la croûte est stable et que l'eau peut atteindre la peau environnante "
     "sans décoller la croûte, lavez la zone normalement. Ne frottez pas pour enlever la croûte. "
     "Si le lavage nuirait à la croûte ou à la peau, essuyez doucement dessus. "
     "Principe clé : 'Allah veut pour vous la facilité, non la difficulté.' (2:185)."),

    # Case: blood from finger prick (glucometer) and wudu
    ("blood glucose finger prick diabetic wudu break prayer",  "fiqh",
     "Whether a small drop of blood from a finger prick (e.g., for blood glucose testing) breaks wudu "
     "is a point of scholarly difference (ikhtilaf) between the Sunni schools: "
     "HANAFI school: Any blood that flows or spreads beyond the wound site (even a small drop) "
     "DOES break wudu. Under this view, you would need to wash your finger before praying. "
     "SHAFI'I, MALIKI, and HANBALI schools: Blood leaving the body does NOT break wudu, regardless "
     "of how much. Under these views, the finger prick does not require washing before prayer — "
     "your wudu completed after the prick remains valid. "
     "Practical recommendation: If you follow the Hanafi school, wipe/wash the finger before prayer. "
     "If you follow another school, no action is needed. "
     "The small amount of blood involved here is well within what any school would classify as minimal. "
     "In all schools, the prayer itself is valid either way — this is a minor (khilaf) not a major ruling."),

    ("glycémie piqûre doigt diabétique wudu rompt prière sang",  "fiqh",
     "La question de savoir si une petite goutte de sang d'une piqûre au doigt (pour le contrôle de la glycémie) "
     "rompt le wudu est un point de divergence entre les écoles sunnites : "
     "École HANAFI : Tout sang qui coule ou se répand au-delà du site de la blessure ROMPT le wudu. "
     "Selon cette position, vous devriez laver le doigt avant de prier. "
     "Écoles SHAFI'I, MALIKI et HANBALITE : Le sang quittant le corps ne rompt PAS le wudu. "
     "Selon ces positions, la piqûre ne nécessite pas de lavage avant la prière. "
     "Recommandation pratique : Si vous suivez l'école hanafite, essuyez/lavez le doigt avant la prière. "
     "Sinon, aucune action n'est nécessaire. Dans tous les cas, la prière est valide."),

    # ─── Marriage & family law ──────────────────────────────────────────────────
    ("What are the conditions for a valid Islamic marriage (nikah)?", "fiqh",
     "A valid Islamic marriage (nikah) requires: 1) Offer and acceptance (ijab and qabul) — the groom or his representative proposes and the bride or her guardian accepts in the same sitting. 2) Wali (guardian) — the bride must have a male guardian (father, brother, uncle) who represents her; without a wali the marriage is invalid according to the majority of scholars. 3) Two witnesses — at least two adult Muslim men must be present. 4) Mahr (dowry) — a gift from the groom to the bride; it is her exclusive right and is obligatory even if not stated. 5) Absence of prohibition — neither party may be in ihram, they may not be of forbidden degrees of relationship (mahram). The marriage should be announced publicly (walimah encouraged). The Prophet ﷺ said: 'There is no nikah except with a wali.' (Abu Dawud, Tirmidhi)."),

    ("Quelles sont les conditions d'un mariage islamique valide ?", "fiqh",
     "Un mariage islamique (nikah) valide nécessite : 1) Offre et acceptation (ijab et qabul) — le marié ou son représentant propose et la mariée ou son tuteur accepte. 2) Wali (tuteur) — la mariée doit avoir un tuteur masculin qui la représente ; sans wali le mariage est invalide selon la majorité des savants. 3) Deux témoins — au moins deux hommes musulmans adultes doivent être présents. 4) Mahr (dot) — un cadeau du marié à la mariée ; c'est son droit exclusif et il est obligatoire. 5) Absence de prohibition — aucune des parties ne doit être en ihram, ils ne doivent pas être de degrés de parenté interdits. Le Prophète ﷺ a dit : 'Il n'y a pas de nikah sans tuteur.' (Abu Dawud, Tirmidhi)."),

    ("What is mahr (dowry) in Islam?", "fiqh",
     "Mahr is the mandatory gift given by the groom to the bride at the time of marriage. It is her exclusive right — she alone decides how to use it. Key rulings: 1) Mahr is obligatory — the marriage is valid without stating it, but it must be paid. 2) There is no minimum or maximum amount in Islam — it can be as little as a ring or Quran teaching. The Prophet ﷺ said: 'Give her a mahr, even if it is an iron ring.' 3) The mahr belongs entirely to the wife — her family has no right to it. 4) If not paid before consummation, it becomes a debt the husband owes. 5) A wife may waive part or all of her mahr voluntarily (4:4). The mahr symbolizes the husband's commitment and the wife's dignity."),

    ("What does Islam say about divorce (talaq)?", "fiqh",
     "Divorce (talaq) in Islam is permitted but discouraged. The Prophet ﷺ said: 'The most hated of permitted things to Allah is divorce.' Key rulings: 1) Talaq must be pronounced by the husband clearly (once is sufficient). 2) It should be pronounced during the wife's state of purity (tuhr), not during menstruation — this is the Sunnah method. 3) After one talaq, there is a waiting period (iddah) of three menstrual cycles during which reconciliation is possible without a new nikah. 4) After two talaqs (revocable), the husband may take the wife back. After a third talaq, the marriage ends permanently — they may only remarry after she marries another man, he divorces her, and she completes iddah (2:229-230). 5) Khul' is divorce initiated by the wife in exchange for returning the mahr. Reconciliation and counseling are strongly encouraged."),

    ("What is the Islamic ruling on polygamy?", "fiqh",
     "Islam permits a man to marry up to four wives under strict conditions (4:3): 'Marry women of your choice, two, three, or four. But if you fear that you shall not be able to deal justly, then only one.' The conditions are: 1) Absolute justice in financial support, housing, time, and treatment between all wives — this is obligatory. 2) The man must have the financial means to support multiple households. 3) Most scholars say the man does not need the first wife's permission, though informing her is respectful and recommended. 4) The verse itself acknowledges that perfect emotional equality is impossible (4:129), suggesting monogamy is the ideal for most people. Many Muslim-majority countries regulate or restrict polygamy by law."),

    ("What does Islam say about raising children?", "fiqh",
     "Islam places great emphasis on raising righteous children. Key responsibilities: 1) Choose a righteous spouse — the Prophet ﷺ advised marrying someone of good character. 2) Give a good name — the Prophet ﷺ said the first right of a child is a good name. 3) Aqiqah — slaughtering one or two sheep on the 7th day after birth. 4) Circumcision for boys (sunnah mu'akkadah in most schools). 5) Teach them to pray from age 7, and require prayer at age 10. 6) Teach the Quran, Islamic values, and good manners. 7) Provide halal provision, education, and emotional support. 8) Be just and equal between children in gifts and treatment. The Prophet ﷺ said: 'Every one of you is a guardian, and every guardian is responsible for his charges.'"),

    # ─── Islamic finance ────────────────────────────────────────────────────────
    ("What is riba (interest) and why is it forbidden in Islam?", "fiqh",
     "Riba literally means 'increase' and refers to interest or usury — any guaranteed excess return on a loan or exchange of like commodities of unequal amounts. Allah says: 'Allah has permitted trade and forbidden riba.' (2:275). Riba is one of the most severely condemned sins in Islam — Allah declares war on those who practice it (2:279). Why forbidden: 1) It exploits the needy and creates wealth without productive work. 2) It concentrates wealth in the hands of the rich. 3) It leads to economic injustice. 4) It corrupts social relations. Islamic alternatives: murabaha (cost-plus sale), ijara (leasing), musharaka (profit-sharing partnership), sukuk (Islamic bonds). Conventional bank interest — whether on savings, loans, mortgages, or credit cards — falls under riba according to the majority of scholars."),

    ("Is it permissible to have a conventional bank account in Islam?", "fiqh",
     "Having a conventional bank account (current/checking account) for safekeeping and transactions is generally permitted by scholars, even if the bank operates with interest, as long as you: 1) Do not receive or pay interest yourself. 2) Use the account only for deposits and withdrawals. If the bank pays interest automatically on your balance, you must not use that interest for personal benefit — donate it to charity without seeking reward (as a way to rid yourself of haram earnings). Using a mortgage or personal loan with interest is forbidden according to the majority. Islamic banking alternatives (murabaha mortgages, profit-sharing accounts) should be sought when available."),

    ("What does Islam say about halal and haram food?", "fiqh",
     "Halal (permitted) foods include: all vegetables and fruits, seafood (according to most schools), livestock that has been slaughtered in Allah's name with a swift cut to the throat (zabiha). Haram (forbidden) foods include: pork and all its derivatives (gelatin, lard, etc.), blood, animals not slaughtered properly, animals that died naturally, birds and animals with fangs/claws that are predators. Alcohol and all intoxicants are strictly forbidden. Fish and seafood are generally halal without requiring zabiha (5:96). When in doubt: 'Leave what makes you doubt for what does not make you doubt.' (Tirmidhi). E-numbers from pork or alcohol sources (like E120, E441) are haram."),

    ("Is music halal or haram in Islam?", "fiqh",
     "Scholars differ on music, but the majority position is: 1) Instruments (especially those associated with entertainment culture — guitar, drums) are forbidden or disliked. 2) Singing without instruments is permitted if the content is not immoral. 3) The duff (frame drum) is specifically permitted, especially at weddings and celebrations. 4) Listening to music that promotes immorality, lust, alcohol, or lyrics against Islamic values is unanimously forbidden. A minority of contemporary scholars permit instrumental music if it does not lead to sin. The Prophet ﷺ said: 'There will be people in my Ummah who will consider fornication, silk, alcohol, and musical instruments as lawful.' (Bukhari). The safe position is to avoid music that distracts from remembrance of Allah."),

    # ─── Islamic creed (Aqeedah) ────────────────────────────────────────────────
    ("Who is Allah in Islam?", "fiqh",
     "Allah is the Arabic name for God — the one, unique, eternal Creator of all existence. In Islam: 1) Tawhid (monotheism) is the foundation — there is no god worthy of worship except Allah alone, without partners, children, or equals. 2) Allah has 99 Beautiful Names (Asma al-Husna) describing His attributes: Al-Rahman (Most Merciful), Al-Raheem (Most Compassionate), Al-Malik (King), Al-Quddus (Most Holy), Al-Salam (Source of Peace), etc. 3) Allah is not like His creation — 'There is nothing like Him.' (42:11). 4) Allah does not have a body, gender in the human sense, or physical form. 5) He is All-Knowing, All-Powerful, All-Seeing, Ever-Living. The Quran's Chapter of Sincerity (112) summarizes: 'Say: He is Allah, One. Allah is the Eternal Refuge. He neither begets nor is born. And there is none like Him.'"),

    ("What is shirk (associating partners with Allah)?", "fiqh",
     "Shirk means associating partners with Allah in His divinity, attributes, or worship — it is the greatest sin in Islam. Allah says: 'Indeed, Allah does not forgive association with Him, but He forgives what is less than that.' (4:48). Types of shirk: 1) Major shirk (al-shirk al-akbar) — worshipping idols, graves, or other beings; calling on the dead for help as if they had independent power. This takes a person outside Islam. 2) Minor shirk (al-shirk al-asghar) — showing off in worship (riya'), swearing by other than Allah, saying 'if Allah and so-and-so will.' Minor shirk does not take one outside Islam but is severely warned against. 3) Hidden shirk (al-shirk al-khafi) — subtle reliance on other than Allah in the heart. The antidote is sincere tawhid, constant du'a: 'O Allah, I seek refuge with You from associating anything with You knowingly, and I ask Your forgiveness for what I do not know.'"),

    ("What is the Islamic belief about the Prophet Muhammad (ﷺ)?", "fiqh",
     "Muslims believe Muhammad ﷺ (born 570 CE, died 632 CE) is the final and seal of all prophets and messengers. Key beliefs: 1) He received the Quran as divine revelation over 23 years through Angel Jibreel. 2) He is a human being — not divine, not to be worshipped. 3) He is the best of all humans and the most beloved to Allah. 4) Obeying him is obeying Allah: 'He who obeys the Messenger has obeyed Allah.' (4:80). 5) His life (Seerah), sayings, and actions (Sunnah/Hadith) are the second source of Islamic law after the Quran. 6) He is to be loved more than oneself, family, and all of creation. 7) Insulting him is a major sin. The Shahada 'Muhammad is the Messenger of Allah' is the second testimony of faith, inseparable from belief in Allah."),

    ("What does Islam say about the Day of Judgment?", "fiqh",
     "The Day of Judgment (Yawm al-Qiyamah) is one of the six pillars of faith in Islam. Key events: 1) The Trumpet will be blown twice — all creation dies, then all are resurrected. 2) All humans from Adam to the last person will be gathered on a vast plain. 3) Everyone will receive their Book of Deeds in their right hand (believers) or left/behind (disbelievers). 4) The Scale (Mizan) will weigh deeds — even an atom's weight of good or evil will be shown (99:7-8). 5) The Bridge (Sirat) must be crossed over Hellfire — some cross like lightning, others struggle, some fall. 6) The Prophet ﷺ will intercede for his Ummah (shafa'a). 7) The final destination is Paradise (Jannah) or Hellfire (Jahannam). Signs before the Day: the Mahdi, Jesus' return, Dajjal, rising of the sun from the West, etc."),

    ("What is the Islamic belief about Jesus (Isa)?", "fiqh",
     "In Islam, Jesus (Isa ibn Maryam — Jesus son of Mary) is one of the greatest messengers of Allah. Islamic beliefs about Jesus: 1) He was born miraculously to the Virgin Mary (Maryam) without a father — a miracle of Allah. 2) He is not the son of God — Allah says: 'It is not befitting for Allah to take a son.' (19:35). 3) He performed miracles by Allah's permission: healing the blind, raising the dead, speaking as an infant. 4) He was not crucified — Allah raised him to the heavens: 'They did not kill him, nor did they crucify him, but it was made to appear so to them.' (4:157). 5) He will return before the Day of Judgment to break the cross, kill the Dajjal, and establish justice. 6) He called people to worship Allah alone and foretold the coming of Prophet Muhammad ﷺ."),

    ("What does Islam say about free will and destiny (qadar)?", "fiqh",
     "The Islamic position on qadar (divine decree) is a middle path: 1) Allah has perfect foreknowledge of everything that will happen — it is written in Al-Lawh al-Mahfuz (the Preserved Tablet). 2) Humans have real free will — they choose their actions and are fully responsible for them. 3) Allah's knowledge does not compel human choice — He knows what you will choose freely. This is like knowing what someone will do without forcing them. 4) Both belief levels are required: believing Allah decreed all things AND that humans are responsible agents. 5) In hardship, accept qadar with patience and trust in Allah. In action, take all necessary means (tawakkul = trust + effort). The Prophet ﷺ said: 'Tie your camel, then put your trust in Allah.' 6) Do not use qadar as an excuse for sin — every person is accountable for their own choices (35:18)."),

    # ─── Quran & knowledge ──────────────────────────────────────────────────────
    ("How should a Muslim recite the Quran (tajweed)?", "fiqh",
     "Tajweed means reciting the Quran with proper pronunciation, articulation, and rhythm as it was revealed. Key rules: 1) Makharij (articulation points) — each letter must be pronounced from its correct point in the mouth/throat. 2) Sifat (characteristics) — heavy and light letters, elongation (madd), stopping and pausing rules. 3) Ghunna — nasalization on nun and mim when doubled or followed by certain letters. 4) Idgham — merging of certain letters. 5) Reciting with tarteel (measured, unhurried rhythm) is commanded: 'Recite the Quran with measured recitation.' (73:4). The Prophet ﷺ said: 'The best of you are those who learn the Quran and teach it.' (Bukhari). Tajweed is a communal obligation (fard kifayah) — enough Muslims must preserve it. Beginners should learn from a qualified teacher."),

    ("What is the virtue of reading the Quran?", "fiqh",
     "Reading the Quran is one of the greatest acts of worship. Key virtues: 1) Every letter earns ten rewards: 'I do not say Alif Lam Mim is one letter, but Alif is a letter, Lam is a letter, and Mim is a letter.' (Tirmidhi). 2) The Quran will intercede for its reciter on the Day of Judgment (Muslim). 3) 'The best of you are those who learn the Quran and teach it.' (Bukhari). 4) Houses where Quran is recited shine like stars to the inhabitants of the heavens (Muslim). 5) Reciting Al-Fatiha, Ayat al-Kursi (2:255), and the last two verses of Al-Baqarah have specific virtues. 6) Reading with reflection (tadabbur) is more important than speed. 7) One should be in a state of purity (wudu) before touching the Quran (56:79). Non-Muslims may handle a translation without controversy."),

    ("Can women recite Quran during menstruation?", "fiqh",
     "Scholars differ on this, but the majority position is: 1) A menstruating woman may NOT touch the Arabic Quran directly (the majority require wudu for touching the mushaf). 2) She MAY recite Quran from memory without touching it — many scholars permit this. The prohibition is on touching the physical text, not on recitation. 3) She may use apps, read on screens (many scholars permit this as it is not touching the physical mushaf). 4) She should engage in dhikr, du'a, and reading Quran translation/tafsir freely. The original prohibition hadith refers to the physical mushaf. The Hanbali and Shafi'i schools are most restrictive; some contemporary scholars are more lenient. The safe position: recite without touching the Arabic text."),

    # ─── Islamic history & prophets ─────────────────────────────────────────────
    ("What is the significance of the Hijra (migration to Medina)?", "fiqh",
     "The Hijra (migration of the Prophet ﷺ from Mecca to Medina in 622 CE) is one of the most significant events in Islamic history. Its significance: 1) It marks the beginning of the Islamic calendar — year 1 AH. 2) It was the turning point from a persecuted minority to an organized community. 3) The Prophet ﷺ established the first Islamic state in Medina, the Constitution of Medina (Sahifat al-Madinah), and the first mosque (Masjid al-Quba). 4) Brotherhood (mu'akhat) was established between the Muhajirun (migrants) and Ansar (helpers of Medina). 5) Allah says: 'Those who believed, migrated, and strove in Allah's path — they are the ones who hope for Allah's mercy.' (2:218). The Hijra teaches that sacrifice for faith leads to establishment and success."),

    ("Who were the four rightly guided caliphs (Khulafa al-Rashidun)?", "fiqh",
     "The four rightly guided caliphs who led the Muslim community after the Prophet ﷺ: 1) Abu Bakr al-Siddiq (632-634 CE) — closest companion, father-in-law of the Prophet, compiled the Quran, suppressed the apostasy wars (ridda). 2) Umar ibn al-Khattab (634-644 CE) — expanded the Islamic state greatly, established many institutions, known for justice; Jerusalem was conquered without bloodshed. 3) Uthman ibn Affan (644-656 CE) — standardized the Quran into one written copy (mushaf Uthmani), expanded the empire. 4) Ali ibn Abi Talib (656-661 CE) — cousin and son-in-law of the Prophet, known for scholarship and justice. The Prophet ﷺ said: 'Hold on to my Sunnah and the Sunnah of the rightly guided caliphs after me.' (Abu Dawud)."),

    # ─── Social ethics ──────────────────────────────────────────────────────────
    ("What does Islam say about backbiting (gheeba)?", "fiqh",
     "Backbiting (gheeba) means mentioning something about your brother/sister that they would dislike, even if true. The Prophet ﷺ defined it: 'Do you know what gheeba is? It is mentioning your brother in a way he would dislike.' (Muslim). Allah compares it to eating the flesh of your dead brother (49:12) — one of the most graphic prohibitions in the Quran. Gheeba is haram (forbidden) unless for specific purposes: reporting wrongdoing to authorities, seeking a fatwa, warning others about a dishonest person. Slander (buhtan) — saying something FALSE about someone — is even worse. Expiation for gheeba: sincerely repent to Allah, make du'a for the person you backbit, and if possible seek their forgiveness. Guard your tongue constantly."),

    ("What does Islam say about jealousy (hasad)?", "fiqh",
     "Hasad (jealousy/envy) means wishing for the removal of a blessing from another person. The Prophet ﷺ said: 'Beware of envy, for envy devours good deeds as fire devours wood.' (Abu Dawud). Hasad is haram and spiritually destructive. Ghibta (admiration without wishing the person to lose the blessing) is permitted and even praiseworthy when directed at people of knowledge and charity. Cures for hasad: 1) Remind yourself that Allah distributes blessings according to His wisdom. 2) Make du'a for the envied person. 3) Say 'MashaAllah' and 'Barakallahu feek.' 4) Remember that jealousy harms you, not them. 5) Seek the cause of the feeling and address it through gratitude for your own blessings. The Prophet ﷺ sought refuge from the jealous: 'From the evil of the envious when he envies.' (Surah al-Falaq 113:5)."),

    ("What does Islam say about anger management?", "fiqh",
     "Islam strongly addresses anger as a spiritual disease. The Prophet ﷺ advised: 'Do not be angry' — repeated three times when asked for advice. (Bukhari). Practical Islamic techniques: 1) Say 'A'udhu billahi min al-Shaytan al-rajim' (I seek refuge in Allah from Satan). 2) If standing, sit; if sitting, lie down — changing position reduces the physiological state of anger. 3) Perform wudu — cold water calms the body and recalls Allah. 4) Stay silent rather than speak in anger. 5) Leave the room or space. The Prophet ﷺ said: 'The strong man is not the one who overcomes others physically; the strong man is the one who controls himself when angry.' (Bukhari/Muslim). Anger becomes sin when it leads to injustice, harming others, or breaking ties of kinship."),

    ("What does Islam say about the rights of neighbors?", "fiqh",
     "Neighbors have great rights in Islam. The Prophet ﷺ said: 'Jibreel kept advising me about the neighbor until I thought he would make the neighbor an heir.' (Bukhari/Muslim). Rights of neighbors: 1) Do not harm them — physically, with noise, or by encroaching on their property. 2) Return their greetings. 3) Assist them when they need help. 4) Give them from your food if you cook something with a nice smell. 5) Be patient with their minor inconveniences. 6) Visit them when sick and congratulate them at happy occasions. 7) Protect their property and family in their absence. These rights apply to Muslim and non-Muslim neighbors equally. The Prophet ﷺ said: 'He is not a believer who eats his fill while his neighbor goes hungry.' (Bukhari in al-Adab al-Mufrad)."),

    # ─── Technology & modern questions ──────────────────────────────────────────
    ("Is it permissible to use a smartphone during wudu planning or prayer timing?", "fiqh",
     "Using a smartphone to: 1) Check prayer times (apps like Muslim Pro, Azan) — completely permissible and recommended. 2) Find the qibla direction — permissible and helpful. 3) Read the Quran — permissible; most scholars say no wudu is required to hold a phone/tablet displaying Quran (as it is not the physical mushaf). 4) Use during prayer — forbidden; looking at the phone, checking messages, or using it during prayer is a major distraction that can invalidate the prayer due to excessive movement or complete distraction of mind. Keep the phone on silent/flight mode during prayer. There is no Islamic ruling against smartphones themselves — they are tools; their permissibility depends on how they are used."),

    ("Is it permissible to pray using a prayer app or reading from a phone?", "fiqh",
     "Praying while reading Quran from a phone or tablet screen: 1) Most contemporary scholars permit reading Quran from a smartphone/tablet during optional (nafl) prayers. 2) During obligatory prayers, the majority opinion is that one should memorize sufficient Quran (at minimum Al-Fatiha + short surah) rather than reading from a device, as holding and operating a phone may constitute excessive movement and distraction. 3) For someone who has not memorized much Quran, some scholars (especially in the Maliki school) permit reading from a copy during all prayers until they memorize. 4) Tarawih (Ramadan night prayers) — many scholars permit holding and reading from a mushaf or device for non-memorizers. The key principle: prayer requires full focus (khushu'), and anything that breaks that focus should be avoided."),

    ("Is cryptocurrency (Bitcoin, Ethereum) halal or haram in Islam?", "fiqh",
     "Scholars are divided on cryptocurrency. Arguments for permissibility: 1) It is a medium of exchange like any currency. 2) It has real-world value determined by supply and demand. 3) Many transactions (buying goods/services) are clearly permissible. Arguments against or for caution: 1) Extreme speculation/gambling element in crypto trading contradicts Islamic principles (maysir). 2) Uncertainty (gharar) is excessive in highly volatile assets used purely for trading. 3) Some cryptocurrencies have no real productive backing. 4) Use in haram transactions (drugs, darknet) is a concern. Most scholars: 1) Using crypto as a currency to buy/sell permissible goods: allowed. 2) Mining crypto with halal means: generally allowed. 3) Pure speculative trading (buying and selling for rapid profit only): closer to maysir/gharar — avoid. Consult a scholar for your specific situation."),

    ("Can I listen to Islamic lectures or Quran while working?", "fiqh",
     "Listening to Islamic content while working is generally encouraged and praiseworthy: 1) Listening to Quran recitation is an act of worship and earns rewards even while working — Allah says: 'When the Quran is recited, listen to it attentively and remain silent, that you may receive mercy.' (7:204). This verse refers to prayer contexts; outside prayer, listening while doing other things is permitted. 2) Islamic lectures, nasheeds (without prohibited instruments), and dhikr while working keep the heart connected to Allah. 3) If the Quran is playing in the background while you are fully occupied and cannot listen attentively, it is better than music — though not optimal. The ideal is to give the Quran full attention when possible. There is no prohibition on listening while doing permissible work."),

    # ─── Health & medicine ──────────────────────────────────────────────────────
    ("Is it permissible to take medication during Ramadan fasting?", "fiqh",
     "Medications and Ramadan fasting: 1) Pills and tablets taken by mouth BREAK the fast — they must be taken before suhoor or after iftar. 2) Injections directly into a vein (IV) or muscle that provide nutrition BREAK the fast. 3) Insulin injections — scholars disagree; most contemporary scholars say insulin does NOT break the fast as it does not nourish and goes directly into cells. The cautious position: consult your doctor and take insulin if medically necessary — necessity (darura) overrides the fast rule. 4) Inhalers for asthma — majority view: breaks the fast. A person with severe asthma who cannot fast may make up the days or pay fidya. 5) Eye/ear drops — scholarly disagreement; the safe position is to avoid during fasting hours. If medication is essential, use and make up the day later. Allah's mercy encompasses medical necessity."),

    ("Can a sick person pray sitting or lying down?", "fiqh",
     "A sick person may pray in whatever position they are able. The ruling in order: 1) Standing (qiyam) — obligatory if able, even leaning on a wall or stick. 2) Sitting — if unable to stand, sit in any comfortable position. 3) Lying on the side — if unable to sit, lie on the right side facing the qibla if possible. 4) Lying on the back — if unable to lie on the side. 5) Head movements — use head movements for ruku' and sujud if unable to fully perform them; sujud is indicated by lowering the head slightly more than ruku'. 6) Eyes — if only eyes can move, use them to indicate the positions. 7) The heart — if completely immobile, perform the prayer in the heart. The Prophet ﷺ said: 'Pray standing; if you cannot, then sitting; if you cannot, then on your side.' (Bukhari). Prayer is NEVER dropped for a conscious Muslim."),

    ("What is the Islamic ruling on abortion?", "fiqh",
     "Abortion in Islam has different rulings depending on the stage: 1) Before 40 days (first 40 days from conception): Most scholars permit abortion for a valid reason (health risk to mother, rape, severe fetal deformity). Without reason, it is disliked (makruh) but not forbidden. 2) Between 40-120 days: Forbidden (haram) according to the majority except for a serious medical necessity (life of the mother in danger). The fetus has received its soul (ruh) according to one hadith at 120 days (40+40+40 stages). 3) After 120 days (4 months): Scholars unanimously consider this equivalent to killing a human soul, forbidden except to save the mother's life. The Quran says: 'Do not kill your children for fear of poverty.' (17:31). All schools agree that the mother's life takes priority over the fetus in a genuine life-or-death situation."),

    # ─── Ramadan specifics ──────────────────────────────────────────────────────
    ("What are the spiritual goals of Ramadan?", "fiqh",
     "Ramadan is not just abstaining from food — it is a comprehensive spiritual transformation. Goals: 1) Taqwa (God-consciousness) — Allah says the purpose of fasting is 'that you may become pious.' (2:183). 2) Quran — Ramadan is the month the Quran was revealed; complete a full recitation (khatm). 3) Tarawih — night prayers in congregation, 8 or 20 rakaat. 4) Laylat al-Qadr — seek it in the last 10 nights, especially the 27th. 5) I'tikaf — spiritual retreat in the mosque in the last 10 days (sunnah). 6) Charity — the Prophet ﷺ was more generous in Ramadan than at any other time. 7) Breaking bad habits — use the month to quit smoking, bad media consumption, backbiting. 8) Strengthening relationships — visit family, forgive those who wronged you. The Prophet ﷺ said: 'Whoever fasts Ramadan with faith and hope, his past sins will be forgiven.' (Bukhari/Muslim)."),

    ("What is zakat al-fitr (sadaqat al-fitr)?", "fiqh",
     "Zakat al-fitr (also called sadaqat al-fitr or fitrana) is an obligatory charity given at the end of Ramadan before Eid prayer. Key rulings: 1) Obligatory on every Muslim who has food beyond their needs on Eid day — including children, with the head of household paying on their behalf. 2) Amount: one sa' (approximately 2.5-3 kg) of the staple food of the region (dates, wheat, rice, barley, etc.) OR its monetary equivalent. 3) Must be given BEFORE the Eid prayer — if given after, it counts as regular sadaqa, not zakat al-fitr. 4) Recipients: the eight categories of zakat recipients, but scholars say it is specifically for the local poor so they can celebrate Eid. The Prophet ﷺ said: 'The Messenger of Allah made zakat al-fitr compulsory as a purification for the fasting person from idle talk and obscenity, and to feed the poor.' (Abu Dawud, Ibn Majah)."),

    # ─── Hajj & Umrah ──────────────────────────────────────────────────────────
    ("What are the obligatory acts of Hajj?", "fiqh",
     "The obligatory acts (arkan) of Hajj that cannot be compensated by blood sacrifice if missed: 1) Ihram — entering the sacred state with the intention of Hajj from the miqat. 2) Wuquf at Arafat — standing at the plain of Arafat on the 9th of Dhul-Hijja between Dhuhr and sunset — this is the PILLAR of Hajj; whoever misses it has missed Hajj entirely. 3) Tawaf al-ifadah — circling the Ka'bah 7 times after returning from Mina. 4) Sa'i — walking 7 times between Safa and Marwa. Obligatory acts (wajibat) that can be compensated by sacrifice if missed: spending the night at Muzdalifah, throwing pebbles at the Jamarat, shaving/cutting hair, tawaf al-wada' (farewell tawaf). Hajj is valid if the 4 arkan are performed. The Prophet ﷺ said about Arafat: 'Hajj is Arafat.' (Abu Dawud, Tirmidhi)."),

    ("What is the difference between Hajj and Umrah?", "fiqh",
     "Hajj: 1) Obligatory once in a lifetime for every able Muslim (5th pillar of Islam). 2) Performed ONLY in the month of Dhul-Hijja (12th Islamic month), specifically between 8-13 Dhul-Hijja. 3) Includes: Arafat standing, Muzdalifah overnight, Mina days (rami al-jamarat), sacrifice. 4) Takes approximately 5-6 days. Umrah: 1) Sunnah mu'akkadah (some say obligatory once) — can be performed at any time of year except during Hajj days. 2) Components: ihram, tawaf (7 rounds), sa'i (7 rounds between Safa and Marwa), shaving/cutting hair. 3) Takes approximately half a day to 2 days. 4) Called the 'minor pilgrimage.' Combined: Hajj al-tamattu' — perform Umrah in Dhul-Hijja, exit ihram, then re-enter ihram for Hajj — requiring a sacrifice (hady). The Prophet ﷺ said: 'Perform Hajj and Umrah consecutively, for they remove poverty and sins.' (Tirmidhi)."),

    # ─── Death & afterlife ──────────────────────────────────────────────────────
    ("What is the Islamic procedure for washing and burying the dead?", "fiqh",
     "Islamic burial procedures: 1) Ghusl (washing) — the body must be washed an odd number of times (minimum once), starting with the right side. Camphor is added to the final wash. Performed by people of the same gender (husband can wash wife or vice versa). 2) Kafan (shrouding) — the body is wrapped in white cloth: three pieces for men, five for women. 3) Salat al-janazah (funeral prayer) — obligatory on the community (fard kifayah); four takbirs, no ruku' or sujud. 4) Burial — promptly (within 24 hours if possible), in the ground, on the right side facing the qibla. The Prophet ﷺ said: 'Hasten the burial.' (Bukhari/Muslim). 5) The grave should not be built upon, plastered, or used as a place of worship. 6) Flowers on graves are not sunnah; reciting Quran near the grave is differed upon. Du'a for the deceased is encouraged."),

    ("What happens in the grave (barzakh)?", "fiqh",
     "The barzakh is the realm between death and resurrection. What Islam teaches: 1) Two angels (Munkar and Nakir) question the deceased: 'Who is your Lord? What is your religion? Who is your prophet?' The believer answers with certainty; the hypocrite/disbeliever cannot answer. 2) The believing soul experiences bliss in the grave — it is widened, filled with light, and they are shown their place in paradise. 3) The sinful/disbelieving soul experiences punishment — the grave is narrowed and dark. 4) The souls of martyrs are with birds in paradise (3:169). 5) Family can benefit the deceased through: du'a, Quran recitation, charity (sadaqa jariyah), performing their missed fasts and Hajj. The Prophet ﷺ sought refuge from the punishment of the grave. The grave is either a garden from the gardens of paradise or a pit from the pits of hellfire."),

    # ─── Spiritual diseases & cures ─────────────────────────────────────────────
    ("What does Islam say about pride (kibr)?", "fiqh",
     "Kibr (pride/arrogance) is one of the most severe spiritual diseases. The Prophet ﷺ defined it: 'Pride is rejecting truth and looking down on people.' (Muslim). Allah says: 'Indeed, He does not love the arrogant.' (16:23). Consequences: 1) Pride was the first sin — Iblis refused to prostrate out of arrogance. 2) The Prophet ﷺ said: 'No one who has even a mustard seed of pride in their heart will enter paradise.' 3) Pride blinds a person to truth and prevents learning. Cures: 1) Remember that you came from a drop of water and will return to dust. 2) Compare yourself to those better than you spiritually. 3) Serve others and perform humbling acts. 4) Remember that all good qualities you have are gifts from Allah, not your achievement. 5) Humility (tawadu') is the opposite virtue — the Prophet ﷺ said he was the most humble of people."),

    ("How to deal with waswas (obsessive whispers) about purity?", "fiqh",
     "Waswas (obsessive whispers) about purity (tahara) is a recognized spiritual affliction in Islam. Key principles: 1) Certainty is not removed by doubt — if you performed wudu and then doubt whether you broke it, assume you are still in wudu until you are CERTAIN it was broken. The Prophet ﷺ said: 'Do not leave prayer unless you hear a sound or smell something.' (Bukhari). 2) A person suffering from persistent doubt (waswas al-qahri) should perform wudu ONCE, make the intention, and not repeat it regardless of doubts that come after. Repeating wudu due to doubt feeds the waswas. 3) Say 'A'udhu billahi min al-Shaytan al-rajim' and ignore the doubt. 4) Scholars say a person with severe waswas should follow the rule: assume purity unless absolutely certain it broke. 5) Seek help from an Islamic counselor or therapist if waswas significantly disrupts daily life — it may be OCD requiring psychological support alongside spiritual treatment."),
]


def seed():
    print("Seeding answers for existing questions...")
    seeded = 0
    for qid, (answer, is_admin) in ANSWERS.items():
        q = db.get_question_by_id(qid)
        if q is None:
            print(f"  Question {qid} not found, skipping.")
            continue
        existing = db.get_answers_for_question(qid, approved_only=False)
        if existing:
            print(f"  Q{qid} already has answers, skipping.")
            continue
        db.add_answer(qid, answer, "system_fiqh", is_admin=is_admin)
        print(f"  ✓ Q{qid}: answer added.")
        seeded += 1

    print(f"\nSeeding {len(THEMATIC_QA)} thematic Q&A pairs...")
    import sqlite3
    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "quran_platform.db")
    conn = sqlite3.connect(db_path)
    existing_texts = {row[0].strip().lower() for row in conn.execute("SELECT question FROM questions").fetchall()}
    conn.close()

    for question, category, answer in THEMATIC_QA:
        if question.strip().lower() in existing_texts:
            print(f"  ~ Already exists, skipping: {question[:60]}...")
            continue
        conn = sqlite3.connect(db_path)
        max_id = conn.execute("SELECT MAX(id) FROM questions").fetchone()[0] or 0
        conn.close()
        qid = max_id + 1
        db.bulk_insert_questions([{"id": qid, "question": question, "category": category, "source": "fiqh_seed"}])
        db.add_answer(qid, answer, "system_fiqh", is_admin=True)
        existing_texts.add(question.strip().lower())
        print(f"  ✓ Added (id={qid}): {question[:60]}...")
        seeded += 1

    print(f"\nDone. {seeded} entries seeded.")


if __name__ == "__main__":
    seed()

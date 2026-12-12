#!/usr/bin/env python3
"""يبني data/qisas.json (قسم «قصص القرآن») من نص تفسير القمي.
الاستعمال: python3 tools/build-qisas.py <مجلد ThaqalaynTafsirData> data/qisas.json
المصدر: https://github.com/narmafraz/ThaqalaynTafsirData  (المجلد ar.qummi، وهو البيانات التي يعرضها موقع ثقلين)
  تفسير القرآن، علي بن إبراهيم القمي (ت ٣٢٩هـ).

كل مقطع عربي يُقتطع آليًا من نص التفسير بين عبارة بداية وعبارة نهاية موجودتين فيه حرفيًا،
فلا يُكتب في الملف أي شرح عربي من خارج المصدر. التعديلات الوحيدة:
  - حذف أرقام الآيات بين معقوفين مثل [63] وحذف فروق النسخ مثل (المدينة ك)
  - تصحيح خطأين مطبعيين ظاهرين في النسخة الرقمية (انظر FIX)
  - إذا اجتمع مقطعان من موضعين يُوصلان بـ « … »
العناوين، و«للتأمّل»، و«درس عملي» من كتابة التطبيق وليست من التفسير، وتُعرض بعنوانها.
الملخّص الفرنسي لكل مشهد ترجمة مختصرة للمقطع العربي (من التطبيق، وليس ترجمة منشورة)."""
import json, re, sys, html

ROOT, OUT = sys.argv[1], sys.argv[2]
FIX = [("أوقدت لما له النار", "أوقدت له النار"), ("في روضة خضراء في الناء", "في روضة خضراء في النار")]

_cache = {}
def blocks(s):
    if s not in _cache:
        d = json.load(open(f"{ROOT}/ar.qummi/{s}.json", encoding="utf-8"))
        txt = [html.unescape(re.sub(r"<[^>]+>", "", b)) for b in d["blocks"]]
        rng = {}
        for x in d["ayahs"]:
            lo, hi = rng.get(x["block"], (x["ayah"], x["ayah"]))
            rng[x["block"]] = (min(lo, x["ayah"]), max(hi, x["ayah"]))
        _cache[s] = (txt, rng, {x["ayah"]: x["block"] for x in d["ayahs"]})
    return _cache[s]

def clean(t):
    t = re.sub(r"\s*\[\d+(?:-\d+)?\]", "", t)
    t = re.sub(r"\s*\([^()]*\s(?:ك|ط|خ ل)\s*-?\s*\)", "", t)
    for a, b in FIX: t = t.replace(a, b)
    return re.sub(r"\s+", " ", t).strip()

def cut(s, ayah, start, end):
    txt, rng, by = blocks(s)
    b = by[ayah]; t = txt[b]
    i = t.find(start)
    if i < 0: sys.exit(f"لم توجد البداية في {s}:{ayah}: {start}")
    j = t.find(end, i)
    if j < 0: sys.exit(f"لم توجد النهاية في {s}:{ayah}: {end}")
    return clean(t[i:j + len(end)]), rng[b]

# كل مشهد: آيات المشهد، العنوان ع/ف، المقاطع [(آية الموضع، بداية، نهاية)]، الملخّص الفرنسي
STORIES = [
 {"id": "musa", "s": 26, "art": "sea",
  "t": ["موسى وعبور البحر", "Moïse et la traversée de la mer"],
  "sub": ["حين كان البحر أمامهم وفرعون خلفهم", "La mer devant eux, Pharaon derrière"],
  "scenes": [
   ([52], ["الخروج", "Le départ"], [(52, "فأوحى الله إلى موسى", "ليقطع بهم البحر.")],
    "Dieu inspira à Moïse de partir de nuit avec Ses serviteurs ; Moïse sortit avec les fils d’Israël pour leur faire traverser la mer."),
   ([61, 62], ["إنّ معي ربّي", "Mon Seigneur est avec moi"], [(57, "فلما قرب موسى البحر", "أي سينجيني.")],
    "Quand Moïse approcha de la mer et que Pharaon approcha de lui, ses compagnons dirent : « Nous allons être rattrapés ». Moïse répondit : « Non ! Mon Seigneur est avec moi, Il me guidera », c’est-à-dire : Il me sauvera."),
   ([63], ["اثنا عشر طريقًا", "Douze chemins"], [(63, "فقام يوشع بن نون", "فأخذ كل سبط منهم في طريق")],
    "Josué fils de Noun demanda à Moïse ce que Dieu avait ordonné : traverser la mer. Josué lança son cheval dans l’eau, puis Dieu inspira à Moïse de frapper la mer de son bâton. Elle se fendit, chaque partie comme une grande montagne, et douze chemins s’ouvrirent, un pour chaque tribu."),
   ([65, 66], ["النجاة", "Le salut"], [(63, "فلما دخلوا كلهم", "يقع عليهم مثل الجبال")],
    "Quand l’armée de Pharaon fut entrée tout entière, et que le dernier des compagnons de Moïse en fut sorti, Dieu ordonna aux vents de frapper la mer, et l’eau retomba sur eux comme des montagnes."),
  ],
  "ref": ["قال أصحاب موسى «إنّا لمُدرَكون»، فقال «كلّا». ما الذي يجعل القلب يقول «كلّا» حين يشتدّ الخوف؟",
          "Ses compagnons dirent « nous allons être rattrapés », il répondit « Non ! ». Qu’est-ce qui permet au cœur de dire « non » à la peur ?"],
  "les": ["حين يضيق عليك أمر، ابدأ بالخطوة التي تعرف أنها صواب، كما تقدّم يوشع إلى الماء قبل أن ينفلق.",
          "Quand une situation se resserre, faites le premier pas que vous savez juste, comme Josué s’avança dans l’eau avant qu’elle ne se fende."]},

 {"id": "ibrahim", "s": 21, "art": "fire",
  "t": ["إبراهيم والنار", "Abraham et le feu"],
  "sub": ["﴿يَا نَارُ كُونِي بَرْدًا وَسَلَامًا﴾", "« Ô feu, sois fraîcheur et paix »"],
  "scenes": [
   ([58], ["يوم العيد", "Le jour de la fête"], [(51, "فلما نهاههم إبراهيم", "الذي كان في الصدر.")],
    "Abraham avait mis son peuple en garde contre le culte des idoles, sans effet. Le jour de leur fête, Nemrod et les siens sortirent et confièrent à Abraham la maison des idoles. Il leur présenta de la nourriture : « Mangez, parlez ! ». Faute de réponse, il les brisa avec une hache, qu’il suspendit au cou de la plus grande."),
   ([63], ["فاسألوهم", "Interrogez-les"], [(59, "قال إبراهيم: { فعله كبيرهم", "فلم يفعل كبيرهم هذا شيئاً")],
    "Abraham dit : « C’est la plus grande d’entre elles qui l’a fait, interrogez-les si elles parlent ». L’Imam as-Sâdiq (a) a dit : par Dieu, Abraham n’a pas menti : il a voulu dire « elle l’a fait si elle parle », et si elle ne parle pas, elle n’a rien fait."),
   ([68], ["المنجنيق", "La catapulte"], [(59, "فحبس إبراهيم وجمع له الحطب", "فوضع إبراهيم عليه السلام في المنجنيق")],
    "Abraham fut emprisonné et l’on rassembla du bois. Le feu était si ardent que nul ne pouvait s’en approcher à une portée de flèche, et l’oiseau qui le survolait brûlait. Iblis leur fabriqua une catapulte, et Abraham y fut placé."),
   ([69], ["بردًا وسلامًا", "Fraîcheur et paix"], [(59, "فدعا إبراهيم عليه السلام ربه", "حتى قال وسلاماً على إبراهيم")],
    "Abraham invoqua son Seigneur par la sourate al-Ikhlâs. Gabriel le rencontra dans les airs : « As-tu besoin de moi ? » — « De toi, non ; du Seigneur des mondes, oui. » Dieu dit au feu : « Sois fraîcheur », au point que les dents d’Abraham claquèrent de froid, puis : « et paix sur Abraham »."),
   ([70, 71], ["الأخسرون", "Les grands perdants"], [(70, "{ وأرادوا به كيداً", "وكوثي رباط.")],
    "Ils voulurent lui nuire et Dieu fit d’eux les plus grands perdants. Il le sauva, lui et Loth, vers la terre bénie, c’est-à-dire le Châm et la région de Koufa."),
  ],
  "ref": ["قال إبراهيم لجبرائيل: «أمّا إليك فلا، وأمّا إلى ربّ العالمين فنعم». إلى من أتوجّه أوّلًا حين أحتاج؟",
          "Abraham dit à Gabriel : « De toi, non ; du Seigneur des mondes, oui ». Vers qui est-ce que je me tourne d’abord quand j’ai besoin ?"],
  "les": ["قل الحقّ بحكمة: إبراهيم أقام الحجّة على قومه بسؤال يوقظ العقل، ولم يكذب.",
          "Dire la vérité avec sagesse : Abraham a éveillé la raison de son peuple par une question, sans mentir."]},

 {"id": "nuh", "s": 11, "art": "ark",
  "t": ["نوح والسفينة", "Noé et l’arche"],
  "sub": ["﴿بِسْمِ اللَّهِ مَجْرَاهَا وَمُرْسَاهَا﴾", "« Au nom de Dieu, qu’elle vogue et qu’elle jette l’ancre »"],
  "scenes": [
   ([36], ["قرونٌ من الدعوة", "Des siècles d’appel"], [(36, "عن أبي عبد الله عليه السلام قال بقي نوح", "فهم أن يدعو عليهم"), (36, "فلما أتى عليهم تسعمائة سنة", "فلا تبتئس بما كانوا يفعلون }")],
    "L’Imam as-Sâdiq (a) a dit : Noé resta trois cents ans parmi son peuple à l’appeler vers Dieu sans qu’ils répondent. […] Après neuf cents ans, Dieu révéla : « Aucun de ton peuple ne croira plus, hormis ceux qui ont déjà cru ; ne t’afflige donc pas de ce qu’ils faisaient »."),
   ([38], ["سفينة في البرّ", "Un navire sur la terre ferme"], [(36, "فأمره الله أن ينحت السفينة", "كيف يتخذها"), (36, "وكانوا يسخرون منه", "ينحت سفينة في البر.")],
    "Dieu ordonna à Noé de tailler l’arche et ordonna à Gabriel de descendre lui apprendre à la construire. […] Et ils se moquaient de lui en disant : il taille un navire sur la terre ferme !"),
   ([40], ["وفار التنّور", "Le four se mit à bouillonner"], [(40, "وكان نجر السفينة في مسجد الكوفة", "وتفجرت الأرض عيوناً")],
    "L’arche fut construite dans la mosquée de Koufa. Le jour fixé, la femme de Noé faisait du pain à l’endroit appelé « Fâr at-Tannûr » ; elle cria quand le four bouillonna. Noé le scella d’argile jusqu’à ce que tous les animaux soient montés, puis le descella : le soleil s’éclipsa, l’eau tomba du ciel à flots et la terre jaillit en sources."),
   ([42, 43], ["يا بنيّ اركب معنا", "Mon fils, monte avec nous"], [(42, "نظر نوح إلى ابنه", "مع الكافرين }."), (43, "قال ابنه كما حكى الله", "إلا من رحم } الله.")],
    "Noé vit son fils tomber et se relever, et lui dit : « Mon fils, monte avec nous, ne reste pas avec les mécréants ». Son fils dit : « Je vais me réfugier sur une montagne qui me protégera de l’eau ». Noé dit : « Nul protecteur aujourd’hui contre l’ordre de Dieu, sauf pour celui à qui Il fait miséricorde »."),
   ([44], ["على الجوديّ", "Sur le Joudi"], [(44, "أمر الله الأرض أن تبلع", "وهو بالموصل جبل عظيم")],
    "Dieu ordonna à la terre d’engloutir son eau et au ciel de cesser. La terre engloutit son eau mais refusa celle du ciel : « Dieu m’a ordonné d’avaler mon eau seulement ». L’arche s’immobilisa sur le Joudi, une grande montagne près de Mossoul."),
  ],
  "ref": ["دعا نوح قومه قرونًا ولم يملّ. ما الدعوة الطيّبة التي تركتها لأنّ أحدًا لم يستجب لها؟",
          "Noé a appelé son peuple pendant des siècles sans se lasser. Quel bien ai-je abandonné parce que personne n’y répondait ?"],
  "les": ["لا نجاة بالقرابة وحدها: ابن نبيّ غرق لأنه لم يركب. اختر طريقك بنفسك، وادعُ من تحبّ إليه برفق.",
          "La parenté seule ne sauve pas : le fils d’un prophète s’est noyé faute d’être monté. Choisissez votre voie, et invitez ceux que vous aimez avec douceur."]},

 {"id": "kahf", "s": 18, "art": "cave",
  "t": ["أصحاب الكهف", "Les gens de la Caverne"],
  "sub": ["﴿إِنَّهُمْ فِتْيَةٌ آمَنُوا بِرَبِّهِمْ﴾", "« Des jeunes gens qui croyaient en leur Seigneur »"],
  "scenes": [
   ([10], ["الفرار بالدين", "Fuir pour sa foi"], [(10, "فقال الصادق عليه السلام: إن أصحاب الكهف", "فأجابهم الكلب وخرج معهم")],
    "L’Imam as-Sâdiq (a) a dit : ils vivaient sous un roi tyran qui tuait quiconque refusait d’adorer les idoles. Ces croyants sortirent de la ville sous prétexte de chasse. Ils invitèrent un berger à les suivre ; il refusa, mais son chien répondit et partit avec eux."),
   ([11], ["النوم الطويل", "Le long sommeil"], [(10, "فلما أمسوا دخلوا ذلك الكهف", "وجاء زمان آخر وقوم آخرون")],
    "Le soir, ils entrèrent dans la caverne avec le chien, et Dieu fit tomber sur eux le sommeil. Ils dormirent jusqu’à ce que Dieu fasse périr ce roi et son royaume, que cette époque passe et qu’en vienne une autre, avec d’autres gens."),
   ([18], ["تحسبهم أيقاظًا", "On les croirait éveillés"], [(18, "قوله: { وتحسبهم", "لئلا تأكلهم الأرض.")],
    "« Tu les croirais éveillés alors qu’ils dorment » : leurs yeux étaient ouverts. « Nous les tournions à droite et à gauche », deux fois par an, pour que la terre ne les ronge pas."),
   ([19], ["كم لبثتم؟", "Combien de temps êtes-vous restés ?"], [(10, "ثم انتبهوا فقال بعضهم لبعض", "ولم يعرف لغتهم")],
    "Ils se réveillèrent : « Combien de temps avons-nous dormi ? » Voyant le soleil haut : « un jour ou une partie de jour ». L’un d’eux partit acheter de la nourriture, déguisé. Il trouva une ville différente, des gens qu’il ne connaissait pas et dont il ne comprenait pas la langue."),
   ([21], ["آيةٌ للناس", "Un signe pour les gens"], [(10, "فأخبرهم صاحبهم أنهم كانوا نائمين", "فإن هؤلاء قوم مؤمنون")],
    "Leur compagnon leur apprit qu’ils avaient dormi très longtemps et qu’ils étaient un signe pour les gens. Ils pleurèrent et demandèrent à Dieu de les rendre à leur sommeil. Le roi dit alors : construisons ici une mosquée et visitons-la, car ce sont des croyants."),
  ],
  "ref": ["خرج الفتية بدينهم ولم يملكوا إلا الدعاء: «ربّنا آتنا من لدنك رحمة». ماذا أطلب من الله حين أختار الحقّ وحدي؟",
          "Les jeunes gens n’avaient que leur prière : « Seigneur, accorde-nous une miséricorde de Ta part ». Que demander à Dieu quand je choisis la vérité seul ?"],
  "les": ["الصحبة الصالحة نجاة، حتى إنّ كلبًا تبعهم فذُكر معهم. انتبه لمن تصحب.",
          "La bonne compagnie sauve : même un chien qui les suivit est mentionné avec eux. Choisissez bien vos compagnons."]},

 {"id": "yusuf", "s": 12, "art": "stars",
  "t": ["يوسف الصدّيق", "Joseph le véridique"],
  "sub": ["﴿نَحْنُ نَقُصُّ عَلَيْكَ أَحْسَنَ الْقَصَصِ﴾", "« Nous te racontons le plus beau des récits »"],
  "scenes": [
   ([4], ["الرؤيا", "Le rêve"], [(4, "فرأى يوسف هذه الرؤيا", "فقصها على أبيه."), (4, "عن أبي جعفر عليه السلام قال: تأويل هذه الرؤيا", "فإخوته")],
    "Joseph eut ce rêve à neuf ans et le raconta à son père. […] L’Imam al-Bâqir (a) a dit : son interprétation est qu’il régnera sur l’Égypte et que ses parents et ses frères viendront à lui ; le soleil est sa mère Rachel, la lune Jacob, et les onze étoiles ses frères."),
   ([15], ["في غيابة الجبّ", "Au fond du puits"], [(15, "فقال يوسف في الجب", "من أحسن الناس وجهاً")],
    "Au fond du puits, Joseph dit : « Ô Dieu d’Abraham, d’Isaac et de Jacob, aie pitié de ma faiblesse, de mon impuissance et de mon jeune âge ». Une caravane d’Égypte fit halte ; on envoya quelqu’un puiser de l’eau, Joseph s’accrocha au seau, et ils virent un garçon d’une grande beauté."),
   ([23], ["معاذ الله", "Que Dieu me protège"], [(24, "قال أبو عبد الله عليه السلام:", "قال أبو عبد الله عليه السلام:"), (24, "قامت إلى صنم في بيتها", "ولا استحي أنا من ربي فوثب")],
    "L’Imam as-Sâdiq (a) a dit : elle alla vers une idole de sa maison et la couvrit de son voile. « Que fais-tu ? » demanda Joseph. — « Je couvre cette idole pour qu’elle ne nous voie pas, j’ai honte devant elle. » Joseph dit : « Tu as honte devant une idole qui n’entend ni ne voit, et moi je n’aurais pas honte devant mon Seigneur ? » et il s’élança vers la porte."),
   ([84], ["يا أسفى على يوسف", "Ô mon chagrin pour Joseph"], [(88, "وسئل أبو عبد الله عليه السلام ما بلغ", "حزن سبعين ثكلى بأولادها")],
    "On demanda à l’Imam as-Sâdiq (a) jusqu’où alla le chagrin de Jacob pour Joseph. Il répondit : le chagrin de soixante-dix mères ayant perdu leurs enfants."),
   ([93, 94], ["ريح يوسف", "Le parfum de Joseph"], [(93, "عن أبي عبد الله عليه السلام قال:", "عن أبي عبد الله عليه السلام قال:"), (93, "إن إبراهيم لما أوقدت", "وجد يعقوب ريحه")],
    "L’Imam as-Sâdiq (a) a dit : quand on alluma le feu pour Abraham, Gabriel lui apporta un vêtement du Paradis ; ni chaleur ni froid ne l’atteignait avec. Il passa d’Abraham à Isaac, puis à Jacob, puis à Joseph. Quand Joseph sortit cette chemise de son étui, Jacob sentit son parfum."),
   ([100], ["تأويل الرؤيا", "Le rêve accompli"], [(101, "فأجاب أبو الحسن عليه السلام", "شكر الله لاجتماع شملهم")],
    "L’Imam Abû al-Hasan (a) répondit : la prosternation de Jacob et de ses fils n’était pas pour Joseph ; c’était obéissance à Dieu et salutation pour Joseph, comme la prosternation des anges devant Adam. Joseph se prosterna avec eux, en remerciement à Dieu pour leur réunion."),
  ],
  "ref": ["دعا يوسف في البئر: «ارحم ضعفي وقلّة حيلتي وصغري». متى اعترفتُ بضعفي أمام الله آخر مرة؟",
          "Dans le puits, Joseph pria : « aie pitié de ma faiblesse et de mon impuissance ». Quand ai-je reconnu ma faiblesse devant Dieu pour la dernière fois ?"],
  "les": ["الحياء من الله يحمي: تذكّر أنّه يراك حين لا يراك أحد.",
          "La pudeur devant Dieu protège : souvenez-vous qu’Il vous voit quand personne ne vous voit."]},
]

out = []
for st in STORIES:
    s = st["s"]; scenes = []
    for ay, title, parts, fr in st["scenes"]:
        texts, rngs = [], []
        for a, b, e in parts:
            t, r = cut(s, a, b, e); texts.append(t); rngs.append(r)
        lo = min(r[0] for r in rngs); hi = max(r[1] for r in rngs)
        scenes.append({"a": ay, "t": title, "q": " … ".join(texts), "src": [lo, hi], "fr": fr})
    out.append({"id": st["id"], "s": s, "art": st["art"], "t": st["t"], "sub": st["sub"],
                "scenes": scenes, "ref": st["ref"], "les": st["les"]})
json.dump({"src": {"ar": "تفسير القمي، علي بن إبراهيم القمي", "fr": "Tafsîr al-Qummî, ʿAlî b. Ibrâhîm al-Qummî",
                   "u": "https://github.com/narmafraz/ThaqalaynTafsirData"}, "stories": out},
          open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", sum(len(x["scenes"]) for x in out), "scenes")

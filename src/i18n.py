"""UI strings in every supported language.

`t(key, lang, **params)` returns the text for a key, falling back to English.
Translations were written with AI assistance; have a native speaker review them.
"""

from src import config

STRINGS: dict[str, dict[str, str]] = {
    # --- Navigation and language selector ---------------------------------
    "language": {"en": "Language", "de": "Sprache", "fr": "Langue", "es": "Idioma", "ur": "زبان", "ar": "اللغة"},

    # --- Single-page sections ---------------------------------------------
    "section.jd": {"en": "2. Analyse the job", "de": "2. Stelle analysieren", "fr": "2. Analyser l'offre", "es": "2. Analizar la oferta", "ur": "2. ملازمت کا تجزیہ", "ar": "2. تحليل الوظيفة"},
    "section.interview": {"en": "4. Mock interview", "de": "4. Probeinterview", "fr": "4. Entretien blanc", "es": "4. Entrevista simulada", "ur": "4. فرضی انٹرویو", "ar": "4. مقابلة تجريبية"},
    "section.prompt_lab": {"en": "5. Prompt lab", "de": "5. Prompt-Labor", "fr": "5. Labo de prompts", "es": "5. Laboratorio de prompts", "ur": "5. پرامپٹ لیب", "ar": "5. مختبر الأوامر"},
    "dev.sidebar": {"en": "Developer", "de": "Entwickler", "fr": "Développeur", "es": "Desarrollador", "ur": "ڈویلپر", "ar": "المطوّر"},
    "dev.mode": {"en": "Developer mode", "de": "Entwicklermodus", "fr": "Mode développeur", "es": "Modo desarrollador", "ur": "ڈویلپر موڈ", "ar": "وضع المطوّر"},
    "dev.mode_help": {
        "en": "Shows model settings, session usage and the Prompt lab. Candidates can leave this off.",
        "de": "Zeigt Modelleinstellungen, Nutzung und das Prompt-Labor. Bewerber können dies ausgeschaltet lassen.",
        "fr": "Affiche les paramètres du modèle, l'utilisation et le labo de prompts. Les candidats peuvent le laisser désactivé.",
        "es": "Muestra los ajustes del modelo, el uso y el laboratorio de prompts. Los candidatos pueden dejarlo desactivado.",
        "ur": "ماڈل سیٹنگز، استعمال اور پرامپٹ لیب دکھاتا ہے۔ امیدوار اسے بند رکھ سکتے ہیں۔",
        "ar": "يعرض إعدادات النموذج والاستخدام ومختبر الأوامر. يمكن للمرشحين تركه متوقفًا.",
    },
    "lab.settings_caption": {
        "en": "Model: `{model}` · Field: **{field}** · change them in the sidebar and above.",
        "de": "Modell: `{model}` · Fachgebiet: **{field}** · änderbar in der Seitenleiste und oben.",
        "fr": "Modèle : `{model}` · Domaine : **{field}** · modifiables dans la barre latérale et plus haut.",
        "es": "Modelo: `{model}` · Área: **{field}** · puede cambiarlos en la barra lateral y más arriba.",
        "ur": "ماڈل: `{model}` · شعبہ: **{field}** · انہیں سائیڈ بار اور اوپر تبدیل کریں۔",
        "ar": "النموذج: `{model}` · المجال: **{field}** · يمكن تغييرهما من الشريط الجانبي وفي الأعلى.",
    },
    "lab.jd_help": {
        "en": "Defaults to the job description analysed above.",
        "de": "Standardmäßig die oben analysierte Stellenbeschreibung.",
        "fr": "Par défaut, l'offre analysée plus haut.",
        "es": "Por defecto, la oferta analizada más arriba.",
        "ur": "طے شدہ طور پر اوپر تجزیہ کی گئی ملازمت کی تفصیل۔",
        "ar": "افتراضيًا وصف الوظيفة الذي تم تحليله في الأعلى.",
    },

    # --- Domains ------------------------------------------------------------
    "domain.IT / Software": {"en": "IT / Software", "de": "IT / Software", "fr": "Informatique / Logiciel", "es": "TI / Software", "ur": "آئی ٹی / سافٹ ویئر", "ar": "تقنية المعلومات / البرمجيات"},
    "domain.AI Engineering": {"en": "AI Engineering", "de": "KI-Engineering", "fr": "Ingénierie IA", "es": "Ingeniería de IA", "ur": "اے آئی انجینئرنگ", "ar": "هندسة الذكاء الاصطناعي"},
    "domain.Data Science / Analytics": {"en": "Data Science / Analytics", "de": "Data Science / Analytik", "fr": "Science des données / Analyse", "es": "Ciencia de datos / Analítica", "ur": "ڈیٹا سائنس / تجزیات", "ar": "علم البيانات / التحليلات"},
    "domain.Product Management": {"en": "Product Management", "de": "Produktmanagement", "fr": "Gestion de produit", "es": "Gestión de producto", "ur": "پروڈکٹ مینجمنٹ", "ar": "إدارة المنتجات"},

    # --- Home ---------------------------------------------------------------
    "home.intro": {
        "en": "**{app}** helps you prepare for your next interview with AI. Paste a job description, get a tailored preparation plan, then practise in a mock interview with feedback on every answer.",
        "de": "**{app}** hilft Ihnen, sich mit KI auf Ihr nächstes Vorstellungsgespräch vorzubereiten. Fügen Sie eine Stellenbeschreibung ein, erhalten Sie einen passenden Vorbereitungsplan und üben Sie dann in einem Probeinterview mit Feedback zu jeder Antwort.",
        "fr": "**{app}** vous aide à préparer votre prochain entretien grâce à l'IA. Collez une offre d'emploi, obtenez un plan de préparation personnalisé, puis entraînez-vous lors d'un entretien blanc avec un retour sur chaque réponse.",
        "es": "**{app}** le ayuda a preparar su próxima entrevista con IA. Pegue una oferta de empleo, obtenga un plan de preparación a medida y practique en una entrevista simulada con comentarios sobre cada respuesta.",
        "ur": "**{app}** اے آئی کی مدد سے آپ کو اگلے انٹرویو کی تیاری میں مدد دیتا ہے۔ ملازمت کی تفصیل پیسٹ کریں، اپنے لیے تیاری کا منصوبہ حاصل کریں، پھر فرضی انٹرویو میں مشق کریں اور ہر جواب پر رائے پائیں۔",
        "ar": "يساعدك **{app}** على الاستعداد لمقابلتك القادمة باستخدام الذكاء الاصطناعي. الصق وصف الوظيفة، واحصل على خطة تحضير مخصصة، ثم تدرّب في مقابلة تجريبية مع ملاحظات على كل إجابة.",
    },
    "home.choose_field": {"en": "1. Choose your field", "de": "1. Wählen Sie Ihr Fachgebiet", "fr": "1. Choisissez votre domaine", "es": "1. Elija su área", "ur": "1. اپنا شعبہ منتخب کریں", "ar": "1. اختر مجالك"},
    "home.field": {"en": "Field", "de": "Fachgebiet", "fr": "Domaine", "es": "Área", "ur": "شعبہ", "ar": "المجال"},
    "home.field_help": {
        "en": "Questions, examples and scoring are tuned to this field.",
        "de": "Fragen, Beispiele und Bewertung sind auf dieses Fachgebiet abgestimmt.",
        "fr": "Les questions, exemples et notations sont adaptés à ce domaine.",
        "es": "Las preguntas, ejemplos y puntuaciones se adaptan a esta área.",
        "ur": "سوالات، مثالیں اور اسکورنگ اسی شعبے کے مطابق ہیں۔",
        "ar": "الأسئلة والأمثلة والتقييم مصممة لهذا المجال.",
    },

    # --- Shared captions ----------------------------------------------------

    # --- Analyse job --------------------------------------------------------
    "analyse.source": {"en": "Job description source", "de": "Quelle der Stellenbeschreibung", "fr": "Source de l'offre d'emploi", "es": "Origen de la oferta", "ur": "ملازمت کی تفصیل کا ذریعہ", "ar": "مصدر وصف الوظيفة"},
    "analyse.paste": {"en": "Paste text", "de": "Text einfügen", "fr": "Coller le texte", "es": "Pegar texto", "ur": "متن پیسٹ کریں", "ar": "لصق النص"},
    "analyse.upload": {"en": "Upload file", "de": "Datei hochladen", "fr": "Importer un fichier", "es": "Subir archivo", "ur": "فائل اپ لوڈ کریں", "ar": "رفع ملف"},
    "analyse.file_label": {"en": "Job description file", "de": "Datei mit Stellenbeschreibung", "fr": "Fichier de l'offre d'emploi", "es": "Archivo de la oferta", "ur": "ملازمت کی تفصیل کی فائل", "ar": "ملف وصف الوظيفة"},
    "analyse.file_help": {
        "en": "Text-based .txt, .pdf or .docx (scanned PDFs are not supported).",
        "de": "Textbasierte .txt-, .pdf- oder .docx-Datei (gescannte PDFs werden nicht unterstützt).",
        "fr": "Fichier texte .txt, .pdf ou .docx (les PDF scannés ne sont pas pris en charge).",
        "es": "Archivo de texto .txt, .pdf o .docx (no se admiten PDF escaneados).",
        "ur": "متن والی ‎.txt، ‎.pdf یا ‎.docx فائل (اسکین شدہ PDF قابل قبول نہیں)۔",
        "ar": "ملف نصي ‎.txt أو ‎.pdf أو ‎.docx (ملفات PDF الممسوحة ضوئيًا غير مدعومة).",
    },
    "analyse.extracted": {"en": "Extracted text", "de": "Extrahierter Text", "fr": "Texte extrait", "es": "Texto extraído", "ur": "نکالا گیا متن", "ar": "النص المستخرج"},
    "analyse.jd_label": {"en": "Job description", "de": "Stellenbeschreibung", "fr": "Offre d'emploi", "es": "Oferta de empleo", "ur": "ملازمت کی تفصیل", "ar": "وصف الوظيفة"},
    "analyse.jd_placeholder": {
        "en": "Paste the full job posting: role, responsibilities, requirements…",
        "de": "Fügen Sie die vollständige Stellenanzeige ein: Rolle, Aufgaben, Anforderungen…",
        "fr": "Collez l'offre complète : poste, missions, exigences…",
        "es": "Pegue la oferta completa: puesto, responsabilidades, requisitos…",
        "ur": "مکمل اشتہار پیسٹ کریں: عہدہ، ذمہ داریاں، تقاضے…",
        "ar": "الصق إعلان الوظيفة كاملًا: الدور، المسؤوليات، المتطلبات…",
    },
    "analyse.button": {"en": "Analyse job description", "de": "Stellenbeschreibung analysieren", "fr": "Analyser l'offre d'emploi", "es": "Analizar la oferta", "ur": "ملازمت کی تفصیل کا تجزیہ کریں", "ar": "حلّل وصف الوظيفة"},
    "analyse.spinner": {"en": "Analysing the job description…", "de": "Stellenbeschreibung wird analysiert…", "fr": "Analyse de l'offre en cours…", "es": "Analizando la oferta…", "ur": "ملازمت کی تفصیل کا تجزیہ ہو رہا ہے…", "ar": "جارٍ تحليل وصف الوظيفة…"},
    "analyse.stale": {
        "en": "This plan was created in another language. Re-analyse to get it in the selected language.",
        "de": "Dieser Plan wurde in einer anderen Sprache erstellt. Analysieren Sie erneut, um ihn in der gewählten Sprache zu erhalten.",
        "fr": "Ce plan a été créé dans une autre langue. Relancez l'analyse pour l'obtenir dans la langue choisie.",
        "es": "Este plan se creó en otro idioma. Vuelva a analizar para obtenerlo en el idioma seleccionado.",
        "ur": "یہ منصوبہ کسی اور زبان میں بنایا گیا تھا۔ منتخب زبان میں حاصل کرنے کے لیے دوبارہ تجزیہ کریں۔",
        "ar": "أُنشئت هذه الخطة بلغة أخرى. أعد التحليل للحصول عليها باللغة المحددة.",
    },
    "analyse.stale_field": {
        "en": "This plan was made for the field {field}. Re-analyse to tailor it to the selected field.",
        "de": "Dieser Plan wurde für das Fachgebiet {field} erstellt. Analysieren Sie erneut, um ihn auf das gewählte Fachgebiet abzustimmen.",
        "fr": "Ce plan a été créé pour le domaine {field}. Relancez l'analyse pour l'adapter au domaine sélectionné.",
        "es": "Este plan se creó para el área {field}. Vuelva a analizar para adaptarlo al área seleccionada.",
        "ur": "یہ منصوبہ {field} شعبے کے لیے بنایا گیا تھا۔ منتخب شعبے کے مطابق بنانے کے لیے دوبارہ تجزیہ کریں۔",
        "ar": "أُعدّت هذه الخطة لمجال {field}. أعد التحليل لتكييفها مع المجال المحدد.",
    },
    "analyse.reanalyse": {"en": "Re-analyse", "de": "Erneut analysieren", "fr": "Relancer l'analyse", "es": "Volver a analizar", "ur": "دوبارہ تجزیہ کریں", "ar": "أعد التحليل"},
    "analyse.plan": {"en": "3. Your preparation plan", "de": "3. Ihr Vorbereitungsplan", "fr": "3. Votre plan de préparation", "es": "3. Su plan de preparación", "ur": "3. آپ کا تیاری کا منصوبہ", "ar": "3. خطة التحضير الخاصة بك"},

    # --- Mock interview -----------------------------------------------------
    "analyse.plan_locked": {
        "en": "Analyse a job description in section 2 to get your plan.",
        "de": "Analysieren Sie in Abschnitt 2 eine Stellenbeschreibung, um Ihren Plan zu erhalten.",
        "fr": "Analysez une offre d'emploi dans la section 2 pour obtenir votre plan.",
        "es": "Analice una oferta en la sección 2 para obtener su plan.",
        "ur": "اپنا منصوبہ حاصل کرنے کے لیے سیکشن 2 میں ملازمت کی تفصیل کا تجزیہ کریں۔",
        "ar": "حلّل وصف وظيفة في القسم 2 للحصول على خطتك.",
    },
    "interview.need_jd": {
        "en": "Analyse a job description first, so the interview is tailored to the role.",
        "de": "Analysieren Sie zuerst eine Stellenbeschreibung, damit das Interview auf die Rolle zugeschnitten ist.",
        "fr": "Analysez d'abord une offre d'emploi pour que l'entretien soit adapté au poste.",
        "es": "Analice primero una oferta para que la entrevista se adapte al puesto.",
        "ur": "پہلے ملازمت کی تفصیل کا تجزیہ کریں تاکہ انٹرویو اس عہدے کے مطابق ہو۔",
        "ar": "حلّل وصف الوظيفة أولًا لتكون المقابلة مناسبة للدور.",
    },
    "interview.thinking": {"en": "The interviewer is thinking…", "de": "Der Interviewer denkt nach…", "fr": "Le recruteur réfléchit…", "es": "El entrevistador está pensando…", "ur": "انٹرویو لینے والا سوچ رہا ہے…", "ar": "المُحاوِر يفكّر…"},
    "interview.progress": {
        "en": "Field: **{field}** · Question {n} of {total}",
        "de": "Fachgebiet: **{field}** · Frage {n} von {total}",
        "fr": "Domaine : **{field}** · Question {n} sur {total}",
        "es": "Área: **{field}** · Pregunta {n} de {total}",
        "ur": "شعبہ: **{field}** · سوال {n} از {total}",
        "ar": "المجال: **{field}** · السؤال {n} من {total}",
    },
    "interview.restart": {"en": "Restart", "de": "Neu starten", "fr": "Recommencer", "es": "Reiniciar", "ur": "دوبارہ شروع کریں", "ar": "إعادة البدء"},
    "interview.intro": {
        "en": "You'll get **{total} questions** mixing technical and behavioural (STAR) questions. After each answer you get a score and feedback. Answer as you would in a real interview.",
        "de": "Sie bekommen **{total} Fragen**, gemischt aus technischen und verhaltensbezogenen (STAR) Fragen. Nach jeder Antwort erhalten Sie eine Bewertung und Feedback. Antworten Sie wie in einem echten Interview.",
        "fr": "Vous aurez **{total} questions**, techniques et comportementales (méthode STAR). Après chaque réponse, vous recevez une note et un retour. Répondez comme lors d'un vrai entretien.",
        "es": "Recibirá **{total} preguntas** técnicas y de comportamiento (método STAR). Tras cada respuesta obtendrá una puntuación y comentarios. Responda como en una entrevista real.",
        "ur": "آپ کو **{total} سوالات** ملیں گے جن میں تکنیکی اور رویے سے متعلق (STAR) سوالات شامل ہیں۔ ہر جواب کے بعد آپ کو اسکور اور رائے ملے گی۔ ایسے جواب دیں جیسے اصل انٹرویو میں دیتے۔",
        "ar": "ستحصل على **{total} أسئلة** تجمع بين الأسئلة التقنية والسلوكية (أسلوب STAR). بعد كل إجابة تحصل على تقييم وملاحظات. أجب كما لو كنت في مقابلة حقيقية.",
    },
    "interview.difficulty": {"en": "Difficulty", "de": "Schwierigkeit", "fr": "Difficulté", "es": "Dificultad", "ur": "مشکل کی سطح", "ar": "مستوى الصعوبة"},
    "interview.difficulty_help": {
        "en": "Easy: foundational questions. Medium: the level the job requires. Hard: in-depth questions as for a senior candidate.",
        "de": "Leicht: Grundlagenfragen. Mittel: das Niveau, das die Stelle verlangt. Schwer: tiefgehende Fragen wie für eine Senior-Position.",
        "fr": "Facile : questions de base. Moyen : le niveau exigé par le poste. Difficile : questions approfondies, comme pour un profil senior.",
        "es": "Fácil: preguntas básicas. Media: el nivel que exige el puesto. Difícil: preguntas en profundidad, como para un perfil sénior.",
        "ur": "آسان: بنیادی سوالات۔ درمیانہ: وہ سطح جو ملازمت کے لیے درکار ہے۔ مشکل: سینئر امیدوار کی طرح گہرے سوالات۔",
        "ar": "سهل: أسئلة أساسية. متوسط: المستوى الذي تتطلبه الوظيفة. صعب: أسئلة متعمقة كما لمرشح خبير.",
    },
    "interview.persona": {"en": "Interviewer style", "de": "Interviewer-Stil", "fr": "Style du recruteur", "es": "Estilo del entrevistador", "ur": "انٹرویو لینے والے کا انداز", "ar": "أسلوب المُحاوِر"},
    "interview.persona_help": {
        "en": "How the interviewer gives feedback: friendly is encouraging, neutral is balanced, strict is direct and demanding.",
        "de": "Wie der Interviewer Feedback gibt: freundlich ist ermutigend, neutral ist ausgewogen, streng ist direkt und fordernd.",
        "fr": "Comment le recruteur donne son retour : bienveillant encourage, neutre reste équilibré, exigeant est direct et pointilleux.",
        "es": "Cómo da comentarios el entrevistador: amable anima, neutral es equilibrado, estricto es directo y exigente.",
        "ur": "انٹرویو لینے والا رائے کیسے دیتا ہے: دوستانہ حوصلہ افزائی کرتا ہے، غیر جانبدار متوازن رہتا ہے، سخت براہِ راست اور مطالبہ کرنے والا ہوتا ہے۔",
        "ar": "طريقة تقديم المُحاوِر للملاحظات: الودود مشجّع، والمحايد متوازن، والصارم مباشر ومتطلّب.",
    },
    "difficulty.easy": {"en": "Easy", "de": "Leicht", "fr": "Facile", "es": "Fácil", "ur": "آسان", "ar": "سهل"},
    "difficulty.medium": {"en": "Medium", "de": "Mittel", "fr": "Moyen", "es": "Media", "ur": "درمیانہ", "ar": "متوسط"},
    "difficulty.hard": {"en": "Hard", "de": "Schwer", "fr": "Difficile", "es": "Difícil", "ur": "مشکل", "ar": "صعب"},
    "persona.friendly": {"en": "Friendly", "de": "Freundlich", "fr": "Bienveillant", "es": "Amable", "ur": "دوستانہ", "ar": "ودود"},
    "persona.neutral": {"en": "Neutral", "de": "Neutral", "fr": "Neutre", "es": "Neutral", "ur": "غیر جانبدار", "ar": "محايد"},
    "persona.strict": {"en": "Strict", "de": "Streng", "fr": "Exigeant", "es": "Estricto", "ur": "سخت", "ar": "صارم"},
    "interview.excerpts": {"en": "JD passages used for this reply ({n})", "de": "Für diese Antwort genutzte Stellen aus der Stellenbeschreibung ({n})", "fr": "Passages de l'offre utilisés pour cette réponse ({n})", "es": "Fragmentos de la oferta usados en esta respuesta ({n})", "ur": "اس جواب کے لیے استعمال ہونے والے ملازمت کی تفصیل کے حصے ({n})", "ar": "مقاطع وصف الوظيفة المستخدمة في هذا الرد ({n})"},
    "interview.similarity": {"en": "Similarity {score}", "de": "Ähnlichkeit {score}", "fr": "Similarité {score}", "es": "Similitud {score}", "ur": "مماثلت {score}", "ar": "التشابه {score}"},
    "interview.download": {"en": "Download transcript", "de": "Protokoll herunterladen", "fr": "Télécharger la transcription", "es": "Descargar transcripción", "ur": "ٹرانسکرپٹ ڈاؤن لوڈ کریں", "ar": "تنزيل النص"},
    "transcript.title": {"en": "Mock interview transcript", "de": "Protokoll des Probeinterviews", "fr": "Transcription de l'entretien d'entraînement", "es": "Transcripción de la entrevista de práctica", "ur": "مشقی انٹرویو کا ٹرانسکرپٹ", "ar": "نص المقابلة التجريبية"},
    "transcript.meta": {
        "en": "**Field:** {field} · **Difficulty:** {difficulty} · **Interviewer style:** {persona} · **Date:** {date}",
        "de": "**Fachgebiet:** {field} · **Schwierigkeit:** {difficulty} · **Interviewer-Stil:** {persona} · **Datum:** {date}",
        "fr": "**Domaine :** {field} · **Difficulté :** {difficulty} · **Style du recruteur :** {persona} · **Date :** {date}",
        "es": "**Área:** {field} · **Dificultad:** {difficulty} · **Estilo del entrevistador:** {persona} · **Fecha:** {date}",
        "ur": "**شعبہ:** {field} · **مشکل کی سطح:** {difficulty} · **انٹرویو لینے والے کا انداز:** {persona} · **تاریخ:** {date}",
        "ar": "**المجال:** {field} · **مستوى الصعوبة:** {difficulty} · **أسلوب المُحاوِر:** {persona} · **التاريخ:** {date}",
    },
    "transcript.interviewer": {"en": "Interviewer", "de": "Interviewer", "fr": "Recruteur", "es": "Entrevistador", "ur": "انٹرویو لینے والا", "ar": "المُحاوِر"},
    "transcript.you": {"en": "You", "de": "Sie", "fr": "Vous", "es": "Usted", "ur": "آپ", "ar": "أنت"},
    "interview.start": {"en": "Start interview", "de": "Interview starten", "fr": "Commencer l'entretien", "es": "Empezar la entrevista", "ur": "انٹرویو شروع کریں", "ar": "ابدأ المقابلة"},
    "interview.done": {
        "en": "Interview complete. Review your feedback above, or restart to practise again.",
        "de": "Interview abgeschlossen. Sehen Sie sich Ihr Feedback oben an oder starten Sie neu, um weiter zu üben.",
        "fr": "Entretien terminé. Relisez vos retours ci-dessus ou recommencez pour vous entraîner encore.",
        "es": "Entrevista terminada. Revise sus comentarios arriba o reinicie para practicar de nuevo.",
        "ur": "انٹرویو مکمل ہو گیا۔ اوپر اپنی رائے دیکھیں یا دوبارہ مشق کے لیے نئے سرے سے شروع کریں۔",
        "ar": "انتهت المقابلة. راجع ملاحظاتك أعلاه أو أعد البدء للتدرّب مرة أخرى.",
    },
    "interview.placeholder": {"en": "Type your answer…", "de": "Geben Sie Ihre Antwort ein…", "fr": "Saisissez votre réponse…", "es": "Escriba su respuesta…", "ur": "اپنا جواب لکھیں…", "ar": "اكتب إجابتك…"},

    # --- Dev settings -------------------------------------------------------
    "dev.caption": {
        "en": "Developer options. Candidates don't need to change anything here.",
        "de": "Entwickleroptionen. Bewerber müssen hier nichts ändern.",
        "fr": "Options développeur. Les candidats n'ont rien à modifier ici.",
        "es": "Opciones de desarrollador. Los candidatos no necesitan cambiar nada aquí.",
        "ur": "ڈویلپر کے اختیارات۔ امیدواروں کو یہاں کچھ تبدیل کرنے کی ضرورت نہیں۔",
        "ar": "خيارات المطوّر. لا يحتاج المرشحون إلى تغيير أي شيء هنا.",
    },
    "dev.system_prompt": {"en": "System prompt", "de": "System-Prompt", "fr": "Prompt système", "es": "Prompt del sistema", "ur": "سسٹم پرامپٹ", "ar": "أمر النظام"},
    "dev.technique": {"en": "Prompt technique", "de": "Prompt-Technik", "fr": "Technique de prompt", "es": "Técnica de prompt", "ur": "پرامپٹ تکنیک", "ar": "تقنية الأوامر"},
    "dev.model_header": {"en": "Model", "de": "Modell", "fr": "Modèle", "es": "Modelo", "ur": "ماڈل", "ar": "النموذج"},
    "dev.effort": {"en": "Reasoning effort", "de": "Denkaufwand", "fr": "Effort de raisonnement", "es": "Esfuerzo de razonamiento", "ur": "سوچ بچار کی سطح", "ar": "مستوى التفكير"},
    "dev.effort_help": {
        "en": "How much the model thinks before answering. Higher = better reasoning, slower, more tokens.",
        "de": "Wie viel das Modell vor der Antwort nachdenkt. Höher = besseres Denken, langsamer, mehr Tokens.",
        "fr": "Temps de réflexion du modèle avant de répondre. Plus élevé = meilleur raisonnement, plus lent, plus de jetons.",
        "es": "Cuánto piensa el modelo antes de responder. Más alto = mejor razonamiento, más lento, más tokens.",
        "ur": "ماڈل جواب سے پہلے کتنا سوچتا ہے۔ زیادہ = بہتر استدلال، سست رفتار، زیادہ ٹوکن۔",
        "ar": "مقدار تفكير النموذج قبل الإجابة. أعلى = استدلال أفضل، أبطأ، رموز أكثر.",
    },
    "dev.effort_default": {"en": "default", "de": "Standard", "fr": "par défaut", "es": "predeterminado", "ur": "طے شدہ", "ar": "افتراضي"},
    "dev.max_tokens": {"en": "Max tokens", "de": "Max. Tokens", "fr": "Jetons max.", "es": "Tokens máx.", "ur": "زیادہ سے زیادہ ٹوکن", "ar": "الحد الأقصى للرموز"},
    "dev.max_tokens_help": {
        "en": "Cap on output tokens. For reasoning models this includes hidden reasoning tokens.",
        "de": "Obergrenze für Ausgabe-Tokens. Bei Reasoning-Modellen inklusive versteckter Denk-Tokens.",
        "fr": "Limite de jetons en sortie. Pour les modèles de raisonnement, elle inclut les jetons de réflexion cachés.",
        "es": "Límite de tokens de salida. En modelos de razonamiento incluye los tokens de razonamiento ocultos.",
        "ur": "آؤٹ پٹ ٹوکن کی حد۔ ریزننگ ماڈلز میں اس میں پوشیدہ سوچ کے ٹوکن بھی شامل ہیں۔",
        "ar": "الحد الأقصى لرموز الإخراج. في نماذج الاستدلال يشمل رموز التفكير المخفية.",
    },
    "dev.set_temp": {"en": "Set temperature", "de": "Temperatur festlegen", "fr": "Définir la température", "es": "Fijar temperatura", "ur": "ٹمپریچر مقرر کریں", "ar": "تحديد درجة الحرارة"},
    "dev.set_temp_help": {
        "en": "Not supported by the GPT-5 models allowed in this project; OpenRouter ignores it. Shown to explain the setting: on other models, lower = more focused, higher = more varied.",
        "de": "Wird von den in diesem Projekt erlaubten GPT-5-Modellen nicht unterstützt; OpenRouter ignoriert sie. Nur zur Erklärung: bei anderen Modellen gilt niedriger = fokussierter, höher = vielfältiger.",
        "fr": "Non pris en charge par les modèles GPT-5 autorisés dans ce projet ; OpenRouter l'ignore. Affiché pour expliquer le réglage : sur d'autres modèles, plus bas = plus ciblé, plus haut = plus varié.",
        "es": "No es compatible con los modelos GPT-5 permitidos en este proyecto; OpenRouter la ignora. Se muestra para explicar el ajuste: en otros modelos, más baja = más enfocada, más alta = más variada.",
        "ur": "اس پروجیکٹ میں اجازت یافتہ GPT-5 ماڈلز اسے سپورٹ نہیں کرتے؛ OpenRouter اسے نظر انداز کرتا ہے۔ صرف وضاحت کے لیے: دوسرے ماڈلز میں کم = زیادہ مرکوز، زیادہ = زیادہ متنوع۔",
        "ar": "غير مدعومة في نماذج GPT-5 المسموح بها في هذا المشروع؛ ويتجاهلها OpenRouter. معروضة لشرح الإعداد: في النماذج الأخرى، الأقل = أكثر تركيزًا، والأعلى = أكثر تنوعًا.",
    },
    "dev.set_seed": {"en": "Set seed", "de": "Seed festlegen", "fr": "Définir la graine (seed)", "es": "Fijar semilla (seed)", "ur": "سیڈ مقرر کریں", "ar": "تحديد البذرة (seed)"},
    "dev.set_seed_help": {
        "en": "Same seed + same input = (mostly) the same output, so experiments can be repeated. Off = normal variation between runs. Best effort: not guaranteed identical.",
        "de": "Gleicher Seed + gleiche Eingabe = (meist) gleiche Ausgabe, damit Experimente wiederholbar sind. Aus = normale Schwankung zwischen Läufen. Ohne Garantie auf identische Ergebnisse.",
        "fr": "Même graine + même entrée = (presque) la même sortie, pour pouvoir répéter les expériences. Désactivé = variation normale entre les exécutions. Sans garantie de résultat identique.",
        "es": "Misma semilla + misma entrada = (casi) la misma salida, para poder repetir experimentos. Desactivado = variación normal entre ejecuciones. Sin garantía de resultado idéntico.",
        "ur": "ایک ہی سیڈ + ایک ہی ان پٹ = (زیادہ تر) ایک ہی آؤٹ پٹ، تاکہ تجربات دہرائے جا سکیں۔ بند = رنز کے درمیان معمول کا فرق۔ یکساں نتیجے کی ضمانت نہیں۔",
        "ar": "البذرة نفسها + الإدخال نفسه = المخرجات نفسها (غالبًا)، لتكرار التجارب. إيقاف = التباين المعتاد بين المرات. دون ضمان تطابق تام.",
    },
    "dev.seed": {"en": "Seed", "de": "Seed", "fr": "Graine (seed)", "es": "Semilla (seed)", "ur": "سیڈ", "ar": "البذرة (seed)"},
    "cost.response": {"en": "This response cost {cost}", "de": "Diese Antwort hat {cost} gekostet", "fr": "Cette réponse a coûté {cost}", "es": "Esta respuesta costó {cost}", "ur": "اس جواب کی لاگت {cost}", "ar": "تكلفة هذا الرد {cost}"},
    "cost.tokens": {"en": "{prompt} input + {completion} output tokens", "de": "{prompt} Eingabe- + {completion} Ausgabe-Tokens", "fr": "{prompt} jetons d'entrée + {completion} de sortie", "es": "{prompt} tokens de entrada + {completion} de salida", "ur": "{prompt} ان پٹ + {completion} آؤٹ پٹ ٹوکن", "ar": "{prompt} رمز إدخال + {completion} رمز إخراج"},
    "cost.reasoning": {"en": "({reasoning} of them reasoning)", "de": "(davon {reasoning} Denk-Tokens)", "fr": "(dont {reasoning} de raisonnement)", "es": "({reasoning} de ellos de razonamiento)", "ur": "(جن میں سے {reasoning} سوچ کے)", "ar": "(منها {reasoning} للتفكير)"},
    "dev.prices": {
        "en": "Live prices for `{model}`: ${prompt} / 1M input · ${completion} / 1M output tokens (reasoning is billed as output).",
        "de": "Aktuelle Preise für `{model}`: ${prompt} / 1 Mio. Eingabe · ${completion} / 1 Mio. Ausgabe-Tokens (Denken zählt als Ausgabe).",
        "fr": "Prix actuels pour `{model}` : ${prompt} / 1 M en entrée · ${completion} / 1 M jetons en sortie (le raisonnement est facturé en sortie).",
        "es": "Precios actuales de `{model}`: ${prompt} / 1 M de entrada · ${completion} / 1 M tokens de salida (el razonamiento se cobra como salida).",
        "ur": "`{model}` کی موجودہ قیمتیں: ${prompt} / 10 لاکھ ان پٹ · ${completion} / 10 لاکھ آؤٹ پٹ ٹوکن (سوچ کو آؤٹ پٹ کے طور پر شمار کیا جاتا ہے)۔",
        "ar": "الأسعار الحالية لـ `{model}`: ${prompt} لكل مليون رمز إدخال · ${completion} لكل مليون رمز إخراج (يُحتسب التفكير كإخراج).",
    },
    "dev.prices_unavailable": {
        "en": "Live prices unavailable right now; costs shown are OpenRouter's reported figures.",
        "de": "Aktuelle Preise derzeit nicht verfügbar; angezeigte Kosten sind die von OpenRouter gemeldeten Werte.",
        "fr": "Prix actuels indisponibles ; les coûts affichés sont ceux communiqués par OpenRouter.",
        "es": "Precios actuales no disponibles; los costes mostrados son los que informa OpenRouter.",
        "ur": "موجودہ قیمتیں ابھی دستیاب نہیں؛ دکھائی گئی لاگت OpenRouter کی رپورٹ کردہ ہے۔",
        "ar": "الأسعار الحالية غير متاحة الآن؛ التكاليف المعروضة هي الأرقام التي أبلغ عنها OpenRouter.",
    },
    "dev.temperature": {"en": "Temperature", "de": "Temperatur", "fr": "Température", "es": "Temperatura", "ur": "ٹمپریچر", "ar": "درجة الحرارة"},
    "dev.usage": {"en": "Session usage", "de": "Nutzung in dieser Sitzung", "fr": "Utilisation de la session", "es": "Uso de la sesión", "ur": "سیشن کا استعمال", "ar": "استخدام الجلسة"},
    "dev.requests": {"en": "Requests", "de": "Anfragen", "fr": "Requêtes", "es": "Solicitudes", "ur": "درخواستیں", "ar": "الطلبات"},
    "dev.tokens": {"en": "Tokens", "de": "Tokens", "fr": "Jetons", "es": "Tokens", "ur": "ٹوکن", "ar": "الرموز"},
    "dev.cost": {"en": "Cost (USD)", "de": "Kosten (USD)", "fr": "Coût (USD)", "es": "Coste (USD)", "ur": "لاگت (USD)", "ar": "التكلفة (USD)"},

    # --- Prompt techniques --------------------------------------------------
    "technique.zero_shot": {"en": "Zero-shot", "de": "Zero-Shot", "fr": "Zero-shot", "es": "Zero-shot", "ur": "زیرو شاٹ", "ar": "بدون أمثلة (Zero-shot)"},
    "technique.few_shot": {"en": "Few-shot", "de": "Few-Shot", "fr": "Few-shot", "es": "Few-shot", "ur": "فیو شاٹ", "ar": "بأمثلة قليلة (Few-shot)"},
    "technique.chain_of_thought": {"en": "Chain-of-Thought", "de": "Chain-of-Thought", "fr": "Chaîne de raisonnement", "es": "Cadena de razonamiento", "ur": "چین آف تھاٹ", "ar": "سلسلة التفكير"},
    "technique.role_persona": {"en": "Role / persona prompting", "de": "Rollen-/Persona-Prompting", "fr": "Prompt par rôle / persona", "es": "Prompt de rol / persona", "ur": "کردار / پرسونا پرامپٹ", "ar": "أوامر الدور / الشخصية"},
    "technique.structured_json": {"en": "Structured output (JSON)", "de": "Strukturierte Ausgabe (JSON)", "fr": "Sortie structurée (JSON)", "es": "Salida estructurada (JSON)", "ur": "منظم آؤٹ پٹ (JSON)", "ar": "إخراج منظم (JSON)"},
    "technique.combined": {"en": "Combined (JSON + few-shot + persona)", "de": "Kombiniert (JSON + Few-Shot + Persona)", "fr": "Combiné (JSON + few-shot + persona)", "es": "Combinado (JSON + few-shot + persona)", "ur": "مشترکہ (JSON + فیو شاٹ + پرسونا)", "ar": "مُركّب (JSON + أمثلة قليلة + شخصية)"},
    "technique_desc.zero_shot": {
        "en": "Plain task instructions with no examples; relies on the model's general knowledge.",
        "de": "Einfache Anweisungen ohne Beispiele; nutzt das Allgemeinwissen des Modells.",
        "fr": "Instructions simples sans exemples ; s'appuie sur les connaissances générales du modèle.",
        "es": "Instrucciones simples sin ejemplos; se basa en el conocimiento general del modelo.",
        "ur": "بغیر مثالوں کے سادہ ہدایات؛ ماڈل کے عمومی علم پر انحصار۔",
        "ar": "تعليمات بسيطة بلا أمثلة؛ تعتمد على المعرفة العامة للنموذج.",
    },
    "technique_desc.few_shot": {
        "en": "Adds a worked example of a question, a weak answer and high-quality feedback, so the model copies the style and depth.",
        "de": "Fügt ein Beispiel mit Frage, schwacher Antwort und hochwertigem Feedback hinzu, damit das Modell Stil und Tiefe übernimmt.",
        "fr": "Ajoute un exemple de question, de réponse faible et de retour de qualité pour que le modèle en reprenne le style et la profondeur.",
        "es": "Añade un ejemplo de pregunta, respuesta débil y comentario de calidad para que el modelo copie el estilo y la profundidad.",
        "ur": "ایک سوال، کمزور جواب اور معیاری رائے کی مثال شامل کرتا ہے تاکہ ماڈل وہی انداز اور گہرائی اپنائے۔",
        "ar": "يضيف مثالًا لسؤال وإجابة ضعيفة وملاحظات عالية الجودة ليحاكي النموذج الأسلوب والعمق.",
    },
    "technique_desc.chain_of_thought": {
        "en": "Asks the model to reason step by step with an explicit evaluation procedure before giving its answer.",
        "de": "Lässt das Modell Schritt für Schritt nach einem festen Bewertungsablauf denken, bevor es antwortet.",
        "fr": "Demande au modèle de raisonner étape par étape selon une procédure d'évaluation explicite avant de répondre.",
        "es": "Pide al modelo razonar paso a paso con un procedimiento de evaluación explícito antes de responder.",
        "ur": "ماڈل سے کہتا ہے کہ جواب دینے سے پہلے واضح طریقہ کار کے ساتھ قدم بہ قدم سوچے۔",
        "ar": "يطلب من النموذج التفكير خطوة بخطوة وفق إجراء تقييم واضح قبل الإجابة.",
    },
    "technique_desc.role_persona": {
        "en": "Gives the model a detailed expert identity (senior hiring manager) whose experience shapes the questions and feedback.",
        "de": "Gibt dem Modell eine detaillierte Expertenrolle (erfahrene Personalverantwortliche), die Fragen und Feedback prägt.",
        "fr": "Donne au modèle une identité d'expert (responsable du recrutement senior) qui façonne les questions et les retours.",
        "es": "Da al modelo una identidad experta (responsable de contratación sénior) que define las preguntas y los comentarios.",
        "ur": "ماڈل کو ایک تفصیلی ماہر کی شناخت (سینئر ہائرنگ مینیجر) دیتا ہے جس کا تجربہ سوالات اور رائے کو تشکیل دیتا ہے۔",
        "ar": "يمنح النموذج هوية خبير مفصلة (مدير توظيف أول) تشكّل خبرته الأسئلة والملاحظات.",
    },
    "technique_desc.structured_json": {
        "en": "Forces a strict JSON schema so the app can render and reuse the output reliably.",
        "de": "Erzwingt ein striktes JSON-Schema, damit die App die Ausgabe zuverlässig darstellen und weiterverwenden kann.",
        "fr": "Impose un schéma JSON strict pour que l'application affiche et réutilise la sortie de façon fiable.",
        "es": "Impone un esquema JSON estricto para que la app muestre y reutilice la salida de forma fiable.",
        "ur": "سخت JSON اسکیما لازم کرتا ہے تاکہ ایپ آؤٹ پٹ کو قابل اعتماد طریقے سے دکھا اور استعمال کر سکے۔",
        "ar": "يفرض مخطط JSON صارمًا حتى يتمكن التطبيق من عرض المخرجات وإعادة استخدامها بشكل موثوق.",
    },
    "technique_desc.combined": {
        "en": "Combines the expert persona (realistic questions), a worked example (feedback depth and score calibration) and the strict JSON schema (reliable rendering).",
        "de": "Kombiniert die Expertenrolle (realistische Fragen), ein ausgearbeitetes Beispiel (Tiefe des Feedbacks und Kalibrierung der Bewertung) und das strikte JSON-Schema (zuverlässige Darstellung).",
        "fr": "Combine l'identité d'expert (questions réalistes), un exemple travaillé (profondeur des retours et calibrage des notes) et le schéma JSON strict (affichage fiable).",
        "es": "Combina la identidad experta (preguntas realistas), un ejemplo resuelto (profundidad de los comentarios y calibración de la puntuación) y el esquema JSON estricto (visualización fiable).",
        "ur": "ماہر کی شناخت (حقیقت پسندانہ سوالات)، ایک حل شدہ مثال (رائے کی گہرائی اور اسکور کی درستگی) اور سخت JSON اسکیما (قابل اعتماد ڈسپلے) کو یکجا کرتا ہے۔",
        "ar": "يجمع بين هوية الخبير (أسئلة واقعية) ومثال محلول (عمق الملاحظات ومعايرة الدرجات) ومخطط JSON الصارم (عرض موثوق).",
    },

    # --- Prompt lab ---------------------------------------------------------
    "lab.caption_prompts": {
        "en": "Run the JD analysis with several system prompts on the same job description and compare quality, tokens, cost and speed. Each prompt is one paid API call.",
        "de": "Führen Sie die Analyse mit mehreren System-Prompts für dieselbe Stellenbeschreibung aus und vergleichen Sie Qualität, Tokens, Kosten und Geschwindigkeit. Jeder Prompt ist ein kostenpflichtiger API-Aufruf.",
        "fr": "Lancez l'analyse avec plusieurs prompts système sur la même offre et comparez qualité, jetons, coût et vitesse. Chaque prompt est un appel API payant.",
        "es": "Ejecute el análisis con varios prompts del sistema sobre la misma oferta y compare calidad, tokens, coste y velocidad. Cada prompt es una llamada de pago a la API.",
        "ur": "ایک ہی ملازمت کی تفصیل پر کئی سسٹم پرامپٹس سے تجزیہ چلائیں اور معیار، ٹوکن، لاگت اور رفتار کا موازنہ کریں۔ ہر پرامپٹ ایک ادائیگی والی API کال ہے۔",
        "ar": "شغّل التحليل بعدة أوامر نظام على وصف الوظيفة نفسه وقارن الجودة والرموز والتكلفة والسرعة. كل أمر هو استدعاء API مدفوع.",
    },
    "lab.caption_settings": {
        "en": "Run the JD analysis with one system prompt at several reasoning efforts and compare quality, tokens (incl. hidden reasoning tokens), cost and speed. Each run is one paid API call.",
        "de": "Führen Sie die Analyse mit einem System-Prompt bei mehreren Denkaufwand-Stufen aus und vergleichen Sie Qualität, Tokens (inkl. versteckter Denk-Tokens), Kosten und Geschwindigkeit. Jeder Lauf ist ein kostenpflichtiger API-Aufruf.",
        "fr": "Lancez l'analyse avec un seul prompt système à plusieurs niveaux d'effort de raisonnement et comparez qualité, jetons (y compris les jetons de raisonnement cachés), coût et vitesse. Chaque exécution est un appel API payant.",
        "es": "Ejecute el análisis con un solo prompt del sistema en varios niveles de esfuerzo de razonamiento y compare calidad, tokens (incluidos los tokens de razonamiento ocultos), coste y velocidad. Cada ejecución es una llamada de pago a la API.",
        "ur": "ایک سسٹم پرامپٹ سے سوچ بچار کی مختلف سطحوں پر تجزیہ چلائیں اور معیار، ٹوکن (بشمول پوشیدہ سوچ کے ٹوکن)، لاگت اور رفتار کا موازنہ کریں۔ ہر رن ایک ادائیگی والی API کال ہے۔",
        "ar": "شغّل التحليل بأمر نظام واحد عند عدة مستويات تفكير وقارن الجودة والرموز (بما فيها رموز التفكير المخفية) والتكلفة والسرعة. كل تشغيل هو استدعاء API مدفوع.",
    },
    "lab.mode": {"en": "Compare", "de": "Vergleichen", "fr": "Comparer", "es": "Comparar", "ur": "موازنہ", "ar": "قارن"},
    "lab.mode.prompts": {"en": "Prompts", "de": "Prompts", "fr": "Prompts", "es": "Prompts", "ur": "پرامپٹس", "ar": "الأوامر"},
    "lab.mode.settings": {"en": "Reasoning effort", "de": "Denkaufwand", "fr": "Effort de raisonnement", "es": "Esfuerzo de razonamiento", "ur": "سوچ بچار کی سطح", "ar": "مستوى التفكير"},
    "lab.prompt": {"en": "System prompt", "de": "System-Prompt", "fr": "Prompt système", "es": "Prompt del sistema", "ur": "سسٹم پرامپٹ", "ar": "أمر النظام"},
    "lab.col_reasoning": {"en": "Reasoning tokens", "de": "Denk-Tokens", "fr": "Jetons de raisonnement", "es": "Tokens de razonamiento", "ur": "سوچ کے ٹوکن", "ar": "رموز التفكير"},
    "lab.prompts": {"en": "Prompts to compare", "de": "Zu vergleichende Prompts", "fr": "Prompts à comparer", "es": "Prompts a comparar", "ur": "موازنے کے لیے پرامپٹس", "ar": "الأوامر المراد مقارنتها"},
    "lab.run": {"en": "Run comparison", "de": "Vergleich starten", "fr": "Lancer la comparaison", "es": "Ejecutar comparación", "ur": "موازنہ چلائیں", "ar": "تشغيل المقارنة"},
    "lab.running": {"en": "Running…", "de": "Läuft…", "fr": "Exécution…", "es": "Ejecutando…", "ur": "چل رہا ہے…", "ar": "جارٍ التشغيل…"},
    "lab.progress": {"en": "Ran {i} of {n}", "de": "{i} von {n} ausgeführt", "fr": "{i} sur {n} exécutés", "es": "{i} de {n} ejecutados", "ur": "{n} میں سے {i} مکمل", "ar": "تم تشغيل {i} من {n}"},
    "lab.col_technique": {"en": "Technique", "de": "Technik", "fr": "Technique", "es": "Técnica", "ur": "تکنیک", "ar": "التقنية"},
    "lab.col_seconds": {"en": "Seconds", "de": "Sekunden", "fr": "Secondes", "es": "Segundos", "ur": "سیکنڈ", "ar": "ثوانٍ"},
    "lab.col_runs": {"en": "Runs", "de": "Durchläufe", "fr": "Exécutions", "es": "Ejecuciones", "ur": "رنز", "ar": "عدد التشغيلات"},
    "lab.col_judge_cost": {"en": "Judge cost", "de": "Kosten Bewerter", "fr": "Coût de l'évaluateur", "es": "Coste del evaluador", "ur": "جج کی لاگت", "ar": "تكلفة المُقيِّم"},
    "lab.judge": {"en": "Score with LLM judge", "de": "Mit LLM-Bewerter benoten", "fr": "Noter avec un évaluateur LLM", "es": "Puntuar con un evaluador LLM", "ur": "ایل ایل ایم جج سے اسکور کریں", "ar": "التقييم بواسطة نموذج لغوي مُقيِّم"},
    "lab.judge_help": {
        "en": "After each analysis, `{model}` scores it 1–5 for relevance, depth and structure, with a reason. It doesn't know which prompt or setting produced the analysis. Each judged run is one extra call.",
        "de": "Nach jeder Analyse bewertet `{model}` sie mit 1–5 für Relevanz, Tiefe und Struktur, jeweils mit Begründung. Der Bewerter weiß nicht, welcher Prompt oder welche Einstellung die Analyse erzeugt hat. Jeder bewertete Durchlauf ist ein zusätzlicher Aufruf.",
        "fr": "Après chaque analyse, `{model}` la note de 1 à 5 en pertinence, profondeur et structure, avec une justification. Il ne sait pas quel prompt ou réglage a produit l'analyse. Chaque exécution notée ajoute un appel.",
        "es": "Tras cada análisis, `{model}` lo puntúa de 1 a 5 en relevancia, profundidad y estructura, con una justificación. No sabe qué prompt o ajuste generó el análisis. Cada ejecución evaluada es una llamada adicional.",
        "ur": "ہر تجزیے کے بعد `{model}` اسے مطابقت، گہرائی اور ساخت پر 1 سے 5 تک وجہ کے ساتھ اسکور دیتا ہے۔ اسے معلوم نہیں ہوتا کہ تجزیہ کس پرامپٹ یا سیٹنگ سے بنا۔ ہر جانچا گیا رن ایک اضافی کال ہے۔",
        "ar": "بعد كل تحليل، يقيّمه `{model}` من 1 إلى 5 في الصلة والعمق والبنية مع ذكر السبب. لا يعرف المُقيِّم أي أمر أو إعداد أنتج التحليل. كل تشغيل يتم تقييمه يضيف استدعاءً واحدًا.",
    },
    "lab.runs": {"en": "Runs per option", "de": "Durchläufe pro Option", "fr": "Exécutions par option", "es": "Ejecuciones por opción", "ur": "ہر آپشن کے رنز", "ar": "عدد التشغيلات لكل خيار"},
    "lab.runs_help": {
        "en": "Outputs vary between runs. Several runs per option give an average instead of a single sample. With a seed set in the sidebar, run 1 uses the seed, run 2 the seed + 1, and so on: runs still differ, but the whole comparison can be repeated.",
        "de": "Ausgaben variieren zwischen Durchläufen. Mehrere Durchläufe pro Option ergeben einen Durchschnitt statt einer Einzelprobe. Ist in der Seitenleiste ein Seed gesetzt, nutzt Durchlauf 1 den Seed, Durchlauf 2 den Seed + 1 usw.: Die Durchläufe unterscheiden sich, aber der ganze Vergleich ist wiederholbar.",
        "fr": "Les résultats varient d'une exécution à l'autre. Plusieurs exécutions par option donnent une moyenne plutôt qu'un seul échantillon. Si une graine (seed) est définie dans la barre latérale, l'exécution 1 utilise la graine, l'exécution 2 la graine + 1, etc. : les exécutions diffèrent, mais toute la comparaison est reproductible.",
        "es": "Los resultados varían entre ejecuciones. Varias ejecuciones por opción dan una media en lugar de una sola muestra. Con una semilla (seed) definida en la barra lateral, la ejecución 1 usa la semilla, la 2 la semilla + 1, etc.: las ejecuciones siguen siendo distintas, pero toda la comparación se puede repetir.",
        "ur": "ہر رن میں نتائج مختلف ہوتے ہیں۔ ہر آپشن کے کئی رنز ایک نمونے کے بجائے اوسط دیتے ہیں۔ اگر سائیڈ بار میں سیڈ مقرر ہو تو رن 1 سیڈ استعمال کرتا ہے، رن 2 سیڈ + 1، وغیرہ: رنز پھر بھی مختلف رہتے ہیں، لیکن پورا موازنہ دہرایا جا سکتا ہے۔",
        "ar": "تختلف النتائج بين التشغيلات. تعطي عدة تشغيلات لكل خيار متوسطًا بدلًا من عيّنة واحدة. عند ضبط قيمة البذرة (seed) في الشريط الجانبي، يستخدم التشغيل 1 البذرة، والتشغيل 2 البذرة + 1، وهكذا: تبقى التشغيلات مختلفة، لكن يمكن تكرار المقارنة كاملة.",
    },
    "lab.calls": {"en": "This comparison makes {n} LLM calls.", "de": "Dieser Vergleich macht {n} LLM-Aufrufe.", "fr": "Cette comparaison effectue {n} appels au LLM.", "es": "Esta comparación hace {n} llamadas al LLM.", "ur": "یہ موازنہ {n} ایل ایل ایم کالز کرے گا۔", "ar": "تُجري هذه المقارنة {n} استدعاءً للنموذج."},
    "lab.over_limit": {
        "en": "This comparison needs {n} calls, but only {left} are left in this session. Choose fewer options or runs.",
        "de": "Dieser Vergleich braucht {n} Aufrufe, in dieser Sitzung sind aber nur noch {left} übrig. Wählen Sie weniger Optionen oder Durchläufe.",
        "fr": "Cette comparaison nécessite {n} appels, mais il n'en reste que {left} dans cette session. Choisissez moins d'options ou d'exécutions.",
        "es": "Esta comparación necesita {n} llamadas, pero solo quedan {left} en esta sesión. Elija menos opciones o ejecuciones.",
        "ur": "اس موازنے کے لیے {n} کالز درکار ہیں، لیکن اس سیشن میں صرف {left} باقی ہیں۔ کم آپشنز یا رنز منتخب کریں۔",
        "ar": "تحتاج هذه المقارنة إلى {n} استدعاءً، لكن لم يتبقَّ في هذه الجلسة سوى {left}. اختر خيارات أو تشغيلات أقل.",
    },
    "lab.averages": {"en": "Values are averages over the runs.", "de": "Die Werte sind Durchschnitte über die Durchläufe.", "fr": "Les valeurs sont des moyennes sur les exécutions.", "es": "Los valores son medias de las ejecuciones.", "ur": "اقدار رنز کی اوسط ہیں۔", "ar": "القيم متوسطات عبر التشغيلات."},
    "lab.judge_caption": {
        "en": "Scores (1–5) from the LLM judge `{model}`. An automatic estimate: compare them with your own reading before you rely on them.",
        "de": "Bewertungen (1–5) vom LLM-Bewerter `{model}`. Eine automatische Schätzung: Vergleichen Sie sie mit Ihrem eigenen Eindruck, bevor Sie sich darauf verlassen.",
        "fr": "Notes (1–5) de l'évaluateur LLM `{model}`. Une estimation automatique : comparez-les avec votre propre lecture avant de vous y fier.",
        "es": "Puntuaciones (1–5) del evaluador LLM `{model}`. Una estimación automática: compárelas con su propia lectura antes de confiar en ellas.",
        "ur": "ایل ایل ایم جج `{model}` کے اسکور (1–5)۔ یہ خودکار اندازہ ہے: ان پر بھروسہ کرنے سے پہلے اپنی رائے سے موازنہ کریں۔",
        "ar": "درجات (1–5) من النموذج المُقيِّم `{model}`. هذا تقدير آلي: قارنه بقراءتك الخاصة قبل الاعتماد عليه.",
    },
    "lab.judge_title": {"en": "Judge's assessment", "de": "Einschätzung des Bewerters", "fr": "Avis de l'évaluateur", "es": "Valoración del evaluador", "ur": "جج کا جائزہ", "ar": "تقييم المُقيِّم"},
    "lab.run_n": {"en": "Run {i}", "de": "Durchlauf {i}", "fr": "Exécution {i}", "es": "Ejecución {i}", "ur": "رن {i}", "ar": "التشغيل {i}"},
    "lab.record": {
        "en": "Record your conclusions in docs/prompt-experiments.md.",
        "de": "Halten Sie Ihre Schlussfolgerungen in docs/prompt-experiments.md fest.",
        "fr": "Notez vos conclusions dans docs/prompt-experiments.md.",
        "es": "Anote sus conclusiones en docs/prompt-experiments.md.",
        "ur": "اپنے نتائج docs/prompt-experiments.md میں لکھیں۔",
        "ar": "سجّل استنتاجاتك في docs/prompt-experiments.md.",
    },

    # --- Field names used in validation messages -----------------------------
    "field.input": {"en": "Input", "de": "Eingabe", "fr": "La saisie", "es": "La entrada", "ur": "اندراج", "ar": "الإدخال"},
    "field.jd": {"en": "Job description", "de": "Stellenbeschreibung", "fr": "L'offre d'emploi", "es": "La oferta", "ur": "ملازمت کی تفصیل", "ar": "وصف الوظيفة"},
    "field.answer": {"en": "Answer", "de": "Antwort", "fr": "La réponse", "es": "La respuesta", "ur": "جواب", "ar": "الإجابة"},
    "field.analysis": {"en": "Analysis", "de": "Analyse", "fr": "L'analyse", "es": "El análisis", "ur": "تجزیہ", "ar": "التحليل"},

    # --- Errors: security ---------------------------------------------------
    "err.empty": {"en": "{field} is empty.", "de": "{field} ist leer.", "fr": "{field} est vide.", "es": "{field} está vacía.", "ur": "{field} خالی ہے۔", "ar": "{field} فارغ."},
    "err.too_short": {
        "en": "{field} is too short (minimum {min} characters).",
        "de": "{field} ist zu kurz (mindestens {min} Zeichen).",
        "fr": "{field} est trop courte (minimum {min} caractères).",
        "es": "{field} es demasiado corta (mínimo {min} caracteres).",
        "ur": "{field} بہت مختصر ہے (کم از کم {min} حروف)۔",
        "ar": "{field} قصير جدًا (الحد الأدنى {min} حرفًا).",
    },
    "err.too_long": {
        "en": "{field} is too long ({length} characters, maximum {max}).",
        "de": "{field} ist zu lang ({length} Zeichen, maximal {max}).",
        "fr": "{field} est trop longue ({length} caractères, maximum {max}).",
        "es": "{field} es demasiado larga ({length} caracteres, máximo {max}).",
        "ur": "{field} بہت طویل ہے ({length} حروف، زیادہ سے زیادہ {max})۔",
        "ar": "{field} طويل جدًا ({length} حرفًا، الحد الأقصى {max}).",
    },
    "err.injection": {
        "en": "Your message looks like it tries to change the assistant's instructions, so it was blocked. Please rephrase it as normal interview content.",
        "de": "Ihre Nachricht scheint die Anweisungen des Assistenten ändern zu wollen und wurde deshalb blockiert. Bitte formulieren Sie sie als normalen Interviewinhalt.",
        "fr": "Votre message semble vouloir modifier les instructions de l'assistant, il a donc été bloqué. Reformulez-le comme un contenu d'entretien normal.",
        "es": "Su mensaje parece intentar cambiar las instrucciones del asistente, así que se ha bloqueado. Reformúlelo como contenido normal de entrevista.",
        "ur": "آپ کا پیغام اسسٹنٹ کی ہدایات بدلنے کی کوشش لگتا ہے، اس لیے روک دیا گیا۔ براہ کرم اسے عام انٹرویو کے مواد کی طرح دوبارہ لکھیں۔",
        "ar": "يبدو أن رسالتك تحاول تغيير تعليمات المساعد، لذلك تم حظرها. يرجى إعادة صياغتها كمحتوى مقابلة عادي.",
    },
    "err.not_jd": {
        "en": "This doesn't look like a job description. Paste the full job posting (role, responsibilities, requirements).",
        "de": "Das sieht nicht nach einer Stellenbeschreibung aus. Fügen Sie die vollständige Anzeige ein (Rolle, Aufgaben, Anforderungen).",
        "fr": "Cela ne ressemble pas à une offre d'emploi. Collez l'annonce complète (poste, missions, exigences).",
        "es": "Esto no parece una oferta de empleo. Pegue el anuncio completo (puesto, responsabilidades, requisitos).",
        "ur": "یہ ملازمت کی تفصیل نہیں لگتی۔ مکمل اشتہار پیسٹ کریں (عہدہ، ذمہ داریاں، تقاضے)۔",
        "ar": "لا يبدو هذا وصفًا لوظيفة. الصق الإعلان كاملًا (الدور، المسؤوليات، المتطلبات).",
    },
    "err.rate_requests": {
        "en": "You've reached the request limit for this session. Refresh the page to start a new one.",
        "de": "Sie haben das Anfragelimit dieser Sitzung erreicht. Laden Sie die Seite neu, um eine neue zu starten.",
        "fr": "Vous avez atteint la limite de requêtes de cette session. Actualisez la page pour en démarrer une nouvelle.",
        "es": "Ha alcanzado el límite de solicitudes de esta sesión. Recargue la página para empezar una nueva.",
        "ur": "آپ اس سیشن کی درخواستوں کی حد تک پہنچ گئے ہیں۔ نیا سیشن شروع کرنے کے لیے صفحہ ریفریش کریں۔",
        "ar": "لقد بلغت حد الطلبات لهذه الجلسة. حدّث الصفحة لبدء جلسة جديدة.",
    },
    "err.rate_tokens": {
        "en": "You've reached the token limit for this session. Refresh the page to start a new one.",
        "de": "Sie haben das Token-Limit dieser Sitzung erreicht. Laden Sie die Seite neu, um eine neue zu starten.",
        "fr": "Vous avez atteint la limite de jetons de cette session. Actualisez la page pour en démarrer une nouvelle.",
        "es": "Ha alcanzado el límite de tokens de esta sesión. Recargue la página para empezar una nueva.",
        "ur": "آپ اس سیشن کی ٹوکن حد تک پہنچ گئے ہیں۔ نیا سیشن شروع کرنے کے لیے صفحہ ریفریش کریں۔",
        "ar": "لقد بلغت حد الرموز لهذه الجلسة. حدّث الصفحة لبدء جلسة جديدة.",
    },
    "refusal": {
        "en": "Sorry, I can't help with that. I can only help you prepare for job interviews.",
        "de": "Dabei kann ich leider nicht helfen. Ich kann Ihnen nur bei der Vorbereitung auf Vorstellungsgespräche helfen.",
        "fr": "Désolé, je ne peux pas vous aider avec cela. Je peux seulement vous aider à préparer vos entretiens d'embauche.",
        "es": "Lo siento, no puedo ayudarle con eso. Solo puedo ayudarle a preparar entrevistas de trabajo.",
        "ur": "معذرت، میں اس میں مدد نہیں کر سکتا۔ میں صرف ملازمت کے انٹرویو کی تیاری میں مدد کر سکتا ہوں۔",
        "ar": "عذرًا، لا أستطيع المساعدة في ذلك. يمكنني فقط مساعدتك في التحضير لمقابلات العمل.",
    },

    # --- Errors: file upload ------------------------------------------------
    "err.file_type": {"en": "Unsupported file type. Please upload {allowed}.", "de": "Nicht unterstützter Dateityp. Bitte laden Sie {allowed} hoch.", "fr": "Type de fichier non pris en charge. Importez {allowed}.", "es": "Tipo de archivo no admitido. Suba {allowed}.", "ur": "یہ فائل قسم قابل قبول نہیں۔ براہ کرم {allowed} اپ لوڈ کریں۔", "ar": "نوع الملف غير مدعوم. يرجى رفع {allowed}."},
    "err.file_empty": {"en": "The uploaded file is empty.", "de": "Die hochgeladene Datei ist leer.", "fr": "Le fichier importé est vide.", "es": "El archivo subido está vacío.", "ur": "اپ لوڈ کی گئی فائل خالی ہے۔", "ar": "الملف المرفوع فارغ."},
    "err.file_too_large": {"en": "The file is too large (maximum {mb} MB).", "de": "Die Datei ist zu groß (maximal {mb} MB).", "fr": "Le fichier est trop volumineux (maximum {mb} Mo).", "es": "El archivo es demasiado grande (máximo {mb} MB).", "ur": "فائل بہت بڑی ہے (زیادہ سے زیادہ {mb} MB)۔", "ar": "الملف كبير جدًا (الحد الأقصى {mb} ميغابايت)."},
    "err.file_mismatch": {"en": "The file content does not match the .{ext} extension.", "de": "Der Dateiinhalt passt nicht zur Endung .{ext}.", "fr": "Le contenu du fichier ne correspond pas à l'extension .{ext}.", "es": "El contenido del archivo no coincide con la extensión .{ext}.", "ur": "فائل کا مواد ‎.{ext} ایکسٹینشن سے مطابقت نہیں رکھتا۔", "ar": "محتوى الملف لا يطابق الامتداد ‎.{ext}."},
    "err.file_unreadable": {"en": "The file could not be read. Try pasting the text instead.", "de": "Die Datei konnte nicht gelesen werden. Fügen Sie den Text stattdessen ein.", "fr": "Le fichier n'a pas pu être lu. Collez plutôt le texte.", "es": "No se pudo leer el archivo. Pruebe a pegar el texto.", "ur": "فائل پڑھی نہیں جا سکی۔ اس کے بجائے متن پیسٹ کریں۔", "ar": "تعذّرت قراءة الملف. جرّب لصق النص بدلًا من ذلك."},
    "err.file_no_text": {"en": "No text found in the file (it may be a scanned image). Try pasting the text instead.", "de": "Kein Text in der Datei gefunden (eventuell ein Scan). Fügen Sie den Text stattdessen ein.", "fr": "Aucun texte trouvé dans le fichier (il s'agit peut-être d'une image scannée). Collez plutôt le texte.", "es": "No se encontró texto en el archivo (puede ser una imagen escaneada). Pruebe a pegar el texto.", "ur": "فائل میں کوئی متن نہیں ملا (شاید اسکین شدہ تصویر ہے)۔ اس کے بجائے متن پیسٹ کریں۔", "ar": "لم يُعثر على نص في الملف (قد يكون صورة ممسوحة ضوئيًا). جرّب لصق النص بدلًا من ذلك."},
    "err.encoding": {"en": "The text file encoding is not supported. Save it as UTF-8.", "de": "Die Kodierung der Textdatei wird nicht unterstützt. Speichern Sie sie als UTF-8.", "fr": "L'encodage du fichier texte n'est pas pris en charge. Enregistrez-le en UTF-8.", "es": "La codificación del archivo de texto no es compatible. Guárdelo como UTF-8.", "ur": "ٹیکسٹ فائل کی انکوڈنگ قابل قبول نہیں۔ اسے UTF-8 میں محفوظ کریں۔", "ar": "ترميز الملف النصي غير مدعوم. احفظه بترميز UTF-8."},
    "err.pdf_encrypted": {"en": "The PDF is password-protected.", "de": "Die PDF ist passwortgeschützt.", "fr": "Le PDF est protégé par un mot de passe.", "es": "El PDF está protegido con contraseña.", "ur": "یہ PDF پاس ورڈ سے محفوظ ہے۔", "ar": "ملف PDF محمي بكلمة مرور."},

    # --- Errors: LLM client -------------------------------------------------
    "err.no_key": {"en": "No OpenRouter API key found. Add OPENROUTER_API_KEY to the .env file.", "de": "Kein OpenRouter-API-Schlüssel gefunden. Tragen Sie OPENROUTER_API_KEY in die .env-Datei ein.", "fr": "Aucune clé API OpenRouter trouvée. Ajoutez OPENROUTER_API_KEY au fichier .env.", "es": "No se encontró la clave de API de OpenRouter. Añada OPENROUTER_API_KEY al archivo .env.", "ur": "OpenRouter API کلید نہیں ملی۔ ‎.env فائل میں OPENROUTER_API_KEY شامل کریں۔", "ar": "لم يُعثر على مفتاح OpenRouter API. أضف OPENROUTER_API_KEY إلى ملف ‎.env."},
    "err.model_not_allowed": {"en": "Model '{model}' is not on the allowed list.", "de": "Das Modell '{model}' ist nicht erlaubt.", "fr": "Le modèle « {model} » n'est pas autorisé.", "es": "El modelo «{model}» no está permitido.", "ur": "ماڈل '{model}' اجازت شدہ فہرست میں نہیں ہے۔", "ar": "النموذج '{model}' غير مسموح به."},
    "err.auth": {"en": "The OpenRouter API key was rejected. Check your .env file.", "de": "Der OpenRouter-API-Schlüssel wurde abgelehnt. Prüfen Sie Ihre .env-Datei.", "fr": "La clé API OpenRouter a été refusée. Vérifiez votre fichier .env.", "es": "La clave de API de OpenRouter fue rechazada. Revise su archivo .env.", "ur": "OpenRouter API کلید مسترد ہو گئی۔ اپنی ‎.env فائل چیک کریں۔", "ar": "تم رفض مفتاح OpenRouter API. تحقّق من ملف ‎.env."},
    "err.rate_limit": {"en": "OpenRouter rate limit reached. Wait a moment and retry.", "de": "OpenRouter-Ratenlimit erreicht. Warten Sie kurz und versuchen Sie es erneut.", "fr": "Limite de débit OpenRouter atteinte. Patientez un instant et réessayez.", "es": "Se alcanzó el límite de OpenRouter. Espere un momento y vuelva a intentarlo.", "ur": "OpenRouter کی حد پوری ہو گئی۔ تھوڑا انتظار کر کے دوبارہ کوشش کریں۔", "ar": "تم بلوغ حد الطلبات في OpenRouter. انتظر قليلًا وأعد المحاولة."},
    "err.timeout": {"en": "The model took too long to respond. Please retry.", "de": "Das Modell hat zu lange gebraucht. Bitte versuchen Sie es erneut.", "fr": "Le modèle a mis trop de temps à répondre. Réessayez.", "es": "El modelo tardó demasiado en responder. Vuelva a intentarlo.", "ur": "ماڈل نے جواب دینے میں بہت دیر لگائی۔ دوبارہ کوشش کریں۔", "ar": "استغرق النموذج وقتًا طويلًا للرد. يرجى إعادة المحاولة."},
    "err.api": {"en": "The AI service returned an error. Please retry.", "de": "Der KI-Dienst hat einen Fehler gemeldet. Bitte versuchen Sie es erneut.", "fr": "Le service d'IA a renvoyé une erreur. Réessayez.", "es": "El servicio de IA devolvió un error. Vuelva a intentarlo.", "ur": "اے آئی سروس نے خرابی بتائی۔ دوبارہ کوشش کریں۔", "ar": "أعادت خدمة الذكاء الاصطناعي خطأً. يرجى إعادة المحاولة."},
    "err.empty_response": {"en": "The model returned an empty response. Please retry.", "de": "Das Modell hat eine leere Antwort geliefert. Bitte versuchen Sie es erneut.", "fr": "Le modèle a renvoyé une réponse vide. Réessayez.", "es": "El modelo devolvió una respuesta vacía. Vuelva a intentarlo.", "ur": "ماڈل نے خالی جواب دیا۔ دوبارہ کوشش کریں۔", "ar": "أعاد النموذج ردًا فارغًا. يرجى إعادة المحاولة."},
    "err.no_text": {"en": "The model returned no text (it may have used all tokens on reasoning). Try again or raise max tokens.", "de": "Das Modell hat keinen Text geliefert (eventuell alle Tokens fürs Denken verbraucht). Versuchen Sie es erneut oder erhöhen Sie die max. Tokens.", "fr": "Le modèle n'a renvoyé aucun texte (il a peut-être utilisé tous ses jetons pour réfléchir). Réessayez ou augmentez les jetons max.", "es": "El modelo no devolvió texto (puede que gastara todos los tokens en razonar). Vuelva a intentarlo o suba los tokens máx.", "ur": "ماڈل نے کوئی متن نہیں دیا (شاید تمام ٹوکن سوچنے میں استعمال ہو گئے)۔ دوبارہ کوشش کریں یا زیادہ سے زیادہ ٹوکن بڑھائیں۔", "ar": "لم يُعد النموذج أي نص (ربما استهلك كل الرموز في التفكير). أعد المحاولة أو زِد الحد الأقصى للرموز."},
    "err.truncated": {"en": "The answer got too long and was cut off. Please try again (developers: raise max tokens or lower reasoning effort).", "de": "Die Antwort wurde zu lang und abgeschnitten. Bitte versuchen Sie es erneut (Entwickler: max. Tokens erhöhen oder Denkaufwand senken).", "fr": "La réponse était trop longue et a été coupée. Réessayez (développeurs : augmentez les jetons max ou baissez l'effort de raisonnement).", "es": "La respuesta era demasiado larga y se cortó. Vuelva a intentarlo (desarrolladores: suba los tokens máx. o baje el esfuerzo de razonamiento).", "ur": "جواب بہت لمبا ہو گیا اور کٹ گیا۔ دوبارہ کوشش کریں (ڈویلپرز: زیادہ سے زیادہ ٹوکن بڑھائیں یا سوچ بچار کی سطح کم کریں)۔", "ar": "أصبحت الإجابة طويلة جدًا فاقتُطعت. يرجى المحاولة مرة أخرى (للمطورين: زِد الحد الأقصى للرموز أو خفّض مستوى التفكير)."},
    "err.invalid_json": {"en": "The model returned invalid JSON. Please try again.", "de": "Das Modell hat ungültiges JSON geliefert. Bitte versuchen Sie es erneut.", "fr": "Le modèle a renvoyé un JSON invalide. Réessayez.", "es": "El modelo devolvió un JSON no válido. Vuelva a intentarlo.", "ur": "ماڈل نے غلط JSON دیا۔ دوبارہ کوشش کریں۔", "ar": "أعاد النموذج JSON غير صالح. يرجى المحاولة مرة أخرى."},
    "busy.title": {"en": "Please wait", "de": "Bitte warten", "fr": "Veuillez patienter", "es": "Espere, por favor", "ur": "براہ کرم انتظار کریں", "ar": "يرجى الانتظار"},
    "busy.close": {"en": "Close", "de": "Schließen", "fr": "Fermer", "es": "Cerrar", "ur": "بند کریں", "ar": "إغلاق"},
    "err.generic": {"en": "Something went wrong. Please try again.", "de": "Etwas ist schiefgelaufen. Bitte versuchen Sie es erneut.", "fr": "Une erreur s'est produite. Réessayez.", "es": "Algo salió mal. Vuelva a intentarlo.", "ur": "کچھ غلط ہو گیا۔ دوبارہ کوشش کریں۔", "ar": "حدث خطأ ما. يرجى المحاولة مرة أخرى."},

    # --- Rendered JSON output headings --------------------------------------
    "md.role_summary": {"en": "Role summary", "de": "Rollenübersicht", "fr": "Résumé du poste", "es": "Resumen del puesto", "ur": "عہدے کا خلاصہ", "ar": "ملخص الدور"},
    "md.seniority": {"en": "Seniority", "de": "Erfahrungsstufe", "fr": "Niveau", "es": "Nivel", "ur": "سینیارٹی", "ar": "مستوى الأقدمية"},
    "md.key_skills": {"en": "Key skills", "de": "Wichtige Fähigkeiten", "fr": "Compétences clés", "es": "Habilidades clave", "ur": "اہم مہارتیں", "ar": "المهارات الأساسية"},
    "md.focus_areas": {"en": "Focus areas", "de": "Schwerpunkte", "fr": "Axes principaux", "es": "Áreas de enfoque", "ur": "توجہ کے شعبے", "ar": "مجالات التركيز"},
    "md.technical_questions": {"en": "Likely technical questions", "de": "Wahrscheinliche Fachfragen", "fr": "Questions techniques probables", "es": "Preguntas técnicas probables", "ur": "متوقع تکنیکی سوالات", "ar": "الأسئلة التقنية المتوقعة"},
    "md.behavioural_questions": {"en": "Likely behavioural questions", "de": "Wahrscheinliche Verhaltensfragen", "fr": "Questions comportementales probables", "es": "Preguntas de comportamiento probables", "ur": "رویے سے متعلق متوقع سوالات", "ar": "الأسئلة السلوكية المتوقعة"},
    "md.skill_gaps": {"en": "Skill gaps to prepare", "de": "Lücken zur Vorbereitung", "fr": "Lacunes à combler", "es": "Carencias a preparar", "ur": "تیاری کے لیے کمزور پہلو", "ar": "فجوات المهارات للتحضير"},
    "md.ask_interviewer": {"en": "Questions to ask the interviewer", "de": "Fragen an die Interviewer", "fr": "Questions à poser au recruteur", "es": "Preguntas para el entrevistador", "ur": "انٹرویو لینے والے سے پوچھنے کے سوالات", "ar": "أسئلة لطرحها على المُحاوِر"},
    "md.strategy": {"en": "Preparation strategy", "de": "Vorbereitungsstrategie", "fr": "Stratégie de préparation", "es": "Estrategia de preparación", "ur": "تیاری کی حکمت عملی", "ar": "استراتيجية التحضير"},
    "md.score": {"en": "Score", "de": "Bewertung", "fr": "Note", "es": "Puntuación", "ur": "اسکور", "ar": "التقييم"},
    "md.strengths": {"en": "Strengths", "de": "Stärken", "fr": "Points forts", "es": "Fortalezas", "ur": "خوبیاں", "ar": "نقاط القوة"},
    "md.improvements": {"en": "To improve", "de": "Verbesserungen", "fr": "À améliorer", "es": "A mejorar", "ur": "بہتری کی ضرورت", "ar": "ما يجب تحسينه"},
    "md.better_answer": {"en": "Stronger answer", "de": "Bessere Antwort", "fr": "Meilleure réponse", "es": "Respuesta mejor", "ur": "بہتر جواب", "ar": "إجابة أقوى"},
    "md.question_n": {"en": "Question {n} of {total}", "de": "Frage {n} von {total}", "fr": "Question {n} sur {total}", "es": "Pregunta {n} de {total}", "ur": "سوال {n} از {total}", "ar": "السؤال {n} من {total}"},
    "card.feedback": {"en": "Feedback on your answer", "de": "Feedback zu Ihrer Antwort", "fr": "Retour sur votre réponse", "es": "Comentarios sobre su respuesta", "ur": "آپ کے جواب پر رائے", "ar": "ملاحظات على إجابتك"},
    "md.next_question": {"en": "Next question", "de": "Nächste Frage", "fr": "Question suivante", "es": "Siguiente pregunta", "ur": "اگلا سوال", "ar": "السؤال التالي"},
    "md.qtype.technical": {"en": "technical", "de": "fachlich", "fr": "technique", "es": "técnica", "ur": "تکنیکی", "ar": "تقني"},
    "md.qtype.behavioural": {"en": "behavioural", "de": "verhaltensbezogen", "fr": "comportementale", "es": "de comportamiento", "ur": "رویے سے متعلق", "ar": "سلوكي"},
    "md.summary": {"en": "Interview summary", "de": "Zusammenfassung des Interviews", "fr": "Bilan de l'entretien", "es": "Resumen de la entrevista", "ur": "انٹرویو کا خلاصہ", "ar": "ملخص المقابلة"},
    "judge.relevance": {"en": "Relevance", "de": "Relevanz", "fr": "Pertinence", "es": "Relevancia", "ur": "مطابقت", "ar": "الصلة"},
    "judge.depth": {"en": "Depth", "de": "Tiefe", "fr": "Profondeur", "es": "Profundidad", "ur": "گہرائی", "ar": "العمق"},
    "judge.structure": {"en": "Structure", "de": "Struktur", "fr": "Structure", "es": "Estructura", "ur": "ساخت", "ar": "البنية"},
    "judge.overall": {"en": "Overall", "de": "Gesamteindruck", "fr": "Bilan", "es": "En general", "ur": "مجموعی رائے", "ar": "التقييم العام"},
}


class LocalizedError(Exception):
    """An error whose message is an i18n key; `str(error)` is the English text."""

    def __init__(self, key: str, **params):
        self.key = key
        self.params = params
        super().__init__(t(key, "en", **params))

    def translated(self, lang: str) -> str:
        return t(self.key, lang, **self.params)


def t(key: str, lang: str = config.DEFAULT_LANGUAGE, **params) -> str:
    """Text for `key` in `lang` (English fallback). String params that are
    themselves keys (e.g. "field.jd") are translated too."""
    entry = STRINGS.get(key)
    if entry is None:
        return key
    text = entry.get(lang) or entry["en"]
    resolved = {
        name: t(value, lang) if isinstance(value, str) and value in STRINGS else value
        for name, value in params.items()
    }
    return text.format(**resolved) if resolved else text

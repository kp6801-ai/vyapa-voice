"""Words the app shows and says, in the owner's chosen language."""
from __future__ import annotations

LANGS = {"hi": "हिन्दी", "mr": "मराठी", "te": "తెలుగు", "gu": "ગુજરાતી", "en": "English"}

TEXT = {
    "hi": {
        "to_collect": "लेना है", "parties": "ग्राहक", "listening": "सुन रहे हैं", "check_save": "जाँचें और सेव करें", "heard": "अब तक सुना", "redo": "फिर से", "save_btn": "सेव करें", "nothing_saved": "आपके टैप करने तक कुछ सेव नहीं होता।", "needs_you": "बाकी वाले", "party": "ग्राहक", "item": "सामान", "this_bill": "यह बिल", "old_udhaar": "पुराना उधार", "total_due": "कुल बाकी", "home": "होम", "mode_l": "भुगतान", "supplier": "सप्लायर", "kind_sale": "बिक्री", "kind_payment": "पैसे मिले", "kind_purchase": "माल आया",
        "undo": "वापस", "idle": "बटन दबाकर बोलिए, जैसे: रमेश को दो किलो चीनी उधार", "sales": "आज बिक्री", "received": "आज मिले", "try": "ऐसे बोलकर देखिए", "today": "आज", "khata": "खाता", "stock_tab": "स्टॉक", "type": "या लिखिए…",
        "retry": "माफ़ कीजिए, ठीक से सुनाई नहीं दिया। एक बार फिर बोलिए?", "ask_mode": "उधार में लिखूँ या कैश?", "ask_customer": "किसके खाते में लिखूँ?",
        "pick_customer": "दो {name} हैं। कौन से वाले?", "new_customer": "{name} नए ग्राहक हैं। उनका खाता खोल दूँ?",
        "mismatch": "आपने {said} बोला, पर सामान का हिसाब {calc} आता है। कौन सा सही है?", "confirm": "ठीक है?",
        "saved": "हो गया, लिख दिया।", "undone": "ठीक है, हटा दिया।", "total": "कुल", "rupees": "रुपये",
        "udhaar": "उधार", "cash": "कैश", "upi": "यूपीआई", "paid": "ने {amount} रुपये दिए",
        "from": "से माल आया", "balance": "{name} का बाकी {amount} रुपये है।",
        "today_udhaar": "आज {amount} रुपये उधार गया।", "today_sales": "आज की बिक्री {amount} रुपये।",
        "stock": "{item} {qty} {unit} बचा है।", "key_not_set": "चाबी सेट नहीं है",
        "hold": "दबाकर बोलिए", "nothing_to_undo": "हटाने को कुछ नहीं",
    },
    "mr": {
        "to_collect": "येणे बाकी", "parties": "ग्राहक", "listening": "ऐकत आहे", "check_save": "तपासा आणि सेव करा", "heard": "आतापर्यंत ऐकले", "redo": "पुन्हा", "save_btn": "सेव करा", "nothing_saved": "तुम्ही टॅप करेपर्यंत काहीही सेव होत नाही.", "needs_you": "बाकी असलेले", "party": "ग्राहक", "item": "माल", "this_bill": "हे बिल", "old_udhaar": "जुने उधार", "total_due": "एकूण बाकी", "home": "होम", "mode_l": "पेमेंट", "supplier": "पुरवठादार", "kind_sale": "विक्री", "kind_payment": "पैसे मिळाले", "kind_purchase": "माल आला",
        "undo": "परत", "idle": "बटण दाबून बोला, जसे: रमेशला दोन किलो साखर उधार", "sales": "आजची विक्री", "received": "आज मिळाले", "try": "असे बोलून पाहा", "today": "आज", "khata": "खाते", "stock_tab": "साठा", "type": "किंवा लिहा…",
        "retry": "माफ करा, नीट ऐकू आलं नाही. पुन्हा एकदा बोला?", "ask_mode": "उधार लिहू की रोख?", "ask_customer": "कोणाच्या नावावर?",
        "pick_customer": "कोणते {name}?", "new_customer": "{name} नवीन ग्राहक आहेत. सेव करायचे?",
        "mismatch": "तुम्ही {said} म्हणालात, हिशोब {calc} येतो.", "confirm": "बरोबर आहे?",
        "saved": "झालं, लिहिलं.", "undone": "काढले", "total": "एकूण", "rupees": "रुपये",
        "udhaar": "उधार", "cash": "रोख", "upi": "यूपीआय", "paid": "यांनी {amount} रुपये दिले",
        "from": "कडून माल आला", "balance": "{name} यांचे {amount} रुपये बाकी आहेत.",
        "today_udhaar": "आज {amount} रुपये उधार गेले.", "today_sales": "आजची विक्री {amount} रुपये.",
        "stock": "{item} {qty} {unit} शिल्लक आहे.", "key_not_set": "की सेट नाही",
        "hold": "दाबून बोला", "nothing_to_undo": "काढण्यासारखे काही नाही",
    },
    "te": {
        "to_collect": "రావాల్సింది", "parties": "కస్టమర్లు", "listening": "వింటున్నాం", "check_save": "చూసి సేవ్ చేయండి", "heard": "ఇప్పటివరకు విన్నది", "redo": "మళ్ళీ", "save_btn": "సేవ్", "nothing_saved": "మీరు నొక్కే వరకు ఏదీ సేవ్ కాదు.", "needs_you": "బాకీ ఉన్నవారు", "party": "కస్టమర్", "item": "సరుకు", "this_bill": "ఈ బిల్లు", "old_udhaar": "పాత అప్పు", "total_due": "మొత్తం బాకీ", "home": "హోమ్", "mode_l": "చెల్లింపు", "supplier": "సరఫరాదారు", "kind_sale": "అమ్మకం", "kind_payment": "డబ్బు వచ్చింది", "kind_purchase": "సరుకు వచ్చింది",
        "undo": "వెనక్కి", "idle": "బటన్ నొక్కి మాట్లాడండి", "sales": "ఈరోజు అమ్మకాలు", "received": "ఈరోజు వచ్చింది", "try": "ఇలా చెప్పి చూడండి", "today": "ఈరోజు", "khata": "ఖాతా", "stock_tab": "స్టాక్", "type": "లేదా టైప్ చేయండి…",
        "retry": "మళ్ళీ చెప్పండి", "ask_mode": "అప్పు లేదా నగదు?", "ask_customer": "ఎవరి పేరు మీద?",
        "pick_customer": "ఏ {name}?", "new_customer": "{name} కొత్త కస్టమర్. సేవ్ చేయాలా?",
        "mismatch": "మీరు {said} అన్నారు, లెక్క {calc} వస్తుంది.", "confirm": "సరేనా?",
        "saved": "సేవ్ అయింది", "undone": "తీసేశాం", "total": "మొత్తం", "rupees": "రూపాయలు",
        "udhaar": "అప్పు", "cash": "నగదు", "upi": "యూపీఐ", "paid": "{amount} రూపాయలు ఇచ్చారు",
        "from": "నుండి సరుకు వచ్చింది", "balance": "{name} బాకీ {amount} రూపాయలు.",
        "today_udhaar": "ఈరోజు {amount} రూపాయలు అప్పు.", "today_sales": "ఈరోజు అమ్మకాలు {amount} రూపాయలు.",
        "stock": "{item} {qty} {unit} మిగిలింది.", "key_not_set": "కీ సెట్ కాలేదు",
        "hold": "నొక్కి పట్టి మాట్లాడండి", "nothing_to_undo": "తీసేయడానికి ఏమీ లేదు",
    },
    "gu": {
        "to_collect": "લેવાના બાકી", "parties": "ગ્રાહકો", "listening": "સાંભળી રહ્યા છીએ", "check_save": "તપાસો અને સેવ કરો", "heard": "અત્યાર સુધી સાંભળ્યું", "redo": "ફરી", "save_btn": "સેવ કરો", "nothing_saved": "તમે ટેપ ન કરો ત્યાં સુધી કંઈ સેવ થતું નથી.", "needs_you": "બાકી વાળા", "party": "ગ્રાહક", "item": "માલ", "this_bill": "આ બિલ", "old_udhaar": "જૂનું ઉધાર", "total_due": "કુલ બાકી", "home": "હોમ", "mode_l": "ચુકવણી", "supplier": "સપ્લાયર", "kind_sale": "વેચાણ", "kind_payment": "પૈસા મળ્યા", "kind_purchase": "માલ આવ્યો",
        "undo": "પાછું", "idle": "બટન દબાવીને બોલો", "sales": "આજનું વેચાણ", "received": "આજે મળ્યા", "try": "આવું બોલી જુઓ", "today": "આજે", "khata": "ખાતું", "stock_tab": "સ્ટોક", "type": "અથવા લખો…",
        "retry": "ફરી બોલો", "ask_mode": "ઉધાર કે રોકડ?", "ask_customer": "કોના નામે?",
        "pick_customer": "કયા {name}?", "new_customer": "{name} નવા ગ્રાહક છે. સેવ કરીએ?",
        "mismatch": "તમે {said} કહ્યું, હિસાબ {calc} થાય છે.", "confirm": "બરાબર છે?",
        "saved": "સેવ થયું", "undone": "કાઢી નાખ્યું", "total": "કુલ", "rupees": "રૂપિયા",
        "udhaar": "ઉધાર", "cash": "રોકડ", "upi": "યુપીઆઈ", "paid": "એ {amount} રૂપિયા આપ્યા",
        "from": "પાસેથી માલ આવ્યો", "balance": "{name} ના {amount} રૂપિયા બાકી છે.",
        "today_udhaar": "આજે {amount} રૂપિયા ઉધાર ગયા.", "today_sales": "આજનું વેચાણ {amount} રૂપિયા.",
        "stock": "{item} {qty} {unit} બાકી છે.", "key_not_set": "કી સેટ નથી",
        "hold": "દબાવીને બોલો", "nothing_to_undo": "કાઢવા માટે કંઈ નથી",
    },
    "en": {
        "to_collect": "To collect", "parties": "parties", "listening": "Listening", "check_save": "Check and save", "heard": "Heard so far", "redo": "Redo", "save_btn": "Save", "nothing_saved": "Nothing is saved until you tap.", "needs_you": "Needs you", "party": "Party", "item": "Item", "this_bill": "This bill", "old_udhaar": "Old udhaar", "total_due": "Total due", "home": "Home", "mode_l": "Mode", "supplier": "Supplier", "kind_sale": "Sale", "kind_payment": "Payment received", "kind_purchase": "Goods received",
        "undo": "Undo", "idle": "Hold the button and speak, like: Ramesh ko do kilo cheeni udhaar", "sales": "Sales today", "received": "Received today", "try": "Try saying", "today": "Today", "khata": "Khata", "stock_tab": "Stock", "type": "Or type…",
        "retry": "Sorry, I did not catch that. Could you say it again?", "ask_mode": "Should I put it on credit, or was it cash?", "ask_customer": "In whose name?",
        "pick_customer": "Which {name}?", "new_customer": "{name} is a new customer. Save?",
        "mismatch": "You said {said}, the items add up to {calc}.", "confirm": "Is that right?",
        "saved": "Done, saved.", "undone": "Removed", "total": "total", "rupees": "rupees",
        "udhaar": "credit", "cash": "cash", "upi": "UPI", "paid": "paid {amount} rupees",
        "from": "delivered goods", "balance": "{name} owes {amount} rupees.",
        "today_udhaar": "{amount} rupees given on credit today.", "today_sales": "Sales today: {amount} rupees.",
        "stock": "{qty} {unit} of {item} left.", "key_not_set": "key not set",
        "hold": "Hold and speak", "nothing_to_undo": "Nothing to undo",
    },
}

ITEM_NAMES_HI = {
    "cheeni": "चीनी", "tel": "तेल", "chawal": "चावल", "atta": "आटा", "dal": "दाल", "doodh": "दूध",
    "chai patti": "चाय पत्ती", "namak": "नमक", "sabun": "साबुन", "biscuit": "बिस्कुट", "maida": "मैदा",
    "besan": "बेसन", "anda": "अंडा", "ghee": "घी", "haldi": "हल्दी", "mirchi": "मिर्ची", "poha": "पोहा",
    "sooji": "सूजी", "batti": "मोमबत्ती", "maggi": "मैगी",
}
UNIT_HI = {"kg": "किलो", "packet": "पैकेट", "piece": "पीस"}


def t(lang: str, key: str, **kw) -> str:
    table = TEXT.get(lang, TEXT["hi"])
    return table.get(key, TEXT["en"][key]).format(**kw)


ITEM_NAMES_MR = {"cheeni": "साखर", "chawal": "तांदूळ", "atta": "पीठ", "namak": "मीठ", "anda": "अंडी",
                 "chai patti": "चहा पावडर", "sabun": "साबण", "mirchi": "मिरची", "poha": "पोहे", "sooji": "रवा"}


def item_label(lang: str, name: str) -> str:
    if lang == "mr":
        return ITEM_NAMES_MR.get(name) or ITEM_NAMES_HI.get(name, name)
    if lang == "hi":
        return ITEM_NAMES_HI.get(name, name)
    return name


def unit_label(lang: str, unit: str) -> str:
    if lang in ("hi", "mr"):
        return UNIT_HI.get(unit, unit)
    return unit


def qty_text(q: float) -> str:
    return str(int(q)) if float(q).is_integer() else str(q)


# ---- spoken readback: said the way a helper at the counter would say it ----
NAMES_DEVANAGARI = {
    "Ramesh": "रमेश", "Sunita": "सुनीता", "Imran": "इमरान", "Lakshmi": "लक्ष्मी", "Anil": "अनिल",
    "Farida": "फ़रीदा", "Suresh": "सुरेश", "Meena": "मीना", "Gopal": "गोपाल", "Kavita": "कविता",
    "Agarwal": "अग्रवाल", "Patel Traders": "पटेल ट्रेडर्स", "Reddy Agencies": "रेड्डी एजेंसीज़",
}
AND = {"hi": "और", "mr": "आणि", "te": "మరియు", "gu": "અને", "en": "and"}
MODE_SPOKEN = {
    "hi": {"udhaar": "उधार", "cash": "कैश में", "upi": "यूपीआई से"},
    "mr": {"udhaar": "उधार", "cash": "रोख", "upi": "यूपीआयने"},
    "te": {"udhaar": "అప్పుగా", "cash": "నగదుగా", "upi": "యూపీఐతో"},
    "gu": {"udhaar": "ઉધાર", "cash": "રોકડા", "upi": "યુપીઆઈથી"},
    "en": {"udhaar": "on credit", "cash": "in cash", "upi": "by UPI"},
}
SPOKEN = {
    "hi": {"sale_credit": "{name} जी के खाते में {items}, कुल {total} रुपये {mode}। लिख दूँ?",
           "sale": "{name}{items}, कुल {total} रुपये {mode}। लिख दूँ?",
           "payment": "{name} जी ने {total} रुपये दिए, {mode}। जमा कर दूँ?",
           "purchase": "{name} से {items} आया, कुल {total} रुपये{later}। लिख दूँ?", "later": ", बाद में देना है"},
    "mr": {"sale_credit": "{name} यांच्या खात्यावर {items}, एकूण {total} रुपये {mode}. लिहू का?",
           "sale": "{name}{items}, एकूण {total} रुपये {mode}. लिहू का?",
           "payment": "{name} यांनी {total} रुपये दिले, {mode}. जमा करू का?",
           "purchase": "{name} कडून {items} आला, एकूण {total} रुपये{later}. लिहू का?", "later": ", नंतर द्यायचे आहेत"},
    "te": {"sale_credit": "{name} గారి ఖాతాలో {items}, మొత్తం {total} రూపాయలు {mode}. రాయమంటారా?",
           "sale": "{name}{items}, మొత్తం {total} రూపాయలు {mode}. రాయమంటారా?",
           "payment": "{name} గారు {total} రూపాయలు ఇచ్చారు, {mode}. జమ చేయమంటారా?",
           "purchase": "{name} నుండి {items} వచ్చింది, మొత్తం {total} రూపాయలు{later}. రాయమంటారా?", "later": ", తర్వాత ఇవ్వాలి"},
    "gu": {"sale_credit": "{name} ના ખાતામાં {items}, કુલ {total} રૂપિયા {mode}. લખી દઉં?",
           "sale": "{name}{items}, કુલ {total} રૂપિયા {mode}. લખી દઉં?",
           "payment": "{name} એ {total} રૂપિયા આપ્યા, {mode}. જમા કરી દઉં?",
           "purchase": "{name} પાસેથી {items} આવ્યો, કુલ {total} રૂપિયા{later}. લખી દઉં?", "later": ", પછી આપવાના છે"},
    "en": {"sale_credit": "{items} for {name}, {total} rupees {mode}. Shall I save it?",
           "sale": "{name}{items}, {total} rupees {mode}. Shall I save it?",
           "payment": "{name} paid {total} rupees {mode}. Shall I add it?",
           "purchase": "{items} from {name}, {total} rupees{later}. Shall I save it?", "later": ", to be paid later"},
}


def spoken_name(lang: str, name: str | None) -> str:
    if not name:
        return ""
    if lang in ("hi", "mr"):
        return NAMES_DEVANAGARI.get(name, name)
    return name


def join_items(lang: str, parts: list[str]) -> str:
    if len(parts) <= 1:
        return "".join(parts)
    return ", ".join(parts[:-1]) + f" {AND.get(lang, 'and')} " + parts[-1]

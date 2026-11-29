"""Words the app shows and says, in the owner's chosen language."""
from __future__ import annotations

LANGS = {"hi": "हिन्दी", "mr": "मराठी", "te": "తెలుగు", "gu": "ગુજરાતી", "en": "English"}

TEXT = {
    "hi": {
        "undo": "वापस", "idle": "बटन दबाकर बोलिए, जैसे: रमेश को दो किलो चीनी उधार", "sales": "आज बिक्री", "received": "आज मिले", "try": "ऐसे बोलकर देखिए", "today": "आज", "khata": "खाता", "stock_tab": "स्टॉक", "type": "या लिखिए…",
        "retry": "फिर से बोलिए", "ask_mode": "उधार या कैश?", "ask_customer": "किसके नाम पे?",
        "pick_customer": "कौन से {name}?", "new_customer": "{name} नया ग्राहक है। सेव करें?",
        "mismatch": "आपने {said} बोला, हिसाब {calc} आता है।", "confirm": "ठीक है?",
        "saved": "सेव हो गया", "undone": "हटा दिया", "total": "कुल", "rupees": "रुपये",
        "udhaar": "उधार", "cash": "कैश", "upi": "यूपीआई", "paid": "ने {amount} रुपये दिए",
        "from": "से माल आया", "balance": "{name} का बाकी {amount} रुपये है।",
        "today_udhaar": "आज {amount} रुपये उधार गया।", "today_sales": "आज की बिक्री {amount} रुपये।",
        "stock": "{item} {qty} {unit} बचा है।", "key_not_set": "चाबी सेट नहीं है",
        "hold": "दबाकर बोलिए", "nothing_to_undo": "हटाने को कुछ नहीं",
    },
    "mr": {
        "undo": "परत", "idle": "बटण दाबून बोला, जसे: रमेशला दोन किलो साखर उधार", "sales": "आजची विक्री", "received": "आज मिळाले", "try": "असे बोलून पाहा", "today": "आज", "khata": "खाते", "stock_tab": "साठा", "type": "किंवा लिहा…",
        "retry": "पुन्हा बोला", "ask_mode": "उधार की रोख?", "ask_customer": "कोणाच्या नावावर?",
        "pick_customer": "कोणते {name}?", "new_customer": "{name} नवीन ग्राहक आहेत. सेव करायचे?",
        "mismatch": "तुम्ही {said} म्हणालात, हिशोब {calc} येतो.", "confirm": "बरोबर आहे?",
        "saved": "सेव झाले", "undone": "काढले", "total": "एकूण", "rupees": "रुपये",
        "udhaar": "उधार", "cash": "रोख", "upi": "यूपीआय", "paid": "यांनी {amount} रुपये दिले",
        "from": "कडून माल आला", "balance": "{name} यांचे {amount} रुपये बाकी आहेत.",
        "today_udhaar": "आज {amount} रुपये उधार गेले.", "today_sales": "आजची विक्री {amount} रुपये.",
        "stock": "{item} {qty} {unit} शिल्लक आहे.", "key_not_set": "की सेट नाही",
        "hold": "दाबून बोला", "nothing_to_undo": "काढण्यासारखे काही नाही",
    },
    "te": {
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
        "undo": "Undo", "idle": "Hold the button and speak, like: Ramesh ko do kilo cheeni udhaar", "sales": "Sales today", "received": "Received today", "try": "Try saying", "today": "Today", "khata": "Khata", "stock_tab": "Stock", "type": "Or type…",
        "retry": "Please say that again", "ask_mode": "Credit or cash?", "ask_customer": "In whose name?",
        "pick_customer": "Which {name}?", "new_customer": "{name} is a new customer. Save?",
        "mismatch": "You said {said}, the items add up to {calc}.", "confirm": "Is that right?",
        "saved": "Saved", "undone": "Removed", "total": "total", "rupees": "rupees",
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

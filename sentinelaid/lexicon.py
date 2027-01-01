"""Words for needs and disasters in Urdu (and Roman Urdu), Arabic, Turkish, Persian, Pashto and Sindhi.

Keyword lists, not a translation model: they let the tools notice what a post or message asks for in the language
it was written in. Matching is on whole words or short phrases; a post with none of them is left to a person, never
dropped. The lists are short on purpose and open to correction by native speakers (edit this file).
"""

from __future__ import annotations

import re
from typing import Dict, List

NEEDS_ML: Dict[str, Dict[str, List[str]]] = {
    "rescue": {"ur": ["پھنس", "بچاؤ", "بچاو", "ریسکیو", "کشتی"], "ur-roman": ["phans", "phanse", "bachao", "kashti",
               "rescue karo"], "ar": ["عالقون", "محاصرون", "إنقاذ", "انقاذ", "أنقذونا", "تحت الأنقاض"],
               "tr": ["mahsur", "enkaz altında", "kurtarın", "kurtarma", "yardım edin"],
               "fa": ["گیر افتاده", "نجات", "زیر آوار"], "ps": ["ژغورنه", "بند پاتې"], "sd": ["ڦاسي", "بچايو"]},
    "medical": {"ur": ["زخمی", "دوا", "ڈاکٹر", "ہسپتال", "ایمبولینس"], "ur-roman": ["zakhmi", "dawai", "doctor",
                "hospital", "ilaj"], "ar": ["جرحى", "مصاب", "دواء", "طبيب", "مستشفى", "إسعاف"],
                "tr": ["yaralı", "ilaç", "doktor", "hastane", "ambulans"],
                "fa": ["زخمی", "دارو", "پزشک", "بیمارستان", "آمبولانس"], "ps": ["ټپي", "درمل", "ډاکټر", "روغتون"],
                "sd": ["زخمي", "دوا", "ڊاڪٽر", "اسپتال"]},
    "water": {"ur": ["پانی"], "ur-roman": ["paani", "pani nahi", "peene ka pani"], "ar": ["مياه", "ماء", "عطش"],
              "tr": ["su yok", "içme suyu", "temiz su", "susuz"], "fa": ["آب آشامیدنی", "بی آبی"], "ps": ["اوبه"],
              "sd": ["پاڻي"]},
    "food": {"ur": ["کھانا", "آٹا", "بھوک", "راشن"], "ur-roman": ["khana", "bhook", "aata", "rashan"],
             "ar": ["طعام", "غذاء", "جوع", "خبز"], "tr": ["yiyecek", "gıda", "ekmek", "mama", "açız"],
             "fa": ["غذا", "گرسنه", "نان"], "ps": ["خواړه", "ډوډۍ", "لوږه"], "sd": ["کاڌو", "بک", "اٽو"]},
    "shelter": {"ur": ["بے گھر", "خیمہ", "خیمے", "چھت گر"], "ur-roman": ["be ghar", "khaima", "ghar gir", "chhat gir"],
                "ar": ["مأوى", "خيمة", "خيام", "نازح", "نازحون"], "tr": ["çadır", "barınak", "evsiz", "evimiz yıkıldı"],
                "fa": ["چادر", "سرپناه", "بی خانمان"], "ps": ["کډوال", "خېمه"], "sd": ["بي گهر", "خيمو"]},
    "missing": {"ur": ["لاپتہ", "گمشدہ"], "ur-roman": ["lapata", "gumshuda"], "ar": ["مفقود", "مفقودين"],
                "tr": ["kayıp", "haber alınamıyor"], "fa": ["مفقود", "گمشده"], "ps": ["ورک"], "sd": ["گم"]},
    "power_comms": {"ur": ["بجلی نہیں"], "ur-roman": ["bijli nahi", "signal nahi"], "ar": ["لا كهرباء", "انقطاع الكهرباء"],
                    "tr": ["elektrik yok", "şebeke yok"], "fa": ["برق نیست", "قطع برق"], "ps": ["برېښنا نشته"],
                    "sd": ["بجلي ناهي"]},
    "transport": {"ur": ["سڑک بند", "پل ٹوٹ"], "ur-roman": ["rasta band", "sarak band", "pul toot"],
                  "ar": ["الطريق مقطوع", "انهيار الجسر"], "tr": ["yol kapalı", "köprü çöktü"],
                  "fa": ["جاده بسته", "پل فرو"], "ps": ["سړک بند"], "sd": ["رستو بند"]},
}
EVENTS: Dict[str, List[str]] = {
    "ur": ["سیلاب", "زلزلہ", "آگ", "طوفان", "بارش"], "ur-roman": ["selaab", "sailab", "zalzala", "toofan", "barish"],
    "ar": ["فيضان", "فيضانات", "سيول", "زلزال", "حريق", "عاصفة"], "tr": ["sel", "taşkın", "deprem", "yangın", "fırtına"],
    "fa": ["سیل", "زلزله", "آتش سوزی", "طوفان"], "ps": ["سیلاب", "زلزله", "اور"], "sd": ["ٻوڏ", "زلزلو", "باھ"],
}
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def _rx(words: List[str]) -> re.Pattern:
    # Arabic joins the article and some particles to the word (المستشفى, والماء, بالخيام)
    return re.compile(r"(?<![\w])(?:ال|وال|بال|لل|و|ب)?(?:" + "|".join(re.escape(w) for w in words) + r")", re.I)


_NEED_RX = {k: _rx([w for ws in v.values() for w in ws]) for k, v in NEEDS_ML.items()}
_EVENT_RX = _rx([w for ws in EVENTS.values() for w in ws])


def script(text: str) -> str:
    """'arabic-script', 'latin' or 'other' (Urdu, Arabic, Persian, Pashto and Sindhi share the Arabic script)."""
    a = sum("\u0600" <= c <= "\u06ff" or "\u0750" <= c <= "\u077f" for c in text)
    lat = sum(c.isascii() and c.isalpha() for c in text) + sum(c in "çğıöşüÇĞİÖŞÜ" for c in text)
    return "arabic-script" if a > lat else ("latin" if lat else "other")


def needs(text: str) -> List[str]:
    return [k for k, rx in _NEED_RX.items() if rx.search(text)]


def about_disaster(text: str) -> bool:
    return bool(_EVENT_RX.search(text))


def western_digits(text: str) -> str:
    """Arabic-Indic and Persian digits as 0-9, so figures can be read."""
    return text.translate(ARABIC_DIGITS)

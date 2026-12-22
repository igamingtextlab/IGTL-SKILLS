#!/usr/bin/env python3
"""igtl-selfcheck: mechanical checks for generated iGaming texts.

Finds what a script can find reliably and lists what a person must verify.
It never decides whether a fact is true.

Usage:
    python3 selfcheck.py FILE [--country DE] [--year 2026] [--format json|text]

FILE: .txt, .md, .html/.htm or .docx. Pasted text: save it to a .txt file first.
Meta tags in a .txt/.md file are recognised on lines such as
"Title: ...", "Description: ...", "Alt: ...".
Standard library only.
"""

import argparse
import bisect
import datetime
import html
import json
import re
import sys
import unicodedata
import zipfile
from collections import Counter, defaultdict
from html.parser import HTMLParser

LIST_CAP = 60

# ---------------------------------------------------------------- locales

# country: decimal separators, group separators, currencies, symbol position, name
LOCALES = {
    "DE": ([","], ["."], {"EUR"}, "after", "Germany"),
    "AT": ([","], [".", " "], {"EUR"}, "any", "Austria"),
    "CH": (["."], ["'", " "], {"CHF"}, "any", "Switzerland"),
    "GB": (["."], [","], {"GBP"}, "before", "United Kingdom"),
    "IE": (["."], [","], {"EUR"}, "before", "Ireland"),
    "US": (["."], [","], {"USD"}, "before", "United States"),
    "CA": ([".", ","], [",", " "], {"CAD"}, "any", "Canada"),
    "AU": (["."], [","], {"AUD"}, "before", "Australia"),
    "NZ": (["."], [","], {"NZD"}, "before", "New Zealand"),
    "IN": (["."], [","], {"INR"}, "before", "India"),
    "FR": ([","], [" "], {"EUR"}, "after", "France"),
    "BE": ([","], [".", " "], {"EUR"}, "any", "Belgium"),
    "NL": ([","], ["."], {"EUR"}, "before", "Netherlands"),
    "ES": ([","], ["."], {"EUR"}, "after", "Spain"),
    "IT": ([","], ["."], {"EUR"}, "after", "Italy"),
    "PT": ([","], [" ", "."], {"EUR"}, "after", "Portugal"),
    "GR": ([","], ["."], {"EUR"}, "after", "Greece"),
    "FI": ([","], [" "], {"EUR"}, "after", "Finland"),
    "EE": ([","], [" "], {"EUR"}, "after", "Estonia"),
    "LV": ([","], [" "], {"EUR"}, "after", "Latvia"),
    "LT": ([","], [" "], {"EUR"}, "after", "Lithuania"),
    "SK": ([","], [" ", "."], {"EUR"}, "after", "Slovakia"),
    "SI": ([","], [".", " "], {"EUR"}, "after", "Slovenia"),
    "HR": ([","], ["."], {"EUR"}, "after", "Croatia"),
    "BG": ([","], [" "], {"EUR"}, "after", "Bulgaria"),
    "BR": ([","], ["."], {"BRL"}, "before", "Brazil"),
    "MX": (["."], [","], {"MXN"}, "before", "Mexico"),
    "AR": ([","], ["."], {"ARS"}, "before", "Argentina"),
    "CL": ([","], ["."], {"CLP"}, "before", "Chile"),
    "CO": ([","], ["."], {"COP"}, "before", "Colombia"),
    "PE": (["."], [","], {"PEN"}, "before", "Peru"),
    "PL": ([","], [" "], {"PLN"}, "after", "Poland"),
    "CZ": ([","], [" "], {"CZK"}, "after", "Czechia"),
    "HU": ([","], [" "], {"HUF"}, "after", "Hungary"),
    "RO": ([","], ["."], {"RON"}, "after", "Romania"),
    "TR": ([","], ["."], {"TRY"}, "any", "Turkey"),
    "RU": ([","], [" "], {"RUB"}, "after", "Russia"),
    "UA": ([","], [" "], {"UAH"}, "after", "Ukraine"),
    "KZ": ([","], [" "], {"KZT"}, "after", "Kazakhstan"),
    "UZ": ([","], [" "], {"UZS"}, "after", "Uzbekistan"),
    "AZ": ([","], [" ", "."], {"AZN"}, "after", "Azerbaijan"),
    "SE": ([","], [" "], {"SEK"}, "after", "Sweden"),
    "NO": ([","], [" "], {"NOK"}, "any", "Norway"),
    "DK": ([","], ["."], {"DKK"}, "after", "Denmark"),
    "JP": (["."], [","], {"JPY"}, "any", "Japan"),
    "KR": (["."], [","], {"KRW"}, "any", "South Korea"),
    "NG": (["."], [","], {"NGN"}, "before", "Nigeria"),
    "ZA": ([",", "."], [" ", ","], {"ZAR"}, "before", "South Africa"),
    "PH": (["."], [","], {"PHP"}, "before", "Philippines"),
}
COUNTRY_ALIASES = {"UK": "GB", "EN-GB": "GB", "GREAT BRITAIN": "GB"}

DOLLARS = {"USD", "CAD", "AUD", "NZD", "MXN", "ARS", "CLP", "COP"}
CRYPTO = {"BTC", "ETH", "USDT", "USDC", "LTC", "TRX", "SOL", "DOGE", "XRP", "BNB", "TON"}

# token -> set of currency codes
CUR_SYMBOLS = {
    "R$": {"BRL"}, "US$": {"USD"}, "C$": {"CAD"}, "CA$": {"CAD"}, "A$": {"AUD"},
    "AU$": {"AUD"}, "NZ$": {"NZD"}, "S/": {"PEN"}, "€": {"EUR"}, "£": {"GBP"},
    "$": DOLLARS, "₽": {"RUB"}, "₺": {"TRY"}, "₹": {"INR"}, "₴": {"UAH"},
    "₸": {"KZT"}, "₦": {"NGN"}, "₩": {"KRW"}, "¥": {"JPY"}, "zł": {"PLN"},
    "Kč": {"CZK"}, "Ft": {"HUF"}, "лв": {"BGN"}, "kr": {"SEK", "NOK", "DKK"},
    "lei": {"RON"}, "TL": {"TRY"}, "руб": {"RUB"}, "грн": {"UAH"}, "тг": {"KZT"},
}
CUR_CODES = ["EUR", "GBP", "USD", "RUB", "TRY", "PLN", "BRL", "CAD", "AUD", "NZD",
             "SEK", "NOK", "DKK", "INR", "UAH", "KZT", "BGN", "CZK", "HUF", "RON",
             "CHF", "JPY", "KRW", "NGN", "ZAR", "MXN", "ARS", "CLP", "COP", "PEN",
             "UZS", "AZN", "PHP"] + sorted(CRYPTO)
for _c in CUR_CODES:
    CUR_SYMBOLS.setdefault(_c, {_c})

CUR_WORDS = [
    (r"евро", {"EUR"}), (r"доллар\w*", DOLLARS), (r"рубл\w*", {"RUB"}),
    (r"тенге", {"KZT"}), (r"гривн\w*", {"UAH"}), (r"лир[аыу]?", {"TRY"}),
    (r"сумов|сум", {"UZS"}), (r"манат\w*", {"AZN"}), (r"euros?", {"EUR"}),
    (r"dollars?", DOLLARS), (r"pounds?", {"GBP"}), (r"reais", {"BRL"}),
    (r"pesos?", {"MXN", "ARS", "CLP", "COP", "PHP"}), (r"złot\w*", {"PLN"}),
    (r"lira|lire", {"TRY"}), (r"kronor", {"SEK"}), (r"kroner", {"NOK", "DKK"}),
    (r"forint", {"HUF"}), (r"leva", {"BGN"}),
]

_sym_alt = "|".join(re.escape(t) for t in sorted(CUR_SYMBOLS, key=len, reverse=True))
SP = r"[\s\u00a0\u202f\u2009]"
CUR_RIGHT = re.compile(r"^" + SP + r"?(" + _sym_alt + r")(?![^\W\d_])")
CUR_LEFT = re.compile(r"(?<![^\W\d_])(" + _sym_alt + r")" + SP + r"?$")
CUR_WORD_RIGHT = re.compile(
    r"^" + SP + r"?(" + "|".join(w for w, _ in CUR_WORDS) + r")(?![^\W\d_])", re.I)

# ---------------------------------------------------------------- patterns

LEFTOVERS = [
    # English
    r"\bas an ai\b", r"\bas a(?:n ai)? language model\b",
    r"\bi(?:'|’)?m (?:sorry|unable to)\b", r"\bi am (?:sorry|unable to)\b",
    r"\bi can(?:not|'t|’t) (?:help|assist|provide|write|create|generate|fulfil|comply|promote)",
    r"\bi (?:don't|don’t|do not) have (?:access to )?(?:real[- ]time|current|up[- ]to[- ]date)",
    r"\b(?:my|the) (?:knowledge|training) (?:cut-?off|data)\b",
    r"\bas of my (?:last|latest) (?:update|training|knowledge)",
    r"\bhere(?:'s|’s| is) (?:the|your|a|an) (?:rewritten |revised |updated |optimi[sz]ed |final )?"
    r"(?:article|review|text|draft|content|version|meta|description|title)\b",
    r"\bcertainly[!]", r"\b(?:certainly|sure|of course)[,!]? here\b", r"\bi hope this helps\b",
    r"\blet me know if you(?:'d| would)? (?:like|want|need)\b",
    r"\bfeel free to (?:ask|let me know|adjust)\b", r"\b(?:would you like|do you want) me to\b",
    # Russian
    r"\bкак (?:ии|искусственный интеллект|языковая модель)\b",
    r"\b(?:извините|к сожалению)[,]? (?:но )?я не могу\b",
    r"\bя не могу (?:помочь|написать|создать|предоставить|выполнить)",
    r"\b(?:конечно|разумеется)[!,.]?\s+(?:вот|ниже)\b",
    r"\bвот (?:ваш[аеи]? |готов\w* |переписанн\w* |обновл[её]нн\w* |исправленн\w* )?"
    r"(?:текст|стать[яюи]|обзор|вариант|черновик|описание|метатеги)\b",
    r"\bнадеюсь,? (?:это|эта|этот|мой|моя|данн\w*)[^.!?\n]{0,30}(?:помо\w*|полез\w*)",
    r"\bнадеюсь,? (?:вам|тебе) (?:понрав|помож|пригод)\w*",
    r"\b(?:если|при необходимости)[^.!?\n]{0,60}(?:дайте знать|напишите мне|скажите мне|обращайтесь)",
    r"\bхотите,? (?:я|чтобы я)\b", r"\bмои (?:данные|знания) (?:ограничены|актуальны)",
    r"\bна момент (?:моего )?последнего обновления",
    r"\bу меня нет доступа к (?:актуальн|интернет|данным в реальном)",
    # German
    r"\bals (?:ki|künstliche intelligenz|sprachmodell|ki-sprachmodell)\b",
    r"\bes tut mir leid,? (?:aber )?ich kann",
    r"\bich kann (?:ihnen |dir )?(?:dabei )?(?:nicht|keine) (?:helfen|unterstützen|erstellen|schreiben|bereitstellen)",
    r"\bhier ist (?:der|die|das|ein|eine|dein|ihr) (?:überarbeitete[rns]? |aktualisierte[rns]? )?"
    r"(?:artikel|text|bewertung|review|entwurf|beitrag|version|beschreibung)\b",
    r"\bich hoffe,? (?:das|dies) hilft", r"\b(?:möchtest du|möchten sie),? dass ich\b",
    r"\bmein wissensstand\b",
    # Spanish
    r"\bcomo (?:una )?(?:ia|inteligencia artificial|modelo de lenguaje)\b",
    r"\blo siento,? (?:pero )?no puedo\b", r"\bno puedo (?:ayudar|proporcionar|crear|escribir|generar)",
    r"\baquí (?:tienes|está|te dejo) (?:el |la |un |una |tu )?(?:artículo|texto|reseña|borrador|versión|descripción)",
    r"\bespero que (?:esto|te) (?:sea útil|ayude|sirva)", r"¿(?:quieres|te gustaría) que\b",
    # Portuguese
    r"\bcomo (?:uma )?(?:ia|inteligência artificial|modelo de linguagem)\b",
    r"\b(?:desculpe|lamento),? (?:mas )?não (?:posso|consigo)\b",
    r"\bnão posso (?:ajudar|fornecer|criar|escrever|gerar)",
    r"\baqui (?:está|vai|tem) (?:o |a |um |uma |seu |sua )?(?:artigo|texto|análise|rascunho|versão|descrição)",
    r"\bespero que (?:isso|isto) (?:ajude|seja útil)", r"\b(?:quer|gostaria) que eu\b",
    # French
    r"\ben tant qu(?:'|’)(?:ia|intelligence artificielle|modèle de langage)\b", r"\bje suis désolé",
    r"\bje ne peux pas (?:vous )?(?:aider|fournir|créer|rédiger|écrire)",
    r"\bvoici (?:l(?:'|’)article|le texte|un article|votre|la version|une version)",
    r"\bj(?:'|’)espère que cela\b", r"\bsouhaitez-vous que je\b",
    # Italian
    r"\bcome (?:un(?:'|’))?(?:ia|intelligenza artificiale|modello linguistico)\b",
    r"\bmi dispiace,? (?:ma )?non posso\b", r"\bnon posso (?:aiutare|fornire|creare|scrivere)",
    r"\becco (?:l(?:'|’)articolo|il testo|un articolo|la versione)",
    r"\bspero che (?:questo|ti) (?:sia utile|aiuti)",
    # Polish, Turkish, Dutch
    r"\bjako (?:ai|sztuczna inteligencja|model językowy)\b", r"\bprzepraszam,? (?:ale )?nie mogę\b",
    r"\bnie mogę (?:pomóc|napisać|stworzyć|udostępnić)", r"\boto (?:artykuł|tekst|recenzja|wersja)\b",
    r"\byapay zeka olarak\b", r"\bbir (?:yapay zeka|dil modeli) olarak\b",
    r"\bbu konuda yardımcı olamam\b", r"\büzgünüm\b",
    r"\bals (?:ai|taalmodel)\b", r"\bhet spijt me\b",
    r"\bik kan (?:je |u )?(?:niet|geen) (?:helpen|schrijven)", r"\bik hoop dat dit helpt\b",
]
LEFTOVER_RE = re.compile("|".join("(?:%s)" % p for p in LEFTOVERS), re.I)

PLACEHOLDER_RES = [
    (re.compile(r"\[(?!\s*[xX ]?\s*\])(?![\d,\s\-–]+\])[^\[\]\n]{1,60}\](?!\()"), "square-bracket placeholder"),
    (re.compile(r"\{\{?[^{}\n]{1,60}\}?\}"), "curly-brace placeholder"),
    (re.compile(r"<\s*(?:insert|вставить|einfügen|brand|бренд|link|ссылка)[^>\n]{0,40}>", re.I), "angle-bracket placeholder"),
    (re.compile(r"<[A-ZА-ЯЁ_ ]{3,30}>"), "angle-bracket placeholder"),
    (re.compile(r"\b(?:XXX+|TBD|TODO|FIXME|PLACEHOLDER)\b"), "placeholder word"),
    (re.compile(r"\b(?:lorem ipsum|insert (?:brand|link|url|name|keyword)|your (?:brand|casino|keyword) here|"
                r"название (?:бренда|казино) здесь|ссылка здесь)\b", re.I), "placeholder phrase"),
    (re.compile(r"\?\?\?+"), "question marks placeholder"),
]
CITATION_RES = [
    re.compile(r"\[\d{1,3}(?:\s*[,\-–]\s*\d{1,3})*\](?!\()"),
    re.compile(r"【[^】\n]{0,60}】"),
    re.compile(r"\b(?:oai)?cite(?:turn\d+\w*)+"),
]
MARKDOWN_RES = [
    re.compile(r"\*\*[^*\n]{1,80}\*\*"),
    re.compile(r"(?m)^#{1,6}\s+[^\n]{1,40}"),
    re.compile(r"```"),
]

PROMISES_RE = re.compile(r"|".join([
    r"\bguaranteed (?:win|wins|winnings|profit|payout|jackpot|money)", r"\brisk[- ]free\b", r"\bno[- ]risk\b",
    r"\bsure(?:-fire)? win\b", r"\beasy money\b", r"\bcan(?:'|’)?t lose\b", r"\bcannot lose\b",
    r"\balways win\b", r"\bget rich\b", r"\bbeat the casino\b",
    r"\bгарантированн\w* (?:выигрыш\w*|прибыл\w*|доход\w*|выплат\w*|джекпот\w*)", r"\bбез риска\b",
    r"\bбеспроигрышн\w*", r"\bл[её]гкие деньги\b", r"\bточно выиграе\w*", r"\bобыграть казино\b",
    r"\bразбогате\w*",
    r"\bgarantiert\w* (?:gewinn\w*|auszahlung\w*)", r"\bgewinngarantie\b", r"\brisikofrei\w*",
    r"\bohne risiko\b", r"\bsicher(?:er|en)? gewinn\w*", r"\bleichtes geld\b", r"\bschnell reich\b",
    r"\bganancias? garantizadas?\b", r"\bsin riesgos?\b", r"\bdinero fácil\b", r"\bgana seguro\b",
    r"\bganhos? garantidos?\b", r"\blucro garantido\b", r"\bsem riscos?\b", r"\bdinheiro fácil\b",
    r"\bgains? garantis?\b", r"\bsans risques?\b", r"\bargent facile\b",
    r"\bvincit[ae] garantit[ae]\b", r"\bsenza rischi?\b", r"\bsoldi facili\b",
    r"\bgwarantowan\w* wygran\w*", r"\bbez ryzyka\b", r"\błatwe pieniądze\b",
    r"\bgarantili kazanç\b", r"\brisksiz\b", r"\bkolay para\b",
]), re.I)

COMPARISON_RES = [
    re.compile(r"\b(?:лучш\w*|самы[йеоахм]\w*|наибол\w*|наимен\w*|быстре\w*|дешевл\w*|выгодне\w*|"
               r"над[её]жне\w*|быстрейш\w*|крупнейш\w*|высочайш\w*|единствен\w*|лидер\w*|топов\w*|"
               r"номер один|в отличие от|не хуже|не уступа\w*|столько же|так же,? как|такой же|такие же|"
               r"как и у|больше,? чем|меньше,? чем)\b", re.I),
    re.compile(r"(?:№|#|No\.?\s?)\s?1\b"),
    re.compile(r"\b(?:best|top[- ]rated|fastest|quickest|cheapest|biggest|largest|highest|lowest|"
               r"most (?:generous|popular|trusted|reliable|secure)|number one|leading|industry[- ]leading|"
               r"unlike (?:other|most|many)|the only|better than|faster than|more than (?:any|most|other)|"
               r"same as|as (?:much|fast|cheap|low|high|good) as|unbeatable|unrivall?ed|unmatched|"
               r"best[- ]in[- ]class|superior)\b", re.I),
    re.compile(r"\b(?:beste[nmrs]?|schnellste[nmrs]?|günstigste[nmrs]?|größte[nmrs]?|höchste[nmrs]?|"
               r"niedrigste[nmrs]?|beliebteste[nmrs]?|nummer (?:1|eins)|führende[nmrs]?|im gegensatz zu|"
               r"als einzige[rs]?|einzige[nmrs]?|besser als|schneller als|genauso|ebenso|unschlagbar\w*|"
               r"unübertroffen\w*)\b", re.I),
    re.compile(r"\b(?:mejor(?:es)?|más (?:rápid|barat|generos|popular|segur|fiable)\w*|mayor(?:es)?|"
               r"el único|la única|a diferencia de|número (?:1|uno)|igual que|tanto como|"
               r"imbatible\w*|insuperable\w*)\b", re.I),
    re.compile(r"\b(?:melhor(?:es)?|mais (?:rápid|barat|generos|popular|segur|confiáv)\w*|maior(?:es)?|"
               r"o único|a única|ao contrário d[eoa]s?|número (?:1|um)|igual a|tanto quanto|"
               r"imbatível|imbatíveis)\b", re.I),
    re.compile(r"\b(?:meilleur(?:e|s|es)?|le plus|la plus|les plus|le moins|la moins|le seul|la seule|"
               r"contrairement à|numéro (?:1|un)|autant que|imbattable\w*)\b", re.I),
    re.compile(r"\b(?:miglior[ei]?|il più|la più|i più|le più|l(?:'|’)unic[oa]|a differenza di|"
               r"numero (?:1|uno)|tanto quanto|imbattibil\w*)\b", re.I),
    re.compile(r"\b(?:najlepsz\w*|najszybsz\w*|najtańsz\w*|największ\w*|najwyższ\w*|jedyn\w*|"
               r"w przeciwieństwie do|numer (?:1|jeden)|lepsz\w* niż|szybsz\w* niż)\b", re.I),
    re.compile(r"\b(?:en iyi|en hızlı|en ucuz|en büyük|en yüksek|en güvenilir|daha iyi|daha hızlı)\b", re.I),
    re.compile(r"\b(?:snelste|goedkoopste|grootste|hoogste|enige|in tegenstelling tot|nummer (?:1|één)|"
               r"toonaangevend\w*|beter dan|sneller dan)\b", re.I),
]

FRESHNESS_RE = re.compile(r"|".join([
    r"\b(?:recently|newly|just) (?:launched|released|opened|added)\b", r"\bbrand[- ]new\b",
    r"\blatest (?:release|addition|slot|game)s?\b", r"\bнедавно (?:запущ|вышед|вышл|появи|открыв|открыл)\w*",
    r"\bновинк\w*", r"\bтолько что (?:вышел|вышла|запущ|появи)\w*",
    r"\bkürzlich (?:gestartet|erschienen|eröffnet|veröffentlicht)\b", r"\bbrandneu\w*",
    r"\bneu(?:e|es|er|en)? (?:casino|slot|spiel|online-casino)s?\b",
    r"\breci[eé]n (?:lanzad|abiert|estrenad)\w*", r"\brecentemente (?:lançad|lanciat|abert|apert)\w*",
    r"\brécemment (?:lancé|ouvert|sorti)\w*", r"\bnowo (?:otwart|uruchomion)\w*",
]), re.I)
STALE_HINT_RE = re.compile(
    r"\b(?:best|top|new|latest|this year|лучш\w*|топ\w*|нов\w*|в этом году|актуальн\w*|"
    r"beste\w*|neu\w*|dieses jahr|aktuell\w*|mejor\w*|nuev\w*|este año|melhor\w*|nov[oa]s?|este ano|"
    r"meilleur\w*|nouveau\w*|cette année|miglior\w*|nuov\w*|najlepsz\w*|now\w*|en iyi|yeni)\b", re.I)

PARAMS = {
    "wager": r"wager\w*|rollover|play-?through|вейджер\w*|отыгр\w*|umsatz\w*|durchspiel\w*|"
             r"requisitos? de apuesta|rollover|apostas? necessári\w*|exigence de mise|conditions de mise|"
             r"requisit\w* di puntata|obrót\w*|çevrim\w*|inzetvereiste\w*",
    "min_deposit": r"min(?:imum|\.)? ?(?:deposit|dep)\w*|мин(?:имальн\w*|\.)? ?(?:депозит|пополнени)\w*|"
                   r"mindesteinzahlung\w*|mindest-?einzahlung|depósito mínimo|dépôt minimum|deposito minimo|"
                   r"minimaln\w* (?:depozyt|wpłat)\w*|minimum yatırım|minimale storting",
    "max_win": r"max(?:imum|\.)? ?(?:win|cash-?out)\w*|макс(?:имальн\w*|\.)? ?выигрыш\w*|"
               r"maximalgewinn\w*|max(?:imaler)? gewinn|ganancia máxima|ganho máximo|gain maximum|vincita massima",
    "withdrawal_limit": r"max(?:imum|\.)? ?(?:withdrawal|payout)\w*|(?:withdrawal|payout) limit\w*|"
                        r"макс(?:имальн\w*|\.)? ?(?:вывод|выплат|сумм\w* вывод)\w*|лимит\w* (?:на )?вывод\w*|"
                        r"maximal\w* auszahlung\w*|auszahlungslimit\w*|retiro máximo|límite de retiro|"
                        r"saque máximo|levantamento máximo|retrait maximum|prelievo massimo",
    "min_bet": r"min(?:imum|\.)? ?(?:bet|stake)\w*|мин(?:имальн\w*|\.)? ?ставк\w*|mindesteinsatz\w*|"
               r"minimal(?:er)? einsatz|apuesta mínima|aposta mínima|mise minimale|puntata minima",
    "max_bet": r"max(?:imum|\.)? ?bet\w*|макс(?:имальн\w*|\.)? ?ставк\w*|maximal(?:er)? einsatz|höchsteinsatz|"
               r"apuesta máxima|aposta máxima|mise maximale|puntata massima",
    "free_spins": r"free ?spins?|\bfs\b|фриспин\w*|фри спин\w*|бесплатн\w* вращен\w*|freispiel\w*|"
                  r"giros gratis|tiradas gratis|rodadas grátis|giros grátis|tours gratuits|free tours|giri gratis|"
                  r"darmow\w* spin\w*|bedava dönüş\w*|gratis spins",
    "rtp": r"\brtp\b|return to player|отдач\w*|auszahlungsquote\w*|retorno al jugador|retorno ao jogador",
    "withdrawal": r"withdraw\w*|payout\w*|cash-?out\w*|вывод\w*|выплат\w*|auszahlung\w*|retiro\w*|"
                  r"saque\w*|levantamento\w*|retrait\w*|prelievo\w*|wypłat\w*|çekim\w*|uitbetaling\w*",
    "bonus": r"bonus\w*|бонус\w*|bono\w*|bônus|bónus|welcome|приветств\w*|willkommen\w*|bienvenida|boas-vindas",
    "cashback": r"cash-?back|кэшбэк\w*|кешбек\w*|reembolso",
}
PARAM_RES = {k: re.compile(v, re.I) for k, v in PARAMS.items()}
CONSISTENCY_PARAMS = ["wager", "min_deposit", "free_spins", "max_bet"]

LICENCE_KEY_RE = re.compile(r"licen[cs]\w*|лиценз\w*|lizenz\w*|licença|licenza|licencja|lisans|vergunning|"
                            r"account number|номер счёта", re.I)
LICENCE_ID_RE = re.compile(r"(?<![\w/])([A-Z0-9]+(?:[/\-.][A-Za-z0-9]+)+|\d{4,})(?![\w/])")
LICENCE_FORMAT_RE = re.compile(r"\bMGA/[A-Z0-9]+/\d+/\d{4}\b|\b\d{3,5}/JAZ[\w\-/]*|\bOGL/\d{4}/\d+/\d+\b|"
                               r"\bGLH-[A-Z0-9\-]+|\bALSI-\d+[\w\-]*")

NAMES = [
    # payments
    "Visa", "Mastercard", "Maestro", "Skrill", "Neteller", "PayPal", "Paysafecard", "MiFinity", "Jeton",
    "ecoPayz", "Trustly", "Sofort", "Klarna", "Giropay", "iDEAL", "Bancontact", "Interac", "Pix", "Boleto",
    "MB Way", "Multibanco", "Bizum", "PayID", "POLi", "Apple Pay", "Google Pay", "Revolut", "BLIK",
    "Przelewy24", "Papara", "Payeer", "Piastrix", "WebMoney", "Qiwi", "ЮMoney", "YooMoney", "СБП", "Kaspi",
    "UPI", "Paytm", "PhonePe", "MuchBetter", "AstroPay", "Neosurf", "Flexepin", "Bitcoin", "Ethereum",
    "Litecoin", "Tether", "USDT", "Dogecoin", "Solana", "TRON", "OXXO", "SPEI", "Mercado Pago", "PSE", "Nequi",
    "Swish", "Vipps", "MobilePay", "Siirto", "Payz", "Volt", "Zimpler", "Euteller", "Rapid Transfer",
    # providers
    "Pragmatic Play", "NetEnt", "Play'n GO", "Play’n GO", "Evolution", "Microgaming", "Games Global",
    "Red Tiger", "Nolimit City", "Push Gaming", "Hacksaw Gaming", "Relax Gaming", "Yggdrasil",
    "Big Time Gaming", "Thunderkick", "Quickspin", "Playson", "BGaming", "Booongo", "Spinomenal",
    "Endorphina", "Wazdan", "Evoplay", "Betsoft", "Habanero", "ELK Studios", "iSoftBet", "Blueprint Gaming",
    "Novomatic", "Merkur", "Greentube", "Amatic", "EGT", "Igrosoft", "Belatra", "Playtech", "Ezugi",
    "Spribe", "Smartsoft", "3 Oaks", "Booming Games", "Platipus", "Gamomat", "Bally Wulff",
    "Light & Wonder", "IGT", "Aviatrix", "Turbo Games", "Kalamba", "Avatar UX", "Print Studios",
    "Fantasma", "Gamzix", "Popiplay", "Octoplay", "Bragg", "Stakelogic", "Peter & Sons", "Slotmill",
    # regulators
    "MGA", "Malta Gaming Authority", "UKGC", "Gambling Commission", "Curaçao", "Curacao", "CGA", "GCB",
    "Kahnawake", "Anjouan", "Gibraltar", "Isle of Man", "GGL", "Gemeinsame Glücksspielbehörde", "DGOJ",
    "ADM", "ANJ", "SRIJ", "Spelinspektionen", "Spillemyndigheden", "Lotteritilsynet", "KSA",
    "Kansspelautoriteit", "ONJN", "ACMA", "AGCO", "iGaming Ontario", "Tobique", "PAGCOR", "SPA",
    "Coljuegos", "Mincetur", "Segob", "GAMSTOP", "BetStop", "OASIS",
]
NAMES_RE = re.compile(r"(?<![\w])(" + "|".join(re.escape(n) for n in sorted(NAMES, key=len, reverse=True))
                      + r")(?![\w])")

STOPWORDS = {
    "en": "the and of to are you your with for this that it on be can will have has from at by an or not all our which their they".split(),
    "de": "der das und ist sind nicht mit für auf ein eine einen dem den des sie ihr ihre auch wird werden bei oder aus wie nur noch zu im vom zum kann können sich".split(),
    "es": "el los las del y es por su sus también más puede pueden pero muy usted hay".split(),
    "pt": "o os as dos das é são com uma por seu sua também pode podem mas muito não você em ao".split(),
    "fr": "les des du et est sont avec pour une par qui ses aussi peut très ce cette pas vous dans sur".split(),
    "it": "gli della del dei è sono per che suo sua anche più può ma molto questo questa non nel nella".split(),
    "nl": "het een en zijn met voor van op dat niet ook als bij aan je uw wordt kan naar om".split(),
    "pl": "w z się jest są nie że dla od przez jak ale oraz może ten jego jej po".split(),
    "tr": "ve bir bu ile için çok daha olan gibi ama ne var yok olarak her kadar sonra".split(),
    "sv": "och är att det som ett för med på av inte till har kan du om eller".split(),
    "ro": "și este sunt cu pentru care nu la din pe mai sau ca ale".split(),
}
STOPSETS = {k: set(v) for k, v in STOPWORDS.items()}
EN_STOP = STOPSETS["en"]

VARIANT_SETS = {
    "US_SPELL": ("US spelling; the target market uses British spelling", [
        (r"\bcolors?\b|\bcolored\b|\bcolorful\b", "colour"), (r"\bfavorites?\b|\bfavorited\b", "favourite"),
        (r"\bcenters?\b", "centre"), (r"\bbehaviors?\b", "behaviour"), (r"\bhonors?\b", "honour"),
        (r"\blabor\b", "labour"), (r"\bneighbors?\b", "neighbour"), (r"\bflavors?\b", "flavour"),
        (r"\bhumor\b", "humour"), (r"\bcatalogs?\b", "catalogue"), (r"\bdefense\b", "defence"),
        (r"\blicenses?\b", "licence (noun)"), (r"\bgray\b", "grey"), (r"\bjewelry\b", "jewellery"),
        (r"\btraveled\b|\btraveling\b", "travelled/travelling"), (r"\bcanceled\b|\bcanceling\b", "cancelled/cancelling"),
        (r"\bmodeling\b", "modelling"), (r"\blabeled\b", "labelled"), (r"\bfulfill\b", "fulfil"),
        (r"\benrollment\b", "enrolment"), (r"\bcheck(?:s)? (?:payment|deposit)", "cheque"),
        (r"\bsoccer\b", "football"), (r"\bcell ?phones?\b", "mobile phone")]),
    "GB_SPELL": ("British spelling; the target market uses US spelling", [
        (r"\bcolours?\b", "color"), (r"\bfavourites?\b", "favorite"), (r"\bcentres?\b", "center"),
        (r"\bbehaviours?\b", "behavior"), (r"\bhonours?\b", "honor"), (r"\blicences?\b", "license"),
        (r"\bdefence\b", "defense"), (r"\bcheques?\b", "check"), (r"\btravelled\b|\btravelling\b", "traveled"),
        (r"\bcancelled\b|\bcancelling\b", "canceled"), (r"\bcatalogue\b", "catalog"),
        (r"\bjewellery\b", "jewelry"), (r"\benrolment\b", "enrollment"), (r"\bmobile phones?\b", "cell phone")]),
    "BR_WORDS": ("Brazilian Portuguese word; the target market is Portugal", [
        (r"\bcadastr\w*", "registo / registar"), (r"\bcelular(?:es)?\b", "telemóvel"), (r"\bequipe\b", "equipa"),
        (r"\bfato\b", "facto"), (r"\bônibus\b", "autocarro"), (r"\bsaques?\b", "levantamento"),
        (r"\busuários?\b", "utilizador"), (r"\btela\b", "ecrã"), (r"\bPix\b", "(Brazilian payment system)"),
        (r"\bregistro\b", "registo"), (r"\bbônus\b", "bónus"), (r"\bgoleiro\b", "guarda-redes")]),
    "PT_WORDS": ("European Portuguese word; the target market is Brazil", [
        (r"\bregisto\b", "registro"), (r"\btelemóve(?:l|is)\b", "celular"), (r"\bequipa\b", "equipe"),
        (r"\bfacto\b", "fato"), (r"\bautocarro\b", "ônibus"), (r"\blevantamentos?\b", "saque"),
        (r"\butilizador(?:es)?\b", "usuário"), (r"\becrã\b", "tela"), (r"\bSRIJ\b", "(Portuguese regulator)"),
        (r"\bMB ?Way\b|\bMultibanco\b", "(Portuguese payment method)"), (r"\bbónus\b", "bônus"),
        (r"\bguarda-redes\b", "goleiro")]),
    "LATAM_WORDS": ("Latin American Spanish word; the target market is Spain", [
        (r"\bcelular(?:es)?\b", "móvil"), (r"\bcomputadora\b", "ordenador"), (r"\bcarro\b", "coche"),
        (r"\bOXXO\b|\bSPEI\b|\bMercado Pago\b|\bNequi\b", "(Latin American payment method)")]),
    "SPAIN_WORDS": ("Spain-specific Spanish; the target market is Latin America", [
        (r"\bvosotros\b|\bvuestr[oa]s?\b", "ustedes / su"), (r"\bordenador(?:es)?\b", "computadora"),
        (r"\bcoche\b", "carro / auto"), (r"\bDGOJ\b", "(Spanish regulator)"),
        (r"\bBizum\b", "(Spanish payment method)")]),
    "CH_SZ": ("Swiss German does not use ß", [(r"ß", "ss")]),
}
VARIANTS_BY_COUNTRY = {
    "GB": "US_SPELL", "IE": "US_SPELL", "AU": "US_SPELL", "NZ": "US_SPELL", "IN": "US_SPELL",
    "US": "GB_SPELL", "PT": "BR_WORDS", "BR": "PT_WORDS", "ES": "LATAM_WORDS",
    "MX": "SPAIN_WORDS", "AR": "SPAIN_WORDS", "CL": "SPAIN_WORDS", "CO": "SPAIN_WORDS", "PE": "SPAIN_WORDS",
    "CH": "CH_SZ",
}

META_LINE_RE = re.compile(
    r"^\s*(?:\*\*|__)?\s*(?P<key>meta[ -]?title|seo[ -]?title|title|meta[ -]?description|description|"
    r"desc|alt(?:[ -]?text)?|h1|мета[ -]?(?:тайтл|заголовок|описание|title|description)|тайтл|"
    r"описание|дескрипшн|дескрипшен|title[ -]тег|альт)\s*(?:\*\*|__)?\s*[:：]\s*(?:\*\*|__)?\s*(?P<val>.+?)\s*$", re.I)

# ---------------------------------------------------------------- loading


class _HTMLText(HTMLParser):
    BLOCK = {"p", "div", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "br", "tr", "td", "th",
             "table", "section", "article", "header", "footer", "blockquote", "dt", "dd", "figcaption",
             "summary", "details", "pre"}
    SKIP = {"script", "style", "noscript", "template", "svg"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.body, self.title, self.meta, self.alts, self.links = [], [], [], [], []
        self._skip = 0
        self._in_title = False
        self._link = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in self.SKIP:
            self._skip += 1
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            name = (a.get("name") or a.get("property") or "").lower()
            if name in ("description", "og:description", "og:title", "twitter:title", "twitter:description"):
                self.meta.append((name, a.get("content") or ""))
        elif tag == "img":
            if a.get("alt"):
                self.alts.append(a["alt"])
        elif tag == "a":
            self._link = [a.get("href"), ""]
        if tag in self.BLOCK:
            self.body.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self._skip = max(0, self._skip - 1)
        elif tag == "title":
            self._in_title = False
        elif tag == "a" and self._link is not None:
            self.links.append(tuple(self._link))
            self._link = None
        if tag in self.BLOCK:
            self.body.append("\n")

    def handle_data(self, data):
        if self._skip:
            return
        if self._in_title:
            self.title.append(data)
            return
        self.body.append(data)
        if self._link is not None:
            self._link[1] += data


def _clean_lines(text):
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
    out, blank = [], False
    for ln in lines:
        if ln:
            out.append(ln)
            blank = False
        elif not blank and out:
            out.append("")
            blank = True
    return "\n".join(out).strip()


def load(path):
    """Return (kind, segments, links). segments: list of (name, text)."""
    low = path.lower()
    if low.endswith(".docx"):
        return "docx", *_load_docx(path)
    with open(path, "rb") as f:
        raw = f.read()
    for enc in ("utf-8-sig", "cp1251", "latin-1"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if low.endswith((".html", ".htm")) or re.search(r"<(?:html|body|p|div|h[1-6])\b", text[:5000], re.I):
        p = _HTMLText()
        p.feed(text)
        segs = [("body", _clean_lines("".join(p.body)))]
        if p.title:
            segs.insert(0, ("title", " ".join("".join(p.title).split())))
        for name, content in p.meta:
            segs.append((name if name != "description" else "description", content.strip()))
        for i, alt in enumerate(p.alts, 1):
            segs.append(("alt %d" % i, alt.strip()))
        return "html", segs, p.links
    kind = "md" if low.endswith((".md", ".markdown")) else "txt"
    return kind, *_split_meta(text)


def _split_meta(text):
    body_lines, segs, alt_n = [], [], 0
    for ln in text.split("\n"):
        m = META_LINE_RE.match(ln)
        if m and len(m.group("val")) > 2:
            key = m.group("key").lower()
            if "alt" in key or "альт" in key:
                alt_n += 1
                name = "alt %d" % alt_n
            elif "desc" in key or "описан" in key or "дескр" in key:
                name = "description"
            elif key == "h1":
                name = "h1"
            else:
                name = "title"
            segs.append((name, m.group("val").strip()))
        else:
            body_lines.append(ln)
    links = [(u, t) for t, u in re.findall(r"\[([^\]\n]*)\]\(([^)\s]*)[^)]*\)", text)]
    return [("body", "\n".join(body_lines).strip())] + segs, links


def _load_docx(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", "replace")
        rels = {}
        try:
            relxml = z.read("word/_rels/document.xml.rels").decode("utf-8", "replace")
            for rid, target in re.findall(r'Id="([^"]+)"[^>]*Target="([^"]*)"', relxml):
                rels[rid] = target
        except KeyError:
            pass
    paras = []
    for p in re.findall(r"<w:p[ >].*?</w:p>", xml, re.S):
        p = re.sub(r"<w:tab/>", "\t", p)
        p = re.sub(r"<w:br[^>]*/>", "\n", p)
        parts = re.findall(r"<w:t(?: [^>]*)?>(.*?)</w:t>|(\t)|(\n)", p, re.S)
        txt = "".join(a or b or c for a, b, c in parts)
        paras.append(html.unescape(txt))
    links = []
    for rid, inner in re.findall(r'<w:hyperlink[^>]*r:id="([^"]+)"[^>]*>(.*?)</w:hyperlink>', xml, re.S):
        t = html.unescape("".join(re.findall(r"<w:t(?: [^>]*)?>(.*?)</w:t>", inner, re.S)))
        links.append((rels.get(rid, ""), t))
    for anchor, inner in re.findall(r'<w:hyperlink[^>]*w:anchor="([^"]*)"[^>]*>(.*?)</w:hyperlink>', xml, re.S):
        links.append(("#" + anchor, ""))
    text = "\n".join(paras)
    segs, _ = _split_meta(text)
    return segs, links

# ---------------------------------------------------------------- helpers


def script_of(ch):
    name = unicodedata.name(ch, "")
    if not name:
        return "OTHER"
    first = name.split(" ")[0]
    if first in ("CJK", "HIRAGANA", "KATAKANA"):
        return "CJK"
    return first


class Seg:
    def __init__(self, name, text):
        self.name, self.text = name, text
        self.paras = [(m.start(), m.end()) for m in re.finditer(r"[^\n]+", text) if m.group().strip()]
        self._starts = [s for s, _ in self.paras]
        self.sents = []
        for ps, pe in self.paras:
            for m in re.finditer(r"\S.*?(?:[.!?…]+(?=[\s\"'»”)]|$)|$)", text[ps:pe]):
                if m.group().strip():
                    self.sents.append((ps + m.start(), ps + m.end()))
        self._sstarts = [s for s, _ in self.sents]

    def para_no(self, pos):
        i = bisect.bisect_right(self._starts, pos) - 1
        return i + 1 if i >= 0 else 1

    def para_span(self, pos):
        i = max(0, bisect.bisect_right(self._starts, pos) - 1)
        return self.paras[i] if self.paras else (0, len(self.text))

    def sent_span(self, pos):
        i = max(0, bisect.bisect_right(self._sstarts, pos) - 1)
        return self.sents[i] if self.sents else (0, len(self.text))

    def ctx(self, s, e, width=70):
        ps, pe = self.para_span(s)
        a, b = max(ps, s - width), min(pe, e + width)
        while a > ps and a < s and not self.text[a - 1].isspace():
            a += 1
        while b < pe and b > e and not self.text[b].isspace():
            b -= 1
        out = self.text[a:b].strip()
        return ("…" if a > ps else "") + " ".join(out.split()) + ("…" if b < pe else "")

    def where(self, pos):
        d = {"segment": self.name}
        if self.name == "body":
            d["paragraph"] = self.para_no(pos)
        return d


def finding(seg, s, e, check, note, **extra):
    d = {"check": check, **seg.where(s), "match": " ".join(seg.text[s:e].split()), "context": seg.ctx(s, e), "note": note}
    d.update(extra)
    return d


def capped(items, cap=LIST_CAP):
    if len(items) > cap:
        return items[:cap] + [{"truncated": len(items) - cap}]
    return items

# ---------------------------------------------------------------- numbers

DATE_RE = re.compile(r"(?<![\d.,/])(\d{1,2})([./-])(\d{1,2})\2((?:19|20)\d{2}|\d{2})(?![\d])|"
                     r"(?<![\d.,/])((?:19|20)\d{2})-(\d{2})-(\d{2})(?![\d])")
URL_RE = re.compile(r"(?:https?://|www\.)\S+", re.I)
NUM_RE = re.compile(
    r"(?<![\d.,/:])"
    r"(\d{1,3}(?:([.,\u00a0\u202f\u2009'’ ])\d{3})(?:\2\d{3})*(?:([.,])\d{1,2}(?!\d))?|\d+(?:([.,])\d+)?)"
    r"(?![\d])")
TIME_RE = re.compile(
    r"^" + SP + r"?(?:час\w*|ч\b|дн\w*|день|недел\w*|месяц\w*|минут\w*|мин\b|hours?\b|hrs?\b|h\b|days?\b|"
    r"weeks?\b|months?\b|minutes?\b|mins?\b|stunden?\b|std\b|tage?n?\b|wochen?\b|monate?n?\b|minuten?\b|"
    r"horas?\b|días?\b|dias?\b|semanas?\b|meses\b|minutos?\b|heures?\b|jours?\b|semaines?\b|mois\b|ore\b|"
    r"giorni\b|settiman\w*|mesi\b|minuti\b|godzin\w*|dni\b|tygodni\w*|saat\b|gün\b|hafta\b|uur\b|dagen\b|weken\b|"
    r"working days|business days|рабочих дн\w*)", re.I)
AGE_RE = re.compile(r"^" + SP + r"?(?:лет\b|jahren?\b|years? old|anos\b|años\b|ans\b|anni\b|lat\b|yaş)", re.I)
UNIT_OK_AFTER = re.compile(r"^(?:[xх×]|k\b|K\b|fs\b|FS\b|h\b|ч\b|min\b|мин\b|%|€|£|\$|zł|Kč|Ft|kr\b|TL\b|"
                           r"[\s\u00a0\u202f\u2009,.;:!?)\]»\"'’”\-–—/+]|$)")


def _norm_sep(c):
    if c in "\u00a0\u202f\u2009 ":
        return " "
    if c in "'’":
        return "'"
    return c


def parse_value(raw, group, dec, loc):
    s = raw
    if group:
        g = group
        if g in ".,":
            if dec:
                s = s.replace(g, "").replace(dec, ".")
            else:
                # one separator followed by three digits: read as thousands (money is rarely
                # written with three decimals); format_issues() flags the ambiguity
                s = s.replace(g, "")
        else:
            s = s.replace(g, "")
            if dec:
                s = s.replace(dec, ".")
    elif dec:
        s = s.replace(dec, ".")
    for ch in "\u00a0\u202f\u2009 '’":
        s = s.replace(ch, "")
    try:
        v = float(s)
        return int(v) if v.is_integer() else v
    except ValueError:
        return None


def extract_numbers(seg, country, year):
    text = seg.text
    loc = LOCALES.get(country)
    skip = []
    dates = []
    for m in URL_RE.finditer(text):
        skip.append((m.start(), m.end()))
    for m in DATE_RE.finditer(text):
        skip.append((m.start(), m.end()))
        dates.append(m)
    for m in LICENCE_FORMAT_RE.finditer(text):
        skip.append((m.start(), m.end()))
    for k in LICENCE_KEY_RE.finditer(text):
        m = LICENCE_ID_RE.search(text, k.end(), min(len(text), k.end() + 60))
        if m and not re.fullmatch(r"(?:19|20)\d\d", m.group(1)):
            skip.append((m.start(), m.end()))
    nums = []
    for m in NUM_RE.finditer(text):
        s, e = m.span(1)
        if any(a <= s < b for a, b in skip):
            continue
        prev = text[s - 1] if s > 0 else " "
        if prev.isalpha() and prev not in "xх×":
            continue
        if not UNIT_OK_AFTER.match(text[e:e + 3]) and not re.match(r"^[\s\u00a0]", text[e:e + 1] or " "):
            # glued to letters such as 5th, 3D, B2C: not a quantity
            if not re.match(r"^(?:[xх×]|k|K|fs|FS)", text[e:e + 2]):
                continue
        raw = m.group(1)
        group = _norm_sep(m.group(2)) if m.group(2) else None
        dec = m.group(3) or m.group(4)
        # a single '.' or ',' followed by exactly 3 digits in the plain branch cannot happen (grouped branch wins)
        after, before = text[e:e + 16], text[max(0, s - 8):s]
        unit, codes, pos, cur_token = "count", None, None, None
        if re.match(r"^" + SP + r"?(?:%|процент|prozent|percent|por ciento|por cento|pour cent|per cento|procent)", after, re.I):
            unit = "%"
        elif re.match(r"^" + SP + r"?[xх×](?![^\W\d_])(?!" + SP + r"?\d)", after) or re.search(r"(?<![\w])[xх×]" + SP + r"?$", before):
            unit = "x"
        elif re.match(r"^" + SP + r"?-?(?:fach\b|кратн\w*|раз\b|times\b|veces\b|vezes\b|fois\b|volte\b|razy\b|kez\b|keer\b)", after, re.I):
            unit = "x"
        elif TIME_RE.match(after):
            unit = "time"
        elif AGE_RE.match(after):
            unit = "age"
        else:
            mr = CUR_RIGHT.match(after)
            mw = CUR_WORD_RIGHT.match(after)
            ml = CUR_LEFT.search(before)
            if mr:
                cur_token, pos, codes = mr.group(1), "after", CUR_SYMBOLS[mr.group(1)]
            elif ml:
                cur_token, pos, codes = ml.group(1), "before", CUR_SYMBOLS[ml.group(1)]
            elif mw:
                w = mw.group(1).lower()
                for pat, cs in CUR_WORDS:
                    if re.fullmatch(pat, w, re.I):
                        cur_token, pos, codes = mw.group(1), "after", cs
                        break
            if codes:
                unit = "currency"
        if unit == "count" and re.fullmatch(r"(?:199\d|20\d\d)", raw):
            unit = "year"
        value = parse_value(raw, group if group else None, dec, loc)
        if re.match(r"^[kK]\b", text[e:e + 2]) and value is not None:
            value = value * 1000
        nums.append({"start": s, "end": e, "raw": raw, "group": group, "dec": dec, "unit": unit,
                     "codes": codes, "cur": cur_token, "pos": pos, "value": value})
    return nums, dates


CLAUSE_SEP_RE = re.compile(
    r"[,;()]|\b(?:and|und|и|а|y|e|et|i|ve|en|och|og|și|plus|while)\b", re.I)


def _belongs_to_other(text, num, nums, ks, ke):
    """True if the keyword at ks:ke describes a neighbouring number, not this one.

    "Bonus 100 €, minimum deposit 10 €": "minimum deposit" is close to 100 but describes 10.
    """
    if num["unit"] == "x":
        return False
    same = [n for n in nums if n is not num and n["unit"] == num["unit"]]
    if ks >= num["end"]:
        nxt = next((n for n in same if n["start"] >= ke), None)
        if nxt is None or CLAUSE_SEP_RE.search(text[ke:nxt["start"]]):
            return False
        gap = text[num["end"]:ks]
        return bool(CLAUSE_SEP_RE.search(gap)) or len(gap) > nxt["start"] - ke
    if ke <= num["start"]:
        between = text[ke:num["start"]]
        after = text[num["end"]:num["end"] + 25]
        other_kw = any(rx.search(between) for rx in PARAM_RES.values())
        if any(ke <= n["start"] < num["start"] for n in same):
            # the keyword already has a number: "max bet £8 with a £100 bonus"
            cur = re.escape(num["cur"] or "")
            return other_kw or any(re.match(r"\s*(?:%s)?\s*(?:%s)" % (cur, rx.pattern), after, re.I)
                                   for rx in PARAM_RES.values())
        prv = next((n for n in reversed(same) if n["end"] <= ks), None)
        if prv is None:
            return False
        gap = text[prv["end"]:ks]
        if CLAUSE_SEP_RE.search(gap):
            return False
        return other_kw or (bool(CLAUSE_SEP_RE.search(between))
                            and not gap.replace(prv["cur"] or "", "").strip())
    return False


def classify_param(seg, num, nums=()):
    """Nearest parameter keyword within the same sentence and 60 characters."""
    ss, se = seg.sent_span(num["start"])
    sent = seg.text[ss:se]
    nums = [n for n in nums if ss <= n["start"] < se]
    best = None
    for name, rx in PARAM_RES.items():
        for m in rx.finditer(sent):
            ks, ke = ss + m.start(), ss + m.end()
            if ke <= num["start"]:
                dist = num["start"] - ke
            elif ks >= num["end"]:
                dist = ks - num["end"]
            else:
                dist = 0
            if dist > 60 or _belongs_to_other(seg.text, num, nums, ks, ke):
                continue
            # a multiplier is a wager unless it sits next to max win or max bet
            if num["unit"] == "x" and name not in ("wager", "max_win", "max_bet", "withdrawal_limit"):
                continue
            if num["unit"] == "%" and name in ("free_spins", "min_deposit", "max_bet", "max_win", "min_bet", "withdrawal_limit"):
                continue
            if num["unit"] == "currency" and name in ("free_spins", "rtp"):
                continue
            if num["unit"] in ("year", "age"):
                continue
            if num["unit"] == "time" and name not in ("withdrawal", "bonus"):
                continue
            if name == "free_spins" and (num["unit"] != "count" or dist > 25):
                continue
            if name == "wager" and (num["unit"] not in ("x", "count") or (num["unit"] == "count" and dist > 20)):
                continue
            if name == "min_deposit" and (num["unit"] not in ("currency", "count") or (num["unit"] == "count" and dist > 20)):
                continue
            if name == "max_bet" and num["unit"] not in ("currency", "x"):
                continue
            score = dist + {"bonus": 15, "withdrawal": 10}.get(name, 0)
            if best is None or score < best[0]:
                best = (score, name)
    if num["unit"] == "x" and best is None:
        return "multiplier"
    return best[1] if best else None


def format_issues(seg, num, country):
    loc = LOCALES.get(country)
    if not loc or num["unit"] == "year":
        return []
    decs, groups, curs, symbol_pos, cname = loc
    out = []
    g, d = num["group"], num["dec"]
    if d and d not in decs and num["unit"] != "x":
        out.append("decimal separator '%s' is not used in %s (expected '%s')" % (d, cname, "' or '".join(decs)))
    if g and g not in groups:
        if g in decs and not d and num["raw"].count(g) == 1:
            out.append("ambiguous: in %s '%s' separates decimals, so %s can be read as a decimal fraction; "
                       "thousands are written with %s" % (cname, g, num["raw"], " or ".join(
                           {" ": "a space", "'": "an apostrophe"}.get(x, "'%s'" % x) for x in groups)))
        else:
            shown = {" ": "space", "'": "apostrophe"}.get(g, g)
            out.append("thousands separator '%s' is not used in %s (expected %s)" % (
                shown, cname, " or ".join({" ": "space", "'": "apostrophe"}.get(x, "'%s'" % x) for x in groups)))
    if num["unit"] == "currency":
        codes = num["codes"] or set()
        if not (codes & CRYPTO):
            if not (codes & curs):
                out.append("currency %s is not the currency of %s (%s): check that the amount applies to this market" % (
                    num["cur"], cname, "/".join(sorted(curs))))
            elif symbol_pos != "any" and num["pos"] != symbol_pos and len(num["cur"]) <= 3 and not num["cur"].isalpha():
                out.append("in %s the currency sign usually goes %s the amount" % (cname, symbol_pos))
    return out

# ---------------------------------------------------------------- checks


def detect_language(words):
    counts = Counter()
    for w in words:
        lw = w.lower()
        for lang, st in STOPSETS.items():
            if lw in st:
                counts[lang] += 1
    if not counts:
        return None, counts
    (top, n), *rest = counts.most_common(2) + [(None, 0)]
    second = rest[0][1] if rest else 0
    if n >= 2 and n >= 2 * second:
        return top, counts
    return None, counts


WORD_RE = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")


def check_scripts_and_languages(segs):
    fix, info = [], {}
    letters = Counter()
    for seg in segs:
        for ch in seg.text:
            if ch.isalpha():
                letters[script_of(ch)] += 1
    if not letters:
        return fix, info
    dominant = letters.most_common(1)[0][0]
    info["dominant_script"] = dominant
    seen_mixed = set()
    for seg in segs:
        words = list(WORD_RE.finditer(seg.text))
        # 1. words that mix alphabets (homoglyphs)
        for m in words:
            scs = {script_of(c) for c in m.group() if c.isalpha()}
            if len(scs) > 1 and m.group() not in seen_mixed:
                seen_mixed.add(m.group())
                odd = [c for c in m.group() if c.isalpha() and script_of(c) != dominant]
                fix.append(finding(seg, m.start(), m.end(), "mixed_alphabet_word",
                                   "one word mixes alphabets (%s); letters from another alphabet: %s. "
                                   "Looks normal but breaks search and spellcheck" % (
                                       "+".join(sorted(scs)), "".join(odd))))
        # 2. runs of words in another script
        runs, cur = [], []
        for m in words:
            scs = {script_of(c) for c in m.group() if c.isalpha()}
            sc = scs.pop() if len(scs) == 1 else "MIXED"
            if cur:
                gap = seg.text[cur[-1].end():m.start()]
                if "\n" in gap or sc != cur_sc:
                    runs.append((cur_sc, cur))
                    cur = []
            if not cur:
                cur_sc = sc
            cur.append(m)
        if cur:
            runs.append((cur_sc, cur))
        for sc, run in runs:
            if sc in (dominant, "MIXED"):
                continue
            s, e = run[0].start(), run[-1].end()
            if dominant == "LATIN":
                fix.append(finding(seg, s, e, "foreign_script",
                                   "%s text inside a %s-script text" % (sc.title(), dominant.title())))
            elif sc == "LATIN":
                ws = [m.group().lower() for m in run]
                lang, counts = detect_language(ws)
                distinct_stop = len({w for w in ws if any(w in st for st in STOPSETS.values())})
                if len(run) >= 5 and distinct_stop >= 2:
                    fix.append(finding(seg, s, e, "foreign_fragment",
                                       "untranslated fragment%s inside a %s text" % (
                                           " (%s)" % lang if lang else "", dominant.title())))
            else:
                fix.append(finding(seg, s, e, "foreign_script",
                                   "%s text inside a %s-script text" % (sc.title(), dominant.title())))
    # 3. sentences in another language (Latin-script texts)
    if dominant == "LATIN":
        sent_langs = []
        for seg in segs:
            for ss, se in seg.sents:
                ws = [m.group() for m in WORD_RE.finditer(seg.text[ss:se])]
                if len(ws) < 5:
                    continue
                lang, counts = detect_language(ws)
                sent_langs.append((seg, ss, se, ws, lang, counts))
        weight = Counter()
        for _, _, _, ws, lang, _ in sent_langs:
            if lang:
                weight[lang] += len(ws)
        if weight:
            main = weight.most_common(1)[0][0]
            info["dominant_language"] = main
            for seg, ss, se, ws, lang, counts in sent_langs:
                if lang and lang != main and counts[lang] >= 3 and counts[main] <= 1:
                    fix.append(finding(seg, ss, se, "foreign_sentence",
                                       "sentence looks like %s inside a %s text" % (lang, main)))
    elif dominant == "CYRILLIC":
        info["dominant_language"] = "cyrillic (ru/uk/kk/bg/sr…)"
    return fix, info


def check_leftovers(segs):
    out = []
    for seg in segs:
        seen = set()
        for m in LEFTOVER_RE.finditer(seg.text):
            sent = seg.sent_span(m.start())
            if sent in seen:
                continue
            seen.add(sent)
            out.append(finding(seg, m.start(), m.end(), "model_leftover",
                               "service text from the model (refusal, reply to the user or note about its knowledge)"))
        for rx, label in PLACEHOLDER_RES:
            for m in rx.finditer(seg.text):
                out.append(finding(seg, m.start(), m.end(), "placeholder", label + " left in the text"))
        for rx in CITATION_RES:
            for m in rx.finditer(seg.text):
                out.append(finding(seg, m.start(), m.end(), "citation_marker",
                                   "source marker left from the model's web search"))
    return out


def check_markdown(segs, kind):
    if kind not in ("docx", "html"):
        return []
    out = []
    for seg in segs:
        for rx in MARKDOWN_RES:
            for m in rx.finditer(seg.text):
                out.append(finding(seg, m.start(), m.end(), "markdown_leftover",
                                   "Markdown symbols in a finished %s: they will show on the page as is" % kind))
    return out


def check_links(links):
    out = []
    for href, text in links:
        h = (href or "").strip()
        bad = (not h or h in ("#", "/") or h.lower().startswith("javascript:") or
               re.search(r"example\.(?:com|org|net)|yourdomain|your-?site|domain\.com|link-?here|url-?here|"
                         r"\[link\]|ссылка|insert", h, re.I))
        if bad:
            out.append({"check": "placeholder_link", "segment": "links", "match": h or "(empty)",
                        "context": text.strip()[:80], "note": "link without a real address"})
    return out


def check_repeats_and_ends(segs):
    out = []
    body = next((s for s in segs if s.name == "body"), None)
    if body is None:
        return out
    seen = defaultdict(list)
    for ss, se in body.sents:
        norm = re.sub(r"[\W_]+", " ", body.text[ss:se].lower()).strip()
        if len(norm) >= 40:
            seen[norm].append((ss, se))
    for norm, spans in seen.items():
        if len(spans) > 1:
            ss, se = spans[1]
            out.append(finding(body, ss, se, "repeated_sentence",
                               "the same sentence appears %d times (paragraphs %s)" % (
                                   len(spans), ", ".join(str(body.para_no(s)) for s, _ in spans))))
    if body.paras:
        ps, pe = body.paras[-1]
        last = body.text[ps:pe].strip()
        if len(last) > 40 and not re.search(r"[.!?…:;»\"”)\]*_]\s*$", last):
            out.append(finding(body, max(ps, pe - 60), pe, "cut_off_end", "the text seems to end mid-sentence"))
    for ps, pe in body.paras:
        p = body.text[ps:pe]
        opened = p.count("(") - len(re.findall(r"(?:^|\s)(?:\d{1,2}|[a-zа-я])\)", p))
        if opened != p.count(")") or p.count("«") != p.count("»"):
            out.append(finding(body, ps, min(pe, ps + 120), "unbalanced_brackets",
                               "unbalanced brackets or quotes: part of the sentence may be lost"))
    return out


def check_variants(segs, country):
    key = VARIANTS_BY_COUNTRY.get(country)
    if not key:
        return []
    note, items = VARIANT_SETS[key]
    out = []
    for seg in segs:
        for pat, fix in items:
            for m in re.finditer(pat, seg.text, re.I if pat != r"ß" else 0):
                out.append(finding(seg, m.start(), m.end(), "language_variant", note, suggestion=fix))
    return out


def check_patterns(segs, rx_list, check, note, sentence=False):
    out, seen = [], set()
    for seg in segs:
        for rx in rx_list:
            for m in rx.finditer(seg.text):
                if sentence:
                    ss, se = seg.sent_span(m.start())
                    key = (seg.name, ss)
                    if key in seen:
                        continue
                    seen.add(key)
                    d = finding(seg, ss, se, check, note)
                    d["match"] = m.group()
                    d["context"] = " ".join(seg.text[ss:se].split())
                    out.append(d)
                else:
                    out.append(finding(seg, m.start(), m.end(), check, note))
    return out


def run(path, country, year):
    kind, raw_segs, links = load(path)
    segs = [Seg(n, t) for n, t in raw_segs if t and t.strip()]
    country = COUNTRY_ALIASES.get((country or "").upper(), (country or "").upper()) or None
    if country and country not in LOCALES:
        unknown_country = country
    else:
        unknown_country = None

    fix_now, check = [], []
    fix_now += check_leftovers(segs)
    script_fix, lang_info = check_scripts_and_languages(segs)
    fix_now += script_fix
    fix_now += check_markdown(segs, kind)
    fix_now += check_links(links)
    rep = check_repeats_and_ends(segs)
    fix_now += [r for r in rep if r["check"] != "unbalanced_brackets"]
    check += [r for r in rep if r["check"] == "unbalanced_brackets"]
    variants = check_variants(segs, country)

    promises = check_patterns(segs, [PROMISES_RE], "promise_of_winning",
                              "promise of winnings or 'no risk': regulated markets usually ban this in gambling ads")
    comparisons = check_patterns(segs, COMPARISON_RES, "comparison",
                                 "comparison or superlative: who compared, and with what?", sentence=True)
    freshness = check_patterns(segs, [FRESHNESS_RE], "freshness_claim",
                               "'new' or 'recently launched': check the date, models often use old data")

    numbers, formats, years, dates_out, licences, names = [], [], [], [], [], []
    by_param = defaultdict(list)
    for seg in segs:
        nums, dates = extract_numbers(seg, country, year)
        for n in nums:
            param = classify_param(seg, n, nums)
            item = {**seg.where(n["start"]), "raw": n["raw"], "unit": n["unit"],
                    "value": n["value"], "context": seg.ctx(n["start"], n["end"], 60)}
            if n["cur"]:
                item["currency"] = n["cur"]
            if param:
                item["parameter"] = param
            if n["unit"] == "year":
                years.append(item)
                ss, se = seg.sent_span(n["start"])
                old = isinstance(n["value"], int) and n["value"] < year
                near_hint = STALE_HINT_RE.search(seg.text[max(ss, n["start"] - 40):min(se, n["end"] + 40)])
                if old and (seg.name != "body" or near_hint):
                    check.append(finding(seg, n["start"], n["end"], "old_year",
                                         "year %s next to 'best/new/current' or in a meta tag: is it still current in %d?" % (
                                             n["raw"], year)))
                continue
            numbers.append(item)
            if param in CONSISTENCY_PARAMS:
                by_param[param].append((n, item))
            for issue in format_issues(seg, n, country):
                formats.append(finding(seg, n["start"], n["end"], "number_format", issue))
        for m in dates:
            d1, sep, d2, yy = m.group(1), m.group(2), m.group(3), m.group(4)
            dates_out.append({**seg.where(m.start()), "raw": m.group(0), "context": seg.ctx(m.start(), m.end(), 60)})
            if d1 and country:
                a, b = int(d1), int(d2)
                if country == "US" and (a > 12 or sep == "."):
                    formats.append(finding(seg, m.start(), m.end(), "date_format",
                                           "US dates are written month/day/year"))
                elif country != "US" and b > 12 and a <= 12:
                    formats.append(finding(seg, m.start(), m.end(), "date_format",
                                           "looks like a US month/day date; %s puts the day first" % LOCALES.get(country, ("", "", "", "", country))[4]))
        lic_seen = set()
        for m in LICENCE_FORMAT_RE.finditer(seg.text):
            lic_seen.add(m.start())
            licences.append({**seg.where(m.start()), "raw": m.group(), "context": seg.ctx(m.start(), m.end(), 50)})
        for k in LICENCE_KEY_RE.finditer(seg.text):
            window_end = min(len(seg.text), k.end() + 60, seg.sent_span(k.start())[1])
            for m in LICENCE_ID_RE.finditer(seg.text, k.end(), window_end):
                if not any(abs(m.start() - x) < 3 for x in lic_seen) and not re.fullmatch(r"(?:19|20)\d\d", m.group(1)):
                    lic_seen.add(m.start())
                    licences.append({**seg.where(m.start()), "raw": m.group(1), "context": seg.ctx(m.start(), m.end(), 50)})
                break
        for m in NAMES_RE.finditer(seg.text):
            names.append(m.group(1))

    inconsistencies = []
    for param, entries in by_param.items():
        vals = defaultdict(list)
        for n, item in entries:
            if n["value"] is None:
                continue
            unit = n["unit"] if n["unit"] != "currency" else "currency:" + "/".join(sorted(n["codes"] or []))
            vals[(n["value"], unit)].append(item)
        if len(vals) > 1:
            inconsistencies.append({
                "check": "different_values", "parameter": param,
                "values": [{"value": "%s%s" % (v, "x" if u == "x" else ""), "places": [
                    {k: it[k] for k in ("segment", "paragraph", "context") if k in it} for it in items]}
                    for (v, u), items in vals.items()],
                "note": "the same parameter has different values; maybe different offers, maybe an error"})

    body = next((s for s in segs if s.name == "body"), None)
    result = {
        "file": path, "format": kind, "country": country,
        "country_name": LOCALES[country][4] if country in LOCALES else None,
        "year": year,
        "stats": {"words": sum(len(WORD_RE.findall(s.text)) for s in segs),
                  "paragraphs": len(body.paras) if body else 0,
                  "segments": [s.name for s in segs], **lang_info},
        "fix_now": capped(fix_now),
        "check_format": capped(formats + variants),
        "verify": {
            "different_values": inconsistencies,
            "parameters": {k: [it for _, it in v] for k, v in by_param.items()},
            "numbers": capped(numbers, 150),
            "dates": capped(dates_out),
            "years": capped(years),
            "licence_numbers": licences,
            "names": sorted(set(names)),
            "comparisons": capped(comparisons),
            "promises": promises,
            "freshness": capped(freshness),
            "other": check,
        },
        "notes": [],
    }
    if not country:
        result["notes"].append("no --country given: number, currency and date formats were not checked")
    if unknown_country:
        result["notes"].append("country %s is not in the format table: formats were not checked" % unknown_country)
    if kind in ("txt", "md") and not any(s.name != "body" for s in segs):
        result["notes"].append("no meta tags found (lines like 'Title: ...', 'Description: ...')")
    return result


def to_text(r):
    lines = ["file: %s | format: %s | country: %s | words: %s" % (
        r["file"], r["format"], r["country"], r["stats"]["words"])]
    for sec in ("fix_now", "check_format"):
        lines.append("\n== %s (%d)" % (sec, len(r[sec])))
        for f in r[sec]:
            if "truncated" in f:
                lines.append("  … %d more" % f["truncated"])
                continue
            loc = f.get("segment", "") + (" p%s" % f["paragraph"] if "paragraph" in f else "")
            lines.append("  [%s] %s | %s | %s" % (f["check"], loc, f["match"], f["note"]))
    v = r["verify"]
    lines.append("\n== different_values (%d)" % len(v["different_values"]))
    for inc in v["different_values"]:
        lines.append("  %s: %s" % (inc["parameter"], ", ".join(x["value"] for x in inc["values"])))
    for key in ("comparisons", "promises", "freshness", "other"):
        lines.append("\n== %s (%d)" % (key, len(v[key])))
        for f in v[key]:
            if "truncated" in f:
                continue
            lines.append("  %s | %s" % (f.get("match", ""), f.get("context", "")[:110]))
    lines.append("\n== numbers: %d, dates: %d, years: %d, licences: %d" % (
        len(v["numbers"]), len(v["dates"]), len(v["years"]), len(v["licence_numbers"])))
    lines.append("== names: " + ", ".join(v["names"]))
    for k, items in v["parameters"].items():
        lines.append("  param %s: %s" % (k, ", ".join(i["raw"] for i in items)))
    for n in r["notes"]:
        lines.append("note: " + n)
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--country", help="ISO code of the target market, e.g. DE, GB, BR, KZ")
    ap.add_argument("--year", type=int, default=datetime.date.today().year)
    ap.add_argument("--format", choices=("json", "text"), default="json")
    a = ap.parse_args()
    # a Windows console may use a legacy code page that cannot print the report
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        r = run(a.file, a.country, a.year)
    except (OSError, zipfile.BadZipFile, KeyError) as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        sys.exit(1)
    if a.format == "text":
        print(to_text(r))
    else:
        print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

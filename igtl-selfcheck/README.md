<p align="center">
  <img src="https://igamingtextlab.com/assets/Logo%20Header.svg" width="220" alt="iGamingTextLab" />
</p>

<h1 align="center">iGaming Text Self-Check</h1>

<p align="center">
  A free Claude skill for checking AI-generated iGaming texts before you publish: model leftovers, market formats, conflicting bonus terms and every fact to verify. For SEOs who aren't editors.<br/>
  By <a href="https://igamingtextlab.com/?utm_source=github&utm_medium=readme&utm_campaign=igtl-skills&utm_content=selfcheck-header">iGamingTextLab</a> · version 1.2 · updated 22 December 2026
</p>

<p align="center">
  <a href="https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest/download/iGamingTextLab-selfcheck.skill">
    <img src="https://img.shields.io/badge/%E2%AC%87%20Download%20the%20skill-iGamingTextLab--selfcheck.skill-black?style=for-the-badge" alt="Download iGamingTextLab-selfcheck.skill" />
  </a>
</p>

<p align="center">
  <b><a href="https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest/download/iGamingTextLab-selfcheck.skill">Download iGamingTextLab-selfcheck.skill</a></b>
  · open it in Claude · click <b>Save skill</b>
</p>

> 🎁 **Get $40 in free credit** to test iGamingTextLab services — iGaming copy written or checked by our editors.
> [Register at client.igamingtextlab.com →](https://client.igamingtextlab.com/register?utm_source=github&utm_medium=readme&utm_campaign=igtl-skills&utm_content=selfcheck-cta)

## Who it is for

SEO specialists, webmasters and affiliates who generate texts themselves and are not editors. Editors can use it as a fast first pass.

## What the skill does

It splits the check in two. A script does the routine; a person decides on the facts.

The script finds:

- model refusals and replies to the user: "I'm sorry", "As an AI", "Here is the article", "Конечно, вот текст", "Hier ist der Artikel" and similar phrases in 10 languages;
- placeholders: [Brand], {{bonus}}, XXX, TBD, source markers such as [1];
- words where Latin and Cyrillic letters are mixed: they look normal but break search and spellcheck;
- passages in another language;
- number, currency and date formats that do not fit the country: "€10,000.50" in a German text, "$" in a text for Kazakhstan, "12/25/2026" for the UK;
- words from another language variant: US spelling for the UK, Brazilian words for Portugal, Latin American words for Spain;
- one parameter with different values: 35x wagering in the intro and 40x in the FAQ;
- repeated sentences, a text that stops mid-sentence, Markdown in .docx and .html, placeholder links;
- promises of winnings and "no risk".

The script lists for verification:

- every number with its context: bonuses, wagering, deposits, limits, times, RTP;
- dates, years and licence numbers;
- providers, payment methods and regulators;
- comparisons and superlatives: "best", "faster", "unlike other casinos".

Claude then reads the text and marks the places that need the question "how do we know that?". With web search, it checks key terms on the brand's official site and links every value it confirmed.

## Install

You need Claude with **Code execution and file creation** turned on (Settings > Capabilities; on Team and Enterprise plans the organisation owner turns it on). Web search is optional: with it, Claude also verifies key terms against the brand's official site.

1. [Download `iGamingTextLab-selfcheck.skill`](https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest/download/iGamingTextLab-selfcheck.skill).
2. Open the file in Claude (desktop or web) and click **Save skill**.
   Or upload it manually: **Customize > Skills**, click **+**, then **Create skill** and **Upload a skill**, and choose the file. Don't unzip it.
3. Turn the skill on.

## First request

Open a new chat and paste a text:

```
Use the igtl-selfcheck skill. Check this review for Germany before publishing.
Brand: [brand]. Site: [official site].
Title: …
Description: …
[text or file]
```

You can write the request in any language: the report comes back in the language of your request, and quotes from the text stay in the original language.

## How to read the report

1. **Fix now:** what can be fixed without a source.
2. **Verify against the site and T&C:** conflicting values and a table of key terms with the status "matches", "differs", "not found" or "not checked".
3. **Check the logic:** claims, comparisons and promises that need the question "how do we know that?".
4. **What the report does not check:** what needs a person.

To get a cleaned-up version, write "Check and fix leftovers and formats, don't touch the facts".

## Limits

- **The skill does not decide whether a fact is true.** It states a correct value only if it found it on the official site in the same session, and gives the link. Without a source it writes "verify".
- **It does not replace a native speaker.** It cannot tell how the text sounds to a local player.
- **It does not replace a lawyer.** It does not assess whether advertising an operator is legal. For market rules, use the iGamingTextLab market skills, such as igtl-geo-uk or igtl-geo-au.
- **Without web search** there is no check against the site: Claude gives you a list of what to verify, and you verify it.
- **Number and currency formats** are known for 49 countries. For other countries this part is skipped.

## Package contents

```
igtl-selfcheck/
├── SKILL.md                 workflow, report format, rules for facts
├── README.md                this page (not included in the .skill file)
└── scripts/
    └── selfcheck.py         the mechanical check; Python 3 standard library only, no network
```

The script also runs without Claude: `python3 scripts/selfcheck.py text.docx --country DE --format text`.

## Updates

An installed skill does not update itself. When a new version is released, download it from [Releases](https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest) and upload it again.

| Version | Date | Changes |
| :---- | :---- | :---- |
| 1.2 | 22.12.2026 | Fewer false conflicts when a bonus and a minimum deposit or maximum bet are in one sentence; the script no longer fails on Windows consoles with a legacy encoding |
| 1.1 | 21.12.2026 | Instructions and README in English; description shortened to fit the 200-character limit |
| 1.0 | 21.12.2026 | First version, in Russian |

## Feedback and bug reports

Write to [order@igamingtextlab.com](mailto:order@igamingtextlab.com). To make an error easier to reproduce, attach the text, the request, Claude's reply and the skill version number.

## About iGamingTextLab

iGamingTextLab writes, edits and localises iGaming content in 68 languages for 103 markets.

- 🎁 [Register & get $40 credit](https://client.igamingtextlab.com/register?utm_source=github&utm_medium=readme&utm_campaign=igtl-skills&utm_content=selfcheck-footer)
- 🌐 [igamingtextlab.com](https://igamingtextlab.com/?utm_source=github&utm_medium=readme&utm_campaign=igtl-skills&utm_content=selfcheck-site)
- ✉️ [order@igamingtextlab.com](mailto:order@igamingtextlab.com)
- 💬 [Telegram](https://t.me/igamingtextlab)
- 📦 [All free iGTL skills](https://github.com/igamingtextlab/IGTL-SKILLS#available-skills)

[CC BY 4.0](../LICENSE) © iGamingTextLab

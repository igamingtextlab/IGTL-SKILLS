<p align="center">
  <img src="https://igamingtextlab.com/assets/Logo%20Header.svg" width="220" alt="iGamingTextLab" />
</p>

<h1 align="center">IGTL Skills</h1>

<p align="center">
  Free Claude Skills from <a href="https://igamingtextlab.com/?utm_source=github&utm_medium=readme&utm_campaign=igtl-skills&utm_content=header">iGamingTextLab</a>
</p>

<p align="center">
  <a href="https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest/download/iGamingTextLab-ai-humanizer.skill">
    <img src="https://img.shields.io/badge/%E2%AC%87%20AI%20Humanizer-iGamingTextLab--ai--humanizer.skill-black?style=for-the-badge" alt="Download iGamingTextLab-ai-humanizer.skill" />
  </a>
  <a href="https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest/download/iGamingTextLab-geo-germany.skill">
    <img src="https://img.shields.io/badge/%E2%AC%87%20GEO%20Germany-iGamingTextLab--geo--germany.skill-black?style=for-the-badge" alt="Download iGamingTextLab-geo-germany.skill" />
  </a>
  <a href="https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest/download/iGamingTextLab-geo-uk.skill">
    <img src="https://img.shields.io/badge/%E2%AC%87%20GEO%20UK-iGamingTextLab--geo--uk.skill-black?style=for-the-badge" alt="Download iGamingTextLab-geo-uk.skill" />
  </a>
  <a href="https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest/download/iGamingTextLab-geo-au.skill">
    <img src="https://img.shields.io/badge/%E2%AC%87%20GEO%20Australia-iGamingTextLab--geo--au.skill-black?style=for-the-badge" alt="Download iGamingTextLab-geo-au.skill" />
  </a>
  <a href="https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest/download/iGamingTextLab-selfcheck.skill">
    <img src="https://img.shields.io/badge/%E2%AC%87%20Self--Check-iGamingTextLab--selfcheck.skill-black?style=for-the-badge" alt="Download iGamingTextLab-selfcheck.skill" />
  </a>
</p>

<p align="center">
  Pick a skill · download the <code>.skill</code> file · open it in Claude · click <b>Save skill</b>
</p>

---

## 🎁 Get $40 in free credit — try us before you use these skills

These skills are built on the same AI-detection know-how our own editors use
every day in production. Want the real thing instead of (or on top of) a
Claude Skill?

**[Register at client.igamingtextlab.com →](https://client.igamingtextlab.com/haai-register?utm_source=github&utm_medium=readme&utm_campaign=igtl-skills&utm_content=cta-main)**
**and get $40 in credit** to test our services — enough for a full
2,000-word article, on us.

A live editor can review text you already have, or generate new copy from
your brief — with human eyes on every stage, not a single AI pass.
[See how Human-Assisted AI works →](https://igamingtextlab.com/services/human-assisted-ai.html?utm_source=github&utm_medium=readme&utm_campaign=igtl-skills&utm_content=haai-link)

> 4x cheaper than fully human-written content. 8x fewer errors than
> standalone AI tools.

---

## Who we are

iGamingTextLab is an iGaming content studio — **500+ writers and editors
worldwide**, 14 years in the industry, delivering 100% human copywriting
and human-assisted AI content in **68 languages across 103 markets**:
product pages, slot and casino reviews, payment guides, comparison pages,
full-scale localization.

Every piece — human-written or AI-assisted — goes through an editor before
it reaches you. That's the whole premise behind the skills in this repo too.

## Available skills

This repo collects Claude Skills built by our editorial team — free to
download, use, and adapt.

### `igaming-ai-humanizer/`

Rewrites or generates iGaming/casino/betting copy — site content, slot
reviews, bonus pages, landing pages — so it drops the lexical, grammatical,
structural, and statistical patterns that make text read as AI-generated.

Covers English and Russian copy, with an iGaming-specific lexicon (the
"seamless experience" / "unbeatable bonus" kind of filler every casino
site is drowning in) on top of general AI-detection patterns.

```
igaming-ai-humanizer/
├── SKILL.md                      # entry point, two modes: edit / write from scratch
└── references/
    ├── en-markers.md             # English AI-text markers
    ├── igaming-lexicon.md        # iGaming-specific clichés, 10 categories
    ├── ru-markers.md             # Russian-language markers
    ├── structure-and-rhythm.md   # rhythm, punctuation, composition rules
    ├── master-prompt.md          # standalone prompt block — usable on its own
    └── self-check-checklist.md   # final pass before output
```

<p>
  <a href="https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest/download/iGamingTextLab-ai-humanizer.skill">
    <img src="https://img.shields.io/badge/Download-iGamingTextLab--ai--humanizer.skill-black?style=for-the-badge" alt="Download .skill" />
  </a>
  <img src="https://img.shields.io/github/downloads/igamingtextlab/IGTL-SKILLS/total?style=for-the-badge&label=downloads" alt="Downloads" />
</p>

**Install:**
1. Download `iGamingTextLab-ai-humanizer.skill` from
   [**Releases**](https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest).
2. Open the file in Claude (desktop or web) and click **Save skill**.
3. Done — Claude will pull it in automatically whenever you ask it to
   de-AI, humanize, or write natural-sounding iGaming copy.

No Claude Skills on your plan yet, or want this as a standalone prompt
instead? Open `igaming-ai-humanizer/references/master-prompt.md` — it's a
self-contained block you can paste into any Claude conversation or your own
content generator.

**[Full description, example prompts and rules →](igaming-ai-humanizer/)**

### `igtl-geo-germany/`

Writes, edits and checks **German-language** iGaming copy for the **German
market (DE)**: operator, slot and sportsbook reviews, bonus pages, landing
pages, comparisons, FAQs and meta tags. Regulatory content is current as of
October 2026.

Checks operator status against the official GGL Whitelist, keeps product
rules for slots, poker, sports betting and Online-Casinospiele apart, and
handles German tone, formats, payments and responsible-gambling wording.
Germany only — not for Austria or Switzerland. Not legal advice.

```
igtl-geo-germany/
├── SKILL.md                      # the skill: rules, status check, final checklist
└── README.md                     # full description (not included in the .skill file)
```

<p>
  <a href="https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest/download/iGamingTextLab-geo-germany.skill">
    <img src="https://img.shields.io/badge/Download-iGamingTextLab--geo--germany.skill-black?style=for-the-badge" alt="Download .skill" />
  </a>
</p>

**Install:**
1. Download `iGamingTextLab-geo-germany.skill` from
   [**Releases**](https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest).
2. Open the file in Claude (desktop or web) and click **Save skill**.
3. Done — ask Claude to write or check a German iGaming text, or name the
   skill: "Use the igtl-geo-germany skill…".

**[Full description, example prompts and rules →](igtl-geo-germany/)**

### `igtl-geo-uk/`

Writes, edits, audits and localises iGaming copy in **British English** for
the **UK market (Great Britain)**: operator, slot and sportsbook reviews,
bonus pages, landing pages, comparisons, FAQs and meta tags.

Checks operator licences against the Gambling Commission register, applies
GB product rules (slot stake limits, bonus wagering cap, mixed-product ban),
player protection and GAMSTOP, CAP Code advertising rules, and British
formats. Returns a Content Draft plus a Research & QA Report. Great Britain
only — not Northern Ireland or the Crown Dependencies. Not legal advice.

```
igtl-geo-uk/
├── SKILL.md                         # modes, source hierarchy, critical facts, final check
├── README.md                        # full description (not included in the .skill file)
└── references/
    ├── licensing.md                 # register, white label, GB vs Northern Ireland
    ├── products.md                  # slots, casino, poker, betting, bingo, bonuses
    ├── player-protection.md         # checks, limits, self-exclusion, GAMSTOP, payments
    ├── style-and-advertising.md     # British English, formats, advertising, footer
    └── sources.md                   # rules register, verification statuses, change log
```

<p>
  <a href="https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest/download/iGamingTextLab-geo-uk.skill">
    <img src="https://img.shields.io/badge/Download-iGamingTextLab--geo--uk.skill-black?style=for-the-badge" alt="Download .skill" />
  </a>
</p>

**Install:**
1. Download `iGamingTextLab-geo-uk.skill` from
   [**Releases**](https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest).
2. Open the file in Claude (desktop or web) and click **Save skill**.
3. Done — ask Claude to write or check a UK iGaming text, or name the
   skill: "Use the igtl-geo-uk skill…".

**[Full description, modes, example requests and rules →](igtl-geo-uk/)**

### `igtl-geo-au/`

Checks, writes, edits and localises iGaming copy in **Australian English
(en-AU)** — main use: auditing a finished text before publishing. Bookmaker
reviews (sport and racing), bonus pages, landing pages, comparisons, FAQs
and meta tags.

Checks licence claims against the ACMA and state registers, products under
the Interactive Gambling Act, inducements, payments, BetStop and player
protection, mandatory advertising taglines, and Australian localisation
(no "acca", "free bet", £ or GAMSTOP). Australia only. Not legal advice.

```
igtl-geo-au/
├── SKILL.md                         # modes, rule types, summary format, final check
├── README.md                        # full description (not included in the .skill file)
└── references/
    ├── licensing.md                 # ACMA and state registers, licence and domain links
    ├── products.md                  # IGA: what is allowed and prohibited, betting, racing
    ├── player-protection.md         # BetStop, deposit limits, identity verification
    ├── style-and-advertising.md     # Australian English, formats, advertising rules
    └── sources.md                   # rules register, sources and check dates, change log
```

<p>
  <a href="https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest/download/iGamingTextLab-geo-au.skill">
    <img src="https://img.shields.io/badge/Download-iGamingTextLab--geo--au.skill-black?style=for-the-badge" alt="Download .skill" />
  </a>
</p>

**Install:**
1. Download `iGamingTextLab-geo-au.skill` from
   [**Releases**](https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest).
2. Open the file in Claude (desktop or web) and click **Save skill**.
3. Done — paste a text and ask Claude to check it for Australia, or name the
   skill: "Use the igtl-geo-au skill…".

**[Full description, example requests and limits →](igtl-geo-au/)**

### `igtl-selfcheck/`

Checks **AI-generated iGaming texts before publishing**, in any language:
casino, slot and sportsbook reviews, bonus pages, landing pages, FAQs and
meta tags. Made for SEOs, webmasters and affiliates who aren't editors.

A script finds model leftovers, placeholders, number, currency and date
formats that don't fit the market, conflicting bonus terms and repeated or
cut-off text, and lists every fact to verify. With web search on, Claude
checks key terms on the brand's official site. It doesn't decide whether a
fact is true and doesn't replace a native speaker or a lawyer.

```
igtl-selfcheck/
├── SKILL.md                         # workflow, report format, rules for facts
├── README.md                        # full description (not included in the .skill file)
└── scripts/
    └── selfcheck.py                 # the mechanical check, no network access
```

<p>
  <a href="https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest/download/iGamingTextLab-selfcheck.skill">
    <img src="https://img.shields.io/badge/Download-iGamingTextLab--selfcheck.skill-black?style=for-the-badge" alt="Download .skill" />
  </a>
</p>

**Install:**
1. Download `iGamingTextLab-selfcheck.skill` from
   [**Releases**](https://github.com/igamingtextlab/IGTL-SKILLS/releases/latest).
2. Open the file in Claude (desktop or web) and click **Save skill**.
3. Done — paste a text and ask Claude to check it before publishing, or name
   the skill: "Use the igtl-selfcheck skill…".

**[Full description, example request and limits →](igtl-selfcheck/)**

More skills land here over time — watch the repo to get notified.

## Talk to us

- 🎁 [Register & get $40 credit](https://client.igamingtextlab.com/haai-register?utm_source=github&utm_medium=readme&utm_campaign=igtl-skills&utm_content=cta-footer)
- 🌐 [igamingtextlab.com](https://igamingtextlab.com/?utm_source=github&utm_medium=readme&utm_campaign=igtl-skills&utm_content=footer)
- ✉️ [order@igamingtextlab.com](mailto:order@igamingtextlab.com)
- 💬 [Telegram](https://t.me/igamingtextlab)
- 💼 [LinkedIn](https://www.linkedin.com/company/igaming-text-lab/)
- 📷 [Instagram](https://www.instagram.com/igamingtextlab/)

## License

[CC BY 4.0](LICENSE) © iGamingTextLab — free to use and adapt with attribution.

# legal-cite-check — does the case you cited exist, and is it the case you named?
Live web tool: https://verifycites.com/legal/?ref=gh-legal-cite-check

> **Not legal advice. This tool only checks whether a cited case exists in CourtListener and whether the case name matches. It does not check whether the case supports your argument, whether quotes or pin cites are accurate, or whether the case is still good law. A case marked NOT FOUND may still exist (CourtListener's coverage is incomplete); a case marked VERIFIED may still be wrong for your purpose. Read every case you cite.**

**Try it in your browser:** Paste a motion or brief at https://verifycites.com/legal/?ref=gh-legal-cite-check. The page extracts each citation in the browser and, for a reported court citation, asks CourtListener whether a record exists at that volume and page (I&N Dec. citations are checked against a BIA library); the document stays in the browser and only the extracted citation is sent.

## What it checks / what it doesn't

Checks, for each full case citation in a brief, motion, or letter:

- whether a case exists at that volume / reporter / page in CourtListener;
- whether the case name written in the text matches the case at that cite.

It does NOT check: whether the case supports your proposition, quote
accuracy, pin cites, good-law / overruled status (that needs a citator),
statutes, regulations, law reviews, or `id.` / `supra` / short-form cites
(those are labelled `NOT_CHECKED`).

Target users: solo and small-firm lawyers, paralegals, and law-school legal-writing courses.

## Labels (and what to do next)

See `docs/labels.md`. In short: `VERIFIED` (found, name matches),
`CITED` (found, name not compared or only partly matches), `AMBIGUOUS`
(more than one match), `MISMATCH` (a different case sits at this cite),
`NOT_FOUND` (valid format, no case at this cite in CourtListener),
`INVALID_REPORTER`, `RATE_LIMITED`, `NOT_CHECKED`. Uncertainty only ever
downgrades a label, never upgrades it. Labels describe only what
CourtListener returned.

## Full check with CourtListener (CLI)

```bash
pip install .
python -m legalcite check brief.md --md report.md --json report.json --html report.html
python -m legalcite check brief.md --fail-on not_found,invalid_reporter,mismatch
```

Exit 1 if any citation has a `--fail-on` label, 0 otherwise, 2 on usage
error. Without a token, every citation is `NOT_CHECKED` (extraction
only) — that is not a crash.

Optional extras: `pip install .[rapidfuzz]` for rapidfuzz name matching
(a pure-Python fallback is built in); `pip install .[eyecite]` plus
`LEGALCITE_USE_EYECITE=1` to try eyecite first, with regex fallback.

## GitHub Action

```yaml
on: [pull_request]
permissions: { contents: read }
jobs:
  cites:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: szzxli/legal-cite-check@main
        with: { files: "briefs/**/*.md" }
        env: { COURTLISTENER_TOKEN: "${{ secrets.COURTLISTENER_TOKEN }}" }
```

## Your CourtListener token and its terms

The CLI and Action use **your own free token** from the environment
variable / Actions secret `COURTLISTENER_TOKEN`. It is masked in Actions
and never printed, logged, cached, or included in reports or artifacts.
By default the CLI sends CourtListener **only the extracted citation
strings**, never your brief text (`--send-full-text` is off by default).

CourtListener membership API access is for personal, educational,
research, journalistic, and exploratory use; solo practitioners and
firms with ≤5 attorneys are welcome. It may **not** power a
revenue-positive commercial product, and internal tools for
organizations count as commercial. Large firms and organizations need
their own agreement with Free Law Project. Read the terms before use:
https://free.law/membership/allowed-api-usage/ — see also
`docs/courtlistener-terms.md`. No commercial use until a separate
agreement is signed.

## Accuracy (benchmark v0.1)

See `benchmark/`. The v0.1 seed is small (5 bad-citation candidates +
6 real controls with mock fixtures + 7 pending placeholders), so all
rates are **signals, not rates**: counts are reported with sample sizes
and every miss / false alarm is listed by id. The live benchmark has
**not** been run: it is blocked pending a user-supplied
`COURTLISTENER_TOKEN` (no token was created or used for this build).
Replay results in `benchmark/results/` use clearly-labelled MOCK
fixtures, not real CourtListener payloads.

Known limits: CourtListener coverage gaps (especially state and
unpublished cases) can make real cases `NOT_FOUND`; the tool does not
check propositions or quotes, which is a large share of the problems
courts describe.

## Privacy

See `docs/privacy.md`. On the live page, the document stays in the browser
and only the extracted citation is sent for a CourtListener lookup. CLI:
reports are written only where you ask; default request body is citation
strings only.

## Credits

CourtListener / Free Law Project; eyecite (BSD-2-Clause); reporter table
in `web/reporters.json` is a small hand-written table (see
`VERIFICATION.md` — the full reporters-db dataset was not bundled).
Benchmark discovery source: see `benchmark/SOURCES.md` (CC BY 4.0, with
attribution) — used as a pointer to court decisions only; seed findings
are pending live verification.

## License

MIT. See `LICENSE`.
## v2 (local-only prototype): trilingual web UI + opinion translation viewer

**Status: the public page is the live tool linked at the top. The notes below describe local files under `web/` in this repository.**

New in v2:

- Web UI language switcher (English / Espa\u00f1ol / \u4e2d\u6587) in `web/`:
  all UI strings, result-label explanations, help text, and the
  disclaimer are translated (`web/i18n.js`). Every language carries
  exactly the same set of UI keys (enforced by
  `web/tests/test_i18n_translate.js`). The English disclaimer is
  authoritative; Spanish and Chinese disclaimers are marked as
  translations. Label codes (`VERIFIED`, `NOT_CHECKED`, ...) never change.
- Opinion translation viewer on the same page: paste opinion text, split
  by paragraph, with an original-vs-translation side-by-side view and a
  prominent machine-translation warning in all 3 languages. The
  **original text prevails** and the translation is **not legal advice**.
- CLI `--lang en|es|zh`: translates report headings only; the English
  disclaimer in every report stays authoritative.

What is NEVER translated (verbatim preservation, `web/translate.js`):

- case names, full citations, reporter abbreviations, and numbers.
  They are masked out (placeholders) before any text leaves the browser
  and restored verbatim afterwards, reusing the citation patterns in
  `web/extract.js`. A node test proves protected spans survive a
  translation round trip unchanged.

Machine-translation limits (read before relying on any translation):

- Translation is **OFF by default**: there is no default endpoint, no
  shipped key, and no paid service. The page translates nothing locally.
  To enable it, the user enters their own LibreTranslate-compatible
  `/translate` URL; that pasted opinion text is then sent to that
  endpoint (and only there). With no endpoint configured, the page says
  so clearly and leaves the text untranslated.
- v2 assumes the pasted opinion is in English. Legal machine
  translation can mistranslate holdings, negations, and conditions;
  Spanish output is generally stronger than Chinese for legal English,
  but neither is reliable for a filing decision. Always read the
  original. This viewer does not fetch opinions from CourtListener
  itself \u2014 the user pastes the text.
- No server, no cost, no token: v2 adds no backend and no
  CourtListener token use. Citation extraction in these local files
  does not send the document. Translation runs only if the user sets
  an endpoint. A briefing fetch, described below, can send saved
  court, topic, and citation query strings when the user asks for it.

### Query auto-translation (v2 behaviour)

On a Chinese or Spanish UI, clicking search automatically translates the
query to English and then searches the English query -- the user never
has to translate by hand. The search panel and the results area both keep
two lines: the original query and the auto-translated English query.
The English query is editable: if the user spots a mistranslation, they
edit the English query and click "Search with this English query" to
re-search without re-translating. On an English UI no translation is
applied. Citation-format content (volume, reporter abbreviation, page)
and numbers are masked before translation and restored verbatim, so
`347 U.S. 483 (1954)` can never come back as a translated or renumbered
cite. Query translation shares the opinion viewer's user-supplied
LibreTranslate-compatible endpoint setting (source = UI language,
target = English). If no endpoint is configured, or translation fails,
the page says so plainly, generates no English query, claims no English
search, and runs citation extraction on the original query only.

## Daily Legal Briefing ("每日法律简报") — local-only, first version

**Status: local prototype only, not pushed or deployed.** A section on the
web page, in the "查自己的导航" line: a morning briefing, open-and-see.

What it does:

- 1-minute onboarding: pick a state (first version ONLY California, Texas,
  Florida, New York — California first), pick topics/issues, paste cases
  you follow. Saving preferences immediately shows a briefing: real items
  when the CourtListener fetch returns ranked matches, otherwise a
  CLEARLY LABELLED SAMPLE briefing (fictional examples marked SAMPLE/示例,
  never presented as real cases) so the page is never an empty state.
- 30-second overview at the top: three counts only — followed-case
  updates, upcoming deadlines, state new-rule items.
- Items in appeal order, total cap 5 (about 5 minutes): (a) followed
  cases — new progress found via CourtListener search; (b) state new
  rules + deadline countdown; (c) court fines news in the user's state
  courts on the user's topics. Every item carries a one-line "why this
  matters to you" (state + topic + which followed case it relates to);
  items with no statable reason are dropped, never shown bare. Every
  item links to its original source.

Limits (read before relying on any briefing item):

- NO email push, NO account, NO server, NO CourtListener token.
  Preferences live only in browser localStorage, with a clear-all button.
- The rules/deadlines bucket comes ONLY from entries the user typed
  (each with a date and a source link);
  countdowns are computed from those dates alone. If nothing is
  verified, that bucket honestly shows empty.
- Item text uses only title/court/date/snippet
  fields from the source. The why-line is generated from the match and
  is labelled as such. Not legal advice — read every original.
- The live fetch runs only when the user clicks "Get today's briefing"
  and sends only saved court/topic/citation query strings (never brief
  text). If the fetch is blocked (sign-in, CORS, or rate limit), the
  page says so plainly and falls back to manual mode (user-pasted
  CourtListener links/text, ranked the same way). The page does not add
  items to fill the briefing.

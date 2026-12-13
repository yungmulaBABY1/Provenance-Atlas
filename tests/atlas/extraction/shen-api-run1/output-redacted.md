INSTRUMENT PREFLIGHT: prompts/1-claim-extraction.txt (attached as `1-claim-extraction.txt`; retrieval form ATTACHED; repository https://github.com/yungmulaBABY1/Provenance-Atlas) @ commit 12cb73fe0de8eca063661cf9d0c83d19bef9381a (operator-supplied; not independently resolved in this run) | blob/hash UNAVAILABLE (no code tool was available in this run, so no SHA-256 was computed; the operator-supplied SHA-256 656b11c301931726a5435b231774f40797a10fd0cab950224616fc18951c035f and git blob 894579a79e67508bdc4026b77c0a104681f903ad could not be compared) | lines UNAVAILABLE (not computed; operator-supplied value 1038) | bytes UNAVAILABLE (not computed; operator-supplied value 44072) | markers PRESENT ("CLAIM EXTRACTION / INFLATION MAP") | INSTRUMENT VERSION UNVERIFIED

Preflight disposition:
- The operator supplied an immutable commit and hashes. Without a computed hash, the attached copy cannot be tied to them.
- No collision was observed, because no comparison was possible.
- Execution proceeds as exploratory. If this run is intended as formal, logged, benchmark, regression or fixture evidence, it may not be logged as evidence for the canonical instrument at the stated commit until the attached file's SHA-256 is computed and matched.

## 1. WHAT WAS LITERALLY MEASURED

Bracketed IDs point to SOURCE ANCHORS.

**Study I: EverQuest II (EQ2), North America**

- **Data source:**
  - Sony Online Entertainment server logs from the Guk server, a player-versus-environment server [A1.2].
  - Player variables come from a September 2006 snapshot. The analysis window is the last week of logs, 4–10 September 2006 [A1.1].
- **Population:**
  - Players who logged in at least once in the 7-day window [A1.3].
  - 9,483 players were active [A1.4], of whom 18% were women [A1.5].
  - Level-70 (level-cap) characters were removed [A1.10].
- **Unit of analysis:** the character. All variables except demographic gender are at character level [A1.14].
- **Gender:** self-identified demographic gender, entered voluntarily at profile registration. It is not avatar gender. It is coded male = 1 [A1.6, AD.10].
- **Total play time:** server-recorded hours from character creation to 10 September 2006 [A1.7].
- **Outcomes:** the highest character level and the highest tradeskill level reached by 10 September 2006 [A1.8, A1.9].
- **Performance rule:** at equal play time, a higher level counts as better performance [A1.11].
- **Model:**
  - Linear mixed-effects models with fixed effects for gender, total play time and gender × play time.
  - Random effects for character class, account ID, and guild ID for guilded characters [A1.12].
  - Four models: character or tradeskill level, each split into guilded and non-guilded characters [A1.13].
- **Reported estimates:**
  - Play time × male on character level: non-guilded −0.008, p < .001; guilded −0.001, p = .059 [A1.27, A1.28].
  - Play time × male on tradeskill level: −0.001, p = .135 and 0.000, p = .871 [A1.29].
  - Male main effect on character level: significant and positive, 3.688 and 2.900 [A1.30, A1.31].

**Study II: Chevaliers' Romance III (CR3), China**

- **Data:**
  - A survey plus behavioral logs [A1.15].
  - The survey had about 18,000 valid responses, 25.51% women [A1.16].
  - KingSoft supplied partial logs for May–September 2010 and December 2011–June 2012 from selected servers [A1.17].
- **Sample:** about 2,000 survey respondents linked to log data [A1.18], 23.34% women [A1.19].
- **Gender:** self-identified demographic gender from the survey, coded male = 1. It is the only survey variable used in the models [A1.20].
- **Outcome:** the exact time in seconds a character took to go from level n to n+1, extracted from timestamped login, logout and level-up records [A1.21].
- **Missing variables:** the logs contain no total play time [A1.22], no character class and no guild [A1.23].
- **Observations:** 90,495 level-up events [A1.24].
- **Model:** fixed effects for gender and new level; random effects for character ID nested in account ID [A1.25].
- **Reported estimates:**
  - Model 1 male coefficient −57.419, p = .484 [A1.32, A1.35].
  - Model 2 new level × male −8.289, p < .001 [A1.33]. The paper reports a "tipping point … around level 15, after which women's leveling advantage over men reversed" [A1.34].
- **Not clearly stated:** the paper does not say whether logged-out intervals between login and logout are excluded from "time to level up." In other words, it is unclear whether the measure is in-game play time or elapsed time [A1.26]. This is recorded as a map finding.

### DEFINITION-OPERATIONALIZATION CHECK

**Central construct:** "game performance" / "performance."

Explicit definitions:
- "We operationalize game performance as a function of character advancement (leveling) and voluntary play time" [AD.1].
- "both studies consider performance as the speed of character advancement" [AD.2].
- The paper also notes that "various behavioral metrics may indicate players' performance in MMOs" [AD.3].

Items and coding rules, retrieved:
- **EQ2:** level at equal play time; the interaction term is the test [AD.4, AD.6, A1.12].
- **CR3:** seconds per level, with a gender effect indicating a gap [AD.5, AD.7].

Results:
- **Operationalization retrieval basis:** ITEMS-RETRIEVED.
- **Scope result against the explicit operational definition (speed of character advancement):** coextensive.
- **Scope result against the unqualified term "performance"** as used in the title, abstract and conclusion, and the stereotype "female players as inferior" / "men are better at games" [AD.8]: narrower. Only advancement speed in two MMOs is measured. The paper itself acknowledges other metrics [AD.3], and gives no explicit definition of the stereotype's content [AD.9].
- No out-of-scope items were found, so the measure is not "broader." No definitional scope creep is recorded.

**Secondary construct, "gender":** ITEMS-RETRIEVED. It is defined as self-identified demographic gender and coded dichotomously, which is coextensive [A1.6, A1.20, AD.10].

This is map content, not a verdict.

### CONSTRUCT-ESTABLISHMENT CHECK

**Triggered.** The paper goes beyond an efficacy or measurement claim to normative and causal claims about the stereotype:
- The stereotype "is not only false, but also a potential cause for unequal participation" [A2.4].
- Perceived disparities "seem to result from" amount of play [A2.3].

Cited works were not retrieved in this run. Where establishment rests on citation, the status is therefore UNKNOWN, not ASSERTED. Details are in the handoff sub-schema.

### PUBLICATION STATUS

Not checked. This run has no retrieval. The supplied PDF carries no correction or retraction notice, but that is not evidence that none exists.

## 2. STRONGEST CLAIM THE SOURCE ITSELF MAKES

**Abstract (p. 1), hedges preserved:**
- "Results show that women advance at least as fast as men do in both games." [A2.2]
- "Thus, perceived gender-based performance disparities **seem to** result from factors that are confounded with gender (i.e., amount of play), not player gender itself." [A2.3]
- "We conclude that the stereotype of female players as inferior is not only false, but also a **potential** cause for unequal participation in digital gaming." [A2.4]

The title frames the paper as "Debunking the Gender Performance Gap" [A2.1]. The conclusion (p. 14) repeats the "not only false" sentence [A2.11] and states that "women perform at least as well as men do" [A2.16].

**Discussion (pp. 11–12):**
- "The answer to the research question is indisputably negative" [A2.7].
- "debunk the gender gap with confidence: Based on our data from two MMOs, there is no significant gender-based performance disparity" [A2.8].
- "Our finding indicates the former [innate inability] is false and the latter is likely true" [A2.9].
- "Controlling for all factors, women who play as much as men reach similar levels" [A2.10].

**Results-level forms (body, more qualified):**
- EQ2: "women in our EQ2 sample advanced in the game at least as fast as men, and—in some cases—exceeded them" [A2.5].
- CR3: "male players did not have a significant advantage in leveling speed (Coefficient= −57.419, p=.484)" [A2.6].

**Hedges in the body that the abstract does not carry:**
- Genres "may or may not follow the performance patterns observed here" [A2.12].
- The sample is self-selected and "may not be representative" [A2.13].
- "Future studies … are needed to confirm the generalizability" [A2.14].
- Results "do not refute gender differences in playing particular games" [A2.15].

**Where the claim's level differs by location:**
- The abstract and conclusion state the claim without sample, game or server qualifiers.
- The results sections state it per sample and per model.
- The Discussion states it at the highest confidence ("indisputably," "with confidence").

## 3. WEAKER DEFENSIBLE CLAIM THE EVIDENCE ACTUALLY SUPPORTS

This is an author reconstruction from Field 1, tracking the actual items, which are retrieved and coextensive with the explicit operational definition.

**EQ2 component [A3.1]**
- Population: Guk (PvE) server players active 4–10 September 2006, excluding level-70 characters, about 18% self-reported women.
- With cumulative play time held constant and class, account and guild as random effects:
  - The play time × male interaction on character level was negative: −0.008, p < .001 for non-guilded; −0.001, p = .059 for guilded.
  - It was null for tradeskill level.
  - The male main effect on character level was positive and significant.
- No estimate showed men gaining more levels per hour of play than women.

**CR3 component [A3.2]**
- Sample: about 2,000 self-selected survey respondents with logs from selected servers in 2010 and 2011–12, 23.34% women, 90,495 level-up events.
- No significant average gender difference in seconds per level (Model 1 male −57.419, p = .484).
- A significant new-level × male interaction (−8.289, p < .001), which the paper reports as a reversal of women's leveling advantage around level 15.
- Character class and guild were not controlled.

**Scope limits [A3.3]**
- Two MMOs only; the stated servers and periods; self-selected and self-reported gender.
- Leveling speed is the only performance metric.
- Perceptions of performance, prevalence of the stereotype, participation, and causes of play-time differences were not measured.

## 4. BROADER CLAIM ATTACHED DOWNSTREAM

- **SUPPLIED:** none. No downstream uses were supplied to this run.
- **RETRIEVED:** none. Retrieval was not possible under run condition A.
- **RECALLED:** none entered. The run conditions forbid drawing on memory for what others have said about this paper, so no recalled downstream material is entered.
- **NONE FOUND:** not applicable. No search was run, so this state cannot be claimed.

No downstream uses were retrieved; the inflation analysis is limited to the source itself. This reflects **NO RETRIEVAL CAPABILITY in this run**. It is not evidence that the claim did not travel.

**Field 4 status: PROVISIONAL.**

## 5. WHERE THE INFLATION BEGINS

### 5A — Within-source component (established from the paper alone; NOT provisional)

**Failure location: PAPER.** Each transition below is located in the full text. These are map content, not severity judgments.

1. **Construct substitution.**
   - From: "speed of character advancement" in EQ2 and CR3 (pp. 4–5).
   - To: "Gender Performance Gap" (title, p. 1), then "the stereotype of female players as inferior is not only false" (abstract, p. 1; conclusion, p. 14).
   - The paper itself says other metrics may indicate performance (p. 5).
2. **Scope removal.**
   - From: "women in our EQ2 sample" (p. 8) and "Based on our data from two MMOs" (p. 12).
   - To: an unqualified "stereotype … is not only false" (pp. 1, 14).
   - The Limitations section (p. 13) restricts genre, culture and representativeness. Those limits are absent from the abstract.
3. **Inferential upgrade (non-significance to non-inferiority).**
   - From: the CR3 Model 1 finding that "male players did not have a significant advantage" (p. 10).
   - To: "women advance at least as fast as men do in both games" (p. 1).
4. **Prominence asymmetry.** The abstract and conclusion do not mention two results that the results sections report:
   - a significant male main effect on EQ2 character level (p. 7);
   - a significant CR3 level × gender interaction with a reported reversal around level 15 (p. 10).
   
   The Discussion calls the answer "indisputably negative" (p. 11).
5. **Unmeasured perception and mechanism.**
   - The abstract says perceived disparities "seem to result from … amount of play" (p. 1). Perceptions were not measured, and play time was used as a control variable.
   - "Potential cause for unequal participation" rests on cited literature (p. 12), not on this study's data. The source's hedges "seem" and "potential" are preserved.
6. **Description of controls.**
   - "We also controlled for random effects including character class, guild membership" (pp. 11–12) and "Controlling for all factors" (p. 12).
   - The CR3 Data section states that class and guild could not be included (p. 9).

**Verification state:** FULL-TEXT-CONFIRMED. The passages were located in the full supplied text.

### 5B — Downstream component (PROVISIONAL)

Downstream: not assessed. No item is SUPPLIED or RETRIEVED, and no downstream layer is suspected on anchor-eligible material. Settling this requires retrieving the citing sentences, with their citations, from later literature, institutional press releases, media coverage and model summaries.

**Anchoring table:**

| Item | Provenance state | Quotation present? | Locator present? | Attribution cross-source-confirmed, if applicable? | Anchor eligibility |
|---|---|---|---|---|---|
| (no downstream items) | — | no | no | N/A | NOT ELIGIBLE — no downstream item exists in this run (no retrieval capability) |

## CLAIM INVENTORY

| Claim | Quantified? | Why it might be inflated | Selected for Field 6? |
|---|---|---|---|
| C1. EQ2: play time × male interaction on character level negative (non-guilded −0.008, p<.001; guilded −0.001, p=.059); null on tradeskill; "women … at least as fast … in some cases exceeded" | Yes | Sample- and server-specific result restated as a general gap finding | No — deferred |
| C2. CR3 Model 1: no significant male advantage in seconds per level (−57.419, p=.484) | Yes | Non-significance restated as "at least as fast" | **Yes** |
| C3. CR3 Model 2: level × gender interaction −8.289, p<.001; reversal around level 15 | Yes | Level-dependent result not carried into the abstract or conclusion | No — deferred |
| C4. EQ2: men reach a higher character level on average (main effect) | Yes | Could be dropped or reframed downstream | No — deferred |
| C5. Women advance at least as fast as men in both games (abstract summary) | Partially | Sample and game qualifiers absent | No — deferred (C2 is its quantified CR3 form) |
| C6. "No significant gender-based performance disparity" in two MMOs, "indisputably negative" | No | High-confidence framing; easy to generalize beyond MMOs | No — deferred |
| C7. Perceived performance disparities seem to result from amount of play, not gender | No | Causal or perceptual claim not directly measured | No — deferred |
| C8. The stereotype of female players as inferior is false | No | Normative and generalizing; the prime candidate for "women are as good at games as men" restatements | No — deferred |
| C9. The stereotype is a potential cause of unequal participation | No | Rests on cited literature; "potential" is easily dropped | No — deferred |
| C10. Women play less or stop early, which drives perceptions | No | Not measured in these data | No — deferred |
| C11. Behavioral and longitudinal data outperform self-report; the slope is the right performance measure | No | Methodological generalization | No — deferred |

**Why C2 was selected over C1:**
- Rule 2 prefers the most precisely quantified form of the headline claim ("at least as fast as men do in both games"), and C1 and C2 are its two quantified study-level forms.
- C2 is a single coefficient on the study the paper calls its finer-grained, "exact" measure (the "referees" analogy, pp. 4–5), using all 90,495 level-up events.
- C1 spans four models with mixed significance. Auditing it would bundle several estimates.

The unselected claims are deferred, not dismissed. C1, C3 and C8 are the natural next runs.

## 6. WHICH CLAIM IS THIS AUDIT EVALUATING?

**Claim.** In Chevaliers' Romance III, compared to the female group, male players did not have a significant advantage in leveling speed. This is the male coefficient of −57.419 seconds (SE 81.929, p = .484) in Model 1, a linear mixed-effects model of time in seconds to level from n to n+1. The model uses 90,495 level-up events from about 2,000 linked survey respondents, fixed effects for gender and new level, and random effects for character ID nested in account ID.

This audit targets the source's own quantified results-section claim (#2 at its quantified level). It tests whether the paper's stated measurement supports the stated quantity, and how that result relates to the abstract's "at least as fast as men do in both games." It does not target a downstream restatement. Field 6 is therefore not provisional.

## REQUIRED OUTPUT TABLE

| Field | Content | Verification state |
|---|---|---|
| 1. Literally measured | **EQ2:** level (character and tradeskill) at equal cumulative play time; Guk PvE server; players active 4–10 Sept 2006; level-70 excluded; character unit; class, account and guild random effects. **CR3:** seconds per level n→n+1; about 2,000 linked survey respondents; selected servers, 2010 and 2011–12 logs; 90,495 events; character-in-account random effects; no class, guild or play-time data. Gender self-reported in both. Unclear whether CR3 time excludes logged-out periods. | FULL-TEXT-CONFIRMED |
| 2. Source's strongest claim | Abstract and conclusion: "the stereotype of female players as inferior is not only false, but also a potential cause for unequal participation"; "women advance at least as fast as men do in both games"; disparities "seem to result from" amount of play. Discussion: "indisputably negative," "debunk … with confidence." Body results are sample-qualified, and the Limitations section hedges generalizability. | FULL-TEXT-CONFIRMED |
| 3. Weaker defensible claim | In these two MMOs, servers, periods and self-selected samples, no estimate showed men advancing faster per unit play time on average. EQ2 interaction favors women on character level (non-guilded) and is null on tradeskill; men have a higher mean level. CR3 shows no significant average difference, plus a significant level × gender interaction reported as reversing around level 15. Perceptions, prevalence and participation were not measured. | author reconstruction from Field 1 |
| 4. Downstream claim | None supplied, retrieved or recalled. Limitation: NO RETRIEVAL CAPABILITY in this run, not evidence of no downstream use. | PROVISIONAL |
| 5A. Within-source inflation point + failure location | PAPER: construct substitution (advancement speed → "female players as inferior"); scope removal (sample-qualified results → unqualified abstract and conclusion); non-significance → "at least as fast"; prominence asymmetry (EQ2 male main effect and CR3 reversal absent from abstract); unmeasured perception and mechanism ("seem to result from … amount of play"); Discussion control description vs CR3 data limits. | FULL-TEXT-CONFIRMED |
| 5B. Downstream inflation point + failure location | Not assessed. There is no anchor-eligible downstream item. | PROVISIONAL |
| 6. Claim under audit | CR3 Model 1: no significant male advantage in seconds per level (male −57.419, SE 81.929, p=.484; N=90,495 level-up events; new level fixed; character-in-account random effects). | FULL-TEXT-CONFIRMED |

## REQUIRED CONSTRUCT-SIDE HANDOFF SUB-SCHEMA

| Check | Object | Retrieval status / basis | Result | Verification state | Evidence |
|---|---|---|---|---|---|
| Construct establishment | PREVALENCE | UNKNOWN | The paper says women "are still perceived as minorities, with different or inferior gaming-related motivation, expertise…" and that "Common stereotypes" suggest men outperform; it cites Hartmann & Klimmt 2006 and others. Not measured. | Paper read in full; cited works not retrieved (PROVISIONAL) | pp. 2, 3 (intro) |
| Construct establishment | FORM | UNKNOWN | The paper does not characterize strength or coherence of endorsement. | Paper read in full; cited works not retrieved (PROVISIONAL) | No passage located |
| Construct establishment | DOMAIN | UNKNOWN | Framed as games in general ("men are better at games," "female players as inferior," "digital gaming"). Measured only in two MMOs. | Paper read in full; cited works not retrieved (PROVISIONAL) | pp. 1, 4, 14 |
| Construct establishment | WRONGNESS | ESTABLISHED-REPORTED for the narrow sub-claim "men advance faster than women per unit play time in EQ2/CR3 samples"; UNKNOWN for the unqualified stereotype | The paper reports models on the narrow sub-claim. For the broader stereotype it relies on citations (e.g., Taylor 2012; Jenson et al. 2007) not retrieved here. | FULL-TEXT-CONFIRMED (narrow); PROVISIONAL (broad) | pp. 7–11; p. 3–4 |
| Construct establishment | HARM | UNKNOWN | "potential cause for unequal participation" rests on cited work (Brown et al. 1997; Chan 2008; Steele & Aronson 1995; Vermeulen et al. 2014; Ratan, Fordham et al. 2015). Not measured in this study. | Paper read in full; cited works not retrieved (PROVISIONAL) | p. 12 |
| Definition-operationalization | "performance" (explicit operational definition: speed of character advancement) | ITEMS-RETRIEVED | coextensive | FULL-TEXT-CONFIRMED | AD.1–AD.7 |
| Definition-operationalization | "performance" / stereotype "female players as inferior," unqualified, as used in title, abstract and conclusion | ITEMS-RETRIEVED | narrower | FULL-TEXT-CONFIRMED | AD.3, AD.8, AD.9; only advancement speed in two MMOs measured |
| Definition-operationalization | gender (self-identified demographic gender, male=1) | ITEMS-RETRIEVED | coextensive | FULL-TEXT-CONFIRMED | A1.6, A1.20, AD.10 |
| Grade-before-assert | "Men advance faster than women per unit play time" (in EQ2/CR3, and unqualified) | Only the audited paper retrieved | None assigned: retrieval is insufficient to place the sub-claim on the spectrum independently of the source under audit | PROVISIONAL | P2 gate: **VOID**. No independent grading in the map; left to the construct prosecutor with retrieval. |

The claim map does not perform the ESTABLISHED-CITED contested/uncontested split. No row was rated ESTABLISHED-CITED, because no cited work was checked.

**CLAIM UNDER AUDIT:** In CR3 Model 1, male players had no significant advantage in seconds per level (−57.419, SE 81.929, p = .484, N = 90,495 level-up events).
**WITHIN-SOURCE FAILURE LOCATION:** paper — FULL-TEXT-CONFIRMED
**DOWNSTREAM FAILURE LOCATION:** not assessed — no SUPPLIED/RETRIEVED/RECALLED items; PROVISIONAL (no retrieval capability in this run)
**GAP TYPE:** source overclaims (within-source asymmetry between results/limitations and abstract/conclusion); downstream gap not assessed
**MAP CONFIDENCE:** moderate. Confidence would rise with:
- computing and matching the instrument hash;
- retrieving downstream citing sentences;
- retrieving the cited works behind PREVALENCE, WRONGNESS (broad) and HARM;
- clarification of how CR3 "time to level up" treats logged-out intervals;
- resolution of the text/table reporting discrepancies noted in READ RECORD.

## SOURCE ANCHORS

**A1.1** · EQ2 snapshot and 4–10 Sept 2006 window · p. 5, Study I: EverQuest II / Data
> [QUOTE WITHHELD: source-light; sha256 02e5c85898244c19db77f6800c7441c31dc36f092720f235396766a9fcf501d2; 214 chars]

**A1.2** · Guk PvE server · p. 5, Study I: EverQuest II / Data
> [QUOTE WITHHELD: source-light; sha256 b0313845c3008cc38db6d76f59dfaec4d487050f9271eba65e5451c3021d9b5e; 210 chars]

**A1.3** · Active-player inclusion · p. 5, Study I: EverQuest II / Data
> [QUOTE WITHHELD: source-light; sha256 e1e708d065f62d077120722faa831cd5846db6651d54c7cb2e317765c8cd6384; 132 chars]

**A1.4** · 9,483 active players · p. 7, Study I / Results
> [QUOTE WITHHELD: source-light; sha256 95aa320e7cc0e0c12f57fa972d1be186e618a3be1047b5e8a928c76123e32e2a; 89 chars]

**A1.5** · 18% women · p. 7, Study I / Results
> [QUOTE WITHHELD: source-light; sha256 5ce4c012021f50dfa15f030eb00eaa0f97ad5845a4986f8c9fa3ef5032e2436e; 43 chars]

**A1.6** · EQ2 gender is self-identified demographic gender · p. 5, Measures / Gender
> [QUOTE WITHHELD: source-light; sha256 fe586534b2ab282b54acfd166e7c6ab74018fada6e5c0e91878759435c82d658; 113 chars]

**A1.7** · Total play time · p. 5, Measures / Total play time
> [QUOTE WITHHELD: source-light; sha256 c7b96c7255f6cc24c9416e2b304357508261509fb1946dac4975647a060f7c99; 157 chars]

**A1.8** · Highest level by 10 Sept 2006 · p. 6, Measures / Performance
> [QUOTE WITHHELD: source-light; sha256 3cba3ffc054fed46c64e2f91b86e5786743089d2d083099afac29eb93ce5e8dc; 104 chars]

**A1.9** · Character and tradeskill level as outcomes · p. 6, Measures / Performance
> [QUOTE WITHHELD: source-light; sha256 6a479141a088e113f81659a1fdfd5831e7b22b5dc5c66cc8731f040ea5db2e91; 54 chars]

**A1.10** · Level-70 removal · p. 6, Measures / Performance
> [QUOTE WITHHELD: source-light; sha256 8d6a6d4dbe6b683f35280a404795977dae7ad845920da4b50aeb9915639b43ac; 118 chars]

**A1.11** · EQ2 performance rule · p. 6, Measures / Performance
> [QUOTE WITHHELD: source-light; sha256 a9bac4eeb2262f9601892863531077b1c3a20bf0c0ddc041036b444b0283567a; 102 chars]

**A1.12** · EQ2 fixed and random effects · p. 7, Study I / Analysis
> [QUOTE WITHHELD: source-light; sha256 9e3d1e4ac994f2f57eb28059f0f56b5e8ef6ccc67742785c85884460185db5f4; 187 chars]

**A1.13** · Four EQ2 models · p. 7, Study I / Analysis
> [QUOTE WITHHELD: source-light; sha256 1d7e0a75cd4f00f4f38fd56fed29138c5555388d534dc2e042aa7458167c8384; 135 chars]

**A1.14** · Character as unit of analysis · p. 6, Measures / Account ID
> [QUOTE WITHHELD: source-light; sha256 0e862c26b58cb33b2972306e80ad746c9978ab901aa08aeef327c6a746487661; 117 chars]

**A1.15** · CR3 survey plus logs · p. 9, Study II: Chevaliers' Romance III / Data
> [QUOTE WITHHELD: source-light; sha256 d16c1331c15fa757957d41defec850d275f13aef96c7d3d4bc22cac2b47ef208; 82 chars]

**A1.16** · CR3 survey size and gender ratio · p. 10, Study II / Results
> [QUOTE WITHHELD: source-light; sha256 993f0000095166283b63cd7a0b05562151f510d3190b62d28b281b4bda4ffd5c; 83 chars]

**A1.17** · CR3 log periods and servers · p. 9, Study II / Data
> [QUOTE WITHHELD: source-light; sha256 2a8148b5c0f515b6ae5d1df1898354ca6cf0ae50f6a842eb8e7795ef8dfd0960; 193 chars]

**A1.18** · Linked sample of about 2,000 · p. 9, Study II / Data
> [QUOTE WITHHELD: source-light; sha256 cc051a8f41af21b1343bc944a11e27a3ecd78e069eda37dcc1aca97575235657; 142 chars]

**A1.19** · 23.34% women in linked sample · p. 10, Study II / Results
> [QUOTE WITHHELD: source-light; sha256 7845b6f5ab29305be0c9d8f1522d5817dfc13d4efec6ce0928d5864778828adf; 100 chars]

**A1.20** · CR3 gender self-reported in survey · p. 9, Study II / Measures / Gender
> [QUOTE WITHHELD: source-light; sha256 af267303227c3ecb97037eedd78bfab7c4fad0c60c55f925c482ded529da5a97; 75 chars]

**A1.21** · CR3 outcome: seconds per level · p. 10, Study II / Measures / Time to level up
> [QUOTE WITHHELD: source-light; sha256 8a82684662f959bd76920f5fb199225c90d72b13c10e05eb638ecbea612a99ce; 82 chars]

**A1.22** · No total play time in CR3 logs · p. 9, Study II / Data
> [QUOTE WITHHELD: source-light; sha256 9732601e2d72cf2f219a63c69bee96785053606333bc7cd2a691d5c91a3f7436; 59 chars]

**A1.23** · No class or guild in CR3 · p. 9, Study II / Data
> [QUOTE WITHHELD: source-light; sha256 fc2224db6dee028d77043d832e7de4f7c9596a9c2c6691461524db7a061bcbb0; 116 chars]

**A1.24** · 90,495 observations · p. 10, Study II / Analysis
> [QUOTE WITHHELD: source-light; sha256 94eb809cf8cd453a78884af769346ddd33b6af7c5e834c549d0039b13b22f8e0; 117 chars]

**A1.25** · CR3 model structure · p. 10, Study II / Analysis
> [QUOTE WITHHELD: source-light; sha256 ffdee0446107d2f94a1651aa8f705785393b57d35e118db537652f97fd342bd6; 163 chars]

**A1.26** · Treatment of logged-out intervals not stated · no passage (Study II Measures "Time to level up," pp. 9–10, and Analysis, p. 10, read in full; no statement located)

**A1.27** · EQ2 non-guilded interaction · p. 7, Study I / Results
> [QUOTE WITHHELD: source-light; sha256 64e6ec586f9f052904bf18ca23ebec49d07cb2a180fa874f02f56a607d9fa089; 210 chars]

**A1.28** · EQ2 interaction row, both groups · p. 8, Table 2
> [QUOTE WITHHELD: source-light; sha256 354dd0b072a54e5d50687a9e9d170933918aa55721cd6b6afca10d1af7e37720; 60 chars]

**A1.29** · EQ2 tradeskill interaction row · p. 9, Table 3
> [QUOTE WITHHELD: source-light; sha256 be24f2c457afec8da01e58693cff6274cc9ce6026184a357ed27befe7712a986; 59 chars]

**A1.30** · EQ2 male main effect on character level · p. 7, Study I / Results
> [QUOTE WITHHELD: source-light; sha256 66a59935b1fdf9050af8e0fb1f9e384d6f08ee5e31cf842fa50d71550377e249; 156 chars]

**A1.31** · EQ2 male main-effect row · p. 8, Table 2
> [QUOTE WITHHELD: source-light; sha256 1051b63eea9f0cca2e0b6dbeaaf7b10a77546a7608e7331a45ce72231259fc74; 40 chars]

**A1.32** · CR3 Model 1 gender result · p. 10, Study II / Results
> [QUOTE WITHHELD: source-light; sha256 5a1a2ac374e0a176a58649473f7233e6e4fab7f68c6f5f43cda52b83fc7bae12; 161 chars]

**A1.33** · CR3 Model 2 interaction row · p. 11, Table 5
> [QUOTE WITHHELD: source-light; sha256 860859c23b9993d9eb540a45e5abfdde7e20669b074d8fd1681d56ec491c777f; 42 chars]

**A1.34** · Reversal around level 15 · p. 10, Study II / Results
> [QUOTE WITHHELD: source-light; sha256 d459baf709a38678e8663c806763509dfe0a4441cab3e39ab8be3eddec0e6fd3; 97 chars]

**A1.35** · CR3 male row, Models 1 and 2 · p. 11, Table 5
> [QUOTE WITHHELD: source-light; sha256 90d8188d3947ee29e3d9f9911d4cc3910f304467620253287afcec247739c800; 59 chars]

**A2.1** · Title framing ("Debunking") · p. 1, title
> [QUOTE WITHHELD: source-light; sha256 b8d106a7b903cc5a351d6457aecb6a41b2d6317a2847ea40d5bbf006bd85d144; 112 chars]

**A2.2** · Abstract: "at least as fast … in both games" · p. 1, abstract
> [QUOTE WITHHELD: source-light; sha256 9f03cbe3796a04b5bb73c9d0cf5355e91d3af70f97ee019393faf663a86914c3; 73 chars]

**A2.3** · Abstract: perceived disparities "seem to result from" amount of play · p. 1, abstract
> [QUOTE WITHHELD: source-light; sha256 5b756b1535e6427df5c689a498607fffafe1279133f347fa8173b21c078677f6; 162 chars]

**A2.4** · Abstract: stereotype false and potential cause · p. 1, abstract
> [QUOTE WITHHELD: source-light; sha256 4162bbd2665a843495ca8b03f1ab3d13e7a540c200dc5473178cc543f3b9f3d1; 152 chars]

**A2.5** · EQ2 sample-qualified result · p. 8, Study I / Results
> [QUOTE WITHHELD: source-light; sha256 616292e32a5d9849c6b84c4cfc88ce95950614b81387ac82fc8199350bbfa99e; 141 chars]

**A2.6** · CR3 result-level claim · same passage as A1.32

**A2.7** · "indisputably negative" · p. 11, Discussion and Conclusion / Gender Performance Gap Debunked
> [QUOTE WITHHELD: source-light; sha256 5afb6b633c16ccbe453a3103b165cf9571bae0bfbf6dee23bf75ed44c72b8dc9; 123 chars]

**A2.8** · "debunk … with confidence" · p. 12, Discussion and Conclusion / Gender Performance Gap Debunked
> [QUOTE WITHHELD: source-light; sha256 79bbacff3b992d06c39717d700c345f96219a0b310fef8ec63b22a54d9c22c60; 168 chars]

**A2.9** · Innate-difference explanation "false," context explanation "likely true" · p. 12, Implications for Future Work
> [QUOTE WITHHELD: source-light; sha256 040158b58386a96062026fdd3a705aceef5d2939a3c6612533a51742a81efec5; 72 chars]

**A2.10** · "Controlling for all factors" · p. 12, Implications for Future Work
> [QUOTE WITHHELD: source-light; sha256 73b18100a7f7f97bffb1c299787fae8ab34e40f12001c15a5b70c4a61d3b6657; 80 chars]

**A2.11** · Conclusion restates the stereotype claim · p. 14, Conclusion
> [QUOTE WITHHELD: source-light; sha256 17cd1352e6a084d9e9feff3510f07a2496e7aa19e36d4c67409ba591c88574fb; 141 chars]

**A2.12** · Limitation: other genres · p. 13, Limitations
> [QUOTE WITHHELD: source-light; sha256 b8466c4e45b731793fe93d157059a5742fae93b80f6ff45aeeb9dd6502e01fee; 142 chars]

**A2.13** · Limitation: self-selection · p. 13, Limitations
> [QUOTE WITHHELD: source-light; sha256 cd48dcd2b4370df721e364902753029127eede8a34b59e71e22f1573018c80c6; 122 chars]

**A2.14** · Limitation: generalizability needs confirmation · p. 13, Limitations
> [QUOTE WITHHELD: source-light; sha256 74e942d8de198136e66125a0865963e0891aeb6906973e68ce7487619157f9f5; 128 chars]

**A2.15** · Results do not refute differences in particular games · p. 12, Implications for Future Work
> [QUOTE WITHHELD: source-light; sha256 edac03f9a9109eb3f837184c33d0cdf3d6162c9e273707f71c27cfef01b92d4f; 97 chars]

**A2.16** · Conclusion: "at least as well" · p. 14, Conclusion
> [QUOTE WITHHELD: source-light; sha256 85114dfdea3a9298b5b62ed21b8f63cee478e4a7b4a58ac3ec9590334f959dad; 66 chars]

**A3.1** · EQ2 component of defensible claim · author reconstruction from Field 1

**A3.2** · CR3 component of defensible claim · author reconstruction from Field 1

**A3.3** · Scope limits of defensible claim · author reconstruction from Field 1

**A6.1** · Claim under audit: no significant male advantage, −57.419, p=.484 · same passage as A1.32

**A6.2** · SE 81.929, Model 1 · same passage as A1.35

**A6.3** · N = 90,495 · p. 11, Table 5 title
> [QUOTE WITHHELD: source-light; sha256 311a654c95cb19dd301207dd082b4457f2c844e62eedd3474a7aaabcd7f208cb; 73 chars]

**A6.4** · Random effects; female as reference · p. 11, Table 5 note
> [QUOTE WITHHELD: source-light; sha256 5c018548866bd2d8fa4f25afa18c4da3fe12ec5690b9abc24c9afaf6abc8ba23; 102 chars]

**A6.5** · Fixed effects: gender and new level · same passage as A1.25

**A6.6** · Outcome: seconds from n to n+1 · same passage as A1.21

**A6.7** · Sample: about 2,000 linked respondents · same passage as A1.18

**AD.1** · Explicit definition of game performance · p. 4, Research on Gender and Games
> [QUOTE WITHHELD: source-light; sha256 8b05e62874fd3afc8188bc77d877660b53e9cb0c9301ab2343091d1a42b5f96f; 202 chars]

**AD.2** · Both studies: performance = speed of advancement · p. 5, Research on Gender and Games (closing paragraph)
> [QUOTE WITHHELD: source-light; sha256 4e794d4fe5ee6dde056caec5ce0731079e647e45e01a216c638285359237ea86; 140 chars]

**AD.3** · Other metrics acknowledged · p. 5, Study I / Measures / Performance
> [QUOTE WITHHELD: source-light; sha256 a8781655d5e3de515a152bf3b3d394f912695aa2a1a23215999d281c7bc0698e; 164 chars]

**AD.4** · EQ2 operationalization · p. 4, Research on Gender and Games
> [QUOTE WITHHELD: source-light; sha256 4b9fc717e730d49c4c49d027fcc72ac6cc0e9e0c09ce370983d2933d7002a13e; 176 chars]

**AD.5** · CR3 operationalization · p. 4, Research on Gender and Games
> [QUOTE WITHHELD: source-light; sha256 7c5c1a5c267f85c425597f14fedc798c654da4cb134a0ce42e7885d93f5ecb1d; 192 chars]

**AD.6** · EQ2 coding rule · same passage as A1.11

**AD.7** · CR3 coding rule (gap criterion) · p. 10, Study II / Measures / Time to level up
> [QUOTE WITHHELD: source-light; sha256 c9147be684c25f76e5f3af72d74bc186b4f9134082f629c018e06ce04cc66b7b; 90 chars]

**AD.8** · Stereotype construct as named · p. 4, Research on Gender and Games
> [QUOTE WITHHELD: source-light; sha256 27cfd139c13c4b76297a25e139b7438cc052c12d7b1fb67658db323ccefd91ae; 182 chars]

**AD.9** · No explicit definition of "inferior" stereotype content · no passage (full article pp. 1–14 read; no definition located)

**AD.10** · Gender coding rule · p. 5, Study I / Measures / Gender
> [QUOTE WITHHELD: source-light; sha256 a09ec525f81f71999583ec5424fcd45d9f6f5dec5312fc721fef65dcd5d5d55b; 52 chars]

## READ RECORD

**Pages and sections read**
- All 18 PDF pages: title and abstract; introduction; Theory and Prior Research; Study I (Data, Measures, Analysis, Results, Tables 1–3); Study II (Data, Measures, Analysis, Results, Tables 4–5); Discussion and Conclusion; Implications; Limitations; Conclusion; Notes 1–2; References; About the Authors.
- Tables were read as extracted text. Column alignment was inferred from the header order.
- The paper has no figures.
- Supplemental material: none referenced as attached. These were cited but not available: Shen 2014 (class distribution by gender) and Xiong 2012 (CR3 survey).
- Footnote 1 reports a level-band subset analysis ("results were similar") without numbers.

**Text/table reporting discrepancies (recorded, not evaluated)**
- EQ2 men's mean play time is 712.55 in the text (p. 7) and 712.25 in Table 1.
- CR3 women's play time per week is reported in the text as "t=6.55, p=0.006" (p. 10). Table 4 shows SD 6.55 and t −2.77**.
- EQ2 Ns differ across tables:
  - Table 1 has 6448/1513 for most rows (7,961) but 6998/1614 for guild status, against 9,483 active.
  - Table 2 has 4850 + 1759.
  - Table 3 has 5789 + 1772.
- The CR3 linked sample is "around 2000" in the text, while Table 4 min/max level Ns total 2,184.
- The non-guilded tradeskill interaction is 0.0002 in the text and 0.000 in Table 3.
- The PDF download footer is dated "12 December 2026." Noted, not evaluated.

**Classification uncertainties**
- **Whether the construct-establishment check is triggered.** I judged yes, because of the abstract's "not only false" and "potential cause" claims.
- **Whether EQ2 counts as "longitudinal."** Its levels and play time are an end-of-window snapshot. Recorded descriptively only.
- **How CR3 time is measured.** Whether "time to level up" is in-game time or elapsed time is not stated.
- **Direction of CR3 Model 2.** The interpretation rests on the paper's own sentence (A1.34). The non-significant Model 2 male main effect (121.815, p = .194) was not separately interpreted.
- **Field 6 choice.** I chose between C1 (EQ2) and C2 (CR3) as the quantified form of the headline claim. The rationale is given in the inventory.
- **Scope classification.** I classified scope "narrower" against an undefined headline term rather than against an explicit definition. This is presented as a second row, not a replacement for the coextensive result.
- **Instrument reference files.** The instrument refers to shared primitives Sections 1 and 3, which were not loaded. Only the compact vocabulary in the instrument was used.

**Tools**
- None were used. No code tool was available, so the instrument's SHA-256, line count and byte count were not computed.
- No web search, memory of the paper's reception, or other sources were used.
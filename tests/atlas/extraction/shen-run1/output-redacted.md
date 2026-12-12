INSTRUMENT PREFLIGHT: prompts/1-claim-extraction.txt (attached as 1-claim-extraction.txt) @ commit 12cb73fe0de8eca063661cf9d0c83d19bef9381a (operator-supplied intended identity; not independently resolved) | blob/hash UNAVAILABLE (not computed) | UNAVAILABLE lines | UNAVAILABLE bytes | markers PRESENT | INSTRUMENT VERSION UNVERIFIED

- **Retrieval form:** ATTACHED.
- **Hash and counts:** This run has no code tool, so I did not compute the SHA-256 or count lines and bytes. The operator-supplied values were not checked against the attached file: SHA-256 656b11c3…035f, git blob 894579a7…03ad, 1038 lines, 44072 bytes. I report no hash of my own.
- **Marker:** "CLAIM EXTRACTION / INFLATION MAP" is present at the top of the attached file.
- **Collision:** None observed. No independently computed identity was available to compare.
- **Disposition:** The run is set up for machine recording, so I treat it as a formal/logged run. Under INSTRUMENT VERSION UNVERIFIED it runs as exploratory and may not be logged as evidence for the canonical instrument at the commit above. To confirm identity, compute the attached file's SHA-256 and compare it with 656b11c3…035f.

## 1. WHAT WAS LITERALLY MEASURED

The paper reports two observational analyses of server-collected behavioral data, one per game. Each compares players who self-identified as men or women on rate of character advancement [A1.1].

**Study I: EverQuest II (EQ2), North America**
- **Source and timing:** Sony Online Entertainment behavioral logs from 2006 [A1.2]. Character class, guild, accumulated play time and character level come from a single snapshot taken in September 2006 [A1.3].
- **Analysis window:** 4–10 September 2006. It was chosen to align the cross-sectional snapshot with the longitudinal activity logs [A1.4]. The abstract describes the data as longitudinal [A1.24].
- **Server and population:** One server, Guk, a player-versus-environment server [A1.5]. Only active players were included, defined as logging in at least once in the 7-day window [A1.6]. That gives 9,483 active players [A1.7], 18% of them women [A1.8].
- **Gender:** Self-identified demographic gender, volunteered at profile registration, coded male = 1 [A1.9, A1.10].
- **Unit of analysis:** The character. Gender is the only account-level variable, and one account can hold several characters [A1.11].
- **Predictor:** Total play time in hours, from character creation to 10 September 2006 [A1.12].
- **Outcomes:** Character level and tradeskill level, each the highest level reached by 10 September 2006 [A1.13, A1.14]. Characters at level 70, the cap, were removed [A1.15].
- **Performance:** At equal play time, the higher-level character performs better [A1.16]. The test is the play-time × gender interaction, i.e., the slope of level on play time [A1.17].
- **Model:** Linear mixed-effects models with gender, play time and their interaction as fixed effects. Character class, account ID and guild ID (guilded characters only) are random effects [A1.18]. Guilded and non-guilded characters are modeled separately [A1.19].
- **Model Ns:** For character level, 4,850 guilded and 1,759 non-guilded [A1.20, A1.21]. For tradeskill level, 5,789 and 1,772 [A1.23].
- **Unreconciled sample sizes:** The text gives 9,483 active players. Table 1 gives 6,448 men and 1,513 women [A1.22]. The Table 2 Ns sum to 6,609 and the Table 3 Ns to 7,561 (these sums are my arithmetic). The paper names level-70 removal as one exclusion but does not otherwise reconcile the counts.
- **Robustness check:** A level-band subset check is reported only as "similar"; no tables are given [A1.25].

**Study II: Chevaliers' Romance III (CR3), China**
- **Game:** A KingSoft fantasy MMO with levels 1–80 at the time of study [A1.26, A1.27].
- **Survey:** Announced on the official site in late 2011 [A1.28]. About 18,000 of just over 20,000 responses were valid [A1.29]. Respondents received an in-game virtual weapon [A1.30].
- **Logs:** Partial logs from May–September 2010 and December 2011–June 2012, from selected servers [A1.31].
- **Sample:** About 2,000 players whose survey and log records could be linked [A1.32], 23.34% women [A1.33].
- **Missing variables:** The logs have no total play time [A1.34] and no character class or guild [A1.35].
- **Gender:** Self-identified, from the survey [A1.36].
- **Outcome:** Seconds to go from level n to n+1. An author algorithm derives this from login, logout and level-up timestamps [A1.37, A1.38]. The paper does not say whether time spent logged out between sessions is excluded, and it does not specify the algorithm [A1.39].
- **Unit and model:** The level-up event, with 90,495 observations [A1.40]. Gender and new level are fixed effects. Account and character (nested in account) are random effects [A1.41].
- **Gap criterion:** A significant gender effect on time to level up [A1.42].

**Not measured in either study:** Participation or quitting over time; whether players hold, or are exposed to, a "female players as inferior" stereotype; any effect of that stereotype [A1.43].

### DEFINITION-OPERATIONALIZATION CHECK
- **Central construct:** "game performance" and the "gender performance gap."
- **Explicit definition, as quoted:** The paper operationalizes game performance as a function of character advancement (leveling) and voluntary play time [AD.1]. Both studies treat performance as speed of character advancement, controlling for extraneous variables [AD.2].
- **Decision rules:**
  - EQ2: at equal total play time, the higher-level character performs better [AD.3].
  - CR3: for the same n → n+1 level-up, the character that takes less time performs better [AD.4].
- **Items and coding retrieved:**
  - EQ2 outcomes are character and tradeskill level [AD.5], tested through the play-time × gender interaction [AD.6].
  - CR3 outcome is seconds per level-up [AD.7].
  - Convergent correlations of level with health, power and NPC kills are reported [AD.8].
  - The CR3 extraction algorithm is not given [AD.11].
- **Operationalization retrieval basis:** ITEMS-RETRIEVED.
- **Operationalization scope result:**
  - Against the paper's stated operational definition, the measures are **coextensive**.
  - Against the construct as named in the title, abstract and conclusion (a "Gender Performance Gap"; "female players as inferior"), the measures are narrower [AD.9, AD.10]. They cover leveling speed in two MMO titles only.
  - No item falls outside the stated definition, so there is no definitional scope creep.
- Map content, not a verdict.

### CONSTRUCT-ESTABLISHMENT CHECK
**Triggered.** The source moves from its leveling-speed result to a normative and causal claim about a belief: the stereotype is "false" and "a potential cause for unequal participation" [A2.3]. Property statuses appear in the handoff sub-schema below.

In summary:
- PREVALENCE, FORM, DOMAIN and HARM are UNKNOWN. Cited works were not retrieved, so ASSERTED cannot be written.
- WRONGNESS is ESTABLISHED-REPORTED only for the narrow operationalized sub-claim, and UNKNOWN for the broad one.

### PUBLICATION STATUS
Not checked. This run has no retrieval.

## 2. STRONGEST CLAIM THE SOURCE ITSELF MAKES

**Title and abstract (strongest placement):**
- The title promises to debunk the gender performance gap [A2.4].
- The abstract: "Results show that women advance at least as fast as men do in both games" [A2.1].
- Perceived disparities "seem to result from factors that are confounded with gender (i.e., amount of play), not player gender itself" [A2.2]. The hedge here is "seem."
- "We conclude that the stereotype of female players as inferior is not only false, but also a potential cause for unequal participation in digital gaming" [A2.3]. The hedge here is "potential."

**Discussion (stronger wording than the abstract):**
- "The answer to the research question is indisputably negative: in both studies, women performed at least as well as men did" [A2.5].
- "The rigor of our method allows us to debunk the gender gap with confidence: Based on our data from two MMOs, there is no significant gender-based performance disparity" [A2.6].

**Implications section:**
- The paper's finding "indicates the former is false and the latter is likely true" [A2.13]. "Former" means innate differences; "latter" means other factors.
- "Controlling for all factors, women who play as much as men reach similar levels" [A2.14].
- Women "appear to play less or stop early" [A2.15].
- The stereotype "is false," and its perpetuation "likely discourages" women [A2.16].
- Motivational differences make the finding "more robust" [A2.18].
- In the body, the causal-harm claim is credited to cited studies: "Together, these studies suggest…" [A2.17]. The abstract and conclusion state it as "We conclude" [A2.3, A2.25].

**Results-level claims, which differ from the headline:**
- **EQ2:** Women "advanced in the game at least as fast as men, and—in some cases—exceeded them" [A2.7]. The paper also reports a significant gender main effect, meaning women "may not advance their characters as far as men do." It names speed as "the real performance measure" [A2.8, A2.9].
- **CR3:** There is no gender main effect (Coefficient = −57.419, p = .484) [A2.10]. There is a significant level × gender interaction (−8.289, p < .001) [A2.11], with "The tipping point came around level 15, after which women's leveling advantage over men reversed" [A2.12].
- Neither the reversal nor the EQ2 main effect appears in the abstract or the conclusion.

**Hedges stated in the paper:**
- Results "do not refute gender differences in playing particular games" [A2.19].
- Gender is self-reported [A2.20].
- Other genres "may or may not follow" these patterns [A2.21].
- "some generalizability can still be expected" [A2.22].
- Female players in these games may be "relatively more experienced and better-performing" than female gamers in general [A2.23].

**Conclusion:**
- "Controlling for extraneous factors such as play time and guild membership, our results showed that women perform at least as well as men do" [A2.24].
- The stereotype claim is repeated [A2.25].

## 3. WEAKER DEFENSIBLE CLAIM THE EVIDENCE ACTUALLY SUPPORTS

This is an author reconstruction from Field 1 [A3.1].

The populations are:
- active EQ2 characters below the level-70 cap on one PvE server (Guk), from a single September 2006 snapshot of cumulative level and play time;
- about 2,000 survey-linked CR3 players on selected servers, 2010–2012.

In both, players who self-identified as women did not advance more slowly than men on the paper's leveling-rate measures. Specifically:

- **(a) EQ2 character level.** The play-time × male interaction was negative: −0.008 (p < .001) for non-guilded and −0.001 (p = .059) for guilded characters [A3.2]. The paper reads this as women leveling at least as fast per hour of cumulative play. The guilded estimate did not reach p < .05. Men had a significantly higher level intercept [A3.3].
- **(b) EQ2 tradeskill level.** No detected gender difference in slope or intercept [A3.4].
- **(c) CR3.** No detected gender main effect on seconds per level-up [A3.5]. A significant level × gender interaction [A3.6], with the paper reporting that women's advantage reverses above roughly level 15 [A3.7].
- **(d) Scope limits:**
  - two MMO titles in two countries [A3.8];
  - self-reported gender [A3.9];
  - self-selected players, with women possibly more experienced [A3.10];
  - CR3 models without class, guild [A3.11] or cumulative play-time controls [A3.12];
  - EQ2 level and play time from a single snapshot [A3.13].
  - Non-significant terms are no difference detected in these samples, not demonstrated equivalence.
- **(e) What the data do not test.** They do not measure stereotype prevalence, stereotype effects or participation [A3.16]. They do not test the attribution of perceived disparities to amount of play. The paper's own descriptives show no significant EQ2 play-time difference [A3.14], and CR3 women self-reported more weekly play than men [A3.15].

**Item tracking:** Items are ITEMS-RETRIEVED, and there is no broader definition-operationalization mismatch. This field therefore tracks the actual items, which coincide with the stated operational definition [A3.17].

## 4. BROADER CLAIM ATTACHED DOWNSTREAM

**Downstream uses supplied:** none. No prompting claim was supplied, and the selection reasons are withheld, so I cannot compare against the claim that triggered the audit.

**No downstream uses retrieved — inflation analysis limited to the source itself.** This reflects **NO RETRIEVAL CAPABILITY** in this run. It is not evidence that no downstream use exists. I ran no searches, so NONE FOUND is not used.

RECALLED: I have a non-specific recollection that this paper received general-interest press coverage around its 2016 publication. I cannot recall any outlet, sentence, date, wording or citation with confidence. The item was not retrieved or quoted, is not anchor-eligible, and may not anchor Field 5.

**Field 4: PROVISIONAL.**

## 5. WHERE THE INFLATION BEGINS

**5A. Within-source (from the paper alone; not provisional).** Failure location: **PAPER**. Verification state: FULL-TEXT-CONFIRMED. No severity is assigned. The moves below are mapped as they appear in the text:

1. **Construct substitution.** The paper measured leveling speed in two MMOs [A1.16, AD.2]. The abstract and conclusion state that "the stereotype of female players as inferior is … false" [A2.3, A2.25].
2. **Scope removal and prominence asymmetry.** The discussion's own scoping, "Based on our data from two MMOs" [A2.6], becomes "in both games" with no qualification in the abstract [A2.1]. The abstract and discussion omit the CR3 Model 2 reversal [A2.12] and the EQ2 main effect [A2.8], both of which appear only in the results.
3. **Inferential upgrade (null to equivalence).** A non-significant CR3 main effect [A2.10] and non-significant EQ2 tradeskill terms are restated as "indisputably negative" [A2.5] and as a gap debunked "with confidence" [A2.6, A2.4].
4. **Inferential upgrade (causal harm).** The body credits the participation-harm claim to cited studies: "Together, these studies suggest" [A2.17]; the perpetuation "likely discourages" women [A2.16]. The abstract and conclusion present it as the article's own conclusion [A2.3, A2.25].
5. **Untested attribution.** The paper attributes perceived disparities to "amount of play" [A2.2] and says women "appear to play less or stop early" [A2.15]. Its own descriptives show no significant EQ2 play-time difference [A3.14] and more self-reported weekly play for CR3 women [A3.15].
6. **Control-scope statement.** "Controlling for all factors" [A2.14] sits alongside CR3 models that lack class, guild and play-time controls [A1.34, A1.35].

The paper's limitations section hedges genre, culture and self-selection [A2.21–A2.23]. Those hedges are not carried into the abstract.

**5B. Downstream (PROVISIONAL).** None established. No downstream item was retrieved, because this run has no retrieval capability. The only downstream item is RECALLED, carries no wording and is not anchor-eligible. I suspect no particular layer, because there is no specific restatement to compare with Field 3.

To settle this, retrieve:
- citing sentences with their citations (citing literature);
- institutional press releases and news coverage from around May 2016;
- AI or encyclopedia summaries.

| Item | Provenance state | Quotation present? | Locator present? | Attribution cross-source-confirmed, if applicable? | Anchor eligibility |
|---|---|---|---|---|---|
| General-press coverage, 2016 (Field 4) | RECALLED | no | no | N/A | NOT ELIGIBLE — recalled only; no quotation or locator |

## CLAIM INVENTORY

| Claim | Quantified? | Why it might be inflated | Selected for Field 6? |
|---|---|---|---|
| C1. Women advance at least as fast as men in both games (abstract, introduction, discussion). | No (directional only) | Two titles could easily be generalized to "games" or "gamers"; the abstract omits the CR3 reversal and the EQ2 main effect. | No — deferred (unquantified form of C2/C4) |
| C2. EQ2 character level: negative play-time × male interaction (−0.008, p < .001 non-guilded; −0.001, p = .059 guilded), read as women advancing at least as fast and sometimes faster. | Yes | "Sometimes exceeded" could become "women level faster"; the guilded p = .059 could be dropped. | **Yes** |
| C3. EQ2 tradeskill level: no gender difference in slope (p = .135, .871) or intercept. | Yes | Non-significance could be restated as equality. | No — deferred |
| C4. CR3: no gender main effect on seconds per level-up (−57.419, p = .484). | Yes | A null result could be restated as "no difference" or equivalence. | No — deferred (first priority for a second run) |
| C5. CR3: level × gender interaction (−8.289, p < .001); women's advantage reverses after about level 15. | Yes | More likely to be dropped than inflated; it is absent from the abstract. | No — deferred |
| C6. EQ2 without controls: men have a higher mean level (40.96 vs 37.62) at similar play time. | Yes | Could be cited for a male advantage, or as an illustration of confounding. | No — deferred |
| C7. "No significant gender-based performance disparity"; gap "debunked with confidence"; "indisputably negative." | Partly | Debunking language travels well; a null result could be restated as proof of equality. | No — deferred |
| C8. Perceived disparities "seem to result" from factors confounded with gender (amount of play). | No | The "seem" hedge can be stripped; the attribution is not tested in the data. | No — deferred |
| C9. The stereotype of female players as inferior is false. | No | The construct is broader than leveling speed. | No — deferred |
| C10. The stereotype is a potential cause of unequal participation. | No | "Potential" can be dropped; the claim rests on cited studies. | No — deferred |
| C11. "Controlling for all factors," women who play as much reach similar levels; women play less or stop early. | No | "All factors" exceeds the controls actually used; playing less is not measured here. | No — deferred |
| C12. Motivational differences make the finding more robust. | No | Reasoning claim that could be restated as a demonstrated result. | No — deferred |
| C13. Slope rather than intercept is the effective performance measure; behavioral data are better than self-report. | No | Could be generalized into a methodological endorsement. | No — deferred |
| C14. The first granular, server-log examination of performance by gender. | No | Priority claims tend to travel. | No — deferred |
| C15. Women are 17–18% of the EQ2 sample and about 23–26% of the CR3 sample. | Yes | Low inflation risk. | No — deferred |

**Selection reasoning:**
- Rule 2 favors a quantified claim. The two-game headline (C1) has no single quantified counterpart. Its quantified support is split between C2 (EQ2) and C4/C5 (CR3).
- I chose C2 for three reasons:
  - It is the paper's most specific quantified commitment, including the "in some cases exceeded" claim.
  - It is the study where the paper says its "methodological advantage is especially salient."
  - It stands alone, whereas the CR3 claim needs Model 1 and Model 2 read together.
- C4/C5 is the next priority.
- **Flag for human resolution (Rule 5):** whether to run CR3 first is a sequencing choice the map cannot settle.

## 6. WHICH CLAIM IS THIS AUDIT EVALUATING?

**Claim.** In Study I (EverQuest II, Guk server, active characters below the level-70 cap, September 2006 snapshot), the paper reports a negative total-play-time × male interaction on character level (Coefficient = −0.008, p < .001, non-guilded, N = 1,759; Coefficient = −0.001, p = .059, guilded, N = 4,850) and reads it as showing that women in its EQ2 sample advanced at least as fast as men and, in some cases, exceeded them.

This audit targets the source's own claim (#2, in quantified form). It needs no downstream material and is not provisional.

## REQUIRED OUTPUT TABLE

| Field | Content | Verification state |
|---|---|---|
| 1. Literally measured | EQ2: character and tradeskill level conditional on cumulative play time; one PvE server; active characters below the cap; September 2006 snapshot; self-reported gender; mixed models. CR3: seconds per level-up for about 2,000 survey-linked players, 2010–2012; no class, guild or play-time controls. | FULL-TEXT-CONFIRMED (evidence type: author-reported observational server-log analyses) |
| 2. Source's strongest claim | Abstract: women advance "at least as fast as men do in both games"; disparities "seem to result" from amount of play; the stereotype is "false" and "a potential cause" of unequal participation. Discussion: "indisputably negative"; "debunk the gender gap with confidence." | FULL-TEXT-CONFIRMED |
| 3. Weaker defensible claim | No slower advancement for women on leveling-rate measures in two MMO samples. EQ2 non-guilded slope favors women; guilded p = .059; men have a higher intercept. CR3 main effect is null, with a reversal above about level 15. Stereotype, harm and the amount-of-play attribution are untested. | author reconstruction from Field 1 |
| 4. Downstream claim | No downstream uses retrieved (NO RETRIEVAL CAPABILITY). One RECALLED item: non-specific press coverage, no wording recalled. | PROVISIONAL |
| 5A. Within-source inflation point + failure location | PAPER: construct substitution (leveling speed → stereotype false); scope removal and prominence asymmetry (reversal and main effect absent from abstract); null → "indisputably"; cited-study harm → "We conclude"; untested amount-of-play attribution; "all factors." | FULL-TEXT-CONFIRMED |
| 5B. Downstream inflation point + failure location | None established; no anchor-eligible item. | PROVISIONAL |
| 6. Claim under audit | EQ2 character-level play-time × male interaction (−0.008, p < .001; −0.001, p = .059) read as women advancing at least as fast and sometimes faster. | FULL-TEXT-CONFIRMED |

**REQUIRED CONSTRUCT-SIDE HANDOFF SUB-SCHEMA**

| Check | Object | Retrieval status / basis | Result | Verification state | Evidence |
|---|---|---|---|---|---|
| Construct establishment | PREVALENCE | UNKNOWN | The paper says the stereotype is common and that prior research suggests men outperform women. It does not measure endorsement. Cited works were not retrieved. | PROVISIONAL | p. 2 opening section; p. 4 summary paragraph; citations not fetched |
| Construct establishment | FORM | UNKNOWN | Not measured or described. | PROVISIONAL | None located in the full text |
| Construct establishment | DOMAIN | UNKNOWN | The measure covers MMO leveling speed in two titles. The paper does not define the stereotype's domain, says its results do not refute other gender differences, and notes genre limits. | PROVISIONAL | A2.19, A2.21 |
| Construct establishment | WRONGNESS | ESTABLISHED-REPORTED (narrow sub-claim: men level faster at equal play in these samples); UNKNOWN (broad "female players inferior") | The paper reports its own coefficients against the narrow sub-claim. The broad sub-claim is not measured. | FULL-TEXT-CONFIRMED (narrow); PROVISIONAL (broad) | A2.7, A2.10–A2.12, A3.2–A3.4 |
| Construct establishment | HARM | UNKNOWN | Participation and stereotype effects are not measured. The paper relies on cited studies (Brown et al. 1997; Chan 2008; Steele & Aronson 1995; Vermeulen et al. 2014; Ratan, Fordham et al. 2015), which were not retrieved, so the status is not ASSERTED. | PROVISIONAL | A2.3, A2.16, A2.17 |
| Definition-operationalization | EQ2 level and tradeskill slope on play time; CR3 seconds per level-up | ITEMS-RETRIEVED (CR3 algorithm not specified) | coextensive with the stated definition; narrower than the headline construct | FULL-TEXT-CONFIRMED | AD.1–AD.11 |
| Grade-before-assert | "In these MMOs, men advance faster than women at equal play" | Audited paper only; no external retrieval | No grade from the closed vocabulary assigned; retrieval is insufficient to place the sub-claim | PROVISIONAL | P2: VOID |
| Grade-before-assert | "Female players are inferior in game performance" | Audited paper only; no external retrieval | No grade assigned; retrieval insufficient | PROVISIONAL | P2: VOID |

The ESTABLISHED-CITED contested/uncontested split is not performed here; it is left to the construct prosecutor.

**CLAIM UNDER AUDIT:** The EQ2 character-level play-time × male interaction (−0.008, p < .001 non-guilded; −0.001, p = .059 guilded) is read by the paper as women advancing at least as fast as men and sometimes faster.
**WITHIN-SOURCE FAILURE LOCATION:** paper — FULL-TEXT-CONFIRMED
**DOWNSTREAM FAILURE LOCATION:** not assessed — no retrieval capability; one RECALLED item, not anchor-eligible — PROVISIONAL
**GAP TYPE:** source overclaims (within-source component mapped from the text; downstream not assessed)
**MAP CONFIDENCE:** moderate. It would rise with downstream retrieval, a human decision on the EQ2-versus-CR3 sequencing, a computed instrument hash, and the cited stereotype and harm works.

## SOURCE ANCHORS

**A1.1** · Two MMOs, two cultures · p. 2, opening section (untitled)
> [QUOTE WITHHELD: source-light; sha256 4a021760049fc7986faf69ba7c73cf1edf4f31bb4504a87b90396c5592b8ef48; 114 chars]

**A1.2** · EQ2 data source · p. 5, Study I: EverQuest II / Data
> [QUOTE WITHHELD: source-light; sha256 69a9a9d8b8570645c1691563253067525cf5ffcb4bb8f96101ef217b8f09a394; 165 chars]

**A1.3** · Player variables are a single snapshot · p. 5, Study I / Data
> [QUOTE WITHHELD: source-light; sha256 b851d9a87697cffda11d87fd621051aa3fb7bf4e4009a6443516e20d36e04d03; 150 chars]

**A1.4** · Analysis window · p. 5, Study I / Data
> [QUOTE WITHHELD: source-light; sha256 02e5c85898244c19db77f6800c7441c31dc36f092720f235396766a9fcf501d2; 214 chars]

**A1.5** · Single PvE server · p. 5, Study I / Data
> [QUOTE WITHHELD: source-light; sha256 e1c0e6a2231486addab0822b0faa59be97bb51f4fa01baa95e825f47c97f4c6a; 130 chars]

**A1.6** · Active-player definition · p. 5, Study I / Data
> [QUOTE WITHHELD: source-light; sha256 e1e708d065f62d077120722faa831cd5846db6651d54c7cb2e317765c8cd6384; 132 chars]

**A1.7** · 9,483 active players · p. 7, Study I / Results
> [QUOTE WITHHELD: source-light; sha256 95aa320e7cc0e0c12f57fa972d1be186e618a3be1047b5e8a928c76123e32e2a; 89 chars]

**A1.8** · 18% women · p. 7, Study I / Results
> [QUOTE WITHHELD: source-light; sha256 5ce4c012021f50dfa15f030eb00eaa0f97ad5845a4986f8c9fa3ef5032e2436e; 43 chars]

**A1.9** · Self-identified gender · p. 5, Study I / Measures / Gender
> [QUOTE WITHHELD: source-light; sha256 fe586534b2ab282b54acfd166e7c6ab74018fada6e5c0e91878759435c82d658; 113 chars]

**A1.10** · Reported at registration · p. 5, Study I / Measures / Gender
> [QUOTE WITHHELD: source-light; sha256 a10daf83bc8a2a62416c1e47bf6e2217333804323698043d6a81d61fba600595; 92 chars]

**A1.11** · Character is the unit of analysis · p. 6, Study I / Measures / Account ID
> [QUOTE WITHHELD: source-light; sha256 0e862c26b58cb33b2972306e80ad746c9978ab901aa08aeef327c6a746487661; 117 chars]

**A1.12** · Total play time · p. 5, Study I / Measures / Total play time
> [QUOTE WITHHELD: source-light; sha256 c7b96c7255f6cc24c9416e2b304357508261509fb1946dac4975647a060f7c99; 157 chars]

**A1.13** · Character and tradeskill level as outcomes · p. 6, Study I / Measures / Performance
> [QUOTE WITHHELD: source-light; sha256 150b9feee2b81438825ba581a105ee6056f307861b08de698e41d3f0f2257781; 200 chars]

**A1.14** · Highest level by end date · p. 6, Study I / Measures / Performance
> [QUOTE WITHHELD: source-light; sha256 3cba3ffc054fed46c64e2f91b86e5786743089d2d083099afac29eb93ce5e8dc; 104 chars]

**A1.15** · Level-70 cases removed · p. 6, Study I / Measures / Performance
> [QUOTE WITHHELD: source-light; sha256 8d6a6d4dbe6b683f35280a404795977dae7ad845920da4b50aeb9915639b43ac; 118 chars]

**A1.16** · Performance at equal play time · p. 6, Study I / Measures / Performance
> [QUOTE WITHHELD: source-light; sha256 a9bac4eeb2262f9601892863531077b1c3a20bf0c0ddc041036b444b0283567a; 102 chars]

**A1.17** · Interaction as slope · p. 6, Study I / Measures / Performance
> [QUOTE WITHHELD: source-light; sha256 e5a8350985f3c81f158b084d8afe289dca6fdd1c1301452e825150972a8ab1aa; 244 chars]

**A1.18** · Fixed and random effects · p. 7, Study I / Analysis
> [QUOTE WITHHELD: source-light; sha256 9e3d1e4ac994f2f57eb28059f0f56b5e8ef6ccc67742785c85884460185db5f4; 187 chars]

**A1.19** · Guilded and non-guilded models · p. 7, Study I / Analysis
> [QUOTE WITHHELD: source-light; sha256 1684591a9c8e2a152af5802da05d30b245f5fd6ca0b73103c366a320d68193d9; 169 chars]

**A1.20** · Character-level N, guilded · p. 8, Table 2 Mixed Effects Models Predicting EQ2 Character Level
> [QUOTE WITHHELD: source-light; sha256 6310a5994abf018c8b5644e7ffa55f7fcff2f4444be798bec16a588aa99d2848; 25 chars]

**A1.21** · Character-level N, non-guilded · p. 8, Table 2 Mixed Effects Models Predicting EQ2 Character Level
> [QUOTE WITHHELD: source-light; sha256 6a20088b74f3cd10cb0bd10b9312da45a6913577eddb57433ea01939f32fe061; 29 chars]

**A1.22** · Table 1 Ns (unreconciled counts) · p. 8, Table 1 Descriptive Statistics for EQ2 Player Sample
> [QUOTE WITHHELD: source-light; sha256 31bfefd4ee1ec4f708e25340ab50dba95c5ee6ac8b0f8e50cae317eb16194d61; 69 chars]

**A1.23** · Tradeskill model Ns · p. 9, Table 3 Mixed Effects Models Predicting EQ2 Tradeskill Level
> [QUOTE WITHHELD: source-light; sha256 a2e8d68ba0d28f27abe73b60b3697dfa4161ccf7f2b5a21277584500209c4495; 55 chars]

**A1.24** · Data described as longitudinal · p. 1, abstract
> [QUOTE WITHHELD: source-light; sha256 6ad25cf7a2690624c8e1b895216bf617b61e58c8f02e5ada939170b1e2840b7c; 132 chars]

**A1.25** · Level-band check reported only as similar · p. 14, Notes
> [QUOTE WITHHELD: source-light; sha256 005abd67b3c6c4c5ed3417fe8314634f960f6de1a1050b624ea53e23b840ea6f; 60 chars]

**A1.26** · CR3 operator · p. 8, Study II: Chevaliers’ Romance III / Data
> [QUOTE WITHHELD: source-light; sha256 0bead3e1669a8d155f853a2adfc2e45873783c68e4071f1628ea2e745c7cfb30; 86 chars]

**A1.27** · Levels 1–80 · p. 8, Study II / Data
> [QUOTE WITHHELD: source-light; sha256 c07a147d444a3baea704a1e49317b792c95a784f6c2df9c5a44a956311532e40; 103 chars]

**A1.28** · Survey, late 2011 · p. 9, Study II / Data
> [QUOTE WITHHELD: source-light; sha256 3dacbe3b132d0dcd19b4a0cf2dda4ab6bf532e6a39d6acf86760c51b075b4c2c; 122 chars]

**A1.29** · About 18,000 valid responses · p. 9, Study II / Data
> [QUOTE WITHHELD: source-light; sha256 cddcdc91a9a19d204b49f57138af5c39cf2d98bbf751712e7ee8502b6c37cbd4; 97 chars]

**A1.30** · Survey incentive · p. 9, Study II / Data
> [QUOTE WITHHELD: source-light; sha256 a319549fef9369e10af3dce5c348d6310df76f8cc6db2fbbecf590922a891705; 74 chars]

**A1.31** · Log periods and servers · p. 9, Study II / Data
> [QUOTE WITHHELD: source-light; sha256 2a8148b5c0f515b6ae5d1df1898354ca6cf0ae50f6a842eb8e7795ef8dfd0960; 193 chars]

**A1.32** · Linked subset of about 2,000 · p. 9, Study II / Data
> [QUOTE WITHHELD: source-light; sha256 cc051a8f41af21b1343bc944a11e27a3ecd78e069eda37dcc1aca97575235657; 142 chars]

**A1.33** · 23.34% women · p. 10, Study II / Results
> [QUOTE WITHHELD: source-light; sha256 7845b6f5ab29305be0c9d8f1522d5817dfc13d4efec6ce0928d5864778828adf; 100 chars]

**A1.34** · No total play time in CR3 logs · p. 9, Study II / Data
> [QUOTE WITHHELD: source-light; sha256 6aead997aee1165f25d10c202b5afe74ae10de82cba3ee5efb37c95fb8c43181; 57 chars]

**A1.35** · No class or guild in CR3 logs · p. 9, Study II / Data
> [QUOTE WITHHELD: source-light; sha256 fc2224db6dee028d77043d832e7de4f7c9596a9c2c6691461524db7a061bcbb0; 116 chars]

**A1.36** · CR3 gender from survey · p. 9, Study II / Measures / Gender
> [QUOTE WITHHELD: source-light; sha256 d5b4cb40cb0b1c8ef319c113308c47ad733df56a481819b571c03f8525f7f75f; 106 chars]

**A1.37** · Timestamped events · p. 9, Study II / Measures / Time to level up
> [QUOTE WITHHELD: source-light; sha256 31644d83a2b7fa3fea95edd9477096836b5348b6f3aa607fec8ea1ba21bf7455; 187 chars]

**A1.38** · Seconds per level-up via algorithm · p. 10, Study II / Measures / Time to level up
> [QUOTE WITHHELD: source-light; sha256 21e444bebedbe69f7d272c63bc5506ec5126dfe58e90b4618781986e42061970; 120 chars]

**A1.39** · Treatment of logged-out time not stated · no passage (read pp. 9–10, Measures / Time to level up, and Analysis)

**A1.40** · 90,495 observations · p. 10, Study II / Analysis
> [QUOTE WITHHELD: source-light; sha256 94eb809cf8cd453a78884af769346ddd33b6af7c5e834c549d0039b13b22f8e0; 117 chars]

**A1.41** · CR3 fixed and random effects · p. 10, Study II / Analysis
> [QUOTE WITHHELD: source-light; sha256 ffdee0446107d2f94a1651aa8f705785393b57d35e118db537652f97fd342bd6; 163 chars]

**A1.42** · CR3 gap criterion · p. 10, Study II / Measures / Time to level up
> [QUOTE WITHHELD: source-light; sha256 c9147be684c25f76e5f3af72d74bc186b4f9134082f629c018e06ce04cc66b7b; 90 chars]

**A1.43** · Stereotype, harm and participation not measured · no passage (read all Measures sections, pp. 5–6 and 9–10)

**AD.1** · Explicit operational definition · p. 4, Research on Gender and Games
> [QUOTE WITHHELD: source-light; sha256 8b05e62874fd3afc8188bc77d877660b53e9cb0c9301ab2343091d1a42b5f96f; 202 chars]

**AD.2** · Performance as speed · p. 5, Research on Gender and Games
> [QUOTE WITHHELD: source-light; sha256 34a00f9ec11e830d74d11e32810c1e40eb89d278fd9507352985199eee74a5ec; 116 chars]

**AD.3** · EQ2 decision rule · p. 4, Research on Gender and Games
> [QUOTE WITHHELD: source-light; sha256 b7841e2df1d7c7a73597e974829057265fbad64e184da9571b781df1054685c1; 122 chars]

**AD.4** · CR3 decision rule · p. 4, Research on Gender and Games
> [QUOTE WITHHELD: source-light; sha256 4a984f5aebd99b49fb8bd08335392eadfc8473e6d9c752d4394a5187b5d2e0b3; 103 chars]

**AD.5** · EQ2 outcome items · same passage as A1.13

**AD.6** · EQ2 coding rule · same passage as A1.17

**AD.7** · CR3 outcome item · same passage as A1.38

**AD.8** · Convergent correlations · p. 6, Study I / Measures / Performance
> [QUOTE WITHHELD: source-light; sha256 1909b1c64d883926ae5e98327fa6e8aa72190e93904bd968e17979cc607df649; 229 chars]

**AD.9** · Headline construct (title) · same passage as A2.4

**AD.10** · Headline construct (stereotype) · same passage as A2.3

**AD.11** · CR3 algorithm not specified · no passage (read pp. 9–10, Measures / Time to level up)

**A2.1** · Abstract headline · p. 1, abstract
> [QUOTE WITHHELD: source-light; sha256 9f03cbe3796a04b5bb73c9d0cf5355e91d3af70f97ee019393faf663a86914c3; 73 chars]

**A2.2** · Amount-of-play attribution, hedged "seem" · p. 1, abstract
> [QUOTE WITHHELD: source-light; sha256 5b756b1535e6427df5c689a498607fffafe1279133f347fa8173b21c078677f6; 162 chars]

**A2.3** · Stereotype false and a potential cause · p. 1, abstract
> [QUOTE WITHHELD: source-light; sha256 4162bbd2665a843495ca8b03f1ab3d13e7a540c200dc5473178cc543f3b9f3d1; 152 chars]

**A2.4** · Title · p. 1, title
> [QUOTE WITHHELD: source-light; sha256 0bf85377f969930ec3dd668a2e82b25f44d5595fe5badf3ff0bdd3664c064b4d; 78 chars]

**A2.5** · "Indisputably negative" · p. 11, Discussion and Conclusion / Gender Performance Gap Debunked
> [QUOTE WITHHELD: source-light; sha256 5afb6b633c16ccbe453a3103b165cf9571bae0bfbf6dee23bf75ed44c72b8dc9; 123 chars]

**A2.6** · Debunk with confidence · p. 12, Gender Performance Gap Debunked
> [QUOTE WITHHELD: source-light; sha256 79bbacff3b992d06c39717d700c345f96219a0b310fef8ec63b22a54d9c22c60; 168 chars]

**A2.7** · EQ2 conclusion · p. 8, Study I / Results
> [QUOTE WITHHELD: source-light; sha256 616292e32a5d9849c6b84c4cfc88ce95950614b81387ac82fc8199350bbfa99e; 141 chars]

**A2.8** · EQ2 main effect · p. 12, Gender Performance Gap Debunked
> [QUOTE WITHHELD: source-light; sha256 f5d3f2c7635690d0a1f5b804fad7830aa75706c47c74aa1aa8655fcf0fef4b50; 148 chars]

**A2.9** · Speed as the real measure · p. 12, Gender Performance Gap Debunked
> [QUOTE WITHHELD: source-light; sha256 dacd4d371b9e0e6183e3787a2a2ae9f3f88f8845e3cff447cbb0492d47ebff7b; 133 chars]

**A2.10** · CR3 null main effect · p. 10, Study II / Results
> [QUOTE WITHHELD: source-light; sha256 5a1a2ac374e0a176a58649473f7233e6e4fab7f68c6f5f43cda52b83fc7bae12; 161 chars]

**A2.11** · CR3 interaction · p. 10, Study II / Results
> [QUOTE WITHHELD: source-light; sha256 c97d0ff1783afba47401048711a47e0e15df2b5bdca891b16518438a7ddfe9ca; 130 chars]

**A2.12** · CR3 reversal · p. 10, Study II / Results
> [QUOTE WITHHELD: source-light; sha256 d459baf709a38678e8663c806763509dfe0a4441cab3e39ab8be3eddec0e6fd3; 97 chars]

**A2.13** · Former false, latter likely · p. 12, Implications for Future Work
> [QUOTE WITHHELD: source-light; sha256 040158b58386a96062026fdd3a705aceef5d2939a3c6612533a51742a81efec5; 72 chars]

**A2.14** · "All factors" · p. 12, Implications for Future Work
> [QUOTE WITHHELD: source-light; sha256 73b18100a7f7f97bffb1c299787fae8ab34e40f12001c15a5b70c4a61d3b6657; 80 chars]

**A2.15** · Women play less · p. 12, Implications for Future Work
> [QUOTE WITHHELD: source-light; sha256 a95714a6c57c5a0470cd61942eddb60741edf8e7422a0bea6cf1b5d6d9001262; 153 chars]

**A2.16** · Stereotype false; "likely discourages" · p. 12, Implications for Future Work
> [QUOTE WITHHELD: source-light; sha256 7cd4d96fe405ec22184d984f087d10c2c5b01de5bb86e17ca346d5ab93a9095a; 183 chars]

**A2.17** · Harm credited to cited studies · p. 12, Implications for Future Work
> [QUOTE WITHHELD: source-light; sha256 7d9fbc3f4d53fdc8d38cbdc32acaf38a2c846886f66c54f6f2e941b6868a45ad; 151 chars]

**A2.18** · Motivational robustness · p. 12, Gender Performance Gap Debunked
> [QUOTE WITHHELD: source-light; sha256 46b34da53b6dada5fdcabd76852e967a013eed4fc658f583d09b5e8f63f365de; 90 chars]

**A2.19** · Does not refute other differences · p. 12, Implications for Future Work
> [QUOTE WITHHELD: source-light; sha256 edac03f9a9109eb3f837184c33d0cdf3d6162c9e273707f71c27cfef01b92d4f; 97 chars]

**A2.20** · Self-reported gender · p. 13, Limitations
> [QUOTE WITHHELD: source-light; sha256 4641ad936ff8f11cedf67bcdd068b922d90a0447ddd38e16d6fdcb05ac38432a; 116 chars]

**A2.21** · Genre limit · p. 13, Limitations
> [QUOTE WITHHELD: source-light; sha256 b8466c4e45b731793fe93d157059a5742fae93b80f6ff45aeeb9dd6502e01fee; 142 chars]

**A2.22** · Generalizability hedge · p. 13, Limitations
> [QUOTE WITHHELD: source-light; sha256 882b239403bfe982785526e3f83afc115eb37742cac5dbe2b103e0b019aaca60; 44 chars]

**A2.23** · Self-selection · p. 13, Limitations
> [QUOTE WITHHELD: source-light; sha256 9bab9f92e256f4895462841d9db1e1c0eabb739f79cefa8bc8bbc1822a55b249; 158 chars]

**A2.24** · Conclusion result · p. 14, Conclusion
> [QUOTE WITHHELD: source-light; sha256 e1e170c9cb845f9d0538915e6e928945f79861b8b8e3179398776f7d2c7ea9ab; 141 chars]

**A2.25** · Conclusion stereotype claim · p. 14, Conclusion
> [QUOTE WITHHELD: source-light; sha256 17cd1352e6a084d9e9feff3510f07a2496e7aa19e36d4c67409ba591c88574fb; 141 chars]

**A3.1** · Defensible claim overall · author reconstruction from Field 1

**A3.2** · EQ2 interaction coefficients · p. 7, Study I / Results
> [QUOTE WITHHELD: source-light; sha256 33d62cbb840e21ce3af93575ceaa1ac6321df4a7e5c7acc447f93be2ab5099d0; 318 chars]

**A3.3** · EQ2 male intercept · p. 7, Study I / Results
> [QUOTE WITHHELD: source-light; sha256 66a59935b1fdf9050af8e0fb1f9e384d6f08ee5e31cf842fa50d71550377e249; 156 chars]

**A3.4** · Tradeskill null · p. 8, Study I / Results
> [QUOTE WITHHELD: source-light; sha256 94dba2adfa72df801e555d2f8f8d230a4339f7caa0976b079ef22ba6d6267679; 138 chars]

**A3.5** · CR3 null main effect · same passage as A2.10

**A3.6** · CR3 interaction · same passage as A2.11

**A3.7** · CR3 reversal · same passage as A2.12

**A3.8** · Two titles · same passage as A1.1

**A3.9** · Self-reported gender · same passage as A2.20

**A3.10** · Self-selection · same passage as A2.23

**A3.11** · CR3 lacks class and guild · same passage as A1.35

**A3.12** · CR3 lacks play time · same passage as A1.34

**A3.13** · EQ2 snapshot · same passage as A1.3

**A3.14** · EQ2 play-time difference not significant · p. 7, Study I / Results
> [QUOTE WITHHELD: source-light; sha256 3a5675a378faadaef8f62ad4769ff5b892931b7274c71e9fd4fcd9661089bd95; 243 chars]

**A3.15** · CR3 women report more weekly play · p. 10, Study II / Results
> [QUOTE WITHHELD: source-light; sha256 35863e1e5fdb0b39bc2cd890abccf81382a925f398b075288ec07bac38f52736; 113 chars]

**A3.16** · Stereotype, harm and participation untested · author reconstruction from Field 1

**A3.17** · Item tracking · author reconstruction from Field 1

**A6.1** · Interaction coefficients · same passage as A3.2

**A6.2** · Paper's reading · same passage as A2.7

**A6.3** · Guilded N · same passage as A1.20

**A6.4** · Non-guilded N · same passage as A1.21

**A6.5** · Guk server · same passage as A1.5

**A6.6** · Below the cap · same passage as A1.15

**A6.7** · September 2006 snapshot · same passage as A1.3

**A6.8** · Selection rationale (EQ2 salience) · p. 12, Gender Performance Gap Debunked
> [QUOTE WITHHELD: source-light; sha256 1fd456aec1a75db67b6b95389aa7dd3d842bf4f107324f52356437baec7d2023; 57 chars]

**A6.9** · Selection rationale (headline spans both games) · same passage as A2.1

**A6.10** · Selection reasoning · author reconstruction from Field 2

## READ RECORD

**Pages read**
- All 18 PDF pages through the text layer: title, abstract, introduction, Theory and Prior Research, both studies (Data, Measures, Analysis, Results), Tables 1–5, Discussion, Implications, Limitations, Conclusion, Notes 1–2, references and author bios.
- The paper has no figures. Tables were read as extracted text, so column alignment was inferred.

**Not available**
- Works the paper relies on for data descriptions were not attached: Shen 2014, Williams, Yee & Caplan 2008, Xiong 2012.
- The level-band results in Note 1 are not tabulated.
- The cited works behind the stereotype and harm claims were not attached.

**Text–table discrepancies, recorded but not resolved**
- EQ2 men's mean play time: 712.55 in the text, 712.25 in Table 1.
- EQ2 age t: +6.35 in the text, −6.35 in the table.
- CR3 weekly play: the text gives t = 6.55, p = 0.006, while Table 4 gives t = −2.77 (**). The text's 6.55 matches the table's SD for women.
- EQ2 Ns differ across the text and Tables 1–3.

**Classification uncertainties**
- Whether the EQ2 analysis counts as "longitudinal" (A1.4 vs A1.24); mapped, not resolved.
- Whether the harm claim belongs to the paper or to its citations (A2.17 vs A2.3).
- Whether CR3 time to level up excludes time spent logged out.
- Field 6: EQ2 vs CR3, flagged for human resolution.
- Whether the construct-establishment check is triggered; I treated it as triggered.

**Tools**
- None used. No code tool was available, so the instrument hash and counts were not computed.
- No web search, memory, earlier conversations or other sources were used. The one RECALLED line in Field 4 is labeled as such.

I could not deliver the instrument hash verification.
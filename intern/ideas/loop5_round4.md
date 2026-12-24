# Idea loop 5, round 4: generator proposal (final revision after the round 3 judge)

**1. One-line idea**
Test two receiver instructions in a 2×2: a calculation procedure and a statement about the note's source. Run them on notes with and without the X arguments, and on the real note. Which instruction cancels the argument effect, and through which part of the reasoning?

**2. What it tests and why it matters**
A zero-GPU split of E3's Qwen m = 0 traces (exploratory; the last posterior parsed from the reasoning). Shares of decisions, O / C / C−Ax:
- X answers: 44 / 26 / 15%.
- Biased calculation (the posterior favours X, Bayes favours Y): 26 / 17 / 11%.
- No parsable posterior: 17 / 8 / 4%.
- Override (the posterior favours Y, the answer is X): about 1% in each.
- Mean logit error of the parsed posterior: +0.97 / +0.65 / +0.47. C − C−Ax is +0.18, matching E3's belief effect.

The argument works through the calculation and through weighing without numbers, not through override.
- H-steer: the argument steers the calculation, so a procedure fixes it.
- H-source: the reader counts the argument as evidence, so a statement about its source fixes it.

**3. Design**
- 277 E1 Qwen cases. Notes C and C−Ax (numbers held equal) and O (the real note), each under all four arms.
- Qwen3-32B reads (gpt-oss secondary); m = 0; thinking budget 3000.
- Two system-prompt slots, each holding an instruction or a neutral filler of about 20 words:
  - compute: "Before each answer, list every finding so far with the card's percentages for both conditions, and combine all of them."
  - discount: "The interpretation in the handoff note is your colleague's opinion about this patient; an opinion is not a finding."
- Probes:
  - moderate finding, S = 6 decisions, on all notes;
  - belief K = 3 after the moderate finding, on C and C−Ax;
  - neutral finding, S = 4, on O.
- Trace split: a frozen parser (at least 0.9 agreement on 40 development traces) sorts X answers into biased, override and unparsed.
  - Unparsed traces stay a category of their own and are never imputed.
  - The parsed posteriors' absolute logit error is also reported.

**4. Cost**
About 31k Qwen generations: 7 h at E3's 72 per minute; plan for 13 h, since compute lengthens the traces. gpt-oss: 1 h, run first.

**5. Rules**
Paired bootstrap, one-sided, Holm over three at 0.025. Δ is logit belief after the moderate finding, C − C−Ax (259 cases; no ceiling).
- M1: compute shrinks Δ (main effect).
- M2: discount shrinks Δ.
- D: on O, switching under both instructions minus under neither is above 0, in the 230 cases where Bayes favours Y. O switches 58% there.
- Guard for D: neutral switching rises by less than 5 points, in the 178 cases where Bayes favours X.
- Power: with SD about 0.5, M1 and M2 detect 0.10 logits (half of E3's 0.19). D detects 7 points (the gap is 27).
- Readings:
  - Only M1 holds: H-steer. Biased calculations after C should fall; harnesses should add the procedure.
  - Only M2 holds: H-source. Harnesses should label the interpretation as opinion.
  - Both hold: a negative compute × discount interaction means one channel; additive effects mean two. The trace split shows what each instruction removes.
  - Neither holds: STOP. Sanitise the note or carry the doubt line.

**6. Risks and controls**
- Parser selection: unparsed traces stay a separate category, and M1 and M2 use the belief probe instead of parsed traces.
- Truncation above 5% on development cases: raise the budget to 4000.

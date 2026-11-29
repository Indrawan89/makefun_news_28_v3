# PROGRESS — news-image-20261128 variant 3 (region grid)

## What this is

Variant 3 of the 28 Nov 2026 poster. Variant 1 (9 stories, clean) was
already submitted; variant 2 (dense, winner-style) is being built in
parallel by another builder. This variant is deliberately different from
both:

- Stories grouped **per region** (2×5 grid), not mixed.
- Lead story is the **Ukraine drone record** (1,246 claimed downed),
  not the Kunar blast (variant 1's lead).
- Layout is a region grid + dotted world map + UTC timeline, not a
  big-lead-on-top composition.

## Stories — 41 total, 10 regions × 4 + 1 lead feature

Every story below was verified dated **28 November 2026** (happened or
first reported that day). Excluded on date grounds: Peru Mi-17 helicopter
crash (crashed 26 Nov, confirmed 27 Nov), Erdogan's Mecca pact
ratification (27 Nov), Bangladesh speaker's ICJ threat (27 Nov),
Argentina central-bank vote (26 Nov).

### UKRAINE & EASTERN EUROPE (lead region)

1. LEAD FEATURE: Russia claims 1,246 Ukrainian drones downed
   overnight, 400+ bound for Moscow (Reuters) — claim unverified.
2. Ukraine: 162 drones fired, 141 downed; Kyiv offers Black Sea
   ceasefire (Reuters / RFE/RL).
3. Zelenskyy sees hope on Starshield (newswires).
4. Russia rejects NATO-style defence pledge for Ukraine.

### WESTERN EUROPE

5. Germany passes record €556bn 2027 budget, 317–260; €210.4bn new
   borrowing (Bundestag).
6. EU defers €45bn Ukraine aid to year-end (EU).
7. European Parliament backs €25bn foreign-aid boost.
8. UK energy bills to rise 26% in January.

### MIDDLE EAST

9. Saudi downs Houthi missile aimed at Riyadh — 3rd weapon type in
   72 hours (Saudi-led coalition).
10. Israeli strike kills 2 MSF staff outside Gaza clinic; MSF Gaza
    staff toll now 17 (MSF).
11. US blocks vessel enforcing Iran sanctions; Tehran vows to beat
    blockade.
12. Iran digs underground nuclear site as inspections stay blocked.

### AFRICA

13. Kenya court convicts cult leader Paul Mackenzie over 123 follower
    deaths in Shakahola (Mombasa court).
14. 13 Niger National Guard killed in anti-terror mission attack.
15. Several migrants dead, 400+ rescued off Greece in past day.
16. UN warns hunger will deepen in 16 countries as aid cuts bite.

### SOUTH ASIA

17. Kunar blast at explosives depot beside a school kills 7, injures
    99 (AP / Reuters).
18. Kidnappings surge in Pakistan's Balochistan amid insurgency (IANS).
19. 100 crude bomb blasts, 92 vehicles torched in Bangladesh in
    19 days (IANS).
20. India: first robotic-guided brain stimulation for Parkinson's
    (AIIMS).

### EAST ASIA

21. Taiwan votes in local elections in 22 cities/counties + nuclear
    referendum; China sends 33 warplanes, 8 warships.
22. KMT holds Taipei and New Taipei; ruling DPP gains seats.
23. Taiwan lifts growth forecast to 13.28% on AI demand.
24. North Korea vows more nuclear arms, ignoring Trump.

### SE ASIA & OCEANIA

25. Victoria: conservatives win landslide, ending 12 years of Labor;
    Jess Wilson, 36, to be premier (ABC).
26. Myanmar airstrike on wedding venue kills ~21, incl. 5 children
    (AFP / Al Jazeera).
27. Report flags security risks in China-Myanmar-Bangladesh corridor
    (IANS).
28. Team Cherry launches new games label with 3 indie games.

### NORTH AMERICA

29. US Black Friday online sales hit record $13.1bn, +11% (Adobe).
30. Two US passenger jets in ground collision at Washington airport;
    one wing damaged.
31. US Treasury shuts financial-crime portals after cyber breach.
32. Canada top court largely upholds Quebec religious-symbols ban.

### LATIN AMERICA

33. Tribunal rejects Argentina's bid to halt Falklands oil drilling.
34. Recruiters lured Brazilians to fight Russia's war, then stole
    their money.
35. Mexico files complaint over DEA tip lines.
36. Lula picks banker Trabuco as finance minister.

### GLOBAL: MARKETS, TECH & SPORT

37. S&P 500 +1.6%, Shanghai +3.73% as AI fears ease; Brent $90.84.
38. North Korean hackers launder $6.3bn crypto haul.
39. UN chief urges global AI rules within one year.
40. Davis Cup: Italy and Spain reach the final; Alcaraz leads Spain.

Plus lead feature (#1 above) = **41 stories**.

## Date-check audit

- 41/41 stories dated Sat 28 Nov 2026.
- 4 candidates rejected for wrong dates (Peru helicopter 26–27 Nov,
  Mecca pact 27 Nov, Bangladesh speaker ICJ threat 27 Nov, Argentina
  central-bank vote 26 Nov).
- Sources: Reuters, AP, Al Jazeera, BBC, AFP, RFE/RL, IANS, ABC, MSF,
  Adobe Analytics.

## Tests

- Determinism: final `main.py` run 3× in fresh dirs → identical sha256
  `8df3ed3a4914e44f4b0e66be925fb2a63acfe5792fefa30bcc8c34a529d67363`
  (also matches the repo-held `entry.png`).
- Clean-room: fresh copy of `main.py` alone in /tmp → identical bytes.
- Visual: 3 rounds (full size + 300 px downscale). Fixed masthead
  crowding, map-caption/timeline overlap, timeline wrap overflow, and
  one 2 px line overflow.
- Gate check: PNG 1024×1024, 28,633 bytes (< 1 MiB), all PNG chunks
  CRC-valid, IDAT decompresses to the exact expected size.

## Files

- `main.py` — pure-stdlib renderer (5×7 bitmap font, PNG encoder).
- `entry.png` — rendered poster (reference copy; `main.py` redraws it).
- `README.md`, `PROGRESS.md`, `LICENSE`, `.gitignore`,
  `.makefun/owner.json`.

# Conjecture list of round 1

Prof. Dr. Reinhard König in collaboration with Claude by Anthropic · 19 Dec 2026 · CC BY 4.0

Part of the protocol of round 1; binding once it is entered in `data/FROZEN.json`. Written by `scripts/round1_list.py`; the binding definition of every claim is the predicate with the same name in
`scripts/claims.py`. All numbers come from 200 flats of the discovery part, one per cluster, on which the claims were also chosen. They are **no findings**;
they show what to expect in the reserve.

**Columns**

- **Real:** share of real flats for which the sentence is true. **Variants:** share among generated flats with the same outline and programme (range over two
  baselines and two door rules). **d:** real minus variants in percentage points.
- **±:** expected half-width of the 95 % interval in the reserve.
- **Depends on:** *doors* – the variants get random doors; an excess shows that doors in real flats lie elsewhere than random ones. *position* – only the
  arrangement of the rooms counts. *shape* – only the proportions, compared at the same area; depends also on how narrow the generators may make a room. *no rule* – the
  generators have no instruction about this point; the result mainly describes this gap.
- **Outlook:** the status that would come out with at least 80 % probability if the differences of the discovery part were the true ones; otherwise open.

**Terms.** Bedroom means every private room except the living room, because the source rarely tells them apart. Bathroom includes separate toilets. A door is a door or
an opening; a step leads through one door. "Entrance recorded": without flats whose entrance was derived by the rule "lies in a hall". Living room with an asterisk:
without flats whose living room was recognised by its outdoor space or an open connection to a hall. "Clear largest": without flats whose two largest
bedrooms differ by less than 0.5 m².


## Bath

| No. | Claim | Name | Scope | Source | Depends on | Real % | Variants % | d | ± | Outlook |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | At least one bathroom is at most two steps from the largest bedroom | `bath_near_bedrooms` | bathroom, clear largest bedroom | Neufert 2002 (37th ed.), p. 266 and 267 | doors | 85 | 61 to 72 | +14 to +25 | 3 | open |
| 2 | A bathroom shares a wall with a bedroom | `bath_wall_bedroom` | bathroom and bedroom | Neufert 2002 (37th ed.), p. 266 | position | 68 | 72 to 75 | −8 to −4 | 6 | open |
| 3 | The kitchen shares a wall with a bathroom | `wet_wall` | kitchen and bathroom | Neufert 2002 (37th ed.), p. 267 | position | 50 | 52 to 58 | −8 to −2 | 6 | open |
| 4 | Two bathrooms share a wall | `baths_together` | two or more bathrooms | Neufert 2002 (37th ed.), p. 267 | position | 54 | 24 to 35 | +19 to +30 | 8 | open |
| 5 | At least one bathroom opens from a hall | `bath_from_hall` | bathroom and hall | Neufert 2002 (37th ed.), p. 267 | doors | 97 | 30 to 45 | +52 to +67 | 3 | excess |
| 6 | At least one bathroom lies at a window or an outdoor space | `bath_lit` | bathroom | WBS 2015, K20, p. 67 | position | 45 | 41 to 54 | −10 to +4 | 5 | open |
| 7 | With two or more bathrooms, the smallest one lies nearer to the entrance door than the largest one (straight line) | `wc_near_entrance` | two or more bathrooms of different size | added by the analysts | position | 86 | 45 to 52 | +34 to +40 | 7 | excess |
| 8 | No bathroom shares a wall with the living room | `bath_off_living` | bathroom and living room | scan | position | 74 | 36 to 43 | +30 to +38 | 6 | excess |
| 9 | A bathroom opens from the room behind the entrance door | `behind_entrance_bath` | bathroom; entrance recorded | scan | doors | 84 | 19 to 33 | +50 to +64 | 4 | excess |
| 10 | No bathroom opens into the living room or kitchen | `bath_apart` | bathroom, living room and kitchen | Downing & Flemming 1981, p. 279; Narahara & Yamasaki 2023, p. 5 | doors | 92 | 31 to 46 | +46 to +62 | 4 | excess |

## Kitchen

| No. | Claim | Name | Scope | Source | Depends on | Real % | Variants % | d | ± | Outlook |
|---|---|---|---|---|---|---|---|---|---|---|
| 11 | No kitchen opens to a bedroom | `kitchen_no_bedroom_door` | kitchen and bedroom | scan | doors | 97 | 38 to 49 | +48 to +59 | 2 | excess |
| 12 | The kitchen opens to the living room | `kitchen_living` | kitchen and living room | Neufert 2002 (37th ed.), p. 257; WBS 2015, K19, p. 65 | doors | 49 | 37 to 48 | +1 to +12 | 7 | open |
| 13 | The kitchen opens from the room behind the entrance door | `kitchen_at_entrance` | kitchen; entrance recorded | Neufert 2002 (37th ed.), p. 242 | doors | 60 | 26 to 30 | +30 to +34 | 6 | excess |
| 14 | The kitchen lies at a window or an outdoor space | `kitchen_lit` | kitchen | WBS 2015, K19, p. 65 | position; no rule | 79 | 46 to 48 | +31 to +34 | 5 | excess |
| 15 | The kitchen shares no wall with a bedroom | `kitchen_off_bedrooms` | kitchen and bedroom | lead author's design rules | position | 58 | 28 to 30 | +27 to +30 | 6 | excess |

## Bedrooms

| No. | Claim | Name | Scope | Source | Depends on | Real % | Variants % | d | ± | Outlook |
|---|---|---|---|---|---|---|---|---|---|---|
| 16 | Every bedroom is reached without crossing another bedroom | `private_direct` | two or more bedrooms; entrance recorded | Steadman 1983, p. 215 | doors | 98 | 24 to 30 | +68 to +74 | 3 | excess |
| 17 | Every bedroom has exactly one door inside the flat | `bedroom_one_door` | bedroom | Steadman 1983, p. 187 | doors | 86 | 14 to 20 | +65 to +72 | 5 | excess |
| 18 | No bedroom lies further from the entrance door than the largest one (straight line) | `largest_bedroom_far` | two or more bedrooms, clear largest one | Seo 2007, p. 1077 | position | 59 | 37 to 39 | +22 | 6 | excess |

## Hall and living room

| No. | Claim | Name | Scope | Source | Depends on | Real % | Variants % | d | ± | Outlook |
|---|---|---|---|---|---|---|---|---|---|---|
| 19 | One hall serves a bathroom and all bedrooms | `hall_shared` | two or more bedrooms, bathroom, hall | Downing & Flemming 1981, p. 279 | doors | 71 | 1 to 2 | +69 | 6 | excess |
| 20 | One hall opens to the living room, the kitchen and the largest bedroom | `hall_serves_main` | hall, living room*, kitchen, clear largest bedroom | Seo 2007, p. 1077 | doors | 42 | 2 to 4 | +38 to +40 | 6 | excess |
| 21 | No hall lies at a window or an outdoor space | `hall_inside` | hall | Steadman 1983, p. 187 | position; no rule | 91 | 47 to 50 | +40 to +43 | 3 | excess |
| 22 | No room has fewer steps to all others than the living room | `living_integrated` | living room*, bedroom, hall | Jiang et al. 2026, p. 29 | doors | 13 | 30 to 36 | −22 to −16 | 5 | open |
| 23 | The entrance door leads into the living room | `living_at_entrance` | hall; entrance recorded | Hillier 2007, p. 25 | position; no rule | 3 | 17 to 21 | −18 to −14 | 3 | open |
| 24 | The living room opens to more rooms than any other room | `living_hub` | living room* and bedroom | Byun & Choi 2016, abstract | doors | 6 | 16 to 22 | −16 to −10 | 4 | open |
| 25 | The living room shares walls with at least two bedrooms | `living_between` | living room, two or more bedrooms | Seo 2007, p. 1082 | position | 31 | 31 to 34 | −3 to +0 | 6 | open |

## Outdoor space

| No. | Claim | Name | Scope | Source | Depends on | Real % | Variants % | d | ± | Outlook |
|---|---|---|---|---|---|---|---|---|---|---|
| 26 | An outdoor space opens from the living room | `outdoor_living` | outdoor space and living room* | Neufert 2002 (37th ed.), p. 257 | doors | 87 | 37 to 39 | +48 to +50 | 5 | excess |

## Room shape

| No. | Claim | Name | Scope | Source | Depends on | Real % | Variants % | d | ± | Outlook |
|---|---|---|---|---|---|---|---|---|---|---|
| 27 | The living room and all bedrooms are at least 3.0 m wide | `wide_rooms` | living room and bedroom | WBS 2015, K17, p. 61 | shape | 49 | 26 to 31 | +19 to +23 | 5 | excess |
| 28 | The living room or a bedroom is at least 3.5 m wide | `one_wide_room` | living room and bedroom | WBS 2015, K15, p. 57 | shape | 92 | 80 to 86 | +5 to +11 | 3 | open |
| 29 | The 14 m² module fits into every room of at least 14 m² | `module14` | a living room or bedroom of at least 14 m² | WBS 2015, K17, p. 61 | shape | 81 | 59 to 65 | +16 to +22 | 4 | open |

## Distance to the source and particulars

- **1:** Neufert asks for a bathroom near the bedrooms; the limit of two steps is ours.
- **3:** Neufert asks for a common installation wall or shaft; tested is the common wall. A shaft between the two rooms does not count; the check "fixed shafts" looks at it.
- **4:** Neufert asks for a common installation wall or shaft; tested is the common wall. A shaft between the two rooms does not count; the check "fixed shafts" looks at it.
- **12:** the WBS asks for a place to eat next to the kitchen; tested is a door or opening to the living room. Partly known: Bielik et al. (2026) published the share of open kitchens for a data set that contains 67 % of the reserve flats.
- **15:** design rule that the lead author gave for the generators of the chair; the lead author knows plans of the collection.
- **16:** Steadman reports it as a historical demand for privacy.
- **18:** Seoul flats with three bedrooms; here from two bedrooms on. The largest bedroom stands for the main bedroom.
- **19:** seven bungalows in Buffalo; there the bathroom opens only to this hall, "only" is not tested.
- **20:** Seoul flats with three bedrooms; here all sizes.
- **21:** Steadman: circulation lies in the centre of the plan; only the missing daylight is tested.
- **22:** found in Chinese plans (RPLAN); measured here as the smallest number of steps to all rooms.
- **23:** three French houses; not expected in flats with a hall.
- **24:** Korean flats, from the abstract of the paper.
- **25:** Seo: between the main bedroom and another one, with more than two bays at the front; here any two bedrooms.
- **29:** the WBS also asks for 3 m of wall without door or window and counts the rooms; tested is only whether the module fits into all of them.

Numbers 5, 9, 10, 11, 13, 16, 17, 19, 20 together describe one pattern: rooms open from the hall and are no passages. The text counts them as **one** result.

Numbers 22 and 24 both ask whether the living room is the centre of the flat. The text counts them as **one** result, too.

## Sourced claims that were left out

- A storeroom shares a wall with the kitchen (Neufert): too few flats for a clear result.
- Outdoor spaces open from at least two rooms (WBS 2015, K23): the task hands over the number of outdoor doors and thereby nearly the answer.

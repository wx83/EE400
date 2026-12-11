# Qualitative examples per category

Reference labels are LLM-generated (Claude), not human annotations. "Evidence" is the labeller's own short note, not transcript text.
Validation examples: 100 validation transcripts (never used for testing). Error examples: locked_v1 test set (n = 50), already evaluated once.

## POLITICS
*Codebook:* Elections, government, public policy and legal institutions. A passing politician name is insufficient.
*Validation transcripts with this label:* 38 (7 single-label)

| Example (validation) | Program | All labels | Evidence note |
|---|---|---|---|
| Ohio Republicans React To Monday's Debate | ATC | POLITICS | throughout: Ohio GOP activists react to presidential debate - Perry, Bachmann, Romney, Social Security, RomneyCare, electability in Ohio |
| Looking To Win Votes? Change Your (Chinese) Name | ATC | POLITICS | throughout: San Francisco candidates choosing flattering Chinese names on translated ballots to win votes; middle: State Sen. Leland Yee's bill to require phone |
| Who Benefits In Money Game, Democracy Or Donors? | ATC | POLITICS | throughout: 2012 campaign spending, superPACs, Obama vs Romney fundraising, Citizens United, disclosure act (Jane Mayer, Bill Burton, Sheila Krumholz) |

| Test error analysis | NMF K=8 | LDA K=8 |
|---|---|---|
| TP | 11: Tackling America's Drug Addiction; Health Summit Provides Obama A Leadership Test | 9: Health Summit Provides Obama A Leadership Test; Week In Politics: Unrest In Egypt |
| FP | 5: U.S. Women Could Win Soccer World Cup -- If; Partner In Time: Retirement Funds You Can Age With | 1: Egypt Referendum Marred By Irregularities |
| FN | 6: Ivory Coast's 'Young Patriots' Volunteer To Fight; Rutgers Roommate Spying Trial Heads To Jury | 8: Tackling America's Drug Addiction; Ivory Coast's 'Young Patriots' Volunteer To Fight |

## WORLD
*Codebook:* International affairs, conflict and diplomacy. Foreign geography alone is insufficient.
*Validation transcripts with this label:* 26 (17 single-label)

| Example (validation) | Program | All labels | Evidence note |
|---|---|---|---|
| Pyongyang Fires On South Korean Island | ATC | WORLD | throughout: North Korea shells Yeonpyeong Island, South returns fire, UN calls it worst attack since Korean War; middle: analysts link attack to Kim Jong-Un suc |
| Pakistan Maintains Relationship With Afghan Taliban, Harvard Researcher Says | ATC | WORLD | throughout: Harvard report says Pakistan's ISI funds, arms and trains Afghan Taliban; Zardari prison visit; Pakistan rejects report, implications for US-Pakista |
| Arab League Announces Deal With Syria | ATC | WORLD | throughout: Arab League deal with Syria to end violence; Qatari FM demands withdrawal of tanks, release of prisoners, Arab monitors; late: 20 killed in Homs, UN |

| Test error analysis | NMF K=8 | LDA K=8 |
|---|---|---|
| TP | 9: Mexico's Drug War Spawns Wave Of Kidnappings; Ivory Coast's 'Young Patriots' Volunteer To Fight | 9: Mexico's Drug War Spawns Wave Of Kidnappings; Ivory Coast's 'Young Patriots' Volunteer To Fight |
| FP | 4: Lost In Translation? TV's 'Raymond' Goes To Russia; Clemens Faces Trial (Again) Over Doping Testimony | 5: Investigators In Tucson Build Case Against Loughner; Clemens Faces Trial (Again) Over Doping Testimony |
| FN | 2: In Europe, Obstacles To A More Perfect Union; Vacationers Rethink Greece Amid Debt Crisis | 2: In Europe, Obstacles To A More Perfect Union; Vacationers Rethink Greece Amid Debt Crisis |

## BUSINESS
*Codebook:* Markets, employment, companies and economic policy.
*Validation transcripts with this label:* 28 (0 single-label)

| Example (validation) | Program | All labels | Evidence note |
|---|---|---|---|
| Delay On Tax Cut Vote Creates Hiring Uncertainty | ATC | POLITICS, BUSINESS | early: Pelosi/Congress defer vote on Bush tax cuts before midterms; middle-late: small businesses (Penn Station chain) won't hire or invest amid tax uncertainty |
| Senate Fails To Cut Tax Provision | ATC | POLITICS, BUSINESS | early-middle: Senate votes on Johanns and Nelson amendments to repeal 1099 provision of health law; throughout: new 1099 paperwork burden on small businesses (N |
| Gadhafi's Visit Raises Ire Over Libya's Role In Italy | ATC | WORLD, BUSINESS | early: Gadhafi visit marks Italy-Libya friendship treaty, Berlusconi praises relations; middle: Libya invested ~$40B in Italy, biggest shareholder in Unicredit, |

| Test error analysis | NMF K=8 | LDA K=8 |
|---|---|---|
| TP | 6: Does Las Vegas Really Need Another Hotel-Casino?; In Europe, Obstacles To A More Perfect Union | 7: 'Midwest Firewall' Helps Secure Obama Victory; Does Las Vegas Really Need Another Hotel-Casino? |
| FP | 6: U.S. Women Could Win Soccer World Cup -- If; Mexico's Drug War Spawns Wave Of Kidnappings | 5: U.S. Women Could Win Soccer World Cup -- If; Mexico's Drug War Spawns Wave Of Kidnappings |
| FN | 3: 'Midwest Firewall' Helps Secure Obama Victory; How A Texas Postman Became An Hermès Designer | 2: How A Texas Postman Became An Hermès Designer; Strategies For Working With The New Congress |

## HEALTH
*Codebook:* Medicine, public health, health care and patient experience.
*Validation transcripts with this label:* 6 (1 single-label)

| Example (validation) | Program | All labels | Evidence note |
|---|---|---|---|
| Platelet-Rich Plasma Therapy Explained | ATC | HEALTH | throughout: orthopedic surgeon explains platelet-rich plasma therapy, centrifuging blood, growth factors, weak evidence base, use for chronic tendon problems |
| Train The Brain: Using Neurofeedback To Treat ADHD | ME | HEALTH, SCI_TECH | early: ADHD treatment alternatives to medication, Ellison's son; middle: neurofeedback brain-wave training sessions; late: Duke researcher calls it promising bu |
| Price Of Premature-Birth Drug Criticized | ME | HEALTH, BUSINESS, POLITICS | throughout: 17P/Makena progesterone injection to prevent premature birth, obstetricians, compounding pharmacies; middle: K-V Pharmaceuticals priced at $1,500/do |

| Test error analysis | NMF K=8 | LDA K=8 |
|---|---|---|
| TP | 0: — | 3: Tackling America's Drug Addiction; What Now For Federally Funded Stem Cell Work? |
| FP | 0: — | 7: Wildfires Continue To Burn In Arizona; Does Las Vegas Really Need Another Hotel-Casino? |
| FN | 7: Tackling America's Drug Addiction; Health Summit Provides Obama A Leadership Test | 4: Health Summit Provides Obama A Leadership Test; 'Spider-Man' Actor Reflects On His Injury |

## SCI_TECH
*Codebook:* Scientific research, engineering and technology beyond a passing mention.
*Validation transcripts with this label:* 21 (7 single-label)

| Example (validation) | Program | All labels | Evidence note |
|---|---|---|---|
| NASA's Voyager 1 Reaches The 'Magnetic Highway' | ATC | SCI_TECH | throughout: Voyager 1 chief scientist Ed Stone explains the 'magnetic highway', heliosphere, solar wind, magnetic field direction as signal of interstellar spac |
| A Bumpy Test Ride With Google's Bike Map | ME | SCI_TECH | early: Google Maps launches bicycle directions after petition; middle-late: reporter test ride D.C. to Arlington, directions loop around Lincoln Memorial Circle |
| Dogs Likely Descended From Middle Eastern Wolf | ME | SCI_TECH | throughout: UCLA genetic study of 900+ dogs and 200 wolves published in Nature points to Middle East domestication; zoologist cites archaeological evidence |

| Test error analysis | NMF K=8 | LDA K=8 |
|---|---|---|
| TP | 0: — | 6: Team Wins Siemens Prize For Speech Analyzer; Mars Rover Curiosity Keeps Busy On Red Planet |
| FP | 0: — | 1: 'Spider-Man' Actor Reflects On His Injury |
| FN | 8: Team Wins Siemens Prize For Speech Analyzer; Mars Rover Curiosity Keeps Busy On Red Planet | 2: What Now For Federally Funded Stem Cell Work?; Cyberattacks Escalate Around The Globe |

## CULTURE
*Codebook:* Arts, books, music, film, sport and cultural criticism.
*Validation transcripts with this label:* 18 (5 single-label)

| Example (validation) | Program | All labels | Evidence note |
|---|---|---|---|
| The Mad Musical Scientist Of Burbank, Calif. | ATC | CULTURE | throughout: composer Diego Stocco makes music from a tree, sand, dry-cleaner machines; late: conservatory anecdote, work with Hans Zimmer on film scores |
| Son Jarocho, The Sound Of Veracruz | ATC | CULTURE | throughout: DJ Betto Arcos presents son jarocho music from Veracruz, jarana instrument, Las Cafeteras, David Wax Museum, Electra-Jarocho remixes |
| Two Very Different Cyclists Steer The Way From Idaho To London Olympics | ATC | CULTURE | throughout: Idaho cyclists Kristin Armstrong (time trial, Beijing gold) and Georgia Gould (mountain bike) preparing for London Olympics |

| Test error analysis | NMF K=8 | LDA K=8 |
|---|---|---|
| TP | 9: U.S. Women Could Win Soccer World Cup -- If; Lost In Translation? TV's 'Raymond' Goes To Russia | 0: — |
| FP | 6: Does Las Vegas Really Need Another Hotel-Casino?; In Europe, Obstacles To A More Perfect Union | 0: — |
| FN | 4: Clemens Faces Trial (Again) Over Doping Testimony; 'The Passage' Teems With Viral Vampires | 13: U.S. Women Could Win Soccer World Cup -- If; Lost In Translation? TV's 'Raymond' Goes To Russia |

## SOCIETY
*Codebook:* Education, social issues, community and substantive personal experiences.
*Validation transcripts with this label:* 28 (2 single-label)

| Example (validation) | Program | All labels | Evidence note |
|---|---|---|---|
| Fast-Acting Citizens Kept Shooting From Being Worse | ME | SOCIETY | throughout: Tucson Safeway shooting timeline, 911 calls, bystanders Patricia Maisch and others subdue gunman |
| A Haitian Boy Rescued At Sea, Now A U.S. Coast Guard Grad | ME | SOCIETY | throughout: Haitian refugee boy rescued at sea, adopted by Navy veteran, becomes citizen and graduates Coast Guard Academy; personal experience, family and educ |
| In Support Of 'Don't Ask, Don't Tell' | ATC | POLITICS, SOCIETY | throughout: debate over keeping military's Don't Ask Don't Tell policy, Congress exclusion law, repeal; middle: openly gay service members, public opinion 2-to- |

| Test error analysis | NMF K=8 | LDA K=8 |
|---|---|---|
| TP | 9: Mexico's Drug War Spawns Wave Of Kidnappings; Wildfires Continue To Burn In Arizona | 0: — |
| FP | 4: Team Wins Siemens Prize For Speech Analyzer; Tackling America's Drug Addiction | 0: — |
| FN | 5: Flood Waters Claim Lives, Property In Tenn.; William Elliott Whitmore's 'Field Songs' Celebrate Farmers | 14: Mexico's Drug War Spawns Wave Of Kidnappings; Wildfires Continue To Burn In Arizona |

## ENVIRONMENT
*Codebook:* Climate, ecology, conservation, natural hazards and environmental policy.
*Validation transcripts with this label:* 8 (0 single-label)

| Example (validation) | Program | All labels | Evidence note |
|---|---|---|---|
| Biotech Crops Are Good For Earth, Report Finds | ATC | SCI_TECH, ENVIRONMENT, BUSINESS | early: National Research Council report on genetically engineered corn/cotton/soy; middle: reduced pesticide use, less soil erosion, glyphosate weed resistance, |
| Poor Haitian Businesswoman Masters High Finance | ME | BUSINESS, WORLD, ENVIRONMENT | throughout: Haitian micro-wholesaler borrows microcredit, buys in Dominican Republic, extends credit to shopkeepers; middle: earthquake destroyed her clients an |
| As Global Population Grows, Water Matters More | TOTN | ENVIRONMENT, BUSINESS, SCI_TECH | early: water scarcity, groundwater depletion, rivers running dry, soil salinization; middle: climate change droughts/floods, food prices spiking, water rights s |

| Test error analysis | NMF K=8 | LDA K=8 |
|---|---|---|
| TP | 0: — | 2: Wildfires Continue To Burn In Arizona; Flood Waters Claim Lives, Property In Tenn. |
| FP | 0: — | 8: Tackling America's Drug Addiction; Does Las Vegas Really Need Another Hotel-Casino? |
| FN | 3: Wildfires Continue To Burn In Arizona; Flood Waters Claim Lives, Property In Tenn. | 1: 'If A Tree Falls': The Earth Liberation Front's Rise |


# Sufi and Shia number register

The owner asked for this register in the twentieth statement of `docs/VISION.md`:

> ensure operations generally optimize to sufi/shia numerology eg 12 13 313 786 ; make a register
> of these and their meanings so we can apply meaningful numerological optimizations down the
> line.

So this register lists the numbers of Sufi and Shia number-lore and what each one means, to whom, and
on what source. When later work has to choose a count, a seed or a period, it can choose one of these
numbers and know what that number stands for. The register does not choose for you. Where a number
has more than one meaning, all of them are given.

Version 2. 44 numbers, 90 meanings.

Files:

- `modules/symbols/numbers.json`: the machine copy. This page is written from it.
- `modules/symbols/abjad.py`: the letter table and the abjad calculator.
  Run it from `modules/`: `python3 -m symbols.abjad "بسم الله الرحمن الرحيم"`.
- `modules/symbols/tests/test_abjad.py`: recomputes every abjad sum in the register.

## Version changes

| Version | Date | Change |
|---|---|---|
| 1 | 2026-12-12 | First register: the four numbers the owner named (12, 13, 313, 786) and the other numbers of Sufi and Shia number-lore whose meaning could be stated with a source. |
| 2 | 2026-12-13 | After a checker's review: the al-Buni recitation of 786 lowered to common, and the Syrian healer and the Myanmar use added; 12 gains the Bektashi twelve and the Mawlid of 12 Rabi al-Awwal; 13 gains the i'tikaf of Rajab and the first Fatimiyya; Ahad (13) and Wahid (19) now say plainly that they are sums only; 5 gains the Twelver five with wilaya and Sahih Muslim 2424; 21 raised to attested with the nights of Qadr (19, 21, 23); al-Hujwiri's hierarchy of saints added (3, 4, 7, 40, 300, 4000); the Naqshbandi principles added to 11; new entries 17, 23 and 53 (Ahmad); the Badr figures under 313 named. |

## How to read an entry

Each meaning carries four labels.

- **To whom** (tradition): shared Islamic, Twelver Shia, Ismaili or Sufi. The order, school or author is
  named in brackets where the meaning belongs to one.
- **Kind**: *abjad* (the sum of the letter values of a word or phrase), *count* (a counted thing),
  *date* (a day or a year), or *structure* (a number the source builds from other numbers).
- **How sure** (confidence):
  - *arithmetic*: a sum or a letter count. The test checks it.
  - *attested*: I found it in a source I can name. The source is given.
  - *common*: widely repeated, but I could not tie it to a source.
  - *contested*: sources differ. The entry says how.

Counts by confidence: attested 58, contested 18, arithmetic 12, common 2.

Meaning and arithmetic are kept apart. An abjad entry gives the sum of a word's letters. Where no
source reads the number as that word, the entry says so: 13 (Ahad) and 19 (Wahid) are such sums.
The arithmetic facts are in their own table further down.

Many sources were read through web search summaries, encyclopedia articles or hadith sites, not in the
printed books. Each entry says what was read where that matters. The last section lists what could
not be checked.

## The numbers

### 3: Three: the Nuqaba

Three Nuqaba, one rank of the hierarchy of saints.

   - To whom: Sufi (al-Hujwiri).
   - How: Counted: the source gives the number of a thing.
   - Source: al-Hujwiri, Kashf al-Mahjub, tr. R. A. Nicholson (1911), p. 214 (read in the Project Gutenberg text, ebook 64786).
   - How sure: attested. Al-Hujwiri's full list: four thousand hidden saints; and, of those 'who have power to loose and to bind', three hundred Akhyar, forty Abdal, seven Abrar, four Awtad, three Nuqaba and one Qutb or Ghawth. This is al-Hujwiri's scheme; I did not compare it with the lists of other authors.

### 4: Four: the Awtad

Four Awtad ('pegs'), one rank of the hierarchy of saints.

   - To whom: Sufi (al-Hujwiri).
   - How: Counted: the source gives the number of a thing.
   - Source: al-Hujwiri, Kashf al-Mahjub, tr. R. A. Nicholson (1911), p. 214 (read in the Project Gutenberg text, ebook 64786).
   - How sure: attested. Al-Hujwiri's full list: four thousand hidden saints; and, of those 'who have power to loose and to bind', three hundred Akhyar, forty Abdal, seven Abrar, four Awtad, three Nuqaba and one Qutb or Ghawth. This is al-Hujwiri's scheme; I did not compare it with the lists of other authors.

### 5: The Five: the People of the Cloak; the five pillars; the five roots

1. The five People of the Cloak (Ahl al-Kisa, in Persian and Urdu Panjtan, 'the five persons'): Muhammad, Ali, Fatima, Hasan and Husayn, whom the Prophet gathered under his cloak.

   - To whom: Twelver Shia.
   - How: Counted: the source gives the number of a thing.
   - Source: Hadith al-Kisa. Sahih Muslim 2424 (narrated by Aisha; Book of the Virtues of the Companions, chapter on the virtues of the Prophet's household); other versions are in Sunan al-Tirmidhi and Musnad Ahmad. Summarised in Wikipedia, 'Ahl al-Kisa'.
   - How sure: attested. The hadith is accepted by Sunnis as well. Shia Islam limits the Ahl al-Bayt to these five (and the Imams after them); a common Sunni view also counts the Prophet's wives. The number 2424 was seen in search results that list the sunnah.com page; sunnah.com itself was blocked here.

2. The five pillars of Islam: the testimony of faith, prayer, zakat, the pilgrimage and the fast of Ramadan ('Islam is built on five').

   - To whom: shared Islamic (the Sunni hadith form).
   - How: Counted: the source gives the number of a thing.
   - Source: Sahih al-Bukhari 8 (narrated by Ibn Umar); also in Sahih Muslim.
   - How sure: attested. This list, with the testimony of faith, is the Sunni form of the hadith. Twelver hadith give a different five, with wilaya (next meaning).

3. Islam is built on five: prayer, zakat, fasting, the pilgrimage and wilaya (the authority of the Imams).

   - To whom: Twelver Shia.
   - How: Counted: the source gives the number of a thing.
   - Source: al-Kulayni, al-Kafi, vol. 2, Kitab al-Iman wa al-Kufr, chapter on the fundamentals of Islam, hadith of Fudayl ibn Yasar from Abu Ja'far (al-Baqir) (Thaqalayn, chapter 2/1/13, seen in search summaries; thaqalayn.net was blocked here). WikiShia, 'Buni l-Islam Hadiths' (search summaries).
   - How sure: attested. WikiShia says the hadith is often graded sound; al-Majlisi graded some chains of Fudayl sound and others weak.

4. The five roots of religion (usul al-din) of Twelver theology: tawhid (oneness of God), adl (divine justice), nubuwwa (prophethood), imama (the Imamate) and ma'ad (the return, the hereafter).

   - To whom: Twelver Shia.
   - How: Counted: the source gives the number of a thing.
   - Source: Wikipedia, 'Twelver theology'; Shia teaching sites (al-islam.org, tag 'usul al-din').
   - How sure: attested.

### 6: The six speaking prophets of Ismaili cyclical history

Six eras of revelation, each opened by a 'speaking' prophet (natiq): Adam, Noah, Abraham, Moses, Jesus and Muhammad. A seventh era belongs to the Qa'im, the Resurrector. Nasir Khusraw likens the six cycles to the six days of creation.

   - To whom: Ismaili.
   - How: Counted: the source gives the number of a thing.
   - Source: Encyclopaedia Iranica, 'Dawr' (Ismaili cyclical history); Nasir Khusraw, as discussed in S. Virani, 'The Days of Creation in the Thought of Nasir Khusraw'; Wikipedia, 'Numerology (Ismailism)'.
   - How sure: attested.

### 7: Seven: the heavens, the Ismaili heptads, the stations and valleys of the Sufi path, the Abrar

1. The seven heavens: God 'created seven heavens in layers'.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Quran 67:3. Wikipedia, 'Seven heavens', notes that some commentators read seven as 'many'.
   - How sure: attested.

2. The heptad of the Imams in Ismaili teaching: after each speaking prophet and his silent legatee (wasi, samit) come seven Imams; the seventh Imam of one era becomes the speaking prophet of the next. Seven also orders the eras themselves (six natiqs and the Qa'im).

   - To whom: Ismaili.
   - How: Counted: the source gives the number of a thing.
   - Source: Encyclopaedia Iranica, 'Dawr'; H. Halm, Die Schia (1988), pp. 202-204, cited in Wikipedia, 'Numerology (Ismailism)'.
   - How sure: attested. Sources differ in detail: al-Sijistani is reported to count six Imams between two natiqs, with many Imams in the era of the sixth natiq until the Qa'im.

3. The seven stations (maqamat) of the Sufi path in Abu Nasr al-Sarraj's Kitab al-Luma': repentance (tawba), scrupulousness (wara'), renunciation (zuhd), poverty (faqr), patience (sabr), trust in God (tawakkul) and contentment (rida).

   - To whom: Sufi (Abu Nasr al-Sarraj of Tus).
   - How: Counted: the source gives the number of a thing.
   - Source: Abu Nasr al-Sarraj, Kitab al-Luma' fi'l-Tasawwuf (ed. R. A. Nicholson, 1914). The seven names are as given in a study of al-Luma' and in a summary of the classical Sufi stations found by web search.
   - How sure: attested. I could not open the Nicholson edition (the download host was blocked), so the list rests on secondary summaries. Other masters count the stations differently: al-Qushayri's Risala has a longer list.

4. The seven valleys the birds cross to reach the Simorgh: Quest, Love, Knowledge, Detachment, Unity, Wonderment, and Poverty and Annihilation.

   - To whom: Sufi (Farid al-Din Attar).
   - How: Counted: the source gives the number of a thing.
   - Source: Farid al-Din Attar, Mantiq al-Tayr (The Conference of the Birds), c. 1177. Wikipedia, 'The Conference of the Birds'.
   - How sure: attested. Some summaries treat Poverty and Annihilation as one valley, others as two names for the seventh.

5. The seven stages of the self (nafs): commanding (ammara), blaming (lawwama), inspired (mulhima), at peace (mutma'inna), pleased (radiya), pleasing (mardiyya), and perfected (kamila).

   - To whom: Sufi (later orders, e.g. Khalwati-Jerrahi, MTO).
   - How: Counted: the source gives the number of a thing.
   - Source: Three names are Quranic: ammara (12:53), lawwama (75:2), mutma'inna (89:27); radiya and mardiyya are in 89:28. (Verse numbers given from memory: the Quran sites could not be opened here.) The sevenfold list is taught in several orders (Jerrahi Order text 'Seven Levels of Being'; MTO, 'Stages of the Nafs').
   - How sure: contested. The orders differ on the last stage: the MTO list ends with the pure self (nafs qudsi), the Jerrahi list with the purified self (nafs safiyya); others end with kamila. I found no single classical source for the exact sequence.

6. Seven Abrar, one rank of the hierarchy of saints.

   - To whom: Sufi (al-Hujwiri).
   - How: Counted: the source gives the number of a thing.
   - Source: al-Hujwiri, Kashf al-Mahjub, tr. R. A. Nicholson (1911), p. 214 (read in the Project Gutenberg text, ebook 64786).
   - How sure: attested. Al-Hujwiri's full list: four thousand hidden saints; and, of those 'who have power to loose and to bind', three hundred Akhyar, forty Abdal, seven Abrar, four Awtad, three Nuqaba and one Qutb or Ghawth. This is al-Hujwiri's scheme; I did not compare it with the lists of other authors.

### 10: Ashura, the tenth of Muharram

1. Ashura, 10 Muharram 61 AH (10 October 680): the day Husayn ibn Ali was killed at Karbala, mourned by the Shia every year.

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: Wikipedia, 'Battle of Karbala' (infobox and lead).
   - How sure: attested.

2. The fast of Ashura on 10 Muharram: the Prophet fasted it and told Muslims to fast it, after learning the Jews of Medina fasted it for the day God saved Moses and the Children of Israel.

   - To whom: shared Islamic.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: Sahih al-Bukhari 2004 (narrated by Ibn Abbas); Sahih Muslim 1130.
   - How sure: attested.

### 11: Eleven: Gyarvi Sharif; the Naqshbandi principles

1. Gyarvi (Gyarhvin) Sharif, 'the noble eleventh': the death anniversary (urs) of Abd al-Qadir al-Jilani on 11 Rabi al-Thani, and in many South Asian Sufi lodges a commemoration on the 11th of every Islamic month, with Quran recitation and the feeding of guests.

   - To whom: Sufi (Qadiri, South Asia).
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: Wikipedia, 'Gyarvi Sharif' (read through an IPFS mirror); Rana Safvi, article on Gyarvin Sharif and the urs of Abd al-Qadir Jilani (ranasafvi.com); questions on islamqa.org (Askimam, Jamia Binoria) about the monthly observance.
   - How sure: attested. The practice is attested; some Hanafi scholars call the monthly observance an innovation.

2. The eleven principles (kalimat-i qudsiya, 'sacred words') of the Naqshbandi order: eight ascribed to Abd al-Khaliq Ghujduwani (d. 1179), and three (awareness of time, of number and of the heart) added by Baha al-Din Naqshband (1318-1389).

   - To whom: Sufi (Naqshbandi).
   - How: built from other numbers, as the source builds it.
   - Source: Wikipedia, 'Eleven Naqshbandi principles'. M. Hosseini, article on the formation of the eleven principles from the early texts to Rashahat 'Ayn al-Hayat, Gawhar-i Guya, vol. 15 (2021); I read only a search summary of its abstract (magiran.com was blocked here).
   - How sure: attested. Built in the sources as 8 + 3. The search summary of Hosseini's abstract says most texts follow Fakhr al-Din Ali Safi's Rashahat 'Ayn al-Hayat in this split, and that Maslak al-Arifin is the earliest source for the terms. I could not read the article to see how far it questions the traditional authorship.

### 12: Twelve: the Imams, the months, the tribes, the Ismaili islands, the Bektashi twelve, the Mawlid

1. The twelve Imams of the Twelver Shia, from Ali ibn Abi Talib to Muhammad al-Mahdi, the twelfth, who is in occultation.

   - To whom: Twelver Shia.
   - How: Counted: the source gives the number of a thing.
   - Source: Encyclopaedia Iranica, 'Chahardah Ma'sum' (Fourteen Infallibles); Wikipedia, 'Twelver Shi'ism'.
   - How sure: attested.

2. The hadith of the twelve successors: the Prophet said the religion would remain strong until twelve caliphs (in one version 'twelve men') had ruled, 'all of them from Quraysh'.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Sahih Muslim 1821a-e (Book of Government, narrated by Jabir ibn Samura).
   - How sure: contested. The hadith itself is accepted by Sunnis and Shia. Who the twelve are is disputed: Twelvers read them as the twelve Imams; Sunni commentators name various caliphs.

3. The twelve months: 'the number of months with God is twelve months in the register of God', four of them sacred.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Quran 9:36.
   - How sure: attested.

4. Twelve springs gushed from the rock Moses struck, one drinking-place for each of the twelve tribes; and God raised twelve leaders (naqib) from the Children of Israel.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Quran 2:60 (twelve springs) and Quran 5:12 (twelve leaders).
   - How sure: attested.

5. The twelve 'islands' (jaza'ir) of the Fatimid Ismaili mission: the world outside Fatimid rule was divided into twelve regions, each led by a chief missionary called a hujja.

   - To whom: Ismaili (Fatimid).
   - How: Counted: the source gives the number of a thing.
   - Source: F. Daftary, Encyclopaedia Iranica, 'Da'i'; Ismaili Heritage, 'Da'i, Da'wa' (twelve hujjas under Imam Muhammad ibn Isma'il).
   - How sure: attested.

6. The twelve Imams venerated in the Bektashi Sufi order: in the ayn-e jam ceremony twelve of the participants stand for the twelve Imams; Balim Sultan (d. 1519) is credited with the first use of twelve candles and with the palihenk, a stone with twelve flutings worn around the neck.

   - To whom: Sufi (Bektashi).
   - How: Counted: the source gives the number of a thing.
   - Source: Encyclopaedia Iranica, 'Bektashiya' (read in search summaries; iranicaonline.org was blocked here); Wikipedia, 'Bektashi Order' (by the 16th century the order had adopted veneration of Ali and the Twelve Imams).
   - How sure: attested.

7. 12 Rabi al-Awwal: the Prophet's birthday (Mawlid) as most Sunnis keep it; Mawlid celebrations are often organised by Sufi orders.

   - To whom: Sufi (and Sunni practice generally).
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: Wikipedia, 'Mawlid'; WikiShia and Wikipedia, 'Islamic Unity week' (search summaries).
   - How sure: contested. Most Sunnis give the 12th; many Twelvers give the 17th (see 17). Wikipedia says al-Kulayni and Ibn Babawayh also gave the 12th. In Iran, 12-17 Rabi al-Awwal is kept as the Week of Unity, named by Khomeini in 1981 at Montazeri's suggestion (WikiShia, in search summaries; sources differ on 1980 or 1981).

### 13: Thirteen: the birth of Ali, the Meccan years, the white days, the i'tikaf of Rajab, the first Fatimiyya

1. 13 Rajab: the birth of Ali ibn Abi Talib, held by the Shia to have taken place inside the Kaaba, about thirty years after the Year of the Elephant. Celebrated each year by Twelvers and Ismailis.

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: Shaykh al-Tusi, Tahdhib al-Ahkam (as quoted on hadith.net); Wikipedia, 'Ali' ('possibly 13 Rajab'); Wikipedia, '13 Rajab'; the.ismaili (13 Rajab).
   - How sure: attested. Wikipedia gives the date as 'possibly 13 Rajab'. The birth inside the Kaaba is reported in al-Mufid's Kitab al-Irshad and in al-Mas'udi's Meadows of Gold (Wikipedia, 'Birthplace of Ali').

2. The thirteen years the Prophet stayed in Mecca receiving revelation before he was ordered to emigrate to Medina.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Sahih al-Bukhari 3902 and 3903 (narrated by Ibn Abbas).
   - How sure: contested. Bukhari gives thirteen years; a version in Sahih Muslim gives fifteen. Commentators generally prefer thirteen.

3. The 13th of the lunar month is the first of the three 'white days' (ayyam al-bid, the 13th, 14th and 15th, when the moon is full), recommended for fasting.

   - To whom: shared Islamic.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: Jami' al-Tirmidhi 761 (Abu Dharr), graded hasan; also Sunan al-Nasa'i.
   - How sure: attested.

4. 13 Rajab begins the three-day i'tikaf (retreat in the mosque) of the white days of Rajab, the 13th to the 15th, widely kept in Iran.

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: WikiShia, 'I'tikaf' and the WikiShia featured article on Rajab (search summaries; en.wikishia.net was blocked here); Islamquest (Italian), on the middle days of Rajab.
   - How sure: attested. WikiShia says the practice is now very widespread in Iran; Islamquest says it draws more people than i'tikaf in Ramadan.

5. 13 Jumada al-Ula: the death of Fatima by the report that she lived 75 days after the Prophet; the first of the Fatimiyya days of mourning, kept by Iraqi Shia.

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: al-Kulayni, al-Kafi, as cited by Hujjat ('Ayyam-e Fatimiyya 1430') and WikiShia (search summaries); Wikipedia, 'Fatimiyya' (first Fatimiyya 13-14 Jumada al-awwal).
   - How sure: contested. Other reports differ. Shaykh al-Tusi gives 3 Jumada al-Thani, 95 days after the Prophet; this is the second Fatimiyya, a national holiday in Iran since 2000. Other reports give 40, 72 or 45 days, or three or six months. Wikipedia notes that 'seventy' and 'ninety' were written alike in unpointed Arabic.

6. The abjad value of Ahad, 'One' (the divine name of Quran 112:1), is 13. This is a sum only: I found no source in these traditions that reads 13 as Ahad.

   - To whom: shared Islamic (the name only).
   - How: abjad sum of أحد, letter by letter: ا (alif) 1 + ح (ḥa) 8 + د (dal) 4 = 13.
   - Source: Abjad sum of the divine name al-Ahad. No source reads the number 13 as this name.
   - How sure: arithmetic. A divine-names site (Satyori, 'Al-Ahad') says 13 is the traditional dhikr count for this name; I found no second source for that.

### 14: Fourteen: the Infallibles and the letters of the openings

1. The Fourteen Infallibles (Chahardah Ma'sum): the Prophet Muhammad, his daughter Fatima, and the twelve Imams.

   - To whom: Twelver Shia.
   - How: built from other numbers, as the source builds it.
   - Source: Encyclopaedia Iranica, 'Chahardah Ma'sum'; Wikipedia, 'The Fourteen Infallibles'.
   - How sure: attested. Built in the source as 1 (the Prophet) + 1 (Fatima) + 12 (the Imams).

2. The fourteen distinct letters of the disjointed letters (muqatta'at) that open 29 surahs: alif, ha, ḥa, ṭa, ya, kaf, lam, mim, nun, sin, ayn, ṣad, qaf, ra. They are exactly half of the 28 letters, and they occur in 14 distinct combinations.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Wikipedia, 'Muqatta'at' (Inventory and Structural analysis sections).
   - How sure: attested. The 28 is the alphabet without hamza; counting hamza gives 29.

3. A Shia saying built from exactly these fourteen letters: 'صراط علي حق نمسكه', 'the path of Ali is truth; we hold fast to it'.

   - To whom: Twelver Shia.
   - How: counted. The saying صراط علي حق نمسكه uses these fourteen letters and no others: ا ح ر س ص ط ع ق ك ل م ن ه ي.
   - Source: Widely repeated in Shia writing; I could not find a named source for it.
   - How sure: common. The test checks that the phrase uses exactly the fourteen letters.

### 15: The fifteenth: the birth of the Mahdi; the full moon

1. 15 Sha'ban (255 AH, Samarra): the birth of Muhammad al-Mahdi, the twelfth Imam.

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: Wikipedia, 'Muhammad al-Mahdi'; al-islam.org.
   - How sure: attested. The day is generally given as 15 Sha'ban; the year is disputed (see 255).

2. The 15th of the lunar month is the last of the three white days recommended for fasting.

   - To whom: shared Islamic.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: Jami' al-Tirmidhi 761.
   - How sure: attested.

### 17: The 17th of Rabi al-Awwal

17 Rabi al-Awwal: the Prophet's birthday as many Twelver Shia keep it.

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: Wikipedia, 'Mawlid'; WikiShia and Wikipedia, 'Islamic Unity week' (search summaries).
   - How sure: contested. Most Sunnis keep the 12th (see 12), and Wikipedia says al-Kulayni and Ibn Babawayh also gave the 12th.

### 18: Ghadir, 18 Dhu al-Hijja

18 Dhu al-Hijja (10 AH, March 632): Ghadir Khumm, where the Prophet, returning from his last pilgrimage, declared Ali the mawla of those whose mawla he was. Shia celebrate it as Eid al-Ghadir, the designation of Ali as successor.

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: Wikipedia, 'Ghadir Khumm' and 'Eid al-Ghadir'.
   - How sure: attested. Sunnis accept that the event took place but do not read it as a designation of succession.

### 19: Nineteen: the guardians, the letters of the basmala, the One, the striking of Ali

1. 'Over it are nineteen': the guardians of Saqar (hell).

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Quran 74:30.
   - How sure: attested.

2. The basmala بسم الله الرحمن الرحيم is written with 19 letters: bism 3, Allah 4, al-Rahman 6, al-Rahim 6.

   - To whom: shared Islamic.
   - How: counted. The written letters of بسم الله الرحمن الرحيم: ب س م ا ل ل ه ا ل ر ح م ن ا ل ر ح ي م (19 letters).
   - Source: Counted from the written text (the test counts it). Also noted in Wikipedia, 'Basmala'.
   - How sure: arithmetic.

3. The abjad value of Wahid, 'the One' (a divine name), is 19. This is a sum only: I found no source in these traditions that reads 19 as Wahid.

   - To whom: shared Islamic (the name only).
   - How: abjad sum of واحد, letter by letter: و (waw) 6 + ا (alif) 1 + ح (ḥa) 8 + د (dal) 4 = 19.
   - Source: Abjad sum of the divine name al-Wahid. No source reads the number 19 as this name.
   - How sure: arithmetic. Divine-names pages give 19 as the dhikr count for this name; I found no classical source for that count.

4. Seven Imams and twelve hujjas follow each speaking prophet: 7 + 12 = 19.

   - To whom: Ismaili (Alavi Bohra, Musta'li).
   - How: built from other numbers, as the source builds it.
   - Source: Alavi Bohra community glossary (alavibohra.org), which says that after each natiq seven Imams and twelve hujjas arise, making nineteen.
   - How sure: attested. A community glossary, not a scholarly source.

5. 19 Ramadan 40 AH: Ali ibn Abi Talib was struck with a sword during the morning prayer in the Great Mosque of Kufa; he died about two days later.

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: Wikipedia, 'Assassination of Ali'; al-islam.org, appendix 'Ali and martyrdom' (search summaries), citing al-Mufid's Kitab al-Irshad.
   - How sure: contested. Wikipedia gives 19 Ramadan in its lead but elsewhere says 17, 19 or 21 Ramadan (26, 28 or 30 January 661).

6. The night of 19 Ramadan is the first of the three nights (19, 21, 23) that Shia hadith name as possible nights of Qadr, kept with night vigil (ihya).

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: WikiShia, 'Laylat al-Qadr' (search summaries; en.wikishia.net was blocked here).
   - How sure: attested. Some hadith say the decrees are written on the 19th, finalised on the 21st and confirmed on the 23rd.

### 21: The 21st of Ramadan: the death of Ali; a night of Qadr

1. 21 Ramadan 40 AH: the death of Ali ibn Abi Talib, two days after he was struck. Mourned by the Shia every year.

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: al-Mufid, Kitab al-Irshad, as cited by al-islam.org, appendix 'Ali and martyrdom' (search summaries); Wikipedia, 'Assassination of Ali' ('commemorated by Shia Muslims on 21 Ramadan', citing Momen 1985, p. 239).
   - How sure: attested. The Julian date is uncertain: Wikipedia dates the attack to 26, 28 or 30 January 661 and the death about two days later. I did not read the Irshad itself.

2. The night of 21 Ramadan is the second of the three nights (19, 21, 23) that Shia hadith name as possible nights of Qadr.

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: WikiShia, 'Laylat al-Qadr' (search summaries; en.wikishia.net was blocked here).
   - How sure: attested.

### 23: The 23rd of Ramadan

The night of 23 Ramadan is the third of the three nights (19, 21, 23) that Shia hadith name as possible nights of Qadr, and the one they hold most likely. It is also called Laylat al-Juhani, after a hadith from al-Baqir.

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: WikiShia, 'Laylat al-Qadr' (search summaries; en.wikishia.net was blocked here).
   - How sure: attested. Sunnis more often favour the 27th night.

### 28: Twenty-eight: the letters and the lunar mansions

1. The 28 letters of the Arabic alphabet, which Ibn Arabi treats as twenty-eight primordial divine letters articulated in the Breath of the All-Merciful (nafas al-rahman).

   - To whom: Sufi (Ibn Arabi, Akbari school).
   - How: Counted: the source gives the number of a thing.
   - Source: Ibn Arabi, al-Futuhat al-Makkiyya, chapter 198; summarised by the Ibn Arabi Society, 'Themes in Ibn Arabi's Writing'.
   - How sure: attested. Counting hamza as a letter gives 29.

2. The 28 lunar mansions (manazil al-qamar), which Ibn Arabi sets in correspondence with the 28 letters and with divine names.

   - To whom: Sufi (Ibn Arabi, Akbari school).
   - How: Counted: the source gives the number of a thing.
   - Source: T. Burckhardt, Mystical Astrology According to Ibn Arabi ('Astronomical Cycles According to Ibn Arabi', Matheson Trust). The Quran speaks of the moon's mansions (36:39) without giving a number.
   - How sure: attested.

### 29: The surahs that open with letters

29 of the 114 surahs open with disjointed letters (muqatta'at).

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Wikipedia, 'Muqatta'at'.
   - How sure: attested.

### 30: The thirty birds

Of the many birds that set out, thirty reach the Simorgh and find that they are the Simorgh: in Persian si morgh means 'thirty birds'.

   - To whom: Sufi (Farid al-Din Attar).
   - How: Counted: the source gives the number of a thing.
   - Source: Attar, Mantiq al-Tayr. Wikipedia, 'The Conference of the Birds'.
   - How sure: attested.

### 33: Thirty-three: the tasbih of Fatima

In the tasbih of Fatima, 'subhan Allah' and 'al-hamdu lillah' are each said 33 times.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Sahih al-Bukhari 5361, 5362, 3705, 6318; al-Kulayni, al-Kafi, vol. 3 (as cited in Wikipedia, 'Tasbih of Fatimah').
   - How sure: attested. The Prophet taught it to Ali and Fatima in place of a servant. Shia practice keeps the order takbir 34, hamd 33, tasbih 33; the Bukhari wording lists tasbih 33, hamd 33, takbir 34.

### 34: Thirty-four: the takbir of the tasbih of Fatima

In the tasbih of Fatima, 'Allahu akbar' is said 34 times.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Sahih al-Bukhari 5361, 3705, 6318; al-Kafi (as cited in Wikipedia, 'Tasbih of Fatimah').
   - How sure: contested. Most reports give 34; some hadith give 33 (Wikipedia: '33 or 34, depending on the hadith').

### 40: Forty: the retreat, the Abdal, the forty nights, the Arba'in

1. The forty-day retreat (Persian chilla, from chehel 'forty'; Arabic arba'in, khalwa), done in a cell (chilla-khana), known mostly in Indian and Persian Sufism.

   - To whom: Sufi (South Asian and Persian orders).
   - How: Counted: the source gives the number of a thing.
   - Source: Wikipedia, 'Chilla (retreat)'; Wikipedia, 'Khalwa (Sufism)'.
   - How sure: attested.

2. A saying used for the retreat: 'whoever devotes himself sincerely to God for forty days, springs of wisdom flow from his heart onto his tongue'.

   - To whom: Sufi.
   - How: Counted: the source gives the number of a thing.
   - Source: Cited in Sufi works; SeekersGuidance, 'What is the ruling on forty-day spiritual seclusion (khalwa)', citing al-Sakhawi and al-Munawi.
   - How sure: contested. Hadith scholars (al-Sakhawi) grade it weak; Sufis use it, and al-Munawi explains forty as the time needed to change a habit.

3. Forty Abdal, one rank of the hierarchy of saints.

   - To whom: Sufi (al-Hujwiri).
   - How: Counted: the source gives the number of a thing.
   - Source: al-Hujwiri, Kashf al-Mahjub, tr. R. A. Nicholson (1911), p. 214 (read in the Project Gutenberg text, ebook 64786).
   - How sure: attested. Al-Hujwiri's full list: four thousand hidden saints; and, of those 'who have power to loose and to bind', three hundred Akhyar, forty Abdal, seven Abrar, four Awtad, three Nuqaba and one Qutb or Ghawth. This is al-Hujwiri's scheme; I did not compare it with the lists of other authors.

4. Moses' forty nights: thirty nights completed with ten more.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Quran 7:142 (thirty plus ten); Quran 2:51 (forty).
   - How sure: attested.

5. The Prophet received his mission at forty.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Sahih al-Bukhari 3902.
   - How sure: attested.

6. Arba'in, 20 Safar: the fortieth day after Ashura, which closes the mourning for Husayn; millions walk to Karbala.

   - To whom: Twelver Shia.
   - How: Counted: the source gives the number of a thing.
   - Source: Wikipedia, 'Arba'in pilgrimage'.
   - How sure: attested.

### 53: Ahmad

Ahmad, the Prophet's name in Quran 61:6: alif (as hamza seat) 1 + ḥa 8 + mim 40 + dal 4 = 53.

   - To whom: shared Islamic.
   - How: abjad sum of أحمد, letter by letter: ا (alif) 1 + ح (ḥa) 8 + م (mim) 40 + د (dal) 4 = 53.
   - Source: Abjad sum of the name Ahmad. The name is in Quran 61:6 (seen in search results from quran.com).
   - How sure: arithmetic.

### 61: The year of Karbala

61 AH (680): the year of the battle of Karbala and the death of Husayn.

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: Wikipedia, 'Battle of Karbala'.
   - How sure: attested.

### 66: Allah

Allah: alif 1 + lam 30 + lam 30 + ha 5 = 66.

   - To whom: shared Islamic.
   - How: abjad sum of الله, letter by letter: ا (alif) 1 + ل (lam) 30 + ل (lam) 30 + ه (ha) 5 = 66.
   - Source: Abjad sum of the name Allah.
   - How sure: arithmetic.

### 72: The seventy-two of Karbala

The seventy-two companions of Husayn at Karbala: in the best-known report, 32 horsemen and 40 foot soldiers.

   - To whom: Twelver Shia.
   - How: Counted: the source gives the number of a thing.
   - Source: Abu Mikhnaf, from al-Dahhak ibn Abd Allah al-Mashriqi, in al-Tabari, Tarikh, vol. 5 (as reported by WikiShia, 'Statistics of the event of Ashura', in search summaries); Wikipedia, 'Battle of Karbala'.
   - How sure: contested. 72 is the most repeated figure. Others differ: some reports give 45 horsemen and 100 foot, al-Mas'udi gives 500 horsemen and 100 foot, and modern historians give 72 to 145.

### 73: The seventy-three sects

The hadith that the Jews split into 71 sects, the Christians into 72, and this community will split into 73, all in the Fire but one.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Sunan Abi Dawud 4596-4597; Jami' al-Tirmidhi 2640 (Tirmidhi: hasan sahih).
   - How sure: contested. Some scholars grade it sound or even mass-transmitted; Ibn Hazm did not accept it.

### 92: Muhammad

Muhammad: mim 40 + ḥa 8 + mim 40 + dal 4 = 92.

   - To whom: shared Islamic.
   - How: abjad sum of محمد, letter by letter: م (mim) 40 + ح (ḥa) 8 + م (mim) 40 + د (dal) 4 = 92.
   - Source: Abjad sum of the name Muhammad.
   - How sure: arithmetic.

### 99: The ninety-nine names

God has ninety-nine names, 'one hundred less one'; whoever enumerates (or memorises) them enters Paradise.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Sahih al-Bukhari 7392, 6410 and 2736; Sahih Muslim (narrated by Abu Huraira).
   - How sure: attested. Scholars note that the hadith does not limit God's names to 99, and that no single sound hadith fixes the list.

### 100: One hundred: the stations; the full tasbih

1. The hundred stations of the path in Abdullah Ansari of Herat (d. 1089): Manazil al-Sa'irin (Arabic) sets out one hundred stations in ten groups of ten; his Persian Sad Maydan ('Hundred Fields') is a separate work on one hundred fields.

   - To whom: Sufi (Ansari of Herat).
   - How: built from other numbers, as the source builds it.
   - Source: Abdullah Ansari, Manazil al-Sa'irin (English: Stations of the Wayfarers, tr. H. Rifa'i, 2011) and Sad Maydan (English: Stations of the Sufi Path, tr. N. Angha, 2010); a study at Marmara University shows the two are separate works.
   - How sure: attested. The ten-by-ten layout rests on a publisher's description; I did not see the text.

2. The tasbih of Fatima makes one hundred: 34 + 33 + 33.

   - To whom: shared Islamic.
   - How: built from other numbers, as the source builds it.
   - Source: Sahih al-Bukhari 6318 and 5361; al-Kafi.
   - How sure: attested.

3. 'One hundred less one': the hadith of the divine names states 99 as a hundred less one.

   - To whom: shared Islamic.
   - How: built from other numbers, as the source builds it.
   - Source: Sahih al-Bukhari 7392.
   - How sure: attested.

### 110: Ali

Ali: ayn 70 + lam 30 + ya 10 = 110.

   - To whom: shared Islamic.
   - How: abjad sum of علي, letter by letter: ع (ayn) 70 + ل (lam) 30 + ي (ya) 10 = 110.
   - Source: Abjad sum of the name Ali.
   - How sure: arithmetic.

### 114: The surahs

The Quran has 114 surahs.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: The Quran; Wikipedia, 'Muqatta'at' ('29 out of the 114 chapters').
   - How sure: attested.

### 118: Hasan

Hasan: ḥa 8 + sin 60 + nun 50 = 118.

   - To whom: shared Islamic.
   - How: abjad sum of حسن, letter by letter: ح (ḥa) 8 + س (sin) 60 + ن (nun) 50 = 118.
   - Source: Abjad sum of the name Hasan.
   - How sure: arithmetic.

### 128: Husayn

Husayn: ḥa 8 + sin 60 + ya 10 + nun 50 = 128.

   - To whom: shared Islamic.
   - How: abjad sum of حسين, letter by letter: ح (ḥa) 8 + س (sin) 60 + ي (ya) 10 + ن (nun) 50 = 128.
   - Source: Abjad sum of the name Husayn.
   - How sure: arithmetic.

### 129: Latif

1. Latif, 'the Subtle, the Kind', a divine name: lam 30 + ṭa 9 + ya 10 + fa 80 = 129.

   - To whom: shared Islamic.
   - How: abjad sum of لطيف, letter by letter: ل (lam) 30 + ط (ṭa) 9 + ي (ya) 10 + ف (fa) 80 = 129.
   - Source: Abjad sum of the divine name al-Latif.
   - How sure: arithmetic.

2. Reciting 'Ya Latif' 129 times, the abjad value of the name, as a practice to ease distress.

   - To whom: Sufi.
   - How: the abjad sum of لطيف, worked out letter by letter in meaning 1 above.
   - Source: A Qadiri blog (tariqahqadiridastagir.blogspot.com); questions put to the Saudi Permanent Committee and to islamweb.net (fatwa 119687) about the practice.
   - How sure: contested. The practice is attested in Sufi circles; the Permanent Committee and islamweb say a fixed count not found in the hadith has no basis. I found no classical text for the count.

### 135: Fatima

Fatima: fa 80 + alif 1 + ṭa 9 + mim 40 + ta marbuta (as ha) 5 = 135.

   - To whom: shared Islamic.
   - How: abjad sum of فاطمة, letter by letter: ف (fa) 80 + ا (alif) 1 + ط (ṭa) 9 + م (mim) 40 + ه (ha) 5 = 135.
   - Source: Abjad sum of the name Fatima.
   - How sure: arithmetic. With ta marbuta counted as ta (400) the sum would be 530; this register counts it 5.

### 255: The year of the Mahdi's birth

255 AH (about 869): the year of the birth of Muhammad al-Mahdi, the twelfth Imam, in Samarra.

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: Wikipedia, 'Muhammad al-Mahdi'; WikiShia (in search summaries).
   - How sure: contested. Many Shia and some Sunni reports give 255; others give 256.

### 260: The beginning of the Minor Occultation

260 AH (874): the death of the eleventh Imam, Hasan al-Askari; the imamate of the twelfth Imam and the Minor Occultation begin, during which he is reached through four deputies.

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: Wikipedia, 'Occultation (Islam)'; Wikipedia, 'Muhammad al-Mahdi'.
   - How sure: attested.

### 300: Three hundred: the Akhyar

Three hundred Akhyar, one rank of the hierarchy of saints.

   - To whom: Sufi (al-Hujwiri).
   - How: Counted: the source gives the number of a thing.
   - Source: al-Hujwiri, Kashf al-Mahjub, tr. R. A. Nicholson (1911), p. 214 (read in the Project Gutenberg text, ebook 64786).
   - How sure: attested. Al-Hujwiri's full list: four thousand hidden saints; and, of those 'who have power to loose and to bind', three hundred Akhyar, forty Abdal, seven Abrar, four Awtad, three Nuqaba and one Qutb or Ghawth. This is al-Hujwiri's scheme; I did not compare it with the lists of other authors.

### 313: Three hundred and thirteen: Badr, Talut, the companions of the Mahdi, the messengers

1. The number of the Muslims at the battle of Badr (2 AH).

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Sahih al-Bukhari 3957 (narrated by al-Bara' ibn Azib): the people of Badr were as many as Talut's companions, 'a little over three hundred and ten' (bid'a ashar wa thalathu-mi'a).
   - How sure: contested. The hadith says 'three hundred and ten-odd'. Other figures: Wikipedia, 'Battle of Badr', gives 313-317 and calls 313 'the generally accepted number' (citing Mubarakpuri, The Sealed Nectar); WikiShia (search summaries) says scholars give 313 to 319, and attributes 319 to al-Dhahabi.

2. The number of the companions of Talut (Saul) who crossed the river with him, all believers.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Sahih al-Bukhari 3957, referring to Quran 2:249 (the Quran gives no number).
   - How sure: contested. Same hadith, same 'three hundred and ten-odd'.

3. The 313 companions of the Mahdi, the commanders of his army, as many as the people of Badr; each will see himself among three hundred.

   - To whom: Twelver Shia.
   - How: Counted: the source gives the number of a thing.
   - Source: Al-Shaykh al-Saduq, Kamal al-Din wa Tamam al-Ni'ma, vol. 2, pp. 654 and 672 (as cited by WikiShia, 'Companions of Imam al-Mahdi'); a report in al-Hakim, al-Mustadrak, also gives 'the number of the people of Badr' (al-islam.org).
   - How sure: attested. I saw the WikiShia citation only in search summaries; the page itself was blocked here. Other reports give larger totals (for example 10,000), read as the wider army under the 313.

4. The number of messengers (rusul) among the prophets, 'a great multitude'.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Hadith of Abu Dharr, Sahih Ibn Hibban 361 and Musnad Ahmad.
   - How sure: contested. Versions give 313, 315 (Abu Umama) or 313 to 319; Ibn Kathir, Ibn al-Jawzi and others grade the Abu Dharr chain very weak or fabricated.

### 329: The beginning of the Major Occultation

329 AH (940-941): the fourth deputy dies without naming a successor and the Major Occultation of the twelfth Imam begins.

   - To whom: Twelver Shia.
   - How: A date: a day of a month or a year of the Islamic (AH) calendar.
   - Source: Wikipedia, 'Occultation (Islam)'.
   - How sure: attested.

### 786: Seven hundred and eighty-six: the basmala

1. The abjad value of the basmala, 'In the name of God, the Merciful, the Compassionate', counted from its 19 written letters: bism 102 + Allah 66 + al-Rahman 329 + al-Rahim 289 = 786.

   - To whom: shared Islamic.
   - How: abjad sum of بسم الله الرحمن الرحيم, letter by letter: ب (ba) 2 + س (sin) 60 + م (mim) 40 + ا (alif) 1 + ل (lam) 30 + ل (lam) 30 + ه (ha) 5 + ا (alif) 1 + ل (lam) 30 + ر (ra) 200 + ح (ḥa) 8 + م (mim) 40 + ن (nun) 50 + ا (alif) 1 + ل (lam) 30 + ر (ra) 200 + ح (ḥa) 8 + ي (ya) 10 + م (mim) 40 = 786.
   - Source: Abjad sum; also stated in Wikipedia, 'Basmala', citing Shah and Haleem (eds.), The Oxford Handbook of Qur'anic Studies (2020), pp. 581, 587-88.
   - How sure: arithmetic.

2. 786 written in place of the basmala at the head of letters, invitations and documents, so that the name of God is not written on paper that may be thrown away. Mostly in India and Pakistan.

   - To whom: shared Islamic.
   - How: the abjad sum of بسم الله الرحمن الرحيم, worked out letter by letter in meaning 1 above.
   - Source: Council of Ulama (islamqa.org, Hanafi), 'Significance of 786'; Darul Ifta Zambia (islamqa.org), 'Does 786 represent Bismillah?'.
   - How sure: contested. A South Asian practice. The Council of Ulama says the practice is not from the Quran or Hadith, arose much later, and is permissible on letterheads where the name may be disrespected; Darul Ifta Zambia says 786 does not represent the basmala and carries no reward.

3. Reciting the basmala 786 times in sequence, the number of its value.

   - To whom: Sufi (letter science, attributed to al-Buni).
   - How: the abjad sum of بسم الله الرحمن الرحيم, worked out letter by letter in meaning 1 above.
   - Source: Wikipedia, 'Basmala', states it without a citation; no work of al-Buni was named or seen.
   - How sure: common. The Wikipedia sentence 'A recommendation of reciting the basmala 786 times in sequence is recorded in Al-Buni' has no footnote.

4. A contemporary Syrian 'spiritual healer' recommends reciting the basmala 786 times over a cup of water.

   - To whom: shared Islamic (folk healing practice, Syria).
   - How: the abjad sum of بسم الله الرحمن الرحيم, worked out letter by letter in meaning 1 above.
   - Source: K. Sündermann, Spirituelle Heiler im modernen Syrien (Hans Schiler, 2006), p. 371, as cited in Wikipedia, 'Basmala'.
   - How sure: attested. Seen only through Wikipedia's summary of the book.

5. Businesses in Myanmar have displayed 786 to show that they are owned by Muslims.

   - To whom: shared Islamic (Myanmar).
   - How: the abjad sum of بسم الله الرحمن الرحيم, worked out letter by letter in meaning 1 above.
   - Source: A. Bookbinder, '969: The Strange Numerological Basis for Burma's Religious Violence', The Atlantic, 9 April 2013, as cited in Wikipedia, 'Basmala'.
   - How sure: attested. Seen only through Wikipedia's summary of the article.

### 4,000: Four thousand: the hidden saints

Four thousand saints who are concealed: they do not know one another and are hidden from themselves and from mankind.

   - To whom: Sufi (al-Hujwiri).
   - How: Counted: the source gives the number of a thing.
   - Source: al-Hujwiri, Kashf al-Mahjub, tr. R. A. Nicholson (1911), p. 214 (read in the Project Gutenberg text, ebook 64786).
   - How sure: attested. Al-Hujwiri's full list: four thousand hidden saints; and, of those 'who have power to loose and to bind', three hundred Akhyar, forty Abdal, seven Abrar, four Awtad, three Nuqaba and one Qutb or Ghawth. This is al-Hujwiri's scheme; I did not compare it with the lists of other authors.

### 124,000: The prophets

The number of the prophets: one hundred and twenty-four thousand.

   - To whom: shared Islamic.
   - How: Counted: the source gives the number of a thing.
   - Source: Hadith of Abu Dharr, Sahih Ibn Hibban 361 and Musnad Ahmad; a version from Abu Umama.
   - How sure: contested. Widely repeated, but hadith critics grade the Abu Dharr chain weak; several scholars say no sound hadith fixes the number.

## Arithmetic facts

Plain arithmetic, worked out by script. These facts may help when a count, seed or period has to be
chosen. They are not meanings.

| Number | Prime | Prime factors | Digit sum | Notable |
|---:|:---:|---|---:|---|
| 3 | yes | 3 | 3 | prime; one less than a power of two: 2^2 - 1; triangular: 1 + 2 + ... + 2; Fibonacci number |
| 4 | no | 2 x 2 | 4 | square: 2 x 2; power of two: 2^2; 3 divisors |
| 5 | yes | 5 | 5 | prime; Fibonacci number |
| 6 | no | 2 x 3 | 6 | perfect number (equal to the sum of its proper divisors); triangular: 1 + 2 + ... + 3; 4 divisors |
| 7 | yes | 7 | 7 | prime; one less than a power of two: 2^3 - 1 |
| 10 | no | 2 x 5 | 1 | triangular: 1 + 2 + ... + 4; 4 divisors |
| 11 | yes | 11 | 2 | prime; reads the same both ways |
| 12 | no | 2 x 2 x 3 | 3 | 6 divisors; product of register numbers: 3 x 4 |
| 13 | yes | 13 | 4 | prime; Fibonacci number |
| 14 | no | 2 x 7 | 5 | 4 divisors |
| 15 | no | 3 x 5 | 6 | one less than a power of two: 2^4 - 1; triangular: 1 + 2 + ... + 5; 4 divisors; product of register numbers: 3 x 5 |
| 17 | yes | 17 | 8 | prime |
| 18 | no | 2 x 3 x 3 | 9 | 6 divisors; product of register numbers: 3 x 6 |
| 19 | yes | 19 | 10 | prime |
| 21 | no | 3 x 7 | 3 | triangular: 1 + 2 + ... + 6; Fibonacci number; 4 divisors; product of register numbers: 3 x 7 |
| 23 | yes | 23 | 5 | prime |
| 28 | no | 2 x 2 x 7 | 10 | perfect number (equal to the sum of its proper divisors); triangular: 1 + 2 + ... + 7; 6 divisors; product of register numbers: 4 x 7 |
| 29 | yes | 29 | 11 | prime |
| 30 | no | 2 x 3 x 5 | 3 | 8 divisors; product of register numbers: 3 x 10, 5 x 6 |
| 33 | no | 3 x 11 | 6 | reads the same both ways; 4 divisors; product of register numbers: 3 x 11 |
| 34 | no | 2 x 17 | 7 | Fibonacci number; 4 divisors |
| 40 | no | 2 x 2 x 2 x 5 | 4 | 8 divisors; product of register numbers: 4 x 10 |
| 53 | yes | 53 | 8 | prime |
| 61 | yes | 61 | 7 | prime |
| 66 | no | 2 x 3 x 11 | 12 | triangular: 1 + 2 + ... + 11; reads the same both ways; 8 divisors; product of register numbers: 6 x 11 |
| 72 | no | 2 x 2 x 2 x 3 x 3 | 9 | 12 divisors; product of register numbers: 4 x 18, 6 x 12 |
| 73 | yes | 73 | 10 | prime |
| 92 | no | 2 x 2 x 23 | 11 | 6 divisors; product of register numbers: 4 x 23 |
| 99 | no | 3 x 3 x 11 | 18 | reads the same both ways; 6 divisors; product of register numbers: 3 x 33 |
| 100 | no | 2 x 2 x 5 x 5 | 1 | square: 10 x 10; 9 divisors; product of register numbers: 10 x 10 |
| 110 | no | 2 x 5 x 11 | 2 | 8 divisors; product of register numbers: 10 x 11 |
| 114 | no | 2 x 3 x 19 | 6 | 8 divisors; product of register numbers: 6 x 19 |
| 118 | no | 2 x 59 | 10 | 4 divisors |
| 128 | no | 2 x 2 x 2 x 2 x 2 x 2 x 2 | 11 | power of two: 2^7; 8 divisors |
| 129 | no | 3 x 43 | 12 | 4 divisors |
| 135 | no | 3 x 3 x 3 x 5 | 9 | 8 divisors |
| 255 | no | 3 x 5 x 17 | 12 | one less than a power of two: 2^8 - 1; 8 divisors; product of register numbers: 15 x 17 |
| 260 | no | 2 x 2 x 5 x 13 | 8 | 12 divisors |
| 300 | no | 2 x 2 x 3 x 5 x 5 | 3 | triangular: 1 + 2 + ... + 24; 18 divisors; product of register numbers: 3 x 100, 10 x 30 |
| 313 | yes | 313 | 7 | prime; reads the same both ways |
| 329 | no | 7 x 47 | 14 | 4 divisors |
| 786 | no | 2 x 3 x 131 | 21 | 8 divisors |
| 4,000 | no | 2 x 2 x 2 x 2 x 2 x 5 x 5 x 5 | 4 | 24 divisors; product of register numbers: 40 x 100 |
| 124,000 | no | 2 x 2 x 2 x 2 x 2 x 5 x 5 x 5 x 31 | 7 | 48 divisors |

## How the abjad sums were checked

Every sum was computed by `modules/symbols/abjad.py`, not by hand. The register stores, for each abjad
meaning, the Arabic text and its letters with their values. The test then checks three things for
each one: that each listed letter has its value in the table, that the listed letters add up to the
number, and that the Arabic text, read by the module, gives the same letters and the same total.
It also checks the letter table itself, the counting rules below, the 19 letters of the basmala, the
fourteen letters of the saying under 14, and the prime factors and digit sums in the arithmetic table.

### The letter table

The common eastern (mashriqi) values, in abjad order:

| Letter | ا | ب | ج | د | ه | و | ز | ح | ط | ي | ك | ل | م | ن |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Value | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 20 | 30 | 40 | 50 |

| Letter | س | ع | ف | ص | ق | ر | ش | ت | ث | خ | ذ | ض | ظ | غ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Value | 60 | 70 | 80 | 90 | 100 | 200 | 300 | 400 | 500 | 600 | 700 | 800 | 900 | 1000 |

In the western (maghribi) order six letters take other values:

| Letter | Eastern | Western |
|---|---:|---:|
| ص (ṣad) | 90 | 60 |
| ض (ḍad) | 800 | 90 |
| س (sin) | 60 | 300 |
| ظ (ẓa) | 900 | 800 |
| غ (ghayn) | 1000 | 900 |
| ش (shin) | 300 | 1000 |

Every entry in this register uses the eastern values. Source for both tables: Wikipedia, 'Abjad
numerals' (the article tags one statement of the maghribi
sequence 'unreliable source?').

### The counting rules

Every abjad entry in this register uses the same rules, called `written` in the code:

- Only written letters count. Vowel signs, sukun, tanwin and tatweel are ignored.
- Hamza on a seat counts as its seat: أ إ آ ٱ count 1 (alif), ؤ counts 6 (waw), ئ counts 10 (ya).
  آ counts once, 1. A hamza standing alone (ء) counts 1. The option `hamza=0` drops it.
- Ta marbuta (ة) counts 5, as the ha it is written as. The option `ta_marbuta=400` counts it as ta.
  Only one entry has a ta marbuta: Fatima, 135 (it would be 530 with ta).
- Alif maqsura (ى) counts 10, as the ya it is written as.
- The dagger alif (the small alif above a letter, as in ٱلرَّحْمَٰن) is a vowel sign, so it is not counted.
  The option `dagger_alif=True` counts it 1. This is why al-Rahman is 329 and the basmala is 786.
- A letter under shadda is counted once, because it is written once. The option `shadda=2` counts it twice.
- The definite article is counted as written, alif 1 + lam 30, also before the sun letters.
- Letters outside the 28 (for example Persian پ چ ژ گ) stop the calculation with an error.

### The test run

From `modules/`: `python3 -m unittest symbols.tests.test_abjad -v`. Output of the plain run when this page
was written:

```
....................
----------------------------------------------------------------------
Ran 20 tests in 0.003s

OK
```

## What could not be checked

- These web hosts were blocked, so these were not opened: WikiShia (en.wikishia.net), the archive.org
  download server that holds Nicholson's edition of al-Sarraj's Kitab al-Luma', the Quran text service
  api.alquran.cloud, Encyclopaedia Iranica (iranicaonline.org), Thaqalayn (thaqalayn.net), sunnah.com,
  hadithweb.com, en.tohed.com and magiran.com. Where an entry cites one of them, I read it only through
  search summaries, and the entry says so. The seven stations of al-Sarraj rest on secondary summaries.
- Quran verses were checked through search results from quran.com, except the verse numbers for the
  stages of the nafs (12:53, 75:2, 89:27-28), for al-Ahad (112:1) and for the moon's mansions (36:39),
  which are given from memory.
- Printed books (al-Kafi, Kamal al-Din, al-Tabari, al-Futuhat, Manazil al-Sa'irin) were not read here.
  Their page numbers come from the encyclopedia or website named in each entry.
- The Shia saying under 14 and the al-Buni recitation under 786 are marked *common*: I could not tie
  them to a cited source.
- I found no source that reads 13 as the Prophet plus the twelve Imams, so that reading is not in the
  register.
- Sahih Muslim 1763 is said to give 319 men at Badr. I could not open the hadith to check, so 313
  names only the figures I could see.
- Hosseini's 2021 article on the Naqshbandi principles (under 11) was seen only as a search summary of
  its abstract.
- I found no source for South Asian use of 92 (Muhammad) or 110 (Ali) in the way 786 is used, so
  those entries give only the abjad sum.

## Where the register could be applied

Written 2026-12-13 for register version 2. Nothing in the code has been changed. This section only says where a register number could stand and what it would mean there. The same list is in `modules/symbols/number_candidates.json`.

The list covers the free numbers in the code: counts, sizes, limits, periods, seeds, steps, list lengths, grid sizes, star and particle counts, timeouts, page sizes, retry counts, palette sizes and default sample sizes. A number is not free when a published questionnaire, its scoring key or norms, astronomy, the calendar, a file format or a protocol fixes it. Those are listed under "Left out" below.

### What I looked at

- Searched: `modules/` (not `modules/polar`), `server/`, `ui/prototype/js`, `tools/` (not `tools/explorer`) and `.github/`. `modules/polar` and `tools/explorer` are still being built and already use 313 people and seed 786 for their generated population (`modules/polar/cli.py:9`).
- I searched for constants, command-line defaults, limits and timers, and I read the stage tables in `modules/visualizer/maps/style.json` and `clarity.json`.
- I did not read every line. Not read in full: the renderer's shaders and geometry code, the sample scene files, the test files, `modules/insights/rules`, and the instrument and exam definitions. This is a list of what I found, not a count of every number in the code.

### How to read the tables

- The tables are grouped by area. The first area, the neutral ones, holds the numbers that change nothing a person sees and nothing measured when the program is running normally. For the timeouts in that area, a different number only changes how long a failure takes to show.
- **Changes what a person sees or what is measured?** says yes or no, and what.
- **Register number and why** gives the number or numbers that could stand there, and the meaning that makes the choice apt. Three kinds of answer:
  - *fit: fair*: a reasonable reading of the register, but it is my reading. The register does not say what any of these numbers should be. I found no place where it does.
  - *Already*: the number there is already a register number. Nothing to change. Most of these match by digits only, and the row says so.
  - *no apt number*: nothing in the register fits what the number does. I did not stretch a meaning to fill the gap.

Found: 97 places with a free number, in 8 areas. 23 are neutral. 10 have a suggested number, 17 are already register numbers and 70 have no apt number.

### Left out: numbers that something else fixes

- `modules/soir/scoring.py:22` `REVERSED = (6,); BEHAVIOR_ITEMS = (1, 2, 3)`: the published SOI-R scoring key (which items are reversed, which belong to behavior).
- `modules/raadsr/key.py:7` `ITEM_COUNT = 80`: the RAADS-R questionnaire has 80 items.
- `modules/qcae/scoring.py:11` `RESPONSE_VALUES = (1, 2, 3, 4)`: the QCAE response scale.
- `modules/pas/wechsler.py:55` `NOTE_B_FLOOR = {TABLE_2: 12, TABLE_1: 11}`: the printed Wechsler tables.
- `modules/babylonian/babcal.py:10` `SYNODIC = 29.530588861`: astronomy: the mean synodic month (the line cites Meeus).
- `modules/babylonian/engine.py:20` `SID_MODE = 38`: a Swiss Ephemeris constant (SE_SIDM_BABYL_BRITTON).
- `modules/babylonian/engine.py:30` `HEL_MAX_LAT = 60`: the Swiss Ephemeris limit on heliacal calls (the line cites its manual, 7.17).
- `modules/jyotish/jyotish.py:32` `YR = 365.25`: the calendar year; 27 nakshatras and 360 degrees (also resolver/jy.py:14) are fixed by the sky and the Jyotish scheme.
- `modules/descent/asof.py:17` `VIMSHOTTARI = (("Ketu", 7), ("Venus", 20), ...`: the traditional Vimshottari dasha years; YEAR_DAYS = 365.25 at line 19 is the calendar.
- `modules/visualizer/astrofait/sphere.py:55` `PATH_DEC = 17.0`: a declination band the line calls a scholarly approximation; 12 signs and houses (line 276) and 360 degrees are fixed by the zodiac.
- `modules/profile/uprofile/views.py:20` `MAX_IDENT = 63`: PostgreSQL's identifier limit (the line says so).
- `server/examrunner/geo.py:47` `min_interval_s=1.0`: the public geocoding service's rule of one request per second (the line says so).
- `ui/prototype/js/live.js:574` `size > 60000`: the browser's 64 KB limit on a keepalive request body (the line says so).
- `.github/workflows/ci.yml:149` `geonameid == 2988507`: the GeoNames identifier of Paris, a fact about a data file.
- Fractions and weights (for example the thresholds in `modules/consistency/config.py` and the reliabilities in `clarity.json`) are not counts or sizes, so they are not in the tables. `ECLIPSE_DAYS` (six lunations, `modules/babylonian/engine.py:27`) I did not judge.

### The tables

#### Logging, storage, build and import plumbing

| Where | Name | Value now | What it controls | Changes what a person sees or what is measured? | Register number and why |
|---|---|---|---|---|---|
| `modules/mclog.py:40` | `MAX_KEYS` | 40 | How many field names one log line lists before it writes '+N more'. | no (log text only) | Already 40, a register number (40: the forty-day retreat, the forty Abdal). Nothing to change. |
| `modules/mclog.py:41` | `MAX_VALUE_CHARS` | 2000 | Longest value, in characters, that a log line keeps before cutting it. | no (log text only) | no apt number |
| `modules/mclog.py:186` | `debug message cut` | 500 | Characters of an error message kept in a log line when debug is on. | no (log text only) | no apt number |
| `modules/mclog.py:187` | `message cut` | 300 | Characters of an error message kept in a log line when debug is off. | no (log text only) | no apt number |
| `modules/mclog.py:193` | `warnings kept` | 10 | How many warnings from a result are copied into its log line. | no (log text only) | no apt number |
| `modules/intake/store.py:129` | `write batch` | 5000 | Rows gathered before one write to the intake database. | no (speed only; the same rows are stored) | no apt number |
| `modules/profile/uprofile/bundle.py:191` | `import batch` | 2000 | Rows gathered before one write when a profile bundle is imported. | no (speed only) | no apt number |
| `modules/profile/uprofile/bundle.py:64` | `hash read size` | 1,048,576 bytes (1 MiB) | How much of a file is read at a time when its checksum is computed. | no (the checksum is the same) | no apt number |
| `modules/intake/jsonstream.py:20` | `JSON read size` | 1,048,576 bytes (1 MiB) | How much of a large JSON file is read at a time. | no (speed and memory only) | no apt number |
| `modules/intake/adapters/feeds.py:27` | `feed read size` | 65,536 bytes | How much of a feed file is read at a time to sniff its type. | no (speed only) | no apt number |
| `modules/profile/uprofile/cli.py:68` | `benchmark subjects` | 1000 | Number of subjects the storage benchmark scales its measurements up to (a command for comparing layouts). A default sample size. | no for people and measurements; it only scales the printed estimate of the benchmark | 313 (fit: fair). 313: the few chosen from many (313, meanings 1 and 2), and the size of the generated population in modules/polar (modules/polar/cli.py:9, -n 313). The benchmark extrapolates to a population, so a 313-person population would match the project's own. This is my reading. |
| `.github/workflows/ci.yml:184` | `database wait tries` | 30 tries, 1 s apart | How many times the build checks that the test PostgreSQL is up before it goes on. | no (the build only) | Already 30, a register number (30: the thirty birds who arrive). The tie is only that the number is the same; the loop is a wait of up to 30 seconds. |
| `server/Dockerfile:45` | `health check timing` | 30 s, 5 s, 20 s (and 4 s at line 46) | How often the container asks the server if it is alive, and how long it waits. | no (the container's own check) | no apt number |
| `server/examrunner/geonames_import.py:50` | `download timeout` | 120 s | How long the place-database download waits for the GeoNames server. | no in normal use; a failed download would show after a different wait | no apt number |
| `modules/profile/uprofile/adapter.py:26` | `busy timeout` | 10,000 ms | How long a second writer waits for the SQLite store before it gives up. | no in normal use; only matters when two writers collide | no apt number |
| `modules/visualizer/astrofait/chart_sphere.py:154` | `Astrolog run limit` | 30 s (also line 210) | How long the chart-sphere converter waits for Astrolog before it stops. | no in normal use; a slow run would fail after a different wait | no apt number |
| `server/examrunner/oidc.py:35` | `sign-in provider timeout` | 10 s | How long the server waits for a sign-in provider to answer. | no in normal use | no apt number |
| `server/examrunner/oidc.py:22` | `clock leeway` | 60 s | How far a sign-in token's clock may differ from the server's and still count. | no in normal use | no apt number |
| `server/examrunner/oidc.py:24` | `key refetch gap` | 60 s | Shortest gap before the server fetches a provider's signing keys again. | no | no apt number |
| `server/examrunner/oidc.py:25` | `Apple secret life` | 3600 s | How long the signed secret sent to Apple lasts. | no | no apt number |
| `server/examrunner/runner.py:486` | `answers per batch` | 500 | Most answers the server accepts in one batch request. | no (the browser sends at most 100, live.js:576) | no apt number |
| `server/examrunner/app.py:31` | `request body limit` | 262,144 bytes | Largest request body the server reads. | no (the browser keeps its requests under 60,000 bytes, live.js:578) | no apt number |
| `ui/prototype/js/live.js:576` | `answers per request` | 100 | Most answers the browser sends in one batch. | no (speed only) | Already 100, a register number (100: the hundred stations; one hundred less one is the ninety-nine names). Nothing to change. |

#### Server settings a person can meet

| Where | Name | Value now | What it controls | Changes what a person sees or what is measured? | Register number and why |
|---|---|---|---|---|---|
| `server/examrunner/config.py:56` | `session_days` | 30 | Days a sign-in lasts before the person must sign in again. | yes: how often a person is asked to sign in | no apt number. 30 is already a register number (the thirty birds) but the register gives it no meaning for a login period. |
| `server/examrunner/config.py:79` | `owner_rate` | 5 tries per 900 s; 4 x 5 overall (owner.py:69) | How many wrong owner passphrases are allowed in a window before the owner is made to wait. | yes: how long the owner is locked out after wrong tries | no apt number. 5 is already a register number (the five People of the Cloak) but no source ties it to tries. |
| `server/examrunner/owner.py:18` | `ITERATIONS` | 600,000 | Work factor for each new owner-passphrase hash. A stored hash keeps its own count (owner.py:40-48). | yes: the time a new hash and each sign-in with it takes | no apt number |
| `server/examrunner/oidc.py:23` | `STATE_TTL_S` | 600 s | How long a started sign-in may take before it is thrown away. | yes: a person who takes longer sees a failed sign-in | no apt number |
| `server/examrunner/config.py:50` | `port` | 8750 (also Dockerfile:20, 44; run.sh:2) | The port the server listens on, and so the address typed into the browser. | yes: the address | no apt number. 786 is below 1024, which Linux reserves for root, and the container runs as the non-root user mc (server/Dockerfile:41-42). |
| `server/Dockerfile:41` | `container user id` | 10001 | The numeric user id the server runs as inside the container. | no for a new install; an existing data volume owned by 10001 would not be writable by a new id until its ownership is changed | 786 (fit: fair). 786 is the abjad value of 'In the name of God' (entry 786, meaning 1), and a user id is the name under which the server acts. 786 is also in the range Debian-family systems use for system accounts (100 to 999 by default; I checked /etc/login.defs on this Ubuntu machine, not on the python:3.12-slim image the Dockerfile uses). This is my reading. |
| `server/examrunner/runner.py:17` | `TEXT_MAX` | 4000 (browser: live.js:464) | Longest free-text answer, in characters. The browser box stops at the same number. | yes: how much a person may write | Already 4,000, a register number (4,000: the hidden saints). The register gives it no meaning for text length; the match is only the digits. |
| `server/examrunner/app.py:267` | `place search limit` | default 8, at most 20 | How many place candidates the birth-place search can return. | yes: the length of the list of places a person picks from (the browser asks for 8, live.js:297) | no apt number |
| `server/examrunner/geo.py:102` | `POOL` | 300 | How many matching places (largest population first) are fetched from the database before they are ranked and cut to the list. | yes, rarely: only when more than 300 places match, the listed places could differ | 313 (fit: fair). 313 is the few chosen out of a multitude: the companions of Talut who crossed the river (313, meaning 2) and the people of Badr (313, meaning 1). A pool is a multitude from which a few are chosen. The register gives 313 as 'a little over three hundred' in Bukhari, so the number is contested; this is my reading. |

#### Browser interface (ui/prototype/js)

| Where | Name | Value now | What it controls | Changes what a person sees or what is measured? | Register number and why |
|---|---|---|---|---|---|
| `ui/prototype/js/app.js:66` | `ambient bubbles` | 12 | How many drifting bubbles sit behind the page. | yes: the number of bubbles | Already 12, a register number (12: the twelve Imams, the twelve months). Nothing to change. |
| `ui/prototype/js/app.js:65` | `bubble seed` | 7 | Start value of the small random-number routine that places and sizes the bubbles. | yes: where the bubbles sit and how big they are | 786 (fit: fair). 786 is the abjad value of the basmala (entry 786, meaning 1) and is written at the head of letters and documents in its place (meaning 2; the register marks that practice contested). A seed is where a run begins, so the number at the head fits. modules/polar already seeds with 786 (modules/polar/cli.py:9). This is my reading; the register says nothing about seeds. |
| `ui/prototype/js/app.js:23` | `toast time` | 2600 ms | How long a small message stays on screen. | yes: how long the message shows | no apt number |
| `ui/prototype/js/app.js:83` | `ripple time` | 700 ms | How long the button ripple lasts before it is removed. | yes: the ripple | no apt number |
| `ui/prototype/js/app.js:477` | `auto-advance delay` | 380 ms | Wait after an answer is tapped before the next item opens. | yes: the pause a person feels; the answer itself is not changed | no apt number |
| `ui/prototype/js/live.js:967` | `auto-advance delay (live)` | 250 ms | The same wait in the live exam page. | yes: the pause a person feels | no apt number |
| `ui/prototype/js/live.js:312` | `place search delay` | 250 ms | How long the place box waits after typing stops before it asks the server. | yes: when the list appears | no apt number |
| `ui/prototype/js/live.js:297` | `place list size asked` | 8 | How many place candidates the browser asks for. | yes: the list a person picks from | no apt number |
| `ui/prototype/js/live.js:464` | `text box length` | 4000 (follow-up box: 2000, line 1089) | Most characters a free-text box lets a person type. | yes: how much a person can write | Already 4,000, a register number (4,000: the hidden saints). Match of digits only. |
| `ui/prototype/js/live.js:548` | `retry waits` | 1, 2, 4, 8, 16, 30 s | Seconds the browser waits between retries when saving answers fails (with 20% jitter, line 595). | yes, offline only: how soon a failed save is tried again | no apt number for the doubling steps. The last wait, 30, is already a register number; the register gives it no meaning for a wait. |
| `ui/prototype/js/live.js:62` | `request timeout` | 20,000 ms (10,000 ms at lines 607, 608, 621, 776, 1437) | How long the browser waits for the server before it counts a request as failed. | yes, only on a slow link: when a failure shows | no apt number |
| `ui/prototype/js/live.js:759` | `device save delay` | 300 ms | Wait after a change before the exam script is copied to the device. | yes, rarely: a change made in the last 300 ms before the tab closes is not copied | no apt number |
| `ui/prototype/js/live.js:769` | `cursor report delay` | 1500 ms | Wait before the browser tells the server which item the person is on. | yes, rarely: the server's idea of the place in the exam lags by this much | no apt number |
| `ui/prototype/js/live.js:974` | `draft save delay` | 500 ms | Wait before an unfinished text answer is kept as a draft on the device. | yes, rarely: text typed in the last 500 ms before the tab closes is not kept | no apt number |
| `ui/prototype/js/app.js:599` | `sky refresh` | 30,000 ms (also live.js:1369; the renderer's own refresh, renderer.js:125) | How often the sky is redrawn from the clock. | yes: how often the sun and moon move on the screen | no apt number |
| `ui/prototype/js/app.js:702` | `symbols shown` | 8 | How many called-up symbols are listed in the explain panel. | yes: the length of the list | no apt number |
| `ui/prototype/js/app.js:772` | `probe time` | 1200 ms | How long the tap marker stays on the tank. | yes: the marker | no apt number |
| `ui/prototype/js/app.js:796` | `recorded loop` | 4000 ms (also live.js:1413) | Length of the clip when a person records the soul. | yes: the length of the clip | no apt number |
| `ui/prototype/js/app.js:758` | `base pitch` | 154 Hz | Pitch of the lowest voice of the soul's sound. | yes: what is heard | no apt number |

#### The soul, the sky and the renderer

| Where | Name | Value now | What it controls | Changes what a person sees or what is measured? | Register number and why |
|---|---|---|---|---|---|
| `ui/prototype/js/soul.js:321` | `star seed` | 20261210 (the date 2026-12-10) | Start value for the random stars in the page's sky, so the sky is the same on every load (comment, soul.js:32). | yes: where each star sits | 786 (fit: fair). 786 is the abjad value of the basmala (entry 786, meaning 1) and is written at the head of letters and documents in its place (meaning 2; the register marks that practice contested). A seed is where a run begins, so the number at the head fits. modules/polar already seeds with 786 (modules/polar/cli.py:9). This is my reading; the register says nothing about seeds. |
| `ui/prototype/js/soul.js:345` | `star count` | 300 + 9700 x d x d, so 300 to 10,000 (capped by screen size, line 346) | How many stars are drawn, from a dim sky to a clear one. | yes: how many stars show | 4000 (fit: fair). 4,000 hidden saints: saints who are concealed and unknown to one another (register 4,000, al-Hujwiri). A rising clarity brings more of the hidden stars into view, so 4,000 could be the count at full clarity. This is my reading; the register gives the number, not the use. The floor, 300, has no apt number. |
| `modules/visualizer/resolver/sky.py:83` | `sky.stars.count` | 600 + 5400 x clarity, so 600 to 6000 | How many stars the scene asks the renderer for. | yes: how many stars show | 4000 (fit: fair). Same reading as the page sky: 4,000 as the count at full clarity (register 4,000, the hidden saints). The floor, 600, has no apt number. |
| `ui/prototype/js/soul.js:87` | `figure points` | 140 | How many points make the outline of the soul figure. | yes: how smooth the outline is | no apt number |
| `ui/prototype/js/soul.js:63` | `voice_count` | 1 to 5 | How many voices the soul's sound has, from one (hazy) to five (clear). | yes: what is heard | Already tops out at 5, a register number (5: the five People of the Cloak). The register gives it no meaning for voices; the match is only the digit. |
| `ui/prototype/js/soul.js:58` | `vertex_snap` | 64 to 1024 (64 x 2 to the power 4 x clarity) | How coarsely the soul's points are snapped to a grid, from rough to fine. | yes: how rough or smooth the figure looks | no apt number |
| `modules/visualizer/renderer/renderer.js:158` | `NIGHT_MOTES` | 60 | Dust motes drawn at night. | yes: how many motes show | no apt number |
| `modules/visualizer/renderer/renderer.js:105` | `max_triangles` | 40,000 | Most triangles the armillary's lines and glyphs may use. | yes, if a chart needs more: lines or glyphs would be dropped | no apt number |
| `modules/visualizer/renderer/renderer.js:2370` | `SETTLE_FRAMES` | 45 | Frames the renderer keeps drawing after a change so its trails settle. | yes: how long trails take to settle | no apt number |
| `modules/visualizer/renderer/geometry.js:851` | `moon craters` | 14 | Bright craters painted on the Moon. | yes: the Moon's look | Already 14, a register number. The register ties 14 to the full moon only through 13, meaning 3, where the 13th, 14th and 15th are the white days of the full moon. This is a loose match. |
| `modules/visualizer/renderer/geometry.js:847` | `Moon paint seed` | 1 | Default start value for the random craters and maria of the painted Moon. | yes: where the craters sit | 786 (fit: fair). 786 is the abjad value of the basmala (entry 786, meaning 1) and is written at the head of letters and documents in its place (meaning 2; the register marks that practice contested). A seed is where a run begins, so the number at the head fits. modules/polar already seeds with 786 (modules/polar/cli.py:9). This is my reading; the register says nothing about seeds. |
| `modules/visualizer/renderer/geometry.js:895` | `EYE_FACE_PX` | 512 | Width in pixels of the Eye-moon's face texture. | yes: how sharp the engraving is | no apt number |

#### Visualizer tables: stage ladders and weather

| Where | Name | Value now | What it controls | Changes what a person sees or what is measured? | Register number and why |
|---|---|---|---|---|---|
| `modules/visualizer/maps/style.json:1771` | `style.weather_mote_count` | 160 (range 0 to 400) | Dust motes in the light. | yes: how many motes show | no apt number |
| `modules/visualizer/maps/style.json:1854` | `style.world_grass_count` | 600 (range 0 to 1500) | Grass tufts in the world. | yes: how many tufts show | no apt number |
| `modules/visualizer/maps/style.json:1791` | `style.weather_mist_cards` | 6 (range 0 to 24); formula 4 + 20 x mist (line 1792) | Mist quads near the ground. | yes: how many mist quads show | Already 6, a register number (6: the six speaking prophets of Ismaili cyclical history). The register gives it no meaning for mist; match of digits only. |
| `modules/visualizer/maps/style.json:2435` | `ember count factor` | 150 (embers, at most 200) | Embers rising from the plinth at full heat. | yes: how many embers show | no apt number |
| `modules/visualizer/maps/style.json:2127` | `palette size` | 12 colours, plus 2 + 2 ramp steps (code: style.py:129) | How many symbol colours go into the scene palette. | yes: the palette | Already 12, a register number (12: the twelve Imams). Nothing to change. |
| `modules/visualizer/maps/style.json:2478` | `point_count by stage` | 1200 (haze), 500 (afterimage), 0 after (lines 2478, 2534, 2590, ...) | Points in the dithered haze that stands for the soul in the first two stages. | yes: the haze's density | no apt number |
| `modules/visualizer/maps/style.json:2477` | `membrane_budget by stage` | 80, 160, 240, 320, 320, 320 (lines 2477, 2533, 2589, 2645, 2701, 2757) | Size budget of the membrane blob that wraps the figure. | yes: the membrane's detail | no apt number |
| `modules/visualizer/maps/style.json:2489` | `world_terrain_grid by stage` | 24, 28, 32, 40, 48, 56 (lines 2489, 2545, 2601, 2657, 2713, 2769) | Grid size of the ground mesh at each stage. | yes: how fine the land is | no apt number |
| `modules/visualizer/maps/style.json:2513` | `ghost_count by stage` | 0, 4, 3, 2, 1, 0 (lines 2513, 2569, 2625, 2681, 2737, 2793) | Faint copies of the figure trailing it. | yes: how many ghost copies show | no apt number |
| `modules/visualizer/maps/style.json:2486` | `light_steps by stage` | 4, 6, 8, 16, 32, 0 (lines 2486, 2542, 2598, 2654, 2710, 2766) | Number of light bands in the figure's shading. | yes: how banded the shading looks | no apt number |
| `modules/visualizer/maps/style.json:2498` | `scan_density by stage` | 30, 40, 60, 80, 100, 120 (lines 2498, 2554, 2610, 2666, 2722, 2778) | Scanline density of the screen effect. | yes: how the screen looks | no apt number |

#### Lists in readings and reports

| Where | Name | Value now | What it controls | Changes what a person sees or what is measured? | Register number and why |
|---|---|---|---|---|---|
| `modules/writeup/engine.py:22` | `INSIGHTS_TOP` | 6 | How many insights the write-up lists under 'What the insights point to'. | yes: the length of the list | Already 6, a register number. The register gives it no meaning for a list; match of digits only. |
| `modules/insights/engine.py:1182` | `unlock list` | 6 | How many exams are listed under 'What more exams would add' in the text report. | yes: the length of the list | Already 6, a register number. Match of digits only. |
| `modules/visualizer/resolver/form.py:369` | `form.glyphs` | 7 | Most glyphs the scene's form carries. | yes: how many glyphs | Already 7, a register number (7: the seven heavens, the seven stations). The register gives it no meaning for glyphs; match of digits only. |
| `modules/visualizer/resolver/style.py:129` | `palette colours` | 12 | Most symbol colours read into the palette. | yes: the palette | Already 12, a register number (12: the twelve Imams). Nothing to change. |
| `modules/babylonian/engine.py:26` | `SPAN_DAYS` | 200 days | How far either side of the reading date lunations and seasons are computed. | yes: which lunations and season events the reading can list | no apt number |
| `modules/babylonian/engine.py:28` | `EVENT_DAYS` | 15 days (also COME_FORTH_DAYS, line 29) | How close a first or last visibility must be to the reading to be reported, and the 'has come forth' window. | yes: which visibility events are reported | Already 15, a register number (15: the full moon, the last white day; the birth of the Mahdi on 15 Sha'ban). The register gives it no meaning for a window; match of digits only. |

#### Measured: minimum answers, retake gaps, half-lives

| Where | Name | Value now | What it controls | Changes what a person sees or what is measured? | Register number and why |
|---|---|---|---|---|---|
| `modules/aacs/scoring.py:19` | `MIN_ITEMS` | 5 of 6 items | Answers the AACS continuum needs before it is scored. | yes: whether a reading is scored | no apt number. With six items the choices are 1 to 6; 5 is already a register number but no source ties it to this. |
| `modules/anima_animus/config.py:43` | `polarity_min_items` | 5 of 6 | Answers the polarity form needs before its read counts. | yes: whether a polarity read counts | no apt number |
| `modules/pas/supplement.py:29` | `MIN_ANSWERED` | 3 of 4, 2 of 3, 1 of 2 (lines 29 to 31) | Answers each draft PASQ supplement block needs before it is scored. | yes: whether a block is scored | no apt number |
| `modules/visualizer/maps/clarity.json:1391` | `retake min_interval_days` | pas 180, qcae 14, raadsr 30, soir 30, anima_animus 30, aacs 30, journal 30 (lines 1391 to 1397) | Days that must pass before a retake counts in full toward clarity. | yes: when a retake counts in full | no apt number. 30 and 14 are already register numbers (the thirty birds; the Fourteen Infallibles and the letters of the openings); the register gives them no meaning for waits. |
| `modules/visualizer/maps/clarity.json:1401` | `recency_half_life_days` | 3650, 1095, 3650, 730, 730, 730, 730, 730 (lines 1401 to 1408) | Days after which an old reading counts for half as much in clarity. | yes: how fast old readings fade | no apt number |
| `modules/consistency/config.py:40` | `LONG_INTERVAL_DAYS` | 90 days | Two answers further apart than this get an interval_days note, so a reader can tell change over time from inconsistency. It does not change what is flagged (config.py:38-39). | yes: which flags carry the interval note; the scores and flags are the same | 40 (fit: fair). 40: the forty-day retreat and the saying that forty days of sincere devotion change a person (40, meanings 1 and 2). al-Munawi explains forty as the time needed to change a habit. The register marks meaning 2 contested: hadith scholars grade the saying weak. That is the very question this number answers, change over time against inconsistency. This is my reading. |

#### Import and analysis tools (modules/intake)

| Where | Name | Value now | What it controls | Changes what a person sees or what is measured? | Register number and why |
|---|---|---|---|---|---|
| `modules/intake/cli.py:120` | `export seed` | "0" | Start value for the random speaker letters in exported chunks. | yes: which letter each speaker gets in each chunk | 786 (fit: fair). 786 is the abjad value of the basmala (entry 786, meaning 1) and is written at the head of letters and documents in its place (meaning 2; the register marks that practice contested). A seed is where a run begins, so the number at the head fits. modules/polar already seeds with 786 (modules/polar/cli.py:9). This is my reading; the register says nothing about seeds. |
| `modules/intake/cli.py:118` | `export budget` | 235,000 characters per chunk | Largest size of one exported chunk. | yes: where chunks break | no apt number. I could not tell what fixes 235,000. If it comes from the size a reader can take, it is not a free choice. |
| `modules/intake/cli.py:119` | `export day offset` | 5 hours | Hours taken off local time to decide which day a message belongs to (so 01:30 counts as the day before). | yes: which day a late-night message is put on | no apt number |
| `modules/intake/cli.py:71` | `dedup window` | 120 s | Messages this close, with the same text, are treated as one. | yes: which messages are collapsed, so counts change | no apt number |
| `modules/intake/cli.py:64` | `actor match window` | 180 s | How close identical messages must be to count as evidence that two names are one person. | yes: which name merges are proposed | no apt number |
| `modules/intake/cli.py:65` | `min shared` | 2 | How many identical messages are needed before a name merge is proposed. | yes: which merges are proposed | no apt number |
| `modules/intake/actors.py:197` | `min message length` | 8 characters | Shortest message that counts as identical-message evidence. | yes: which merges are proposed | no apt number |
| `modules/intake/cli.py:72` | `gap days` | 7 days | Silences longer than this are reported. | yes: which silences are listed | Already 7, a register number (7: the seven heavens, the seven stations). Match of digits only. |
| `modules/intake/cli.py:107` | `context size` | 10 messages | Messages shown either side of a hit. | yes: how much context is printed | no apt number |
| `modules/intake/adapters/whatsapp.py:45` | `date-order sniff` | 50,000 lines | How many dated lines whose day and month could be either way are read before the importer falls back to the form default. | yes, rarely: a file whose order only becomes clear after that many lines could be read differently | no apt number |
| `modules/intake/adapters/entries.py:24` | `DATE_ONLY_HOUR` | 12 (noon) | The local hour given to a journal entry that has a date but no time. | yes: the time such an entry is stored with, and so its day under --day-offset | Already 12, a register number (12: the twelve Imams, the twelve months). Match of digits only; nothing to change. |

### For the owner

Neutral: could be changed at once. They change nothing a person sees and nothing measured.

- `modules/profile/uprofile/cli.py:68` `benchmark subjects`: 1000 now, 313 instead.
- The other 22 neutral numbers have no apt number (19) or are already register numbers (3). There is nothing to change in them.

Change what a person sees or what is measured: these await your word.

- `server/Dockerfile:41` `container user id`: 10001 now, 786 instead. Changes: no for a new install; an existing data volume owned by 10001 would not be writable by a new id until its ownership is changed.
- `server/examrunner/geo.py:102` `POOL`: 300 now, 313 instead. Changes: yes, rarely: only when more than 300 places match, the listed places could differ.
- `ui/prototype/js/app.js:65` `bubble seed`: 7 now, 786 instead. Changes: yes: where the bubbles sit and how big they are.
- `ui/prototype/js/soul.js:321` `star seed`: 20261210 (the date 2026-12-10) now, 786 instead. Changes: yes: where each star sits.
- `ui/prototype/js/soul.js:345` `star count`: 300 + 9700 x d x d, so 300 to 10,000 (capped by screen size, line 346) now, 4000 instead. Changes: yes: how many stars show.
- `modules/visualizer/resolver/sky.py:83` `sky.stars.count`: 600 + 5400 x clarity, so 600 to 6000 now, 4000 instead. Changes: yes: how many stars show.
- `modules/visualizer/renderer/geometry.js:847` `Moon paint seed`: 1 now, 786 instead. Changes: yes: where the craters sit.
- `modules/consistency/config.py:40` `LONG_INTERVAL_DAYS`: 90 days now, 40 instead. Changes: yes: which flags carry the interval note; the scores and flags are the same.
- `modules/intake/cli.py:120` `export seed`: "0" now, 786 instead. Changes: yes: which letter each speaker gets in each chunk.

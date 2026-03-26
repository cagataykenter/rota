# Rota Pre-Screening Survey — Google Forms Specification

**Purpose:** Phase 1 recruitment survey to build a categorized participant pool for the field pilot.
**Target:** 200-300 Bogazici University students/staff
**Estimated completion time:** 3 minutes
**Language:** Turkish (English translations provided for reference)

---

## Design Rationale — Why Only 20 Items

Completion rates drop sharply above 3 minutes for unsolicited Google Forms surveys among university students. This survey collects ONLY what's needed to:

1. **Screen** eligibility (Bogazici affiliation + walks 3+/week)
2. **Classify** into personality archetype (TIPI-TR + sensation seeking)
3. **Contact** for Phase 2 invitation
4. **Gauge** basic transport mode usage (for multi-modal planning)

Everything else (BFI-2-XS convergent validity, infrastructure satisfaction, detailed mode attitudes, supplementary mobility items) is collected in Phase 2 within the pilot app, where participants are already committed.

---

## Form Settings

- **Title:** Kampus Yuruyus Tercihleri Arastirmasi / Campus Walking Preferences Study
- **Description:** (see Section 0 below)
- **Collect email addresses:** Yes (needed for Phase 2 invitation)
- **Limit to 1 response:** Yes (per Google account)
- **Show progress bar:** Yes
- **Shuffle question order:** No (sections must stay in order)
- **Confirmation message:** (see Section 4 below)

---

## Section 0: Welcome & Consent

**Section title:** Bilgilendirilmis Onam / Informed Consent

**Section description:**

> Bu anket, Bogazici Universitesi Yonetim Bilisim Sistemleri (MIS) programi kapsaminda yurutulen bir yuksek lisans tez calismasinin parcasidir. Arastirma, kampus yuruyus tercihlerinizi kisilik ozelliklerinizle iliskilendirmeyi amaclamaktadir.
>
> Anket yaklasik 3 dakika surmektedir. Katilim tamamen gonulludur ve istediginiz zaman cekilebilirsiniz. Yanitlariniz anonim olarak islenir ve yalnizca akademik amacla kullanilir. Kisisel verileriniz 6698 sayili KVKK kapsaminda korunmaktadir.
>
> Arastirmanin ikinci asamasinda, 2 haftalik bir pilot uygulamaya katilmak uzere secilen katilimcilara davet gonderilecektir. Ikinci asamaya katilim ayrica ve bagimiz bir onayi gerektirir.
>
> Sorulariniz icin: [researcher email]

_English translation:_

> This survey is part of a master's thesis study conducted under the Management Information Systems (MIS) program at Bogazici University. The research aims to relate your campus walking preferences to your personality traits.
>
> The survey takes approximately 3 minutes. Participation is entirely voluntary and you can withdraw at any time. Your responses are processed anonymously and used only for academic purposes. Your personal data is protected under KVKK (Law No. 6698).
>
> In the second phase of the study, selected participants will be invited to a 2-week pilot application. Participation in the second phase requires separate, independent consent.

**Q0.1** (Required, Checkbox — must check to proceed)

- [ ] Yukaridaki bilgilendirmeyi okudum ve arastirmaya gonullu olarak katiliyorum.
      _(I have read the above information and voluntarily participate in this research.)_

---

## Section 1: Uygunluk / Eligibility (4 questions)

**Section description:** Katilim kriterlerinizi belirlemek icin birkac soru.

**Q1.1** Bogazici Universitesi'nde mevcut durumunuz nedir?
_(What is your current status at Bogazici University?)_

- Lisans ogrencisi / Undergraduate student
- Yuksek lisans ogrencisi / Graduate student
- Doktora ogrencisi / PhD student
- Akademik personel / Academic staff
- Idari personel / Administrative staff
- Diger / Other: \_\_\_
- Bogazici Universitesi ile baglantim yok / Not affiliated with Bogazici _(→ screen out)_

**Q1.2** Haftada ortalama kac kez kampuste yurursunuz?
_(How many times per week do you walk on campus on average?)_

- Hic yurumuyorum / I don't walk on campus _(→ screen out)_
- 1-2 kez / 1-2 times
- 3-4 kez / 3-4 times _(minimum for inclusion)_
- 5-7 kez / 5-7 times
- 7'den fazla / More than 7

**Q1.3** Agirlikli olarak hangi kampusu kullaniyorsunuz?
_(Which campus do you primarily use?)_

- Guney Kampus (Bebek) / South Campus
- Kuzey Kampus (Hisarustu) / North Campus
- Hisar Kampus / Hisar Campus
- Ucaksavar Kampus / Ucaksavar Campus
- Birden fazla kampus / Multiple campuses

**Q1.4** Arastirmanin ikinci asamasinda (2 haftalik pilot uygulama) iletisim icin e-posta veya telefon numaraniz:
_(Your email or phone number for contact in the second phase (2-week pilot):)_

- [Short answer, required]
- _(Note: This is separate from Google Forms email collection. Some participants may prefer WhatsApp contact.)_

---

## Section 2: TIPI-TR — Kisilik Olcegi (10 questions)

**Section title:** Kisilik Ozellikleri / Personality Traits
**Section description:**

> Asagidaki ifadelerin size ne kadar uygun oldugunu belirtin. Dogru veya yanlis cevap yoktur; ictenlikle yanitlamaniz yeterlidir.

_(Rate how well each statement describes you. There are no right or wrong answers; just respond honestly.)_

**Scale for all items:** 7-point Likert
1 = Kesinlikle katilmiyorum _(Strongly disagree)_
2 = Katilmiyorum _(Disagree)_
3 = Biraz katilmiyorum _(Slightly disagree)_
4 = Ne katiliyorum ne katilmiyorum _(Neither agree nor disagree)_
5 = Biraz katiliyorum _(Slightly agree)_
6 = Katiliyorum _(Agree)_
7 = Kesinlikle katiliyorum _(Strongly agree)_

**Q2.1** Kendimi disa donuk, coskulu biri olarak goruyorum.
_(I see myself as extraverted, enthusiastic.)_
→ Extraversion, Direct

**Q2.2** Kendimi elestirici, kavgaci biri olarak goruyorum.
_(I see myself as critical, quarrelsome.)_
→ Agreeableness, **Reversed**

**Q2.3** Kendimi guvenilir, disiplinli biri olarak goruyorum.
_(I see myself as dependable, self-disciplined.)_
→ Conscientiousness, Direct

**Q2.4** Kendimi endiseli, kolayca sinirlenen biri olarak goruyorum.
_(I see myself as anxious, easily upset.)_
→ Neuroticism, Direct

**Q2.5** Kendimi yeni deneyimlere acik, karmasik biri olarak goruyorum.
_(I see myself as open to new experiences, complex.)_
→ Openness, Direct

**Q2.6** Kendimi cekingen, sessiz biri olarak goruyorum.
_(I see myself as reserved, quiet.)_
→ Extraversion, **Reversed**

**Q2.7** Kendimi sempatik, sicakkanli biri olarak goruyorum.
_(I see myself as sympathetic, warm.)_
→ Agreeableness, Direct

**Q2.8** Kendimi daginik, dikkatsiz biri olarak goruyorum.
_(I see myself as disorganized, careless.)_
→ Conscientiousness, **Reversed**

**Q2.9** Kendimi sakin, duygusal olarak dengeli biri olarak goruyorum.
_(I see myself as calm, emotionally stable.)_
→ Neuroticism, **Reversed**

**Q2.10** Kendimi geleneksel, yaratici olmayan biri olarak goruyorum.
_(I see myself as conventional, uncreative.)_
→ Openness, **Reversed**

---

## Section 3: Kampus Tercihleri / Campus Preferences (6 questions)

**Section title:** Kampus Yuruyus ve Ulasim Tercihleri / Campus Walking & Transport Preferences
**Section description:**

> Kampuste yururken ve ulasim araclarini kullanirken tercihlerinizi dusunun.

_(Think about your preferences while walking and using transport on campus.)_

### 3a. Walking Preferences (2 items, 7-point Likert — same scale as Section 2)

**Q3.1** Kampuste yeni yollar kesfetmekten hoslanirim.
_(I enjoy discovering new paths on campus.)_
→ Sensation seeking (SS component 1)

**Q3.2** Macera dolu guzergahlari denemeyi severim.
_(I like trying adventurous routes.)_
→ Sensation seeking (SS component 2)

### 3b. Transport Mode Usage (4 items, 5-point frequency)

**Scale:**
1 = Hic _(Never)_
2 = Ayda 1-2 kez _(1-2x per month)_
3 = Haftada 1-2 kez _(1-2x per week)_
4 = Haftada 3-5 kez _(3-5x per week)_
5 = Her gun _(Daily)_

**Q3.3** Kampuste yuruyerek ulasim
_(Walking on campus)_
→ Walk frequency

**Q3.4** Kampus servisi/ring kullanimi
_(Campus shuttle/ring usage)_
→ Shuttle frequency

**Q3.5** Bisiklet kullanimi (kendi veya paylasimli)
_(Bicycle use — own or shared)_
→ Bike frequency

**Q3.6** Elektrikli scooter kullanimi
_(E-scooter use)_
→ Scooter frequency

---

## Section 4: Confirmation / Thank You Page

**Google Forms confirmation message:**

> Katiliminiz icin tesekkur ederiz! Yanitlariniz basariyla kaydedilmistir.
>
> Kisilik profiliniz ve kampus yuruyus arketipiniz hakkinda bilgi almak icin arastirmanin ikinci asamasina davet edildiginizde size detaylar paylasacagiz.
>
> Sorulariniz icin: [researcher email]

_(Thank you for your participation! Your responses have been saved successfully. We will share details about your personality profile and campus walking archetype when you are invited to the second phase of the study. For questions: [researcher email])_

---

## Scoring Reference (NOT shown to participants)

### TIPI-TR Scoring (Section 2)

```
Reverse score items: Q2.2, Q2.6, Q2.8, Q2.9, Q2.10
  Reversed = 8 - raw

Trait scores (mean of 2 items, then normalize to [0,1]):
  Extraversion    = mean(Q2.1, R(Q2.6))      → (score - 1) / 6
  Agreeableness   = mean(R(Q2.2), Q2.7)      → (score - 1) / 6
  Conscientiousness = mean(Q2.3, R(Q2.8))    → (score - 1) / 6
  Neuroticism     = mean(Q2.4, R(Q2.9))      → (score - 1) / 6
  Openness        = mean(Q2.5, R(Q2.10))     → (score - 1) / 6
```

### Sensation Seeking Scoring (Section 3a)

```
SS = mean(Q3.1, Q3.2)  → (score - 1) / 6

Complete PersonaProfile: Ψ = (O, C, E, A, N, SS) ∈ [0, 1]^6
```

### Transport Mode Frequency Scoring (Section 3b)

```
Mode Usage Frequency (Q3.3-3.6):
  Scored as ordinal 0-4 (Never=0, Daily=4)
  walk_freq      = Q3.3
  shuttle_freq   = Q3.4
  bike_freq      = Q3.5
  scooter_freq   = Q3.6
```

### Archetype Classification

```
Compute Euclidean distance from Ψ to each archetype centroid:
  Efficient Commuter: (0.35, 0.80, 0.45, 0.55, 0.50, 0.30)
  Explorer:           (0.80, 0.40, 0.60, 0.50, 0.35, 0.80)
  Anxious Walker:     (0.40, 0.55, 0.30, 0.55, 0.80, 0.20)
  Social Navigator:   (0.55, 0.50, 0.80, 0.75, 0.35, 0.55)
  Eco-Conscious:      (0.60, 0.60, 0.50, 0.80, 0.40, 0.40)

Assign to nearest centroid.
Confidence = exp(-2.0 × distance)
```

---

## Data Processing Pipeline

After collecting responses, run the classification pipeline:

```bash
# Export Google Forms responses as CSV
# Then run:
python scripts/process_survey_pool.py --input survey_responses.csv --output participant_pool.csv
```

The script should:

1. Read CSV export from Google Forms
2. Filter: exclude non-Bogazici and <3 walks/week
3. Score TIPI-TR → OCEAN + SS → PersonaProfile
4. Classify → archetype + confidence
5. Score transport mode frequencies
6. Output: participant_pool.csv with columns:
   - respondent_id, email/phone, campus, walks_per_week
   - O, C, E, A, N, SS
   - archetype, confidence, distance
   - walk_freq, shuttle_freq, bike_freq, scooter_freq

---

## Items Deferred to Phase 2 (Pilot App)

The following items were in the original 51-item survey but are now collected within the pilot app, where participants are already committed and motivated:

| Deferred Section | Items | Reason |
|-----------------|-------|--------|
| BFI-2-XS (15 items) | Convergent validity check | Backup instrument — only needed if TIPI-TR shows poor cluster separation |
| Mobility items 12-14 | Time priority, elevation avoidance, crowd tolerance | Supplementary data for Phase 2 weight refinement |
| Mode attitudes (8 items) | Shuttle pref, scooter affinity, bike affinity, car dependence, transfer tolerance, parking pain, wait sensitivity, eco-consciousness | Collected in-app during Phase 2 onboarding |
| Infrastructure satisfaction (4 items) | Bike/scooter/parking/shuttle infra ratings | Observable + collected in Phase 2 post-survey |

---

## Item Count Summary

| Section                  | Items  | Scale                  | Time       |
| ------------------------ | ------ | ---------------------- | ---------- |
| Consent                  | 1      | Checkbox               | 15s        |
| Eligibility              | 4      | Multiple choice + text | 45s        |
| TIPI-TR                  | 10     | 7-point Likert         | 1.5 min    |
| Sensation seeking        | 2      | 7-point Likert         | 15s        |
| Transport mode usage     | 4      | 5-point frequency      | 15s        |
| **Total**                | **21** |                        | **~3 min** |

**Reduction:** 51 → 21 items (59% fewer). Estimated completion time: ~8 min → ~3 min.

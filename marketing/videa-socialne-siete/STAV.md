# STAV – videá na sociálne siete (RODACAR Slovakia marketing)

Posledná zmena: 12.12.2026

## Pravidlá
- Nič sa nezverejní bez súhlasu admina. Najprv diskusia, potom tvorba.
- Do repozitára len texty, skripty a nastavenia. MP4, fotky so ŠPZ, tvárami alebo menami zákazníkov sem nepatria (repo je verejné).
- Texty pred použitím skontrolovať skillom ludsky-text.
- Služby vždy celým názvom: „Školenia obsluhy“ (nie „Školenia“). Oleje Mobil zatiaľ nie.
- Hotové videá: PC → Plocha\RODACAR CLAUDE SERVIS\VIDEO MARKETING\<rok-mesiac téma>\
- Formát: MP4 na výšku 1080×1920 (Reels, TikTok, Shorts).

## Účty
YouTube, TikTok, Facebook, Instagram (@rodacarslovakia_admin). Web: rodacar-slovakia.sk.
Presné názvy ostatných účtov: doplniť.

## Hotové
- Reel 1 (30.11.2026): RODACAR_reel_1_final.mp4, 22 s, fotky z webu, schválený.
  Hlas ElevenLabs „Tomáš H“ (voice ID 4t8KB4zQBYNMJ6SS6Wq2, model eleven_multilingual_v2).
  Render skript sa vtedy neuložil – pri ďalšom videu napísať nanovo a uložiť do skripty/.

## Prieskum 15.12.2026 (Meta Business Suite, rok 2026)
Instagram: 107 príspevkov, 78 sledovateľov. Video z IG ide zároveň aj na FB, YouTube a TikTok (YT a TikTok štatistiky zatiaľ nepozreté).
Zobrazenia (IG + FB):
- 05.06. Reel „Pretesnenie a spätná montáž valca zdvihu ramena“ – 488 zobr., 344 divákov, 136× pozreté 3 s → NAJLEPŠÍ (skutočná práca)
- 30.11. Reel 1 „Všetko pre VZV…“ – FB 360 + IG 108 zobr.
- 20.03. Reel „Vysokozdvižné vozíky a manipulačná technika“ – 260
- 23.09. Reel „Všetko pre manipulačnú techniku“ – 162
- fotky bez textu 15–155
Priemerná doba pozerania všetkých videí: 4–5 s → rozhoduje prvé 2 s (háčik hneď na začiatku).
Ponaučenie: ukážka reálnej opravy funguje lepšie ako všeobecná reklama.

## Nástroje
- Hlas: ElevenLabs zatiaľ nie – videá len s textom (titulky).
- Hudba: Flow Music (flowmusic.app, admin prihlásený) – Claude napíše prompt pre „Producer“.

## Video: výmena motora DESTA (16.12.2026)
- Fotky od admina (13 ks, WhatsApp), príbeh: nefunkčný motor (porucha + opotrebenie) → motor z druhej DESTA. Bez času opravy, bez mena zákazníka.
- Reel 22 s + celý postup 57 s, 9:16, logo z hlavičky CP, záverečná karta s kontaktmi (bez olejov Mobil). Rozmazaný banner EQUIPMENT a značky v pozadí.
- Skript: skripty/render.py, scenáre: skripty/vymena-motora-desta/video1.json, video2.json (fotky nie sú v repe).
- Hudba: Flow Music (stiahnutie cez Claude v Chrome nefunguje, MP3 stiahne admin a nahrá do chatu). Reel = „Power Lift“, postup = „Steel Torque“; hlasitosť -14 LUFS, 3 s fade-out na konci.
- Stav: schválené 16.12.2026, uložené v VIDEO MARKETING\2026-12 Vymena motora DESTA. Na koncovej karte je ešte „Školenia“ (ponechané), skript je už opravený.
- ZVEREJNENÉ 16.12.2026: reel 22 s na Instagram + Facebook (Meta Business Suite), TikTok, YouTube Shorts („Výmena motora na VZV DESTA | RODACAR Slovakia“). Claude pripravil v Chrome, admin klikol na zverejnenie.
- Dlhšia verzia (postup 57 s) sa NEBUDE zverejňovať nikde (rozhodnutie admina 16.12.2026). Štatistiky zatiaľ nesledovať.

## Video: Vedeli ste, že… o batérii VZV (17.12.2026)
- Grafika (batéria, počítadlo cyklov) + fotka nádoby na vodu (Walcon), koncová karta „Servis a výmena trakčných batérií“. Hudba Steel Torque. 52 s.
- Fakty: TVH (1 500 cyklov, každé pripojenie = cyklus, nabíjať pri 20–30 %, raz denne až 5 rokov), OSHA (vodu dolievať po nabití).
- Admin chcel: pomalšie tempo (text na obrazovke ~0,6–1 s na slovo, po animácii držať obraz), text na fotke BEZ akéhokoľvek pozadia (priamo na predmete, v strede obrazu).
- Skript: skripty/bateria.py. Uložené: VIDEO MARKETING\2026-12 Vedeli ste bateria.
- ZVEREJNENÉ 17.12.2026 dopoludnia (admin povolil zverejniť priamo): IG+FB (Meta Business Suite), TikTok (bol v kontrole obsahu), YouTube Shorts.

## Video: Zima a vysokozdvižný vozík (22.12.2026)
- Grafika + sneh, fakty: Toyota (−20 °C → 55 % kapacity olovenej batérie), Crown (studená batéria – nabíjanie môže skončiť predčasne), vlastné CP a leták zimnej servisnej kontroly. 56 s.
- Hudba: Flow Music „Winter Ready“, fade-out 3 s na konci.
- Nové: logo hore = modrý piktogram VZV + modrý nápis z hlavičky CP (render.brand_layer).
- Nové: stmievací efekt na konci (render.render_outro). Efekty striedať: tu 'iris' (kruh). Ďalej v poradí: 'fade', 'blinds', 'zoom'.
- ZVEREJNENÉ 22.12.2026 (admin povolil hneď po kontrole): IG+FB, TikTok, YouTube Shorts. Uložené VIDEO MARKETING\\2026-12 Zima a VZV.

## Profily sietí – úpravy 22.12.2026
- Instagram: meno „RODACAR Slovakia | Servis VZV“, nový bio (služby vrátane Školenia obsluhy, Bratislava, 0905 605 880). Odkaz na olejcar.sk v profile ostáva – zmazať sa dá len v mobilnej aplikácii (rieši admin).
- TikTok: meno „RODACAR Slovakia – servis VZV“, nový bio (73 znakov). Meno sa dá meniť raz za 7 dní.
- YouTube: popis doplnený o školenia obsluhy, zimné kontroly a kontakt (limit 1000 znakov – vypadla všeobecná veta o technickej bezpečnostnej kontrole). K existujúcim kľúčovým slovám pridané: VZV, opravy VZV, STK VZV, revízia LPG, prenájom VZV, predaj VZV, retrak, školenie obsluhy VZV, Bratislava. Kľúčové slová o olejoch ostali.
- Profilová fotka (22.12.2026, nasadená na YouTube, TikTok a Instagram): biely kruhový odznak – hore po oblúku „Rodacar Slovakia s.r.o.“ (písmo z CP, bez čiarky, bodky v s.r.o. okrúhle), v strede pôvodný 3D VZV z CP (zväčšený EDSR, opravený len spodok zadného kolesa vľavo), dole po oblúku „Vysokozdvižné vozíky a manipulačná technika“, po bokoch 3D matice (otvor jemne do modra). Skript profilova-fotka/badge.py. Facebook zatiaľ nie.
- Olej Mobil: eshop olejcar.sk už len katalóg; predaj pôjde cez novú podstránku webu (plánovaný upgrade webu).

## Zverejňovanie (postup)
- Bez Postizu (Postiz nemá bezplatný plán). Meta Business Suite (IG+FB), TikTok Studio, YouTube Studio cez Claude v Chrome; Claude vyplní, admin klikne na zverejnenie.
- Nahrávanie cez prehliadač max. 3,8 MB → nahrávať zmenšenú kópiu (2-pass x264 ~1,2 Mb/s, overiť SSIM).
- Odkazy: VIDEO MARKETING\\ODKAZY (.url).

## Návrhy na profily (zatiaľ nerobené)
- Profilová fotka na IG/FB/YT/TikTok má staré logo s olejcar.sk a Mobil → nahradiť novým modrým logom.
- TikTok: meno „Admin RODACAR SLOVAKIA“ → „RODACAR Slovakia“, odkaz na rodacar-slovakia.sk (nie olejcar.sk), telefón v bio.
- IG: používateľské meno zatiaľ nemeniť; Highlights neskôr.

## Ďalej
1. Prejsť web a účty cez Claude v Chrome (YouTube Studio, TikTok Studio, Meta Business Suite): čo už je, čo funguje, aký štýl.
2. Overiť ElevenLabs: slovenčina a spotreba kreditov na 1 video.
3. Overiť Postiz (samostatný účet RODACAR): pripojenie účtov a či ukazuje štatistiky.
4. Navrhnúť štýl a 3 témy na prvé videá.
5. Urobiť 1 skúšobné video bez postovania.

## Štruktúra priečinka
- temy/ – zoznam tém a nápadov
- skripty/ – texty a scenáre videí, render skripty
- nastavenia/ – hlas, farby, logo, Postiz

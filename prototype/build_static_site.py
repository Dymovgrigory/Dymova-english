#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Сборка полноценного статического сайта из фрагментов-блоков
(самописный статический сайт, без конструктора).

Берёт:
  - block_shapka.html / block_footer.html — общая шапка/подвал;
  - page_*.html — контент каждой страницы (вывод build_subpages.py /
    build_course_pages.py, уже актуален после `make build`);
  - main_combined_v7.html — отдельно собранная главная (уже содержит
    шапку и подвал сама, не оборачивается);
  - seo_meta_live.json — title/description/canonical, снятые с реально
    опубликованных страниц сайта (не выдуманы, см. DEVLOG).
    ВАЖНО: этот файл ПЕРЕОПРЕДЕЛЯЕТ то, что извлекается из страницы
    (extract_article_meta: title из <h1>, description из Article JSON-LD),
    причём по каждому ключу отдельно. 14.09.2026 сюда добавлены
    укороченные title для 54 страниц: в выдаче Google обрезается всё
    длиннее ~65 символов, а <h1> и текст статей при этом менять не нужно.
    Следствие: если поменять <h1> у такой страницы, title в выдаче
    НЕ изменится — правку надо вносить и здесь;
  - seo_schema/ — sitewide LocalBusiness + по-страничные Course/FAQ/
    BreadcrumbList JSON-LD (карта — seo_schema/DEPLOY_MAP.md).

Каждая страница оборачивается в полный HTML5-документ и раскладывается
как dist/<alias>/index.html (чистые URL без .html, под nginx с
`try_files $uri $uri/ index.html`). Плюс sitemap.xml и robots.txt.

Запуск:
  python3 build_static_site.py            # прод-сборка (индексируемая)
  python3 build_static_site.py --noindex  # стейджинг: noindex,nofollow везде
  python3 build_static_site.py --out dist_staging --noindex
"""
from __future__ import annotations

import seo_lastmod
import blog_check
import seo_opportunities
import seo_online_links
import seo_online_events
import online_time_converter
import online_lesson_guide
import oge_speaking_practice
import seo_diagnostic_bridge
import blog_rtb
import christmas_campaign
import startup_splash
import argparse
import json
import os
import re
import shutil
from datetime import datetime

from pages_wave12 import WAVE12_FIGURES

DIR = os.path.dirname(os.path.abspath(__file__))
SITE = "https://dymova-english.ru"

# Параметры-метки, не меняющие содержимое страницы: уходят в Clean-param
# robots.txt, чтобы Яндекс склеивал такие URL с чистым адресом.
# erid — обязательная маркировка рекламы (Яндекс.Директ, ВК, посевы),
# utm_* — кампании, yclid/gclid/ymclid/_openstat — клики из рекламных систем.
TRACKING_PARAMS = [
    "erid", "utm_source", "utm_medium", "utm_campaign", "utm_content",
    "utm_term", "yclid", "gclid", "ymclid", "_openstat", "from",
    # Метки рекламы на Яндекс Картах (геореклама, Бизнес): в 10.2026 такие
    # копии главной (/?utm_referer=geoadv…&etext=…) попали в индекс Яндекса.
    "utm_referer", "utm_ya_campaign", "yabizcmpgn", "utm_candidate", "etext",
]

# page_<slug>.html -> alias на сайте. Совпадает с алиасами, которые
# использовались при выкладке подстраниц (история — в DEVLOG).
PAGE_ALIASES = {
    "page_doshkolniki.html": "doshkolniki",
    "page_tseny.html": "tseny",
    "page_mladshie_shkolniki.html": "mladshie-shkolniki",
    "page_podrostki.html": "podrostki",
    "page_reading.html": "reading",
    "page_spotlight_2_klass.html": "spotlight-2-klass",
    "page_spotlight_3_klass.html": "spotlight-3-klass",
    "page_spotlight_4_klass.html": "spotlight-4-klass",
    "page_spotlight_5_klass.html": "spotlight-5-klass",
    "page_grammar.html": "grammar",
    "page_preparation.html": "preparation",
    "page_kursy_v_dolgoprudnom.html": "kursy-v-dolgoprudnom",
    "page_geo_mytishchi.html": "geo/mytishchi",
    "page_geo_moskva.html": "geo/moskva",
    "page_geo_sankt_peterburg.html": "geo/sankt-peterburg",
    "page_geo_novosibirsk.html": "geo/novosibirsk",
    "page_geo_ekaterinburg.html": "geo/ekaterinburg",
    "page_geo_kazan.html": "geo/kazan",
    "page_geo_nizhnij_novgorod.html": "geo/nizhnij-novgorod",
    "page_geo_chelyabinsk.html": "geo/chelyabinsk",
    "page_geo_samara.html": "geo/samara",
    "page_geo_omsk.html": "geo/omsk",
    "page_geo_rostov_na_donu.html": "geo/rostov-na-donu",
    "page_online_zanyatiya.html": "online-zanyatiya",
    "page_podderzhivayushchie_online.html": "podderzhivayushchie-online",
    "page_standartnye_offline.html": "standartnye-offline",
    "page_letnyaya_akademiya.html": "letnyaya-akademiya",
    "page_kontakty.html": "kontakty",
    "page_raspisanie.html": "raspisanie",
    "page_diagnostika.html": "diagnostika",
    "page_nedelya_znakomstva.html": "nedelya-znakomstva",
    "page_policy.html": "policy",
    "page_novosti.html": "novosti",
    "page_vakansii.html": "vakansii",
    "page_oge_anglijskij.html": "oge-anglijskij",
    "page_ege_anglijskij.html": "ege-anglijskij",
    "page_anglijskij_dlya_vzroslyh.html": "anglijskij-dlya-vzroslyh",
    "page_nemeckij_yazyk.html": "nemeckij-yazyk",
    "page_kitajskij_yazyk.html": "kitajskij-yazyk",
    "page_ispanskij_yazyk.html": "ispanskij-yazyk",
    "page_russkij_kak_inostrannyj.html": "russkij-kak-inostrannyj",
    "page_repetitor.html": "repetitor",
    "page_repetitor_nachalnaya_shkola.html": "repetitor-nachalnaya-shkola",
    "page_novosti_so_skolki_let_uchit_anglijskij.html": "novosti-so-skolki-let-uchit-anglijskij",
    "page_novosti_kak_podgotovitsya_k_oge_anglijskij.html": "novosti-kak-podgotovitsya-k-oge-anglijskij",
    "page_novosti_kak_prohodyat_smeny_letnej_akademii.html": "novosti-kak-prohodyat-smeny-letnej-akademii",
    "page_novosti_vtoroj_inostrannyj_yazyk_nemeckij_ili_kitajskij.html": "novosti-vtoroj-inostrannyj-yazyk-nemeckij-ili-kitajskij",
    "page_novosti_anglijskij_letom_kak_ne_poteryat_navyk.html": "novosti-anglijskij-letom-kak-ne-poteryat-navyk",
    "page_novosti_kak_ponyat_uroven_rebenka_pered_uchebnym_godom.html": "novosti-kak-ponyat-uroven-rebenka-pered-uchebnym-godom",
    "page_novosti_zapis_na_novyj_uchebnyj_god_anglijskij_nemeckij_kitajskij.html": "novosti-zapis-na-novyj-uchebnyj-god-anglijskij-nemeckij-kitajskij",
    "page_novosti_yazykovaya_shkola_ili_repetitor_kak_vybrat.html": "novosti-yazykovaya-shkola-ili-repetitor-kak-vybrat",
    "page_novosti_anglijskij_dlya_vzroslyh_s_nulya_s_chego_nachat.html": "novosti-anglijskij-dlya-vzroslyh-s-nulya-s-chego-nachat",
    "page_novosti_lozhnye_druzya_perevodchika_slova_kotorye_obmanyvayut.html": "novosti-lozhnye-druzya-perevodchika-slova-kotorye-obmanyvayut",
    "page_novosti_komu_nuzhen_repetitor_po_anglijskomu_5_priznakov.html": "novosti-komu-nuzhen-repetitor-po-anglijskomu-5-priznakov",
    "page_novosti_otkryt_nabor_na_novyj_uchebnyj_god_2026.html": "novosti-otkryt-nabor-na-novyj-uchebnyj-god-2026",
    "page_novosti_kak_vybrat_programmu_anglijskogo_dlya_rebenka.html": "novosti-kak-vybrat-programmu-anglijskogo-dlya-rebenka",
    "page_novosti_podgotovka_k_novomu_uchebnomu_godu_anglijskij.html": "novosti-podgotovka-k-novomu-uchebnomu-godu-anglijskij",
    "page_novosti_start_novogo_uchebnogo_goda_2026.html": "novosti-start-novogo-uchebnogo-goda-2026",
    "page_vpr_anglijskij.html": "vpr-anglijskij",
    "page_razgovornyj_anglijskij.html": "razgovornyj-anglijskij",
    "page_meropriyatiya.html": "meropriyatiya",
    "page_zhizn_shkoly.html": "zhizn-shkoly",
    "page_vypusknoj_2026.html": "vypusknoj-2026",
    "page_ekskursii.html": "ekskursii",
    "page_prazdniki.html": "prazdniki",
    "page_vesennyaya_akademiya_2026.html": "vesennyaya-akademiya-2026",
    "page_nositel_yazyka.html": "nositel-yazyka",
    "page_otzyvy.html": "otzyvy",
    "page_about.html": "about",
    "page_test_uroven.html": "test-uroven",
    "page_test_gotov_k_shkole.html": "test-gotov-k-shkole",
    "page_test_format.html": "test-format",
    "page_english_words.html": "english-words",
    "page_english_words_zhivotnye.html": "english-words/zhivotnye",
    "page_english_words_eda.html": "english-words/eda",
    "page_english_words_shkola.html": "english-words/shkola",
    "page_english_words_semya.html": "english-words/semya",
    "page_english_words_tsveta.html": "english-words/tsveta",
    "page_english_words_puteshestviya.html": "english-words/puteshestviya",
    "page_english_words_vremya-i-chisla.html": "english-words/vremya-i-chisla",
    "page_english_words_hobbi.html": "english-words/hobbi",
    "page_english_words_priroda.html": "english-words/priroda",
    "page_english_words_prazdniki.html": "english-words/prazdniki",
    "page_blog.html": "blog",
    "page_blog_anglijskij_dlya_detej_3_4_goda.html": "blog-anglijskij-dlya-detej-3-4-goda",
    "page_blog_kak_nauchit_rebenka_chitat_po_anglijski.html": "blog-kak-nauchit-rebenka-chitat-po-anglijski",
    "page_blog_rebenok_ne_ponimaet_anglijskij_v_shkole.html": "blog-rebenok-ne-ponimaet-anglijskij-v-shkole",
    "page_blog_vpr_po_anglijskomu_4_klass.html": "blog-vpr-po-anglijskomu-4-klass",
    "page_blog_razgovornyj_barjer_u_podrostka.html": "blog-razgovornyj-barjer-u-podrostka",
    "page_blog_struktura_oge_po_anglijskomu.html": "blog-struktura-oge-po-anglijskomu",
    "page_blog_gotov_li_rebenok_k_shkole.html": "blog-gotov-li-rebenok-k-shkole",
    "page_blog_onlajn_ili_oflajn_anglijskij.html": "blog-onlajn-ili-oflajn-anglijskij",
    "page_blog_kitajskij_dlya_detej.html": "blog-kitajskij-dlya-detej",
    "page_blog_repetitor_ili_gruppa.html": "blog-repetitor-ili-gruppa",
    "page_blog_kak_vyuchit_anglijskie_slova_bystro.html": "blog-kak-vyuchit-anglijskie-slova-bystro",
    "page_blog_present_simple_dlya_roditelej.html": "blog-present-simple-dlya-roditelej",
    "page_blog_anglijskij_v_5_klasse_chto_zhdat.html": "blog-anglijskij-v-5-klasse-chto-zhdat",
    "page_blog_skolko_stoit_anglijskij_dlya_rebenka.html": "blog-skolko-stoit-anglijskij-dlya-rebenka",
    "page_blog_chtenie_na_anglijskom_s_chego_nachat.html": "blog-chtenie-na-anglijskom-s-chego-nachat",
    "page_blog_kak_vybrat_posobie_po_anglijskomu.html": "blog-kak-vybrat-posobie-po-anglijskomu",
    "page_blog_letnij_intensiv_itogi_i_plany.html": "blog-letnij-intensiv-itogi-i-plany",
    "page_blog_vesennyaya_akademiya_2026_kak_eto_bylo.html": "blog-vesennyaya-akademiya-2026-kak-eto-bylo",
    "page_blog_ekskursii_yu_klinika_pozharnaya_stanciya.html": "blog-ekskursii-yu-klinika-pozharnaya-stanciya",
    "page_blog_halloween_v_foxinburge_kak_eto_bylo.html": "blog-halloween-v-foxinburge-kak-eto-bylo",
    "page_blog_novyj_god_2026_v_foxinburge.html": "blog-novyj-god-2026-v-foxinburge",
    "page_blog_probely_po_anglijskomu.html": "blog-probely-po-anglijskomu",
    "page_blog_oshibki_v_anglijskom_top_15.html": "blog-oshibki-v-anglijskom-top-15",
    "page_blog_audirovanie_kak_nauchitsya_ponimat.html": "blog-audirovanie-kak-nauchitsya-ponimat",
    "page_blog_anglijskij_pered_1_sentyabrya.html": "blog-anglijskij-pered-1-sentyabrya",
    "page_blog_kruzhok_anglijskogo_dlya_doshkolnika.html": "blog-kruzhok-anglijskogo-dlya-doshkolnika",
    "page_blog_anglijskij_letom_progress.html": "blog-anglijskij-letom-progress",
    "page_blog_present_perfect_prostymi_slovami.html": "blog-present-perfect-prostymi-slovami",
    "page_blog_multfilmy_na_anglijskom_po_vozrastam.html": "blog-multfilmy-na-anglijskom-po-vozrastam",
    "page_blog_pesni_na_anglijskom_dlya_detej.html": "blog-pesni-na-anglijskom-dlya-detej",
    "page_blog_domashka_po_anglijskomu_roditel_bez_yazyka.html": "blog-domashka-po-anglijskomu-roditel-bez-yazyka",
    "page_blog_shkola_ili_repetitor_otlichiya.html": "blog-shkola-ili-repetitor-otlichiya",
    "page_blog_anglijskij_dlya_postupleniya_v_gimnaziyu.html": "blog-anglijskij-dlya-postupleniya-v-gimnaziyu",
    "page_blog_kogda_nachinat_gotovitsya_k_oge.html": "blog-kogda-nachinat-gotovitsya-k-oge",
    "page_blog_halloween_rozhdestvo_foxinburg.html": "blog-halloween-rozhdestvo-foxinburg",
}

# Новогодняя cinematic-кампания: отдельные landing pages.
PAGE_ALIASES.update({
    "page_novogodnie_vecherinki.html": "novogodnie-vecherinki",
    "page_santa_vs_grinch.html": "novogodnie-vecherinki/santa-vs-grinch",
    "page_reindeer_party.html": "novogodnie-vecherinki/reindeer-party",
    "page_posledniy_snegopad.html": "novogodnie-vecherinki/posledniy-snegopad",
    "page_novogodnie_vecherinki_6_8_let.html": "novogodnie-vecherinki/6-8-let",
    "page_novogodnie_vecherinki_7_9_let.html": "novogodnie-vecherinki/7-9-let",
    "page_novogodnie_vecherinki_9_11_let.html": "novogodnie-vecherinki/9-11-let",
})

# Новые страницы сессии 2026-09-03: geo + словарь + блог/новости
for _a in [
    "geo/himki", "geo/moskva-sao", "geo/hlebnikovo",
    "english-words/professii", "english-words/odezhda", "english-words/pogoda",
    "english-words/transport", "english-words/dom", "english-words/sport",
    "blog-chto-dolzhen-umet-rebenok-pered-1-klassom", "blog-kak-nauchit-rebenka-chitat-po-slogam",
    "blog-schet-do-20-kak-gotovit-doma", "blog-razvitie-rechi-pered-shkoloj",
    "blog-podgotovka-ruki-k-pismu", "blog-psihologicheskaya-gotovnost-k-shkole",
    "blog-ispanskij-dlya-detej-s-chego-nachat", "blog-kitajskij-s-nulya-tony-i-ieroglify",
    "blog-nemeckij-dlya-shkolnikov", "blog-ispanskij-ili-nemeckij-vtorym-yazykom",
    "blog-kitajskij-dlya-vzroslyh", "blog-ispanskij-dlya-puteshestvij",
    "blog-probely-po-anglijskomu-5-klass", "blog-probely-po-russkomu-3-klass",
    "blog-anglijskij-s-nositelem-kogda-nuzhen", "blog-vtoroj-inostrannyj-kogda-nachinat",
    "blog-kak-vybrat-kruzhok-rebenku", "blog-repetitor-nachalnoj-shkoly-kogda-nuzhen",
    "blog-kak-ne-poteryat-anglijskij-v-techenie-goda", "blog-god-podgotovki-k-ege-plan",
    "novosti-1-sentyabrya-v-parke-2026", "novosti-raspisanie-na-sentyabr-2026",
    "novosti-novye-gruppy-2026", "novosti-dognat-programmu-posle-leta",
    "novosti-nabor-2026-2027", "novosti-akciya-privedi-druga",
    "novosti-den-otkrytyh-dverej-sentyabr-2026", "novosti-raspisanie-osen-2026",
    "novosti-itogi-oge-ege-2026",
    "blog-kak-vybrat-shkolu-anglijskogo-v-dolgoprudnom",
    "blog-podgotovka-k-shkole-v-dolgoprudnom-obzor",
    "blog-my-level-uchebniki", "blog-present-simple-detyam",
    "blog-vozrast-na-anglijskom", "blog-probely-po-anglijskomu-3-klass",
    "blog-probely-po-anglijskomu-6-klass", "blog-probely-po-anglijskomu-8-klass",
    "blog-anglijskij-cherez-igru", "blog-anglijskij-vzroslomu-s-nulya",
    "blog-bally-ege-anglijskij", "blog-bally-oge-anglijskij",
    "blog-bilingvizm", "blog-chto-dolzhen-znat-pervoklassnik",
    "blog-chto-takoe-vpr", "blog-dvojka-po-anglijskomu",
    "blog-effektivnost-onlajn", "blog-ege-anglijskij-komu-nuzhen",
    "blog-ege-na-80-ballov", "blog-ege-za-god",
    "blog-esse-ege-anglijskij", "blog-gruppa-ili-individualno",
    "blog-hsk-ekzamen", "blog-kak-podgotovit-k-vpr",
    "blog-kak-priuchit-rebenka", "blog-kak-vybrat-repetitora",
    "blog-kak-zagovorit-po-anglijski", "blog-kak-zainteresovat-podrostka",
    "blog-kitajskij-ili-anglijskij", "blog-kogda-vpr-2026",
    "blog-kriterii-oge-anglijskij", "blog-nauchit-rebenka-chitat",
    "blog-nemeckij-ili-francuzskij", "blog-nuzhen-li-ege-anglijskij",
    "blog-oge-za-god", "blog-podrostok-ne-hochet-anglijskij",
    "blog-ponimayu-no-ne-govoryu", "blog-pozdno-li-uchit-anglijskij",
    "blog-razmer-gruppy", "blog-skolko-vremeni-uchit-anglijskij",
    "blog-slozhno-li-kitajskij", "blog-slozhno-li-sdat-oge",
    "blog-so-skolki-let-nemeckij-ili-kitajskij-vtoroj", "blog-struktura-oge-anglijskij",
    "blog-struktura-vpr-anglijskij", "blog-struktura-ege-anglijskij",
    "blog-ustnaya-chast-oge", "blog-ustnaya-chast-ege",
    "blog-vpr-zadaniya", "blog-yazykovoj-barer",
    "blog-zachem-uchit-nemeckij",
    "blog-mne-10-let-na-anglijskom", "blog-v-kakom-klasse-prohodyat-present-simple",
    "blog-urok-anglijskogo-dlya-malyshej-3-4-goda", "blog-probely-po-anglijskomu-2-klass",
    "blog-probely-po-anglijskomu-4-klass", "blog-probely-po-anglijskomu-7-klass",
    "blog-probely-po-anglijskomu-9-klass", "blog-past-simple-detyam",
    "blog-future-simple-detyam", "blog-present-continuous-detyam",
    "blog-anglijskij-alfavit-dlya-detej",
    "blog-repetitor-ili-kursy", "blog-slova-po-temam",
    "blog-frazy-na-anglijskom-dlya-detej", "blog-anglijskij-dlya-puteshestvij",
    "blog-nemeckij-s-nulya", "blog-anglijskij-dlya-pensionerov",
    "blog-anglijskij-dlya-raboty-i-pereezda", "blog-podgotovka-k-shkole-matematika-i-gramota",
    "blog-anglijskij-po-vozrastam", "geo/lobnya",
    "blog-probely-po-russkomu-4-klass", "blog-schot-na-anglijskom",
    "blog-anglijskij-dlya-studentov", "blog-anglijskij-na-kanikulah",
    "blog-so-skolki-let-anglijskij", "blog-vremena-dlya-shkolnikov",
    "blog-kak-uchit-slova", "blog-oshibki-oge",
    "blog-kak-proverit-uroven",
    "blog-10-minut-v-den", "blog-audirovanie-ege",
    "blog-kak-vybrat-kursy", "blog-nositel-ili-ne-nositel",
    "blog-grammatika-prosto", "blog-skolko-slov-shkolniku",
    "geo/vodniki", "geo/pavelcevo", "geo/vinogradovo", "geo/hovrino",
    "probnoe-zanyatie", "russkij-i-matematika",
    "geo/novaya-dacha", "geo/sheremetevskij",
    "blog-oge-s-nulya", "blog-kartochki-anglijskij", "blog-leksika-ege",
    "blog-slova-semya-5-7-klass", "blog-vpr-anglijskij-5-klass",
    "blog-transkripciya-dlya-detej", "blog-razgovornyj-klub-anglijskij",
    "novosti-nabor-onlajn-anglijskij-rossiya",
    "blog-onlajn-anglijskij-dlya-detej-s-5-let",
    "blog-my-level-get-involved-onlajn",
    "blog-onlajn-diagnostika-anglijskogo",
    "blog-kak-vybrat-onlajn-shkolu-anglijskogo",
    "blog-rki-s-chego-nachat",
    "novosti-rki-russkij-kak-inostrannyj",
    "blog-onlajn-repetitor-ili-onlajn-shkola",
    "blog-skolko-stoyat-onlajn-zanyatiya-anglijskim",
    "blog-otzyvy-ob-onlajn-shkolah-anglijskogo",
    "blog-onlajn-anglijskij-chasovye-poyasa",
    "blog-motivaciya-rebenka",
    "blog-nyanya-s-anglijskim",
    "blog-rebenok-stesnyaetsya",
    "blog-samouchitel-detyam",
    "blog-anglijskij-v-detskom-sadu",
    "blog-test-gotovnosti-k-shkole-onlajn",
    "blog-onlajn-anglijskij-dlya-vzroslyh",
    "blog-kak-prohodit-urok-onlajn",
    "blog-onlajn-bezopasnost-rebenka",
    "blog-onlajn-letnij-intensiv-dlya-shkolnikov",
    "blog-onlajn-russkij-kak-inostrannyj",
    "blog-onlajn-nemeckij-dlya-detej",
    "blog-onlajn-kitajskij-dlya-shkolnikov",
    "blog-onlajn-podgotovka-k-oge-anglijskij",
    "blog-onlajn-ekrannoe-vremya",
    "blog-probely-po-anglijskomu-10-klass",
    "blog-probely-po-anglijskomu-11-klass",
    "novosti-chleny-tpp-moskovskoj-oblasti",
    "novosti-programma-v-navigatore-i-zapis-cherez-gosuslugi",
    "blog-zapis-cherez-gosuslugi-i-navigator",
]:
    PAGE_ALIASES["page_" + _a.replace("/", "_").replace("-", "_") + ".html"] = _a

import pages_wave35 as _w35
import pages_wave37 as _w37
import pages_wave38 as _w38
import pages_wave39 as _w39
import pages_wave40 as _w40
import pages_wave43 as _w43
PAGE_ALIASES.update(_w43.FILES)
import pages_wave44 as _w44
PAGE_ALIASES.update(_w44.FILES)
import pages_wave45 as _w45
PAGE_ALIASES.update(_w45.FILES)
import parent_lessons
PAGE_ALIASES.update(parent_lessons.FILES)
for _a in _w40.ALIASES:
    PAGE_ALIASES["page_" + _a.replace("-", "_") + ".html"] = _a
for _a in _w39.ALIASES:
    PAGE_ALIASES["page_" + _a.replace("/", "_").replace("-", "_") + ".html"] = _a
for _a in _w38.ALIASES:
    PAGE_ALIASES["page_" + _a.replace("/", "_").replace("-", "_") + ".html"] = _a
for _a in _w37.ALIASES:
    PAGE_ALIASES["page_" + _a.replace("/", "_").replace("-", "_") + ".html"] = _a
for _a in _w35.ALIASES:
    PAGE_ALIASES["page_" + _a.replace("/", "_").replace("-", "_") + ".html"] = _a

# Статьи уже несут собственную Article+BreadcrumbList JSON-LD внутри себя
# (article_jsonld() в build_subpages.py) — им из seo_schema/ ничего не
# добавляем, чтобы не задвоить разметку.
ARTICLE_ALIASES = {a for a in PAGE_ALIASES.values() if a.startswith(("novosti-", "blog-"))} | set(_w35.ALIASES) | set(_w37.ALIASES) | set(_w39.ALIASES)

# alias -> список файлов seo_schema/ (кроме sitewide org_localbusiness.html,
# который идёт на каждую страницу). Взято из seo_schema/DEPLOY_MAP.md.
SCHEMA_MAP = {
    "reading": ["course_reading.html", "breadcrumb_reading.html"],
    "grammar": ["course_grammar.html", "breadcrumb_grammar.html"],
    "preparation": ["course_preparation.html", "breadcrumb_preparation.html"],
    "letnyaya-akademiya": ["course_letnyaya-akademiya.html", "breadcrumb_letnyaya-akademiya.html"],
    "kontakty": ["breadcrumb_kontakty.html"],
    "doshkolniki": ["breadcrumb_doshkolniki.html"],
    "mladshie-shkolniki": ["breadcrumb_mladshie-shkolniki.html"],
    "podrostki": ["breadcrumb_podrostki.html"],
    "online-zanyatiya": ["course_online-zanyatiya.html", "breadcrumb_online-zanyatiya.html"],
    "russkij-kak-inostrannyj": ["course_russkij-kak-inostrannyj.html", "breadcrumb_russkij-kak-inostrannyj.html"],
    "podderzhivayushchie-online": ["breadcrumb_podderzhivayushchie-online.html"],
    "standartnye-offline": ["breadcrumb_standartnye-offline.html"],
    "novosti": ["breadcrumb_novosti.html"],
    "vakansii": ["breadcrumb_vakansii.html"],
    "oge-anglijskij": ["course_oge-anglijskij.html", "breadcrumb_oge-anglijskij.html"],
    "ege-anglijskij": ["course_ege-anglijskij.html", "breadcrumb_ege-anglijskij.html"],
    "anglijskij-dlya-vzroslyh": ["course_anglijskij-dlya-vzroslyh.html", "breadcrumb_anglijskij-dlya-vzroslyh.html"],
    "nemeckij-yazyk": ["course_nemeckij-yazyk.html", "breadcrumb_nemeckij-yazyk.html"],
    "kitajskij-yazyk": ["course_kitajskij-yazyk.html", "breadcrumb_kitajskij-yazyk.html"],
    "ispanskij-yazyk": ["course_ispanskij-yazyk.html", "breadcrumb_ispanskij-yazyk.html"],
    "repetitor": ["course_repetitor.html", "breadcrumb_repetitor.html"],
    "repetitor-nachalnaya-shkola": ["course_repetitor-nachalnaya-shkola.html", "breadcrumb_repetitor-nachalnaya-shkola.html"],
    "tseny": ["breadcrumb_tseny.html"],
    # vpr-anglijskij / razgovornyj-anglijskij / otzyvy / about несут
    # Course/WebPage + BreadcrumbList инлайн в контенте (extra_jsonld в
    # build_subpages.py) — файлы seo_schema/ в той сессии не создавались,
    # поэтому здесь записей нет.
}
INDEX_SCHEMA = ["faq.html"]

# Новые статьи этой сессии не были на живом сайте -> нет записи в
# seo_meta_live.json. Title/description для них уже заданы в самом
# генераторе (NEWS_POST_*["title"/"description"]) — здесь не дублируем
# вручную, а достаём прямо из HTML (<h1>/шапка статьи), см. extract_article_meta().
NEWS_ALIAS_TITLES_FALLBACK = True


def read(fname: str) -> str:
    with open(os.path.join(DIR, fname), "r", encoding="utf-8") as f:
        return f.read()


def read_schema(fname: str) -> str:
    with open(os.path.join(DIR, "seo_schema", fname), "r", encoding="utf-8") as f:
        return f.read()


def crumbs_nav_html(items: list) -> str:
    """Видимые хлебные крошки с микроразметкой Schema.org (сессия 62).
    items: [(name, url|None), ...] — последний пункт без ссылки."""
    lis = []
    for i, (name, url) in enumerate(items):
        pos = f'<meta itemprop="position" content="{i + 1}">'
        if url:
            inner = (f'<a itemprop="item" href="{url}">'
                     f'<span itemprop="name">{name}</span></a>' + pos)
        else:
            inner = f'<span itemprop="name">{name}</span>' + pos
        lis.append('<li itemprop="itemListElement" itemscope '
                   'itemtype="https://schema.org/ListItem">' + inner + '</li>')
    return ('<nav class="fxb-breadcrumbs" aria-label="Хлебные крошки">'
            '<ol itemscope itemtype="https://schema.org/BreadcrumbList">'
            + "".join(lis) + '</ol></nav>')


def crumbs_from_schema_files(fnames: list) -> list | None:
    """Достаёт пункты BreadcrumbList из seo_schema/breadcrumb_*.html."""
    for fname in fnames:
        if "breadcrumb" not in fname:
            continue
        m = re.search(r"<script[^>]*>(.*?)</script>", read_schema(fname), re.S)
        if not m:
            continue
        try:
            d = json.loads(m.group(1))
        except ValueError:
            continue
        if d.get("@type") == "BreadcrumbList":
            items = [(el.get("name", ""), el.get("item"))
                     for el in d.get("itemListElement", [])]
            if items:
                items[-1] = (items[-1][0], None)
            return items
    return None


# Self-hosted Montserrat (сессия 47): вместо блокирующих <link> на
# fonts.googleapis.com во всех шаблонах — @font-face инлайном в <head>
# каждой страницы. Файлы — variable font (кириллица 21 КБ, латиница 35 КБ)
# в assets/fonts/, копируются в dist вместе с assets/.
# html,body{margin:0} — убирает белую рамку 8px (стандартный отступ браузера)
# по краям экрана на компьютере и телефоне: фон блоков уходит в края (26.10.2026).
# overflow-x:clip — декоративные свечения (.fxb-glow) не распирают страницу вбок
# на телефоне; в отличие от hidden, clip не ломает position:sticky (проверено).
FONT_FACE_STYLE = ("<style>html,body{margin:0;padding:0;overflow-x:clip}" + read("assets/fonts/montserrat.css")
                   + "</style>")


def iso_duration_seconds(iso: str) -> int | None:
    """PT1M34S → 94. Video-sitemap требует длительность в секундах,
    тогда как schema.org VideoObject — в формате ISO 8601."""
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m or not any(m.groups()):
        return None
    h, mi, s = (int(x) if x else 0 for x in m.groups())
    return h * 3600 + mi * 60 + s


def video_sitemap(pages: list[tuple[str, str]]) -> tuple[str, int]:
    """sitemap-video.xml из VideoObject-разметки собранных страниц.

    Источник намеренно один и тот же — JSON-LD, который уже стоит на
    странице: так карта видео не может разойтись с разметкой. Ролики без
    обязательных для Google полей (thumbnail_loc/title/description/
    content_loc) в карту не попадают — неполная запись всё равно была бы
    отклонена.
    """
    def esc(s: str) -> str:
        return (s.replace("&", "&amp;").replace("<", "&lt;")
                 .replace(">", "&gt;").replace('"', "&quot;"))

    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">']
    total = 0
    for loc, html in pages:
        entries = []
        for raw in re.findall(
                r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue
            for item in (data if isinstance(data, list) else [data]):
                if not isinstance(item, dict) or item.get("@type") != "VideoObject":
                    continue
                need = (item.get("thumbnailUrl"), item.get("name"),
                        item.get("description"), item.get("contentUrl"))
                if not all(need):
                    continue
                thumb, name, desc, content = need
                fields = [f"      <video:thumbnail_loc>{esc(thumb)}</video:thumbnail_loc>",
                          f"      <video:title>{esc(name)}</video:title>",
                          f"      <video:description>{esc(desc)}</video:description>",
                          f"      <video:content_loc>{esc(content)}</video:content_loc>"]
                secs = iso_duration_seconds(item.get("duration", ""))
                if secs:
                    fields.append(f"      <video:duration>{secs}</video:duration>")
                if item.get("uploadDate"):
                    fields.append("      <video:publication_date>"
                                  f"{esc(item['uploadDate'])}</video:publication_date>")
                fields.append("      <video:family_friendly>"
                              f"{'yes' if item.get('isFamilyFriendly', True) else 'no'}"
                              "</video:family_friendly>")
                entries.append("    <video:video>\n" + "\n".join(fields)
                               + "\n    </video:video>")
        if entries:
            total += len(entries)
            out.append(f"  <url><loc>{esc(loc)}</loc>\n"
                       + "\n".join(entries) + "\n  </url>")
    out.append("</urlset>")
    return "\n".join(out) + "\n", total


def extract_article_meta(html: str) -> tuple[str | None, str | None]:
    """Для новых статей без записи в seo_meta_live.json: title из <h1>,
    description — из уже встроенного в страницу Article JSON-LD (та же
    строка, что задана в NEWS_POST_*["description"] в build_subpages.py),
    а не угадывается по первому абзацу тела."""
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    title = re.sub(r"<[^>]+>", "", h1.group(1)).strip() if h1 else None
    # Сначала — description из JSON-LD статьи/страницы; VideoObject/ImageObject
    # (медиаблоки волны 41) пропускаем, иначе мета берётся из подписи к видео.
    desc = None
    skip = {"VideoObject", "ImageObject", "BreadcrumbList", "FAQPage", "Question", "Answer"}
    for blk in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        try:
            data = json.loads(blk)
        except Exception:
            continue
        for obj in (data if isinstance(data, list) else data.get("@graph", [data]) if isinstance(data, dict) else []):
            if not isinstance(obj, dict):
                continue
            typ = obj.get("@type")
            typs = set(typ) if isinstance(typ, list) else {typ}
            if typs & skip or not obj.get("description"):
                continue
            desc = obj["description"]
            break
        if desc:
            break
    if not desc:
        for m in re.finditer(r'"description":\s*"((?:[^"\\]|\\.)*)"', html):
            ctx = html[max(0, m.start() - 400):m.start()]
            if "VideoObject" in ctx or "ImageObject" in ctx:
                continue
            desc = json.loads(f'"{m.group(1)}"')
            break
    return title, desc


def build_head(alias: str, title: str, description: str, canonical: str, noindex: bool, extra_schema: list[str], og_type: str = "website") -> str:
    robots = "noindex,nofollow" if noindex else "index,follow"
    # Волна 12: у 30 статей — фирменная иллюстрация вместо общей og-заглушки
    if alias in WAVE12_FIGURES:
        og_image = f"{SITE}/article-images/{alias}.webp"
    else:
        og_image = f"{SITE}/assets/og-cover.png"
    parts = [
        '<meta charset="UTF-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        PRELOADER_HEAD if startup_splash.blocking_preloader_enabled(alias) else "",
        FONT_FACE_STYLE,
        '<link rel="preload" href="/assets/fonts/montserrat-cyrillic.woff2" as="font" type="font/woff2" crossorigin>',
        '<link rel="preload" href="/assets/fonts/montserrat-latin.woff2" as="font" type="font/woff2" crossorigin>',
        # ранние соединения к нашим поддоменам: LMS CMS API и чат-бот (сессия 61)
        '<link rel="preconnect" href="https://lms.dymova-english.ru" crossorigin>',
        '<link rel="dns-prefetch" href="https://lms.dymova-english.ru">',
        '<link rel="preconnect" href="https://bot.dymova-english.ru" crossorigin>',
        '<link rel="dns-prefetch" href="https://bot.dymova-english.ru">',
        '<link rel="icon" type="image/png" href="/favicon.png">',
        f"<title>{title}</title>",
        f'<meta name="description" content="{description}">',
        # canonical/og:url опускаем, если canonical пуст (404.html — отдаётся с любого URL)
        *([f'<link rel="canonical" href="{canonical}">'] if canonical else []),
        f'<meta name="robots" content="{robots}">',
        # подтверждение владения сайтом для Яндекс.Вебмастера (сессия 47)
        '<meta name="yandex-verification" content="c08742055e803bc5">',
        # подтверждение владения для Google Search Console (сессия 59)
        '<meta name="google-site-verification" content="ZvzgMgWANwISH6Ke2ApOXh6a-KjCxK-RQPrmjerGoOs">',
        f'<meta property="og:title" content="{title}">',
        f'<meta property="og:description" content="{description}">',
        *([f'<meta property="og:url" content="{canonical}">'] if canonical else []),
        f'<meta property="og:type" content="{og_type}">',
        '<meta property="og:locale" content="ru_RU">',
        '<meta property="og:site_name" content="Языковая школа Фоксинбург">',
        f'<meta property="og:image" content="{og_image}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:image" content="{og_image}">',
        read_schema("org_localbusiness.html"),
    ]
    for fname in extra_schema:
        parts.append(read_schema(fname))
    return "\n".join(parts)


# WOW-эффекты (prototype/wow/) — scroll-reveal, магнитные кнопки, tilt,
# параллакс — подключаются на всех страницах перед </body>.
# 3D-маскот Фокси (prototype/mascot/): ригнутая модель с 17 клипами
# (сессия 41) — ходит по нижней кромке, реагирует на скорость скролла,
# курсор и CTA. three.js и GLB грузятся ПОСЛЕ load + requestIdleCallback.
# (сессия 52: снимали по недоразумению — владелец вернул: «он не мешает».)
# ВАЖНО: importmap обязан идти раньше первого <script type="module"> —
# поэтому он вынесен в MASCOT_IMPORTMAP (самое начало <body>).
# Чат-виджет Фокси (бот, POST /api/chat) — на всех страницах, правый нижний угол.
# Cookie-согласие (wow/foxi-consent.js) — баннер с localStorage + событие
# 'fxb-consent' (сессия 46). С 14.09.2026 согласием управляется не вся
# аналитика, а расширенная часть: вебвизор, карта кликов и GA4. Базовая
# обезличенная Метрика работает всегда — подробный разбор в шапке
# wow/foxi-analytics.js.
WOW_SNIPPET = (
    '<link rel="stylesheet" href="/wow/foxi-wow.css">\n'
    '<script type="module" src="/wow/foxi-wow.js?v=20261029spook2"></script>\n'
    "<script>window.FOXI_CONFIG={modelUrl:'/mascot/foxi-rigged.glb'};</script>\n"
    '<script type="module" src="/mascot/mascot.js"></script>\n'
)
COMMON_WIDGETS = (
    '<link rel="stylesheet" href="/wow/foxi-consent.css">\n'
    '<link rel="stylesheet" href="/wow/foxi-lead-modal.css?v=20261223">\n'
    '<script src="/wow/foxi-lead-modal.js?v=20261224geo" defer></script>\n'
    '<script src="https://bot.dymova-english.ru/widget/foxi.js?v=20261013b" defer></script>\n'
    # Аналитика: базовая Метрика 109945462 стартует сразу, вебвизор, карта
    # кликов и GA4 — по согласию fxb-consent. Порядок важен: этот файл должен
    # идти РАНЬШЕ foxi-consent.js, иначе тот успеет разослать announce()
    # сохранённого выбора до того, как мы подпишемся на событие.
    '<script src="/wow/foxi-analytics.js?v=leadack1" defer></script>\n'
    '<script src="/wow/foxi-consent.js" defer></script>\n'
    # noscript-пиксель: робот Метрики / клиенты без JS видят счётчик
    # (без него code_status часто CS_ERR_UNKNOWN).
    '<noscript><div><img src="https://mc.yandex.ru/watch/109945462" '
    'style="position:absolute;left:-9999px;" alt="" /></div></noscript>'
)

# ATMOS (сессия 58): единая «кинематографичная» атмосфера внутренних страниц —
# те же WebGL-чернила в hero, след за указателем, cursor-glow, glass-карточки.
# Подключается ТОЛЬКО на внутренних страницах: у главной своя встроенная
# fluid-система, и она не меняется. Цвет glow — data-fxb-glow на #fxb-page.
ATMOS_SNIPPET = (
    '<link rel="stylesheet" href="/wow/foxi-atmos.css?v=20260930">\n'
    '<script src="/wow/foxi-atmos.js" defer></script>'
)


# Заставка-прелоадер (сессия 46, v2.1): РИГНУТЫЙ 3D-Фокси (/mascot/foxi-rigged.glb,
# клип Big_Wave_Hello) машет над полосой загрузки. Статичного webp-фолбэка НЕТ
# (запрос владельца: «только живой») — пока модель грузится, на градиенте
# просто текст и полоса; canvas плавно проявляется при готовности модели.
# Раскладка: крупная надпись «Языковая школа Фоксинбург» сверху, под ней
# маскот, ниже — полоса загрузки; фон — многослойный брендовый градиент
# с жёлтым/оранжевым свечением. Критический CSS инлайном в <head> первым,
# оверлей и скрипты — первыми в <body>: никакой белой вспышки. Прогресс —
# rAF до 90%, скрытие: window.load И (3D готов ИЛИ прошло 5 с), мин. показ
# 1.2 с, принудительно через 8 с; reduced-motion — без анимаций и ожидания 3D.
# Если GLB пришёл после скрытия заставки — 3D-сцену не стартуем (экономим CPU).
PRELOADER_HEAD = (
    "<style>"
    "#fxb-splash{position:fixed;inset:0;z-index:99999;display:grid;place-items:center;"
    "background:"
    "radial-gradient(120% 90% at 50% 26%,rgba(252,249,81,.13) 0%,rgba(252,249,81,0) 55%),"
    "radial-gradient(100% 80% at 82% 92%,rgba(238,115,73,.2) 0%,rgba(238,115,73,0) 60%),"
    "linear-gradient(135deg,#241a36 0%,#392852 42%,#662d92 78%,#7b4fc0 100%);"
    "transition:opacity .5s ease,visibility .5s}"
    "#fxb-splash::after{content:'';position:absolute;inset:0;pointer-events:none;"
    "background:radial-gradient(60% 45% at 50% 34%,rgba(252,249,81,.1) 0%,rgba(252,249,81,0) 70%);"
    "animation:fxbSplashGlow 3.2s ease-in-out infinite}"
    "@keyframes fxbSplashGlow{0%,100%{opacity:.5}50%{opacity:1}}"
    "#fxb-splash.fxb-splash-done{opacity:0;visibility:hidden;pointer-events:none}"
    ".fxb-splash-inner{position:relative;display:flex;flex-direction:column;align-items:center;gap:16px;padding:24px;text-align:center}"
    ".fxb-splash-brand{font-family:'Montserrat',system-ui,-apple-system,sans-serif;font-weight:700;"
    "font-size:clamp(24px,4.6vw,34px);letter-spacing:.03em;color:rgba(255,255,255,.95);"
    "text-shadow:0 2px 18px rgba(0,0,0,.35)}"
    ".fxb-splash-brand b{font-weight:800;color:#fcf951}"
    ".fxb-splash-stage{position:relative;width:220px;height:210px}"
    ".fxb-splash-3d{position:absolute;inset:0;width:220px;height:210px;opacity:0;transition:opacity .5s ease;"
    "filter:drop-shadow(0 14px 30px rgba(0,0,0,.35))}"
    ".fxb-splash-3d-on .fxb-splash-3d{opacity:1}"
    ".fxb-splash-bar{width:220px;height:7px;border-radius:99px;background:rgba(255,255,255,.16);overflow:hidden;"
    "box-shadow:0 2px 12px rgba(0,0,0,.25)}"
    ".fxb-splash-bar span{display:block;height:100%;width:0;border-radius:99px;"
    "background:linear-gradient(90deg,#fcf951,#c24712);transition:width .25s ease;"
    "animation:fxbSplashBar 1.9s ease-out forwards}"
    "@keyframes fxbSplashBar{0%{width:0}60%{width:55%}100%{width:88%}}"
    "@media (prefers-reduced-motion:reduce){"
    "#fxb-splash::after{animation:none}.fxb-splash-bar span{animation:none;width:60%}}"
    "</style>"
    # three.js вендорен локально (prototype/mascot/vendor, min-сборки) — без задержек на CDN;
    # modulepreload начинает качать модули сразу, fetch в <head> — GLB,
    # поэтому живой Фокси появляется практически сразу с началом загрузки
    # (дублирующий prefetch draco-wasm убран в сессии 52 — wasm грузит сам DRACOLoader)
    '<link rel="modulepreload" href="/mascot/vendor/three/build/three.module.min.js">'
    '<link rel="modulepreload" href="/mascot/vendor/three/build/three.core.min.js">'
    '<link rel="modulepreload" href="/mascot/vendor/three/examples/jsm/loaders/GLTFLoader.js">'
    '<link rel="modulepreload" href="/mascot/vendor/three/examples/jsm/loaders/DRACOLoader.js">'
    "<script>window.__fxbPre={"
    "glb:fetch('/mascot/foxi-splash.glb').then(function(r){return r.arrayBuffer();}).catch(function(){return null;})"
    "};</script>"
)

MASCOT_IMPORTMAP = (
    '<script type="importmap">{"imports":{'
    '"three":"/mascot/vendor/three/build/three.module.min.js",'
    '"three/addons/":"/mascot/vendor/three/examples/jsm/"'
    "}}</script>\n"
)

PRELOADER_BODY = MASCOT_IMPORTMAP + (
    '<div id="fxb-splash" aria-hidden="true">'
    '<div class="fxb-splash-inner">'
    '<div class="fxb-splash-brand">Языковая школа <b>Фоксинбург</b></div>'
    '<div class="fxb-splash-stage">'
    '<canvas class="fxb-splash-3d" width="220" height="210"></canvas>'
    "</div>"
    '<div class="fxb-splash-bar"><span></span></div>'
    "</div></div>\n"
    "<noscript><style>#fxb-splash{display:none}</style></noscript>\n"
    # прогресс и скрытие — обычный скрипт, работает даже при недоступном CDN
    "<script>(function(){var s=document.getElementById('fxb-splash');if(!s)return;"
    "var bar=s.querySelector('.fxb-splash-bar span'),t0=performance.now(),done=false,loaded=false;"
    "var rm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;"
    "var MIN=rm?0:900,WAIT3D=rm?0:1500,MAX=3500;"
    "function pct(v){if(bar)bar.style.width=v+'%';}"
    "function tick(){if(done)return;var t=(performance.now()-t0)/1800;"
    "pct(Math.min(90,Math.round(t*90)));if(t<1)requestAnimationFrame(tick);}"
    "requestAnimationFrame(tick);"
    "function tryHide(){if(done||!loaded)return;"
    "if(!window.__fxb3dReady&&performance.now()-t0<WAIT3D)return;done=true;pct(100);"
    "var wait=Math.max(0,MIN-(performance.now()-t0));"
    "setTimeout(function(){s.classList.add('fxb-splash-done');"
    "setTimeout(function(){if(window.__fxbSplashStop)window.__fxbSplashStop();"
    "s.parentNode&&s.parentNode.removeChild(s);},600);},wait);}"
    "window.addEventListener('load',function(){loaded=true;tryHide();});"
    "document.addEventListener('fxb-splash-3d-ready',tryHide);"
    "setTimeout(function(){loaded=true;tryHide();},MAX);})();</script>\n"
    # ригнутый Фокси — модуль; GLB уже летит с <head> (__fxbPre.glb) — берём буфер
    # через loader.parse, а не ждём повторную загрузку; three.js локальный (vendor)
    "<script type=\"module\">"
    "try{"
    "const THREE=await import('three');"
    "const{GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');"
    "const{DRACOLoader}=await import('three/addons/loaders/DRACOLoader.js');"
    "const stage=document.querySelector('.fxb-splash-stage');"
    # сеть слишком медленная: заставка уже скрыта, пока качались модули — тихо выходим
    "if(!stage)throw new Error('splash-already-hidden');"
    "const canvas=stage.querySelector('.fxb-splash-3d');"
    "const renderer=new THREE.WebGLRenderer({canvas,alpha:true,antialias:true});"
    "renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));"
    "renderer.setSize(220,210,false);"
    "const scene=new THREE.Scene();"
    "const camera=new THREE.PerspectiveCamera(40,220/210,0.1,50);"
    "camera.position.set(0,1.0,3.2);camera.lookAt(0,0.85,0);"
    "scene.add(new THREE.HemisphereLight(0xffffff,0xd9c8ff,1.05));"
    "const dl=new THREE.DirectionalLight(0xffffff,1.4);dl.position.set(2,4,3);scene.add(dl);"
    "const draco=new DRACOLoader().setDecoderPath('/mascot/vendor/draco/');"
    "const loader=new GLTFLoader().setDRACOLoader(draco);"
    "const onReady=(gltf)=>{"
    "window.__fxb3dReady=true;"
    # заставка уже скрылась (медленная сеть) — сцену не стартуем, цикл не крутим
    "if(!document.getElementById('fxb-splash'))return;"
    "const model=gltf.scene;"
    "const box=new THREE.Box3().setFromObject(model);"
    "const c=box.getCenter(new THREE.Vector3());"
    "model.position.x-=c.x;model.position.z-=c.z;model.position.y-=box.min.y;"
    "const size=box.getSize(new THREE.Vector3());"
    "const body=new THREE.Group();body.add(model);"
    "body.scale.setScalar(1.7/Math.max(size.y,0.001));"
    "scene.add(body);"
    "const mixer=new THREE.AnimationMixer(model);"
    "const clips={};for(const cl of gltf.animations)clips[cl.name]=mixer.clipAction(cl);"
    "(clips['Big_Wave_Hello']||Object.values(clips)[0]).play();"
    "const clock=new THREE.Clock();"
    "renderer.setAnimationLoop(()=>{mixer.update(clock.getDelta());renderer.render(scene,camera);});"
    "window.__fxbSplashStop=()=>renderer.setAnimationLoop(null);"
    "stage.classList.add('fxb-splash-3d-on');"
    "document.dispatchEvent(new Event('fxb-splash-3d-ready'));"
    "};"
    "const pre=(window.__fxbPre&&window.__fxbPre.glb)||Promise.resolve(null);"
    "const onErr=(e)=>{try{window.__fxb3dError=[String((e&&e.message)||e),Object.prototype.toString.call(e),e&&e.type,e&&e.error].join('|');}catch(_){window.__fxb3dError='unserializable';}};"
    "pre.then((buf)=>{"
    "if(buf)loader.parse(buf,'/mascot/',onReady,onErr);"
    "else loader.load('/mascot/foxi-splash.glb',onReady,undefined,onErr);"
    "}).catch(onErr);"
    "}catch(e){window.__fxb3dError=String((e&&e.message)||e);}</script>"
)


# Второй слой WOW (26.10.2026): объёмные кнопки, заголовки по словам, 3D-вход
# карточек, параллакс фото, раскрытие разделов, счётчики, курсор. Только на
# главной. Правило владельца: вёрстку, тексты, цвета и маскота НЕ меняет —
# только анимирует. Идёт ПОСЛЕ foxi-wow.js (перехватывает его h2-reveal).
MOTION_SNIPPET = (
    '<link rel="stylesheet" href="/wow/foxi-motion.css?v=20261026b">\n'
    '<script src="/wow/foxi-motion.js?v=20261029a" defer></script>\n'
    # Осеннее украшение (листья, тыквы, паутина, паучки; картинки из Meshy).
    # Само включается 15.10–31.10, вне сезона ничего не грузит, кроме этих 2 файлов.
    '<link rel="stylesheet" href="/wow/foxi-autumn.css?v=20261026c">\n'
    '<script src="/wow/foxi-autumn.js?v=20261101a" defer></script>\n'
    # Новогоднее оформление: снег и фирменные сезонные декорации главной.
    '<link rel="stylesheet" href="/wow/foxi-winter.css?v=20261203d">\n'
    '<script src="/wow/foxi-winter.js?v=20261203d" defer></script>'
)


def wrap_page(alias: str, content: str, shapka: str, footer: str, meta: dict, noindex: bool) -> str:
    christmas_story = "/" + alias in christmas_campaign.CAMPAIGN_ROUTES.values()
    title = meta.get("title") or f"{alias} — Фоксинбург"
    description = meta.get("description") or ""
    # пустая строка = явное «без canonical» (404); отсутствие ключа = дефолт SITE/alias
    canonical = meta["canonical"] if "canonical" in meta else f"{SITE}/{alias}"
    extra_schema = INDEX_SCHEMA if alias == "index" else SCHEMA_MAP.get(alias, [])
    og_type = "website"
    if alias in ARTICLE_ALIASES:
        extra_schema = []  # уже есть собственная Article+BreadcrumbList
        og_type = "article"
    head = build_head(alias, title, description, canonical, noindex, extra_schema, og_type)
    # foxi-atmos (параллакс-атмосфера на подстраницах) — в <head>, а не в конце
    # body (аудит 85: stylesheet в body задерживал отрисовку и перестраивал стили)
    if alias != "index" and "foxi-hub-v2" not in content and not christmas_story:
        head += "\n" + ATMOS_SNIPPET
    if christmas_story:
        head += "\n" + christmas_campaign.STYLE
    # Видимые хлебные крошки для страниц, чей BreadcrumbList живёт в seo_schema/
    # (курсы из SCHEMA_MAP). У лендингов из build_subpages крошки уже в контенте.
    if alias != "index" and '<nav class="fxb-breadcrumbs"' not in content:
        crumbs = crumbs_from_schema_files(extra_schema)
        if crumbs and '<div class="fxb-hero-inner">' in content:
            content = content.replace(
                '<div class="fxb-hero-inner">',
                '<div class="fxb-hero-inner">' + crumbs_nav_html(crumbs), 1)
        elif crumbs and '<span class="fxb-eyebrow">' in content:
            # кастомные страницы без fxb-hero-inner (например, kontakty)
            content = content.replace(
                '<span class="fxb-eyebrow">',
                crumbs_nav_html(crumbs) + '<span class="fxb-eyebrow">', 1)
    content = seo_diagnostic_bridge.inject(alias, content)
    content, footer = seo_online_events.prepare(alias, content, footer)
    content, footer = seo_online_events.prepare_general(alias, content, footer, skip=noindex or christmas_story)
    # Seasonal story wrappers retain the legacy shared footer handler.
    # Preserve its UI success, but require the same evidence for tracking.
    if christmas_story and not noindex:
        footer = footer.replace(seo_online_events.SUCCESS,
            "if(data&&data.ok){if(window.fxbTrackSiteLead)window.fxbTrackSiteLead(data);window.fxbZSuccess();}")
    body = content if alias == "index" else ((shapka if not christmas_story else "") + "\n" + content + "\n" + footer)
    return (
        "<!DOCTYPE html>\n"
        '<html lang="ru">\n<head>\n' + head + "\n</head>\n<body>\n"
        + ("" if christmas_story else (
            PRELOADER_BODY if startup_splash.blocking_preloader_enabled(alias)
            else MASCOT_IMPORTMAP
        )) + "\n" + body + "\n"
        + ("" if christmas_story else WOW_SNIPPET) + COMMON_WIDGETS + "\n"
        + seo_online_events.snippet(alias)
        + (MOTION_SNIPPET + "\n" if alias == "index" else "")
        + "</body>\n</html>\n"
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--noindex", action="store_true", help="Стейджинг: noindex,nofollow на всех страницах")
    args = ap.parse_args()

    out_dir = os.path.join(DIR, args.out)
    os.makedirs(out_dir, exist_ok=True)

    with open(os.path.join(DIR, "seo_meta_live.json"), "r", encoding="utf-8") as f:
        seo_meta = json.load(f)

    shapka = read("block_shapka.html")
    footer = read("block_footer.html")

    written = []

    # Главная — отдельный случай, уже полностью собрана (шапка+блоки+подвал).
    index_content = read("main_combined_v7.html")
    index_meta = seo_meta.get("index", {})
    index_html = wrap_page("index", index_content, "", "", index_meta, args.noindex)
    index_path = os.path.join(out_dir, "index.html")
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(index_html)
    written.append(("index", "/", os.path.join(DIR, "main_combined_v7.html")))

    missing_meta = []
    for fname, alias in PAGE_ALIASES.items():
        src_path = os.path.join(DIR, fname)
        if not os.path.exists(src_path):
            print(f"!! пропускаю {fname}: файла нет (запусти `make build`)")
            continue
        legacy_target = christmas_campaign.LEGACY_ROUTES.get("/" + alias)
        if legacy_target:
            page_dir = os.path.join(out_dir, alias)
            os.makedirs(page_dir, exist_ok=True)
            with open(os.path.join(page_dir, "index.html"), "w", encoding="utf-8") as f:
                f.write(christmas_campaign.render_legacy_redirect(legacy_target))
            continue
        content = read(fname)
        if "/" + alias in christmas_campaign.CAMPAIGN_ROUTES.values():
            content = christmas_campaign.render_story(alias)
            if "/" + alias != christmas_campaign.BASE:
                content += read("block_christmas_party_form.html")
        # Мини-проверка + онлайн-диагностика в топовых статьях (blog_check.py)
        content = seo_opportunities.inject(alias, content)
        content = seo_online_links.inject(alias, content)
        content = online_time_converter.inject(alias, content)
        content = online_lesson_guide.inject(alias, content)
        content = oge_speaking_practice.inject(alias, content)
        content = blog_check.inject(alias, content)
        meta = dict(seo_meta.get(alias, {}))
        if not meta.get("title") or not meta.get("description"):
            t, d = extract_article_meta(content)
            meta.setdefault("title", t)
            meta.setdefault("description", d)
            if not meta.get("title") or not meta.get("description"):
                missing_meta.append(alias)
        if alias.startswith("video/") and meta.get("title") and "Фоксинбург" not in meta["title"]:
            meta["title"] = meta["title"] + " — видео из школы Фоксинбург"
        meta.setdefault("canonical", f"{SITE}/{alias}")
        html = wrap_page(alias, content, shapka, footer, meta, args.noindex)
        if not args.noindex:
            html = blog_rtb.inject(alias, html)
        page_dir = os.path.join(out_dir, alias)
        os.makedirs(page_dir, exist_ok=True)
        with open(os.path.join(page_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(html)
        written.append((alias, f"/{alias}", src_path))

    # sitemap-video.xml: отдельная карта для видео-поиска. Google не выводит
    # ролики в видео-выдачу по одной VideoObject-разметке — карта видео даёт
    # ему явный список и отчёт «Видео» в Search Console.
    video_pages = []
    for alias, path, _src in written:
        page_file = (os.path.join(out_dir, "index.html") if path == "/"
                     else os.path.join(out_dir, alias, "index.html"))
        loc = SITE + (path if path != "/" else "/")
        with open(page_file, "r", encoding="utf-8") as f:
            video_pages.append((loc, f.read()))
    video_xml, video_count = video_sitemap(video_pages)
    with open(os.path.join(out_dir, "sitemap-video.xml"), "w", encoding="utf-8") as f:
        f.write(video_xml)

    if args.noindex:
        robots = "User-agent: *\nDisallow: /\n"
    else:
        # Clean-param (только Яндекс): рекламные и аналитические метки не должны
        # плодить дубли. Проверка 14.09.2026 нашла в индексе Яндекса отдельную
        # страницу /?erid=3MtFQRkqfB2huzBcHHttG97eGrRorw — это главная с меткой
        # маркировки рекламы. canonical у Google это снимает, Яндекс же требует
        # явной директивы. Директива нестандартная: другие роботы её игнорируют,
        # поэтому вынесена в отдельную секцию User-agent: Yandex.
        robots = (
            "User-agent: *\n"
            "Allow: /\n\n"
            "User-agent: Yandex\n"
            "Allow: /\n"
            f"Clean-param: {'&'.join(TRACKING_PARAMS)}\n\n"
            f"Sitemap: {SITE}/sitemap.xml\n"
            f"Sitemap: {SITE}/sitemap-video.xml\n"
        )
    with open(os.path.join(out_dir, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots)

    # 404-страница (сессия 59, SEO P0): Caddy отдаёт её через handle_errors
    # при промахе try_files. Всегда noindex — статуса 404 достаточно, но
    # мета страхует от индексации при ошибках конфигурации. Не входит в
    # sitemap и в список written.
    not_found_content = (
        '<section class="fxb-section" style="text-align:center;padding:120px 20px 80px">'
        '<p class="fxb-eyebrow">Ошибка 404</p>'
        "<h1>Страница не найдена</h1>"
        '<p class="fxb-sub">Похоже, такой страницы нет или она переехала. '
        "Вот что может помочь:</p>"
        '<div class="fxb-card-grid" style="max-width:900px;margin:40px auto 0">'
        '<a class="fxb-card" href="/"><h2 style="font-size:1.17em;margin:1em 0">Главная</h2>'
        "<p>Программы, цены и запись на бесплатную диагностику.</p></a>"
        '<a class="fxb-card" href="/doshkolniki"><h2 style="font-size:1.17em;margin:1em 0">Английский для детей</h2>'
        "<p>Дошкольники, младшие школьники и подростки.</p></a>"
        '<a class="fxb-card" href="/tseny"><h2 style="font-size:1.17em;margin:1em 0">Цены</h2>'
        "<p>Стоимость всех программ и форматов.</p></a>"
        '<a class="fxb-card" href="/kontakty"><h2 style="font-size:1.17em;margin:1em 0">Контакты</h2>'
        "<p>Адреса филиалов, телефон и мессенджеры.</p></a>"
        "</div></section>"
    )
    not_found_html = wrap_page(
        "404", not_found_content, shapka, footer,
        {"title": "Страница не найдена — Фоксинбург",
         "description": "Такой страницы нет. Перейдите на главную, к программам или контактам школы Фоксинбург в Долгопрудном.",
         # 404.html отдаётся с любого несуществующего URL — canonical на конкретный
         # /404 (которого нет) вреден; noindex уже выставлен, canonical не нужен
         "canonical": ""},
        True,
    )
    with open(os.path.join(out_dir, "404.html"), "w", encoding="utf-8") as f:
        f.write(not_found_html)

    # WOW-ассеты (scroll-эффекты; foxi-3d.js и его модель foxi.glb удалены —
    # не подключались нигде, сессии 35 и 85)
    wow_src = os.path.join(DIR, "wow")
    if os.path.isdir(wow_src):
        shutil.copytree(wow_src, os.path.join(out_dir, "wow"), dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("foxi.glb"))

    # 3D-маскот (mascot.js + ригнутый foxi-rigged.glb). Демо-страницы
    # (index.html, test-rigged.html), README и неиспользуемые модели
    # (foxi.glb ~1.2 МБ, foxi-rigged-v1-17clips.glb ~1.2 МБ — бэкапы,
    # сессия 59) в прод не уходят; файлы остаются в репозитории.
    mascot_src = os.path.join(DIR, "mascot")
    if os.path.isdir(mascot_src):
        shutil.copytree(mascot_src, os.path.join(out_dir, "mascot"), dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("*.html", "README.md",
                                                      "foxi.glb", "foxi-rigged-v1-17clips.glb"))

    # Общие ассеты сайта (og-cover.png, fonts/, brand/ и т.п.)
    # Seasonal landing page is standalone and excluded from the public sitemap.
    campaign = "december-3000"
    shutil.copytree(
        os.path.join(DIR, "campaigns", campaign),
        os.path.join(out_dir, campaign),
        dirs_exist_ok=True,
    )
    shutil.copytree(
        os.path.join(DIR, "campaigns", "expert"),
        os.path.join(out_dir, "expert"),
        dirs_exist_ok=True,
    )

    assets_src = os.path.join(DIR, "assets")
    if os.path.isdir(assets_src):
        shutil.copytree(assets_src, os.path.join(out_dir, "assets"), dirs_exist_ok=True)

    # Локальные медиа (сессия 47): галерея, фото/видео команды, видео страниц.
    # В прод уходят только webp/mp4 — jpg/png-исходники остаются в репозитории.
    for media_dir in ("gallery", "team-media", "media"):
        src = os.path.join(DIR, media_dir)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(out_dir, media_dir), dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("*.jpg", "*.jpeg", "*.png", "*.opt.mp4", "*-src.mp4", "wow-src", "incoming_tg", "_review", "kalchenko*", "prokudina*"))

    # Иллюстрации к статьям (волна 12): в прод уходят только webp,
    # png-исходники 1792x1024 остаются в репозитории.
    article_images_src = os.path.join(DIR, "article-images")
    if os.path.isdir(article_images_src):
        shutil.copytree(article_images_src, os.path.join(out_dir, "article-images"), dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("*.png", "*.jpg", "*.jpeg"))

    # favicon → корень сайта
    # Ключи подтверждения IndexNow и Курсографа должны быть доступны в корне сайта.
    for name in os.listdir(DIR):
        if re.fullmatch(r"(?:[0-9a-f]{32}|kursograf-kg-[0-9a-f]{20})\.txt", name):
            shutil.copy(os.path.join(DIR, name), os.path.join(out_dir, name))
    favicon_src = os.path.join(DIR, "favicon.png")
    if os.path.exists(favicon_src):
        shutil.copy(favicon_src, os.path.join(out_dir, "favicon.png"))

    # YML-фиды Яндекс.Вебмастера (сессия 59): feed_education.xml зарегистрирован
    # в Вебмастере по адресу /feed_education.xml — должен переживать деплой
    # (rsync --delete). Источник правды — seo_schema/ в репозитории.
    # RSS «Свежее и актуальное»: только материалы за последние 8 дней.
    import fresh_feed
    fresh_path = os.path.join(DIR, "seo_schema", "feed_fresh.xml")
    fresh_count = fresh_feed.write(fresh_path)
    shutil.copy(fresh_path, os.path.join(out_dir, "feed_fresh.xml"))
    print(f"feed_fresh.xml: {fresh_count} материалов")

    for feed in ("feed_education.xml", "feed_education_online.xml"):
        feed_src = os.path.join(DIR, "seo_schema", feed)
        if os.path.exists(feed_src):
            shutil.copy(feed_src, os.path.join(out_dir, feed))

    # Прайс Яндекс Карт: файл для кабинета и для ссылки /feeds/yandex-business-full.yml
    maps_yml = os.path.join(os.path.dirname(DIR), "media", "generated", "maps-products", "feed", "yandex-business-full.yml")
    if os.path.exists(maps_yml):
        feeds_dir = os.path.join(out_dir, "feeds")
        os.makedirs(feeds_dir, exist_ok=True)
        shutil.copy(maps_yml, os.path.join(feeds_dir, "yandex-business-full.yml"))

    import humanize  # чистка шаблонных «машинных» оборотов во всех готовых страницах
    print("humanize:", humanize.run(out_dir), "файлов")
    import public_copy
    print("public copy:", public_copy.run(out_dir), "файлов")
    import video_player
    print("unified video frames:", video_player.run(out_dir), "файлов")
    import site_layout
    print("public card spacing:", site_layout.run(out_dir), "файлов")

    # sitemap.xml dates must describe final rendered HTML after humanize.
    # Only retain factual dates when the reviewed page fingerprint matches.
    lastmod_manifest = seo_lastmod.load_manifest(os.path.join(DIR, "seo_lastmod.json"))
    urlset = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for alias, path, src in written:
        loc = SITE + (path if path != "/" else "/")
        html_path = os.path.join(out_dir, "index.html") if alias == "index" else os.path.join(out_dir, alias, "index.html")
        with open(html_path, encoding="utf-8") as html_file:
            lastmod = seo_lastmod.lastmod_for(lastmod_manifest, alias, html_file.read())
        lastmod_xml = f"<lastmod>{lastmod}</lastmod>" if lastmod else ""
        # Волна 12: image-sitemap для страниц с фирменной иллюстрацией
        image_xml = ""
        if alias in WAVE12_FIGURES:
            image_xml = (f'<image:image><image:loc>{SITE}/article-images/{alias}.webp</image:loc>'
                         f'</image:image>')
        urlset.append(f"  <url><loc>{loc}</loc>{lastmod_xml}{image_xml}</url>")
    urlset.append("</urlset>")
    with open(os.path.join(out_dir, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(urlset) + "\n")

    # Standalone Skill2Go ownership verification: preserve exact bytes and keep out of SEO maps.
    verification_name = "skill2go-61ISSLyPiIx5DRkIw04YZgl6iEH6sjjw.html"
    shutil.copyfile(os.path.join(DIR, verification_name), os.path.join(out_dir, verification_name))

    print(f"\nСобрано страниц: {len(written)} -> {out_dir}")
    print(f"sitemap-video.xml: {video_count} роликов")
    print(f"robots: {'NOINDEX (стейджинг)' if args.noindex else 'индексируемый (прод)'}")
    if missing_meta:
        print(f"!! нет title/description (ни в seo_meta_live.json, ни в <h1>/<p>): {missing_meta}")


if __name__ == "__main__":
    main()

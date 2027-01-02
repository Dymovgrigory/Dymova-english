"use strict";
// Candidate-only browser smoke for the manually reviewed pages. All external
// requests, including analytics and actual lead submissions, are blocked.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const origin = "http://127.0.0.1:8765";
const pages = {
  "/": ["вместе с Фоксинбургом!", "Как начать обучение в Фоксинбурге", "Помогаем разобраться со школьными заданиями"],
  "/about/": ["Наши принципы обучения", "Связь с родителями"],
  "/diagnostika/": ["и рекомендации по обучению"],
  "/online-zanyatiya/": ["Частые вопросы родителей", "Приходите на бесплатный онлайн-урок", "Попробовать онлайн-урок бесплатно", "Проверить уровень с методистом", "Записаться на бесплатный онлайн-урок", "Сверьте местное и московское время"],
  "/blog-onlajn-anglijskij-chasovye-poyasa/": ["Сверьте время урока"],
  "/probnoe-zanyatie/": ["Знакомство с уроком", "Стоимость первого занятия", "Попробовать онлайн-урок бесплатно"],
  "/tseny/": ["Бесплатная диагностика", "Скидка при оплате за год", "Налоговый вычет"],
  "/kursy-anglijskogo-dlya-detej/": ["Программа на несколько лет"],
  "/doshkolniki/": ["Успехи ребёнка"],
  "/podrostki/": ["Чему учатся подростки"],
  "/anglijskij-dlya-vzroslyh/": ["Разговорная практика"],
  "/kitajskij-yazyk/": ["Изучаем произношение, тоны, иероглифы и разговорные фразы."],
  "/nemeckij-yazyk/": ["Грамматика и произношение"],
  "/kontakty/": ["Позвоните, напишите нам или посетите ближайший филиал."],
  "/russkij-kak-inostrannyj/": ["Как проходят индивидуальные занятия", "Русский как иностранный в Фоксинбурге", "Кому подойдут занятия"],
  "/blog-rki-s-chego-nachat/": ["Чем полезны индивидуальные занятия"],
  "/novosti-rki-russkij-kak-inostrannyj/": ["Мы открыли направление «Русский как иностранный» для тех, кому русский язык не родной. На занятиях можно учиться общаться в быту, на работе и в учёбе."],
  "/blog-onlajn-russkij-kak-inostrannyj/": ["Как проходят занятия для взрослых"],
  "/mladshie-shkolniki/": ["Программа обучения по годам", "Чтение и звуки букв"],
  "/preparation/": ["Два года подготовки к школе", "Самостоятельность и самоконтроль"],
  "/standartnye-offline/": ["Очные занятия в мини-группах", "Как проходят занятия в филиалах"],
  "/reading/": ["Звуки букв"],
  "/grammar/": ["Подготовьтесь к новому учебному году", "Понятные объяснения"],
  "/ispanskij-yazyk/": ["Изучаем произношение, слова, грамматику и учимся составлять фразы по-испански."],
  "/onlajn-anglijskij-5-6-let/": ["Первые слова в игре", "60 минут в небольшой группе с преподавателем."],
  "/onlajn-anglijskij-7-10-let/": ["60 минут в небольшой группе с преподавателем."],
  "/onlajn-anglijskij-11-14-let/": ["60 минут в небольшой группе с преподавателем."],
  "/onlajn-anglijskij-15-17-let/": ["Подготовка к уровню B2"],
  "/geo/moskva/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/sankt-peterburg/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/novosibirsk/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/ekaterinburg/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/kazan/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/nizhnij-novgorod/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/chelyabinsk/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/samara/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/omsk/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/rostov-na-donu/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/repetitor/": ["Занятия по вашим целям", "Обучение в вашем темпе"],
  "/repetitor-nachalnaya-shkola/": ["Повторение школьной программы"],
  "/razgovornyj-anglijskij/": ["Учимся разговаривать по-английски"],
  "/nositel-yazyka/": ["Разговорные встречи"],
  "/kursy-v-dolgoprudnom/": ["Правила чтения, грамматика и разговорная практика с учётом школьной программы. Программа 1–4 классов — от 9 000 ₽/мес."],
  "/chisla/1/": ["I'm one year old.", "the first page"],
  "/chisla/21/": ["I'm twenty-one years old.", "the twenty-first page"],
  "/chisla/100/": ["the one hundredth page"],
  "/onlajn-anglijskij-dlya-detej-5-let/": ["Примеры навыков на этом уровне", "Подходящая программа"],
  "/onlajn-anglijskij-dlya-detej-6-let/": ["Примеры навыков на этом уровне", "Подходящая программа"],
  "/onlajn-anglijskij-dlya-detej-7-let/": ["Примеры навыков на этом уровне", "Подходящая программа"],
  "/onlajn-anglijskij-dlya-detej-8-let/": ["Примеры навыков на этом уровне", "Подходящая программа"],
  "/onlajn-anglijskij-dlya-detej-9-let/": ["Примеры навыков на этом уровне", "Подходящая программа"],
  "/onlajn-anglijskij-dlya-detej-10-let/": ["Примеры навыков на этом уровне", "Подходящая программа"],
  "/onlajn-anglijskij-dlya-detej-11-let/": ["Примеры навыков на этом уровне", "Подходящая программа"],
  "/onlajn-anglijskij-dlya-detej-12-let/": ["Примеры навыков на этом уровне", "Подходящая программа"],
  "/geo/mytishchi/": ["Преподаватели групповых и индивидуальных занятий."],
  "/geo/himki/": ["Преподаватели групповых и индивидуальных занятий."],
  "/geo/moskva-sao/": ["Преподаватели групповых и индивидуальных занятий."],
  "/geo/hlebnikovo/": ["Преподаватели групповых и индивидуальных занятий."],
  "/geo/lobnya/": ["Преподаватели групповых и индивидуальных занятий."],
  "/geo/vodniki/": ["Преподаватели групповых и индивидуальных занятий."],
  "/geo/pavelcevo/": ["Преподаватели групповых и индивидуальных занятий."],
  "/geo/vinogradovo/": ["Преподаватели групповых и индивидуальных занятий."],
  "/geo/hovrino/": ["Преподаватели групповых и индивидуальных занятий."],
  "/geo/novaya-dacha/": ["Преподаватели групповых и индивидуальных занятий."],
  "/geo/sheremetevskij/": ["Преподаватели групповых и индивидуальных занятий."],
  "/geo/centralnyj/": ["Преподаватели групповых и индивидуальных занятий."],
  "/geo/kotovo/": ["Преподаватели групповых и индивидуальных занятий."],
  "/geo/granitnyj/": ["Преподаватели групповых и индивидуальных занятий."],
  "/geo/lihachevo/": ["Преподаватели групповых и индивидуальных занятий."],
  "/podderzhivayushchie-online/": ["Чем полезны летние занятия"],
  "/oge-anglijskij/": ["Тренировка устной части"],
  "/ege-anglijskij/": ["Подготовка к ЕГЭ по английскому онлайн и очно", "Записаться на бесплатную диагностику", "Пробные экзамены", "Письменные задания по критериям ФИПИ"],
  "/vpr-anglijskij/": ["Порядок выполнения заданий"],
  "/russkij-i-matematika/": ["Русский язык и математика перед школой"],
  "/spotlight-2-klass/": ["Чему учимся в течение года", "Грамматика и чтение"],
  "/spotlight-3-klass/": ["Чему учимся в течение года", "Грамматика и чтение"],
  "/spotlight-4-klass/": ["Чему учимся в течение года", "Грамматика и чтение"],
  "/spotlight-5-klass/": ["Чему учимся в течение года", "Грамматика и чтение"],
  "/blog-present-simple-detyam/": ["Проверь себя: 6 предложений"],
  "/blog-schot-na-anglijskom/": ["Как различать thirteen и thirty"],
  "/blog-anglijskij-alfavit-dlya-detej/": ["Как перейти к чтению слов"],
  "/blog-frazy-na-anglijskom-dlya-detej/": ["40 английских фраз для детей", "Первый онлайн-урок бесплатно", "Программы и бесплатный урок"],
  "/blog-transkripciya-dlya-detej/": ["Как познакомить ребёнка с транскрипцией", "Первый онлайн-урок бесплатно", "Программы и бесплатный урок"],
  "/blog-vpr-po-anglijskomu-4-klass/": ["Как готовиться к ВПР", "Пример плана на четыре недели"],
  "/blog-kriterii-oge-anglijskij/": ["Основные баллы ОГЭ 2027 года"],
  "/blog-present-simple-dlya-roditelej/": ["Три основных правила", "Первый онлайн-урок бесплатно", "Программы и бесплатный урок"],
  "/anglijskij-alfavit/bukva-a/": ["Слова с буквой A для детей"],
  "/anglijskij-alfavit/bukva-c/": ["Слова с буквой C для детей"],
  "/anglijskij-alfavit/bukva-q/": ["Слова с буквой Q для детей"],
  "/anglijskij-alfavit/bukva-y/": ["Слова с буквой Y для детей"],
  "/english-words/": ["16 тем, 455 слов и выражений"],
  "/english-words/semya/": ["Родственники и слова для рассказа о семье."],
  "/english-words/sport/": ["Виды спорта, игры и действия."],
  "/english-words/zhivotnye/": ["Названия домашних и диких животных."],
  "/mne-3-goda-na-anglijskom/": ["Как говорить о возрасте", "Три распространённые ошибки"],
  "/mne-18-let-na-anglijskom/": ["Как говорить о возрасте"],
  "/blog-mne-10-let-na-anglijskom/": ["Таблица возрастов от 5 до 18 лет"],
  "/blog-slova-po-temam/": ["Пример занятий на неделю"],
  "/raspisanie/": ["Расписание занятий Фоксинбурга в Долгопрудном"],
  "/letnyaya-akademiya/": ["Посмотрите, как проходили занятия, игры и творческие проекты."],
  "/nedelya-znakomstva/": ["Неделя знакомства: акция завершилась", "Посмотреть условия пробных занятий"],
  "/vakansii/": ["Работа в Фоксинбурге"],
  "/zhizn-shkoly/": ["Школьные будни и праздники"],
  "/vypusknoj-2026/": ["Как прошёл выпускной"],
  "/ekskursii/": ["Экскурсии для учеников"],
  "/prazdniki/": ["Праздники и мастер-классы"],
  "/vesennyaya-akademiya-2026/": ["Что было в программе"],
  "/podarochnyj-sertifikat/": ["Подарок для обучения"],
  "/test-uroven/": ["Как проходит тест"],
  "/test-gotov-k-shkole/": ["12 вопросов о навыках ребёнка"],
  "/test-format/": ["7 вопросов для выбора формата"],
  "/blog-vremena-dlya-shkolnikov/": ["Как устроена таблица английских времён"],
  "/blog-past-simple-detyam/": ["Правильные и неправильные глаголы"],
  "/blog-future-simple-detyam/": ["Вопросы и отрицания"],
  "/blog-present-continuous-detyam/": ["Главная пара: Simple против Continuous"],
  "/blog-v-kakom-klasse-prohodyat-present-simple/": ["Что искать в учебнике"],
  "/video/": ["116 видео из архива Фоксинбурга: занятия дошкольников, школьников и подростков, подготовка к экзаменам, онлайн-уроки, праздники и отзыв родителя."],
  "/video/igra-flashlight-nazyvaem-slovo-na-kartochke-f2744/": ["Хотите узнать больше о занятиях? На бесплатной диагностике педагог оценит знания и предложит подходящую программу."],
  "/video/pedagog-igraet-s-malyshami-na-myagkom-kovre-2fadd/": ["Хотите узнать больше о занятиях? На бесплатной диагностике педагог оценит знания и предложит подходящую программу."],
  "/video/rabota-v-parah-voprosy-i-otvety-na-2d102/": ["Хотите узнать больше о занятиях? На бесплатной диагностике педагог оценит знания и предложит подходящую программу."],
  "/blog-kak-prohodit-urok-onlajn/": ["Подготовка к уроку", "Задания и разговорная практика", "Пример урока на 60 минут", "О чём спросить после пробного урока"],
  "/blog-skolko-stoyat-onlajn-zanyatiya-anglijskim/": ["Стоимость онлайн-занятий в Фоксинбурге", "Что уточнить перед оплатой"],
  "/blog-kak-proverit-uroven/": ["Как проверить знания английского у ребёнка дома за 20 минут", "Когда лучше обратиться к методисту"],
  "/blog-effektivnost-onlajn/": ["С какого возраста можно заниматься онлайн", "Преимущества занятий из дома"],
  "/blog-gruppa-ili-individualno/": ["Как различаются форматы занятий", "Когда полезны занятия в группе"],
  "/blog-dni-nedeli-na-anglijskom/": ["Примеры фраз о днях недели"],
  "/blog-vremena-goda-na-anglijskom/": ["Времена года и месяцы в Северном полушарии", "Как писать названия сезонов"],
  "/blog-mesyacy-na-anglijskom/": ["Как запомнить месяцы"],
  "/blog-zimnie-slova-na-anglijskom/": ["26 зимних слов"],
  "/blog-rozhdestvo-na-anglijskom/": ["22 праздничных слова", "Чем отличаются традиции"],
  "/novosti-den-otkrytyh-dverej-sentyabr-2026/": ["Что было запланировано", "Как познакомиться со школой сейчас"],
  "/novosti-raspisanie-na-sentyabr-2026/": ["Как записаться на занятия сейчас"],
  "/novosti-raspisanie-osen-2026/": ["Свободные места на момент публикации", "Как записаться на занятия сейчас"],
  "/novosti-dognat-programmu-posle-leta/": ["Как подобрать занятия сейчас"],
  "/novosti-nabor-onlajn-anglijskij-rossiya/": ["Для кого наши онлайн-занятия", "Как записаться на занятия"],
  "/novosti/": ["День открытых дверей: анонс сентября 2026 года", "Осеннее расписание 2026 года: архив новости", "Новые группы в сентябре 2026: подготовка к школе, испанский и китайский"],
  "/novosti-nabor-2026-2027/": ["Бонус за раннюю запись в сентябре", "Набор на 2026/27 учебный год: группы и условия записи"],
  "/novosti-novye-gruppy-2026/": ["Новые группы в сентябре 2026: подготовка к школе, испанский и китайский", "Как записаться"],
  "/novosti-start-novogo-uchebnogo-goda-2026/": ["Что важно в первые недели занятий", "Как подготовиться к первому уроку"],
  "/novosti-otkryt-nabor-na-novyj-uchebnyj-god-2026/": ["Когда можно присоединиться к группе"],
  "/novosti-zapis-na-novyj-uchebnyj-god-anglijskij-nemeckij-kitajskij/": ["Как проходят занятия по трём языкам", "Как оплатить обучение"],
  "/blog-kak-vybrat-kursy/": ["1. Программа обучения", "5. Связь с родителями"],
  "/blog-kak-vybrat-repetitora/": ["Шаг 2. Узнайте об опыте преподавателя", "Шаг 3. Шесть вопросов преподавателю"],
  "/blog-repetitor-ili-gruppa/": ["Как цель обучения влияет на выбор", "Когда можно сочетать оба формата"],
  "/blog-repetitor-ili-kursy/": ["Чем отличаются два формата", "Когда удобно совмещать форматы"],
  "/blog-shkola-ili-repetitor-otlichiya/": ["Чем отличаются занятия в школе и с репетитором", "Как подобрать формат ребёнку"],
  "/blog/": ["Баллы ЕГЭ по английскому: как выбрать цель для поступления", "Структура ОГЭ по английскому 2027: 38 заданий, 68 баллов", "Структура ЕГЭ по английскому 2027: 42 задания, 82 балла"],
  "/blog-anglijskij-v-5-klasse-chto-zhdat/": ["Пять навыков, которые стоит проверить", "Как реагировать на оценки"],
  "/blog-rebenok-ne-ponimaet-anglijskij-v-shkole/": ["Пример плана на три месяца", "Первый месяц: понимание речи на слух"],
  "/blog-domashka-po-anglijskomu-roditel-bez-yazyka/": ["1. Помогите организовать занятия", "2. Повторяйте вместе знакомые слова", "Онлайн-занятия: первый урок бесплатно"],
  "/blog-rebenok-stesnyaetsya/": ["Почему ребёнку может быть трудно говорить", "Когда стоит поговорить с преподавателем"],
  "/blog-motivaciya-rebenka/": ["Шесть способов поддержать интерес", "Когда стоит обсудить формат занятий"],
  "/blog-kak-priuchit-rebenka/": ["Идеи для домашних занятий", "Как замечать успехи"],
  "/blog-struktura-vpr-anglijskij/": ["ВПР в 10 классе", "Как организована ВПР"],
  "/blog-vpr-anglijskij-5-klass/": ["Из чего может состоять ВПР в пятом классе", "Пример плана повторения на месяц"],
  "/blog-vpr-zadaniya/": ["Где искать материалы для подготовки", "Как спланировать подготовку"],
  "/blog-kogda-vpr-2026/": ["Сроки и продолжительность ВПР по иностранным языкам в 2027 году", "Два урока, каждый до 45 минут"],
  "/blog-kak-podgotovit-k-vpr/": ["Шаг 2. Список тем для повторения.", "Шаг 5. Пробный вариант."],
  "/blog-chto-takoe-vpr/": ["Как оценивается ВПР", "В каких классах пишут ВПР по английскому"],
  "/blog-chto-dolzhen-umet-rebenok-pered-1-klassom/": ["Что важно при подготовке к первому классу", "Что делать, если какие-то задания вызывают трудности"],
  "/blog-chto-dolzhen-znat-pervoklassnik/": ["Что важно знать родителям о подготовке"],
  "/blog-gotov-li-rebenok-k-shkole/": ["Когда полезна дополнительная поддержка", "На что обратить внимание родителям"],
  "/blog-podgotovka-k-shkole-matematika-i-gramota/": ["Математика: с чего начать"],
  "/blog-probely-po-anglijskomu-5-klass/": ["Почему английский в пятом классе может стать сложнее", "Как составить план повторения"],
  "/blog-probely-po-anglijskomu-6-klass/": ["Какие навыки проверить у шестиклассника", "Пример плана повторения"],
  "/blog-probely-po-anglijskomu-7-klass/": ["Какие навыки проверить у семиклассника", "Как проверить знания дома"],
  "/blog-probely-po-anglijskomu-8-klass/": ["Какие навыки проверить у восьмиклассника", "Пример плана на учебный год"],
  "/blog-probely-po-anglijskomu/": ["Как составить план повторения", "Как заметить трудности с английским"],
  "/blog-probely-po-anglijskomu-2-klass/": ["Что стоит проверить у второклассника", "Пример плана повторения"],
  "/blog-probely-po-anglijskomu-3-klass/": ["Какие навыки проверить у третьеклассника", "Как проверить знания дома"],
  "/blog-probely-po-anglijskomu-4-klass/": ["Какие навыки проверить у четвероклассника", "Что полезно повторить перед средней школой"],
  "/blog-my-level-get-involved-onlajn/": ["Почему группу подбирают по знаниям, а не только по возрасту", "Как проходят занятия на разных уровнях"],
  "/blog-onlajn-repetitor-ili-onlajn-shkola/": ["Когда удобны занятия с репетитором", "Как выбрать подходящий формат"],
  "/blog-onlajn-bezopasnost-rebenka/": ["Уточните у школы, как преподаватель ограничивает доступ к уроку и допускает только приглашённых участников."],
  "/blog-anglijskij-dlya-raboty-i-pereezda/": ["Четыре задачи, для которых нужен английский"],
  "/blog-ege-po-anglijskomu-za-polgoda/": ["С чего начать"],
  "/blog-oge-po-anglijskomu-za-polgoda/": ["С чего начать"],
  "/blog-probely-po-anglijskomu-10-klass/": ["Английский в 10 классе: как восполнить пробелы", "Что проверить у десятиклассника"],
  "/blog-probely-po-anglijskomu-11-klass/": ["Как помочь одиннадцатикласснику подготовиться к ЕГЭ", "Первая неделя: проверка знаний"],
  "/blog-oge-za-god/": ["Сентябрь–октябрь: проверка знаний и повторение", "Март–апрель: пробные экзамены на время"],
  "/blog-ege-za-god/": ["В течение учебного года важно развивать английский и знакомиться с экзаменационными заданиями. По спецификации ФИПИ 2027 года ЕГЭ содержит 42 задания: аудирование, чтение, грамматика и лексика, электронное письмо, письменное высказывание по таблице или диаграмме и устная часть. Прямого соответствия между уровнем A1–C2 и итоговым баллом нет. Выбирайте упражнения по результатам диагностики."],
  "/blog-ege-anglijskij-komu-nuzhen/": ["ЕГЭ состоит из письменной и устной частей. В 2027 году проверяются аудирование, чтение, грамматика и лексика, электронное письмо, письменное высказывание по таблице или диаграмме и четыре устных задания. Чтобы оценить готовность, выполните официальную демоверсию. Оценки в школе и баллы ЕГЭ не имеют прямого соответствия."],
  "/blog-nuzhen-li-ege-anglijskij/": ["ЕГЭ проверяет аудирование, чтение, грамматику и лексику, письменную и устную речь. В 2027 году письменная часть длится 190 минут, устная — 17 минут вместе с подготовкой. Актуальные демоверсию, спецификацию, кодификатор и критерии публикует ФИПИ. Результат экзамена нельзя напрямую сопоставить с уровнем A1–C2."],
  "/novosti-kak-podgotovitsya-k-oge-anglijskij/": ["Как подготовиться к ОГЭ по английскому: план занятий", "План подготовки к экзамену"],
  "/blog-esse-ege-anglijskij/": ["План высказывания по абзацам", "Сравнение и комментарий:", "Проблема и решение:"],
  "/blog-kriterii-oge-anglijskij/": ["Основные баллы ОГЭ 2027 года", "Ответы на вопросы опроса"],
  "/blog-probely-po-anglijskomu-9-klass/": ["Как совместить школьную программу и подготовку к ОГЭ"],
  "/blog-leksika-ege/": ["Письменное высказывание на ЕГЭ"],
  "/blog-ege-na-80-ballov/": ["80 баллов и выше — возможный ориентир подготовки, но не универсальный проходной балл в вуз. Проверьте требования выбранных программ и конкурс прошлых лет. Результат ЕГЭ нельзя напрямую переводить в уровень A1–C2. Для подготовки используйте актуальные демоверсию, спецификацию, кодификатор и критерии ФИПИ."],
  "/blog-god-podgotovki-k-ege-plan/": ["письменное высказывание по таблице или диаграмме: план, работа с данными, связность текста и разбор ошибок;"],
  "/blog-audirovanie-ege/": ["Структура ЕГЭ по английскому 2027"],
  "/blog-oshibki-oge/": ["Структура ОГЭ по английскому 2027"],
  "/blog-ustnaya-chast-ege/": ["3. Интервью", "4. Сообщение о проекте"],
  "/blog-ustnaya-chast-oge/": ["Ответы на вопросы опроса", "Монолог по плану"],
  "/blog-bally-ege-anglijskij/": ["Как оценить готовность к поступлению", "Как спланировать подготовку"],
  "/blog-struktura-ege-anglijskij/": ["Структура ЕГЭ по английскому 2027: 42 задания, 82 балла", "Письменная часть включает 38 заданий: аудирование — 9 заданий (12 баллов), чтение — 9 заданий (12 баллов), грамматика и лексика — 18 заданий (18 баллов), письменная речь — 2 задания (20 баллов). Всего до 62 первичных баллов за 190 минут."],
  "/blog-bally-oge-anglijskij/": ["Баллы ОГЭ по английскому в 2027 году: как узнать нужную оценку"],
  "/blog-struktura-oge-anglijskij/": ["Структура ОГЭ по английскому 2027: 38 заданий, 68 баллов", "Что учитывать в 2027 году", "Устная часть: задания и время", "В письменной части 35 заданий: аудирование — 11 заданий (15 баллов), чтение — 8 заданий (13 баллов), грамматика и лексика — 15 заданий (15 баллов), письмо — 1 задание (10 баллов). Всего до 53 первичных баллов за 120 минут. На пробном экзамене можно подобрать удобное распределение времени."],
  "/blog-struktura-oge-po-anglijskomu/": ["Структура ОГЭ по английскому: разделы и формат заданий"],
  "/blog-skolko-stoit-anglijskij-dlya-rebenka/": ["Стоимость занятий в Фоксинбурге", "Материнский капитал и налоговый вычет", "Зачем приходить на пробное занятие"],
  "/blog-zapis-cherez-gosuslugi-i-navigator/": ["Где искать программу"],
  "/novosti-programma-v-navigatore-i-zapis-cherez-gosuslugi/": ["Какие группы есть в Навигаторе"]
};
(async () => {
  const browser = await chromium.launch({headless:true, executablePath:process.env.CHROME_BIN});
  const output = process.argv[2] || "editorial-audit";
  fs.mkdirSync(output,{recursive:true});
  const rows=[];
  try {
    for (const width of [360,390,768,1440]){
      const context=await browser.newContext({viewport:{width,height:900},deviceScaleFactor:1,isMobile:width<500,hasTouch:width<500,reducedMotion:"reduce"});
      await context.route("**/*",r=>r.request().url().startsWith(origin+"/")?r.continue():r.abort());
      await context.addInitScript(()=>localStorage.setItem("fxb_cookie_consent_v1",JSON.stringify({v:"decline",t:Date.now()})));
      for (const [route,expected] of Object.entries(pages)){
        const page=await context.newPage();
        const response=await page.goto(origin+route,{waitUntil:"domcontentloaded",timeout:30000});
        assert.equal(response.status(),200);
        await page.evaluate(async()=>{await document.fonts.ready;});
        await page.waitForTimeout(route==="/"?1000:400);
        // The September promotion is obsolete and deliberately left in the
        // source with its original end date. Check the actual rendered state.
        if(route==="/") assert.equal(await page.locator("#fxb-event").isVisible(),false);
        if(route==="/nedelya-znakomstva/"){
          const expired=page.locator('[data-fxb-subject^="Неделя знакомства —"]');
          assert.equal(await expired.count(),7);
          for(const el of await expired.all()) assert.equal(await el.isVisible(),false);
          assert.equal(await page.locator('[data-fxb-archive-link]').getAttribute("href"),"/probnoe-zanyatie");
        }
        if(route==="/blog-present-simple-detyam/"){
          assert.equal(await page.locator("[data-ps-fallback]").isVisible(),false);
          assert.equal(await page.locator("[data-ps-practice]").isVisible(),true);
        }
        if(["/online-zanyatiya/","/blog-present-simple-dlya-roditelej/","/blog-domashka-po-anglijskomu-roditel-bez-yazyka/","/blog-frazy-na-anglijskom-dlya-detej/","/blog-transkripciya-dlya-detej/"].includes(route)){
          const isHub=route==="/online-zanyatiya/";
          const selector=isHub?'[data-seo-online^="hub-age-"] a[href]':'a[data-seo-online^="parent-"]';
          const links=page.locator(selector);
          assert.equal(await links.count(),isHub?12:route.includes("domashka-po-anglijskomu")?1:3);
          for(const el of await links.all()){
            if(isHub) assert.match(await el.getAttribute("href"),/^\/onlajn-anglijskij-/);
            else assert.equal(await el.getAttribute("href"),"/online-zanyatiya");
            assert.equal(await el.isVisible(),true);
          }
          const observed=await page.evaluate((selector)=>{
            const link=document.querySelector(selector);
            const calls=[];
            const previous=window.ym, key="fxb_cookie_consent_v1", saved=localStorage.getItem(key);
            const prevent=e=>e.preventDefault();
            link.addEventListener("click",prevent);
            try {
              window.ym=(...args)=>calls.push(args);
              const click=()=>link.dispatchEvent(new MouseEvent("click",{bubbles:true,cancelable:true}));
              localStorage.setItem(key,JSON.stringify({v:"decline"}));click();
              const declined=calls.length;
              localStorage.setItem(key,JSON.stringify({v:"accept"}));click();click();
              return {declined,calls};
            } finally {
              window.ym=previous;
              if(saved===null)localStorage.removeItem(key);else localStorage.setItem(key,saved);
              link.removeEventListener("click",prevent);
            }
          },selector);
          assert.deepEqual(observed,{declined:0,calls:[[109945462,"params",{fxb_online_funnel_v1:"program_click"}]]});
        }
        if(route==="/blog-kak-prohodit-urok-onlajn/"){
          const cards=page.locator("#fox-lesson-example .fh-proof");
          assert.equal(await cards.count(),4);
          for(const el of await cards.all()){
            assert.equal(await el.isVisible(),true);
            const geometry=await el.evaluate(e=>({width:e.clientWidth,scroll:e.scrollWidth,padding:parseFloat(getComputedStyle(e).paddingLeft)}));
            assert(geometry.scroll<=geometry.width+1 && geometry.padding>=12,JSON.stringify(geometry));
          }
          assert.equal(await page.locator('#fox-lesson-parent-checklist a[href="/probnoe-zanyatie"]').count(),1);
          assert.equal(await page.locator("#fxb-zayavka-modal").count(),1);
        }
        if(route==="/blog-onlajn-anglijskij-chasovye-poyasa/"){
          const widget=page.locator("#online-time-tool");
          assert.equal(await widget.count(),1);
          assert.equal(await widget.locator("[data-time-controls]").isVisible(),true);
          assert.equal(await widget.locator("[data-time-fallback]").isVisible(),false);
          const zone=widget.locator("[data-time-zone]"), mode=widget.locator("[data-time-mode]"), clock=widget.locator("[data-time-clock]");
          await zone.selectOption("9");await mode.selectOption("moscow");await clock.fill("23:15");
          assert.equal(await widget.locator("[data-time-value]").innerText(),"08:15 по местному времени");
          assert.equal(await widget.locator("[data-time-day]").innerText(),"На следующий день");
          await mode.selectOption("local");await clock.fill("00:30");
          assert.equal(await widget.locator("[data-time-value]").innerText(),"15:30 по Москве");
          assert.equal(await widget.locator("[data-time-day]").innerText(),"В предыдущий день");
          assert.equal(await widget.locator("[data-time-zone] option").count(),11);
          assert.ok(await widget.evaluate(e=>{const r=e.getBoundingClientRect();return [...e.querySelectorAll("select,input")].every(x=>{const b=x.getBoundingClientRect();return b.left>=r.left&&b.right<=r.right+1})}));
        }
        // Shared labels are ordinary Russian; all existing link targets stay intact.
        for(const [selector,label] of [[".fxb-maxbot","Бот в MAX"],[".fxb-nav-lk","Личный кабинет"]]){
          for(const el of await page.locator(selector).all()){
            assert.equal((await el.textContent()).trim(),label,route+" navigation label");
          }
        }
        for(const el of await page.locator(".fxb-breadcrumbs").all()){
          assert.equal(await el.getAttribute("aria-label"),"Навигация по разделам",route+" breadcrumb label");
        }
        const found=await page.evaluate(expected=>{
          const normalize=s=>s.replace(/\s+/g," ").trim();
          return expected.map(text=>{
            const matches=[...document.querySelectorAll("h1,h2,h3,h4,p,span,a,button,b,strong,td,th,li")].filter(e=>{
              const r=e.getBoundingClientRect(),s=getComputedStyle(e);
              return normalize(e.innerText||"")===text && r.width>0&&r.height>0&&s.display!=="none"&&s.visibility!=="hidden";
            });
            const e=matches.find(el=>!matches.some(child=>child!==el&&el.contains(child)))||matches[0];
            if(!e)return {text,visible:false};
            const r=e.getBoundingClientRect();const range=document.createRange();range.selectNodeContents(e);
            const lines=[...range.getClientRects()].filter(r=>r.width>0&&r.height>0);
            return {text,visible:true,left:r.left,right:r.right,viewport:innerWidth,
              lineBounds:lines.map(l=>({left:l.left,right:l.right}))};
          });
        },expected);
        for (const item of found) {
          assert.ok(item.visible,route+" missing visible copy: "+item.text);
          assert.ok(item.lineBounds.every(l=>l.left>=-4&&l.right<=item.viewport+4),route+" editorial text exceeds viewport: "+item.text);
        }
        const key=route==="/"?"home":route.replaceAll("/","");
        await page.screenshot({path:path.join(output,key+"-"+width+".jpg"),type:"jpeg",quality:84,animations:"disabled"});
        rows.push({route,width,found});
        await page.close();
      }
      await context.close();
    }
    const nojs=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:844}});
    try {
      await nojs.route("**/*",r=>r.request().url().startsWith(origin+"/")?r.continue():r.abort());
      const page=await nojs.newPage();
      await page.goto(origin+"/blog-present-simple-detyam/",{waitUntil:"domcontentloaded"});
      assert.equal(await page.locator("[data-ps-fallback]").isVisible(),true);
      assert.equal(await page.locator("[data-ps-practice]").isVisible(),false);
      console.log("Present Simple browser fallback verified with JS enabled and disabled");
      await page.goto(origin+"/blog-onlajn-anglijskij-chasovye-poyasa/",{waitUntil:"domcontentloaded"});
      assert.equal(await page.locator("[data-time-fallback]").isVisible(),true);
      assert.equal(await page.locator("[data-time-controls]").isVisible(),false);
      await page.locator("#online-time-tool summary").click();
      assert.equal(await page.locator("#online-time-tool details li").count(),11);
      assert.equal(await page.locator("#online-time-tool details li").last().isVisible(),true);
      console.log("Time converter browser and readable no-JS table verified");
    } finally { await nojs.close(); }
  }finally{await browser.close();}
  fs.writeFileSync(path.join(output,"report.json"),JSON.stringify(rows,null,2));
  console.log("Editorial browser page/viewports:",rows.length);
})().catch(e=>{console.error(e);process.exitCode=1});

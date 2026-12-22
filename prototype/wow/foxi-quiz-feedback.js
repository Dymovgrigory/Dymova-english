(function () {
  "use strict";
  // Feedback stays in memory and is rendered with textContent. Each index
  // is tied to the versioned question list currently shipped in the quiz.
  var quizGroups = {
    english: [
      ["Базовые конструкции", [0,1,2,3], "Составьте 5 предложений с am/is/are и 3 вопроса."],
      ["Времена и формы глагола", [4,5,6,8], "Сравните действия каждый день, вчера и с результатом сейчас; напишите по два примера."],
      ["Сравнение и условные предложения", [7,9], "Сравните два предмета и составьте три предложения с if."],
      ["Сложные конструкции", [10,11,12,13,14], "Повторите пассивный залог, косвенную речь и конструкции с wish."]
    ],
    readiness: [
      ["Внимание", [0,1,2], "Играйте по 10 минут в задания по инструкции из двух шагов."],
      ["Речь и начальная грамотность", [3,4,7], "Обсуждайте картинки, играйте в слова и первые звуки."],
      ["Счёт и сравнение", [5], "Считайте игрушки до десяти, сравнивайте две группы предметов."],
      ["Мелкая моторика", [6], "Рисуйте дорожки, обводите и лепите без спешки."],
      ["Общение", [8,9,11], "Разыгрывайте ситуации просьбы о помощи и ожидания очереди."],
      ["Самостоятельность", [10], "Пусть ребёнок собирает вещи по короткому списку в своём темпе."]
    ]
  };
  window.fxbQuizFeedback = function (kind, responses, target) {
    var groups = quizGroups[kind];
    if (!groups || !target || !Array.isArray(responses)) return;
    var expected = kind === "english" ? 15 : 12;
    var max = kind === "english" ? 1 : 2;
    if (responses.length !== expected || responses.some(function(v) {
      return !Number.isInteger(v) || v < 0 || v > max;
    })) return;
    var panel = document.createElement("section");
    panel.className = "fxb-qz-feedback ym-hide-content";
    var h = document.createElement("h3");
    h.textContent = kind === "english" ? "Что повторить по английскому" : "Какие навыки можно развивать";
    panel.appendChild(h);
    var explanation = document.createElement("p");
    explanation.textContent = "Это ориентир по ответам, а не полная оценка уровня или готовности. Рекомендации остаются на этом экране.";
    panel.appendChild(explanation);
    var list = document.createElement("ul");
    groups.forEach(function(group) {
      var improve = group[1].some(function(i){ return responses[i] < max; });
      var item = document.createElement("li");
      item.textContent = group[0] + ": " + (improve ? group[2] : "По этим вопросам всё получилось. Продолжайте практиковаться.");
      list.appendChild(item);
    });
    panel.appendChild(list);
    target.appendChild(panel);
  };

})();

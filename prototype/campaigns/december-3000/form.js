const form = document.querySelector('#enrollment');
const fields = document.querySelector('#fields');
const status = document.querySelector('#status');
const submit = form.querySelector('button');
const title = document.querySelector('#form-title');
const intro = document.querySelector('#form-intro');
const start = Date.parse('2026-12-01T00:00:00+03:00');
const end = Date.parse('2027-01-01T00:00:00+03:00');

function checkDates() {
  if (Date.now() >= start && Date.now() < end) return true;
  form.hidden = true;
  title.textContent = Date.now() < start ? 'Запись откроется 1 декабря' : 'Акция завершилась';
  intro.hidden = true;
  status.replaceChildren(Object.assign(document.createElement('a'), {
    href: '/', textContent: 'Перейти на сайт школы',
  }));
  return false;
}

form.addEventListener('submit', async event => {
  event.preventDefault();
  if (submit.disabled || !checkDates()) return;

  const data = Object.fromEntries(new FormData(form));
  data.phone = data.phone.trim();
  data.fio_parent = data.fio_parent.trim();
  data.fio_child = data.fio_child.trim();
  if (!data.fio_parent || !data.fio_child || !/^\+?\d{10,15}$/.test(data.phone.replace(/[\s()-]/g, ''))) {
    status.textContent = 'Проверьте имена и номер телефона.';
    return;
  }
  submit.disabled = true;
  status.textContent = 'Отправляем заявку…';
  try {
    const response = await fetch('https://bot.dymova-english.ru/api/lead', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...data, consent: true, campaign: 'december-3000' }),
    });
    const result = await response.json();
    if (!response.ok || !result.ok) {
      status.textContent = result.error || 'Не удалось отправить заявку. Попробуйте ещё раз.';
      return;
    }
    if (window.fxbTrackSiteLead) window.fxbTrackSiteLead(result);
    form.reset();
    form.hidden = true;
    intro.hidden = true;
    title.textContent = 'Заявка отправлена';
    status.textContent = 'Администратор свяжется с вами по указанному телефону.';
  } catch {
    status.textContent = 'Ответ сервера не получен. Проверьте соединение и попробуйте ещё раз.';
  } finally {
    submit.disabled = false;
  }
});

fields.disabled = !checkDates();

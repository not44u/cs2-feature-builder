import {initialLanguage, labels, preferenceKey, translate} from './strings.js';

const $ = id => document.getElementById(id);
const money = value => '$' + value.toLocaleString('en-US');
let language = initialLanguage();
const t = (key, values) => translate(language, key, values);

let state = {start: 'mid', rounds: []};
let snapshot, timer;
let plans = [];
let errorKey = '';
let request = 0;
let busy = false;

// Keep the simulator's buy codes stable when the visible labels change.
for (const side of ['ct', 't']) {
  for (const mode of ['放掉', '半起', '强起', '全起']) {
    const option = new Option('', mode);
    option.dataset.i18n = mode;
    $(side).add(option);
  }
  $(side).value = side === 'ct' ? '强起' : '全起';
}

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function transitionText(change) {
  if (!change) return '';
  if (change.kind === 'end') return t('end', {winner: change.winner});
  return t(change.kind, {cash: money(change.cash)});
}

function setError(key) {
  errorKey = key;
  $('error').textContent = key ? t(key) : '';
  if (key) {
    $('compare').removeAttribute('aria-busy');
    showPlans([]);
  }
}

function selectPlan(side) {
  for (const button of $('plans').children) {
    const selected = button.value === $(side).value;
    button.setAttribute('aria-pressed', selected);
    button.querySelector('.label small').hidden = !selected;
  }
}

function showPlans(comparison) {
  plans = comparison;
  $('compare').hidden = !plans.length;
  $('plans').replaceChildren();
  if (!plans.length) return;
  $('hint').textContent = transitionText(plans[0].transition) || t('hint');
  const side = $('side').value;
  for (const plan of plans) {
    const button = element('button', undefined, 'plan');
    button.value = plan.mode;
    const title = element('span', t(plan.mode), 'label');
    title.append(element('small', t('selected')));
    button.append(title);
    for (const [key, value] of [
      ['nextCash', plan.next_cash], ['spent', plan.spent], ['kept', plan.kept]
    ]) {
      const row = element('span');
      const amount = element(key === 'nextCash' ? 'b' : 'span', value === null ? '—' : money(value));
      row.append(element('small', t(key)), amount);
      button.append(row);
    }
    button.onclick = () => {
      if (busy) return;
      $(side).value = plan.mode;
      selectPlan(side);
    };
    $('plans').append(button);
  }
  selectPlan(side);
}

// Update the labels in place so edits, focus and the ledger survive a language change.
function renderRoundText() {
  if (!snapshot) return;
  $('round').textContent = snapshot.done ? t('done') : t('round', {n: snapshot.round});
  $('nextHeading').textContent = t(snapshot.done ? 'finalCash' : 'next');
  for (const team of snapshot.teams) {
    for (const player of team.players) {
      const row = $('player-' + player.name);
      const gear = player.gear.map(item => Object.hasOwn(labels, item) ? t(item) : item.toUpperCase());
      row.querySelector('small').textContent = gear.join(' · ') || t('gear');
      row.querySelector('input')?.setAttribute('aria-label', t('cash', {player: player.name}));
    }
  }
  $('log').replaceChildren();
  for (const round of snapshot.log.slice(-4)) {
    const line = t('log', {n: round.round, winner: round.winner, result: t(round.result)});
    const note = transitionText(round.transition);
    $('log').append(element('div', note ? line + ' · ' + note : line));
  }
}

function updateTitle() {
  document.title = t($('game').hidden ? 'demo' : 'economy') + ' · CS2 Toolkit';
}

function configureLanguage() {
  document.documentElement.lang = language;
  for (const button of document.querySelectorAll('[data-lang]')) {
    button.setAttribute('aria-pressed', button.dataset.lang === language);
  }
  for (const node of document.querySelectorAll('[data-i18n]')) {
    node.textContent = t(node.dataset.i18n);
  }
  for (const node of document.querySelectorAll('[data-label]')) {
    node.setAttribute('aria-label', t(node.dataset.label));
  }
  updateTitle();
  setError(errorKey);
  renderRoundText();
  showPlans(plans);
}

function display(data) {
  snapshot = data;
  $('teams').replaceChildren();
  for (const [index, team] of data.teams.entries()) {
    const box = element('div', undefined, 'team');
    box.style.setProperty('--t', index ? '#ffae79' : '#85ceff');
    const header = element('div', undefined, 'teamHead');
    header.append(element('span', team.name + ' · ' + team.side), element('b', team.score));
    box.append(header);
    for (const player of team.players) {
      const row = element('div', undefined, 'person');
      row.id = 'player-' + player.name;
      row.append(element('b', player.name), element('small'));
      if (state.rounds.length) {
        row.append(element('b', money(player.cash)));
      } else {
        const input = element('input');
        Object.assign(input, {type: 'number', min: 0, max: 16000, value: player.cash});
        row.append(input);
      }
      box.append(row);
    }
    $('teams').append(box);
  }
  $('ledger').hidden = !data.ledger.length;
  $('entries').replaceChildren();
  for (const entry of data.ledger) {
    const row = element('tr');
    row.append(element('td', entry.player));
    const income = entry.team + entry.extra + entry.plant + entry.defuse + entry.kills;
    for (const value of [entry.start, entry.spent, income, entry.capped, entry.next]) {
      row.append(element('td', money(value)));
    }
    $('entries').append(row);
  }
  $('sample').textContent = data.sample.map(event => JSON.stringify(event)).join('\n');
  renderRoundText();
}

function move() {
  return {ct: $('ct').value, t: $('t').value, result: $('result').value};
}

function current() {
  if (state.rounds.length || !snapshot) return state;
  const cash = Array.from(document.querySelectorAll('.person input'), input => input.valueAsNumber);
  return {...state, cash};
}

function setBusy(value) {
  busy = value;
  $('go').disabled = busy || !snapshot || snapshot.done;
  $('undo').disabled = busy || !state.rounds.length;
  $('reset').disabled = busy;
  for (const input of document.querySelectorAll('#game select, #game input')) input.disabled = busy;
}

async function calculate(next) {
  const payload = {...next, compare: {...move(), side: $('side').value}};
  try {
    const response = await fetch('/calculate', {
      method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload)
    });
    if (!response.ok) return {error: 'invalid'};
    return {data: await response.json()};
  } catch {
    return {error: 'offline'};
  }
}

async function load(next, preview = false) {
  if (busy) return;
  clearTimeout(timer);
  const id = ++request;
  if (next.cash?.some(n => !Number.isInteger(n) || n < 0 || n > 16000)) return setError('cashError');
  if (next.rounds.length > 120) return setError('limit');
  setError('');
  $('compare').setAttribute('aria-busy', 'true');
  if (!preview) setBusy(true);
  const {data, error} = await calculate(next);
  if (id !== request) return;
  $('compare').removeAttribute('aria-busy');
  if (error) {
    $('start').value = state.start;
    setBusy(false);
    return setError(error);
  }
  if (!preview) {
    state = next;
    display(data);
    setBusy(false);
  }
  showPlans(data.comparison);
}

$('teams').oninput = () => {
  ++request;
  clearTimeout(timer);
  $('compare').setAttribute('aria-busy', 'true');
  timer = setTimeout(() => load(current(), true), 180);
};
for (const id of ['side', 'ct', 't', 'result']) {
  $(id).onchange = () => load(current(), Boolean(snapshot));
}
$('go').onclick = () => load({...current(), rounds: [...state.rounds, move()]});
$('undo').onclick = () => load({...state, rounds: state.rounds.slice(0, -1)});
$('reset').onclick = $('start').onchange = () => load({start: $('start').value, rounds: []});

for (const id of ['eco', 'demo']) {
  $(id).onclick = () => {
    $('game').hidden = id !== 'eco';
    $('info').hidden = id !== 'demo';
    for (const tab of ['eco', 'demo']) $(tab).setAttribute('aria-pressed', tab === id);
    updateTitle();
  };
}
for (const button of document.querySelectorAll('[data-lang]')) {
  button.onclick = () => {
    language = button.dataset.lang;
    configureLanguage();
    try {
      localStorage.setItem(preferenceKey, language);
    } catch {
      // A blocked preference store should not prevent switching in this tab.
    }
  };
}
configureLanguage();
load(state);

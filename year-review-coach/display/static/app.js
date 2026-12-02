// Basic chat-app frontend for the voice agent.
// Streams incremental transcript deltas into chat bubbles so the text
// appears in sync with the audio, instead of waiting for each utterance
// to finish. All API-provided strings go through textContent.

const statusEl = document.getElementById('status');
const chatEl = document.getElementById('chat');
const emptyEl = document.getElementById('empty-state');
const messagesEl = document.getElementById('messages');
const typingEl = document.getElementById('typing');

const AVATAR_URL = '/static/avatar.png';
const KNOWN_STATES = new Set(['listening', 'thinking', 'speaking']);

// Active bubbles currently being streamed, keyed by the server-provided
// content_id so deltas always land in the right place even if two speakers
// overlap during a barge-in.
const activeBubbles = new Map(); // content_id -> { role, bubbleEl }

let currentState = 'listening';

function setStatus(text, cls) {
  statusEl.textContent = text;
  statusEl.className = `chat-status${cls ? ' ' + cls : ''}`;
}

function timestamp() {
  const d = new Date();
  const hh = String(d.getHours()).padStart(2, '0');
  const mm = String(d.getMinutes()).padStart(2, '0');
  return `${hh}:${mm}`;
}

function nearBottom() {
  const gap = chatEl.scrollHeight - chatEl.scrollTop - chatEl.clientHeight;
  return gap < 80;
}

function scrollToBottom() {
  chatEl.scrollTop = chatEl.scrollHeight;
}

function hideEmptyState() {
  if (!emptyEl.hidden) emptyEl.hidden = true;
}

/**
 * Create an empty bubble for the given role and append it to the message
 * list. Returns the inner bubble element so deltas can append text to it.
 */
function createBubble(role) {
  hideEmptyState();

  const row = document.createElement('div');
  row.className = `msg msg-${role === 'user' ? 'user' : 'assistant'}`;

  if (role !== 'user') {
    const avatar = document.createElement('img');
    avatar.className = 'msg-avatar';
    avatar.src = AVATAR_URL;
    avatar.alt = '';
    row.appendChild(avatar);
  }

  const column = document.createElement('div');
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.textContent = '';
  column.appendChild(bubble);

  const time = document.createElement('div');
  time.className = 'bubble-time';
  time.textContent = timestamp();
  column.appendChild(time);

  row.appendChild(column);
  messagesEl.appendChild(row);
  return bubble;
}

function handleMessageDelta(data) {
  const { role, content_id, delta } = data;
  if (!content_id || typeof delta !== 'string' || !delta) return;

  const stickToBottom = nearBottom();

  let entry = activeBubbles.get(content_id);
  if (!entry) {
    const bubbleEl = createBubble(role);
    entry = { role, bubbleEl };
    activeBubbles.set(content_id, entry);

    // If the assistant has started producing text, retire the typing
    // indicator — the bubble itself is the live indicator now.
    if (role === 'assistant') typingEl.hidden = true;
  }

  // textContent += is safe (no HTML parsing) and preserves prior text.
  entry.bubbleEl.textContent = entry.bubbleEl.textContent + delta;

  if (stickToBottom) scrollToBottom();
}

function handleMessageEnd(data) {
  // Drop the active-bubble handle so the map doesn't grow unbounded.
  // The DOM stays put — the bubble is a finalized message.
  if (data && data.content_id) activeBubbles.delete(data.content_id);
}

function addSystemNote(text) {
  if (!text) return;
  hideEmptyState();

  const stickToBottom = nearBottom();

  const note = document.createElement('div');
  note.className = 'system-note';
  note.textContent = text;
  messagesEl.appendChild(note);

  if (stickToBottom) scrollToBottom();
}

function formatPokemonNote(data) {
  const parts = [];
  if (typeof data.pokedex_number === 'number') {
    parts.push('#' + String(data.pokedex_number).padStart(3, '0'));
  }
  if (data.name) parts.push(data.name);
  if (Array.isArray(data.types) && data.types.length) {
    parts.push('(' + data.types.join(' / ') + ')');
  }
  return parts.length ? 'Looked up ' + parts.join(' ') : 'Looked up a Pokémon';
}

function formatTypeNote(data) {
  const typeName = (data.type || '').toString();
  const count = Array.isArray(data.pokemon) ? data.pokemon.length : 0;
  return typeName
    ? `Looked up ${typeName}-type${count ? ` (${count} examples)` : ''}`
    : 'Looked up a Pokémon type';
}

/** Should the typing indicator be visible right now? */
function typingShouldBeVisible() {
  if (currentState !== 'thinking' && currentState !== 'speaking') return false;
  // If any assistant bubble is actively streaming, the bubble IS the
  // indicator — hide the dots to avoid a duplicate "the agent is talking"
  // signal on screen.
  for (const entry of activeBubbles.values()) {
    if (entry.role === 'assistant') return false;
  }
  return true;
}

function setState(state) {
  currentState = KNOWN_STATES.has(state) ? state : 'listening';
  const stickToBottom = nearBottom();
  typingEl.hidden = !typingShouldBeVisible();
  if (stickToBottom) scrollToBottom();
}

function clearAll() {
  messagesEl.textContent = '';
  activeBubbles.clear();
  emptyEl.hidden = false;
  typingEl.hidden = true;
}

function handleEvent(evt) {
  if (!evt || typeof evt !== 'object') return;
  const data = evt.data || {};
  if (evt.type === 'message_delta') {
    handleMessageDelta(data);
  } else if (evt.type === 'message_end') {
    handleMessageEnd(data);
  } else if (evt.type === 'pokemon_lookup') {
    addSystemNote(formatPokemonNote(data));
  } else if (evt.type === 'type_lookup') {
    addSystemNote(formatTypeNote(data));
  } else if (evt.type === 'goal_saved') {
    addSystemNote(`Saved goal: ${data.goal} (${data.rating}/10)`);
  } else if (evt.type === 'plan_saved') {
    addSystemNote(`2027 focus saved: ${data.focus}`);
  } else if (evt.type === 'state_change') {
    setState(data.state);
  } else if (evt.type === 'clear') {
    clearAll();
  }
}

function connect() {
  setStatus('connecting...');
  // Pick ws/wss to match page protocol so HTTPS deployments work out of the box.
  const proto = location.protocol === 'https:' ? 'wss:' : 'ws:';
  const ws = new WebSocket(`${proto}//${location.host}/ws`);
  ws.addEventListener('open', () => setStatus('online', 'live'));
  ws.addEventListener('message', (ev) => {
    try { handleEvent(JSON.parse(ev.data)); } catch { /* ignore malformed */ }
  });
  ws.addEventListener('close', () => {
    setStatus('disconnected (retrying...)', 'disconnected');
    setTimeout(connect, 2000);
  });
  ws.addEventListener('error', () => { try { ws.close(); } catch {} });
}

document.addEventListener('DOMContentLoaded', connect);

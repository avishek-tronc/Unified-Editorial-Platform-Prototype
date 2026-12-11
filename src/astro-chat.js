'use strict';
// Astropods chat: answers messages from the Astropods chat (web playground,
// Slack, ...) with the Editorial Assistant (src/assistant.js).
// Starts only when Astropods runs the app with the messaging interface on,
// which injects GRPC_SERVER_ADDR. Locally and on Render it does nothing.

const assistant = require('./assistant');

const STAT_LIMIT = 6;
const ITEM_LIMIT = 8;
const BAR_LIMIT = 6;

// Turn an Editorial Assistant answer into Markdown for a chat reply.
function toMarkdown(ans) {
  const out = [];
  const head = [ans.icon, ans.title].filter(Boolean).join(' ');
  if (head) out.push(`### ${head}`);
  if (ans.scope) out.push(`_Journal: ${ans.scope}_`);
  if (ans.text) out.push(ans.text);
  if (Array.isArray(ans.stats) && ans.stats.length) {
    out.push(ans.stats.slice(0, STAT_LIMIT)
      .map(s => `- ${s.icon ? s.icon + ' ' : ''}${s.label}: **${s.value}**`).join('\n'));
  }
  if (Array.isArray(ans.bars) && ans.bars.length) {
    out.push(ans.bars.slice(0, BAR_LIMIT).map(b => `- ${b.label}: ${b.value}`).join('\n'));
  }
  if (Array.isArray(ans.items) && ans.items.length) {
    const lines = ans.items.slice(0, ITEM_LIMIT)
      .map(i => `- ${i.text}${i.sub ? `\n  ${i.sub}` : ''}`);
    if (ans.items.length > ITEM_LIMIT) lines.push(`- …and ${ans.items.length - ITEM_LIMIT} more`);
    out.push(lines.join('\n'));
  }
  if (ans.direction) out.push(`**Direction:** ${typeof ans.direction === 'string' ? ans.direction : JSON.stringify(ans.direction)}`);
  if (Array.isArray(ans.followUps) && ans.followUps.length) {
    out.push('**You can also ask:**\n' + ans.followUps.map(f => `- ${f.icon ? f.icon + ' ' : ''}${f.question}`).join('\n'));
  }
  return out.join('\n\n');
}

const adapter = {
  name: 'UEP Editorial Assistant',
  async stream(prompt, hooks, options) {
    try {
      const ans = assistant.ask({ q: prompt, tzOffset: 0 });
      hooks.onChunk(toMarkdown(ans));
      hooks.onFinish();
    } catch (err) {
      hooks.onError(err instanceof Error ? err : new Error(String(err)));
    }
  },
  getConfig() {
    return {
      systemPrompt: 'Editorial Assistant for the Unified Editorial Platform: answers editors\' questions about MSC intake, review status, throughput, delays, reviewers, editors and journals from the live prototype data.',
      tools: []
    };
  }
};

async function startAstroChat() {
  if (!process.env.GRPC_SERVER_ADDR) return false;
  const { MessagingBridge } = await import('@astropods/adapter-core');
  const bridge = new MessagingBridge(adapter);
  // Keep the web app running even if the chat service cannot be reached.
  bridge.start().catch(err => console.error('Astropods chat could not start:', err && err.message ? err.message : err));
  console.log(`Astropods chat connecting to ${process.env.GRPC_SERVER_ADDR}`);
  return true;
}

module.exports = { startAstroChat, toMarkdown, adapter };

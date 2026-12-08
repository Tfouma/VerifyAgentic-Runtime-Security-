#!/usr/bin/env node
/*
 * Records "Agentic Runtime Security Target Architecture, Step by Step": a narrated walkthrough
 * of the target architecture (demo/agentic_runtime_target_architecture.html, drawn from the
 * same data as docs/architecture/agentic-runtime-security-target-architecture.pptx). The
 * camera follows one request through steps 1 to 8, then covers the four kill switches, the
 * SOC, resilience, the layers around the path, ISPM and ITDR, four real attacks and the
 * eight design choices.
 *
 *   node demo/film/record_runtime_target_architecture.js [output.mp4]     captions only
 *   KOKORO_MODEL=/path/to/kokoro-v1.0.onnx KOKORO_VOICES=/path/to/voices-v1.0.bin FILM_VOICE=af_heart \
 *     FILM_PYTHON=/path/to/venv/bin/python FILM_CRF=26 node demo/film/record_runtime_target_architecture.js
 * See narrate.py for the voice setup and record_film.js for the requirements.
 */
'use strict';
const path = require('path');
const { record } = require('./lib');

const NARRATED = Boolean(process.env.FILM_VOICE);
const OUT = path.resolve(process.argv[2] || path.join(__dirname, 'agentic-runtime-security-target-architecture.mp4'));

// `text` is the caption, `say` what the narrator reads (acronyms spelled the way they
// are spoken). Lines without `text` are spoken over a title card.
const LINES = {
  open1: { say: 'One request. Eight steps. Four kill switches.' },
  open2: { say: 'This is the target architecture for agentic runtime security: resilient, built for transactions, and tested against four real attacks.' },

  ov1: { text: "The bank's target architecture for agentic runtime security.",
         say: "This is the bank's target architecture for agentic runtime security: one agent pattern on the request path, built to keep running, and extended to the whole estate." },
  ov2: { text: "The request path runs left to right: people, the edge, identity, the agent, IBM Agent Identity, and the bank's systems.",
         say: "The request path runs from left to right: the people, the internet edge, the workforce identity provider, the agent's control plane, I.B.M. Agent Identity, and the bank's systems, with HashiCorp Vault." },
  ov3: { text: 'Around it: suppliers, attackers, operations, pre-production, the admin plane, the SOC and resilience.',
         say: 'Around the path are the other layers: third parties, real attackers, bank operations, pre-production, the admin plane, the security operations centre, and resilience.' },
  ov4: { text: 'Across the top, ISPM and ITDR watch every identity, in every environment.',
         say: 'Across the top, posture management and threat detection, I.S.P.M. and I.T.D.R., watch every identity, in every environment.' },
  ov5: { text: 'Numbered arrows carry one request. Amber numbers are design choices. Red letters are real attacks.',
         say: 'How to read it. The numbered arrows carry one request, step by step. Amber numbers mark the eight design choices. Red letters trace real attacks. And the red boxes are kill switches.' },

  s1a: { text: 'Step 1 · The employee signs in through the remote-access gateway, with a passkey on a managed device.',
         say: 'Step one. The relationship manager signs in through the remote-access gateway, with a pass key, on a managed device.' },
  s1b: { text: 'Passkeys only, sessions bound to the device, risk signals sent out: a stolen password does not open the door.',
         say: "The identity provider accepts pass-key sign-in only, and no text-message codes. It binds the session to the device, and sends risk signals out. That's design choice five: a stolen password, or a stolen session, does not open the door." },
  s2a: { text: 'Step 2 · The employee chats with the Payments Assistant. The model picks the tools, and never sees a token.',
         say: "Step two. The employee chats with the Payments Assistant, across the same edge. The language model picks the tools, but it never sees a token. And the identity connection keeps each employee's own token." },
  s3a: { text: 'Step 3 · Every tool call must go through the MCP gateway, with injection and data-loss filters.',
         say: "Step three. Every tool call must go through the M.C.P. gateway. It filters prompt injection and data leaks, and gives each agent only its own tools. That's design choice six." },
  s3b: { text: 'The MCP server gets its own workload identity, an egress allow-list, and never logs a token.',
         say: "The call reaches the banking tools M.C.P. server, with the employee's token. The server has its own workload identity, can only reach approved destinations, and never logs a token. That's design choice three." },
  s4a1: { text: 'Step 4a · Is the agent live? The agent registry in IBM Agent Identity knows its owner and its state.',
          say: 'Step four A. The tools server asks I.B.M. Agent Identity whether the agent is live. The agent registry knows the agent, its owner, and its state: active, or suspended. An active agent gets its own token.' },
  s4a2: { text: 'Kill switch 1 suspends the agent, and that is pushed at once to every service.',
          say: "Kill switch one suspends the agent. That suspension is pushed at once, through shared signals, to every service that holds a token. That's design choice two." },
  s4b1: { text: "Step 4b · Token exchange: the subject is the employee, the actor is the agent, and the token is bound to the server's key.",
          say: "Step four B. Token exchange. The employee's token and the agent's token become one: its subject is the employee, and its actor is the agent. It is also bound to the server's own key, so a copied token is useless." },
  s4b2: { text: "First, Agent Identity checks the identity provider's signature with its published keys.",
          say: "Before exchanging anything, Agent Identity checks the identity provider's signature, with its published keys." },
  s4c1: { text: 'Step 4c · One token per action, with an amount ceiling, a payee and an account, valid one minute or less.',
          say: "Step four C. For each action, one more token, with rich authorization details: an amount ceiling, the payee, and the account. The token lives one minute or less. The agent is authorized for a transaction, not just a role. That's design choice four." },
  s5a: { text: 'Step 5 · Above a set amount, or for a new payee, the employee approves on their own phone.',
         say: "Step five. Above a set amount, or for a new payee, Agent Identity asks the employee to approve, on their own phone, before the token is issued. A hijacked session cannot approve a payment on its own." },
  s6a: { text: "Step 6 · The server asks Vault for a database login. Vault checks Agent Identity's signature and its trust profile.",
         say: "Step six. The tools server asks HashiCorp Vault for a database login, and presents the per-action token. Vault checks Agent Identity's signature, and maps the user to the subject, and the agent to the actor." },
  s6b: { text: "Vault decides: employee's policy ∩ agent's ceiling ∩ token's request, with an online check for high-risk actions.",
         say: "Then Vault decides. The employee's policy, the agent's ceiling, and the token's request must all say yes. And for high-risk actions, Vault also checks online that nothing has been revoked." },
  s6c: { text: "Allowed: a view-only database user that lives two minutes. Kill switch 2 disables the agent's entity.",
         say: "When the answer is yes, Vault's database engine creates a database user that lives two minutes, and can only read. The audit log names the employee, the agent, and the transaction. And kill switch two disables the agent's entity in Vault." },
  s7a1: { text: 'Step 7a · The server reads the payments database with the two-minute user. Then the user is gone.',
          say: 'Step seven A. The tools server reads the payments database with that two-minute user. Two minutes later, the user is gone.' },
  s7b1: { text: 'Step 7b · To pay, the server calls the payments hub: the only path that writes payments.',
          say: 'Step seven B. To make a payment, the server calls the payments hub, with the per-action token. The hub is the only path that writes payments.' },
  s8a: { text: 'Step 8 · Fraud scoring, sanctions screening, limits and maker-checker run first. Then the hub writes.',
         say: 'Step eight. The hub runs fraud scoring, sanctions screening, amount limits, and maker-checker, and only then writes the payment. Kill switch three freezes anything the agent has queued.' },
  feed: { text: 'Every action goes to the activity feed: employee, agent, token and decision, for the SIEM and SOAR.',
          say: 'Every action also goes to the activity feed: the employee, the agent, the token, and the decision, for the S.I.E.M. and SOAR.' },

  kills: { text: 'Four kill switches: 0 platform, 1 Agent Identity, 2 Vault, 3 payments hub. Any one of them cuts the chain.',
           say: 'So there are four kill switches, in four places. Zero, in the agent platform. One, in Agent Identity. Two, in Vault. And three, in the payments hub. Any one of them cuts the chain.' },
  soc: { text: 'The SOC runs playbooks with target times, drills the kill switches every quarter, and shares indicators.',
         say: 'The security operations centre runs playbooks with target times: block in seconds, revoke in under a minute, suspend an agent in under five minutes. It drills the kill switches every quarter, and shares indicators with partners.' },
  res1: { text: 'Agent Identity runs active-active in two regions. Vault has a three-node cluster and a DR replica.',
          say: "Agent Identity and Vault sit on the path of every action, so both are built to keep running. Agent Identity runs active-active, in two regions. Vault runs a three-node cluster, with a disaster-recovery replica. That's design choice one." },
  res2: { text: 'If either is down, the design fails closed: agents stop, payments wait, staff carry on.',
          say: 'If either one is down, the design fails closed. Agents stop, payments wait, and staff carry on without agents. And failover is tested against agreed recovery times.' },

  edge: { text: 'The internet edge: every door mapped, no default passwords, critical patches in 24 hours, passkeys everywhere.',
          say: 'Now, around the path. First, the internet edge. Every door is mapped. No default passwords. Critical patches within twenty-four hours. Pass keys, or multi-factor, on V.P.N. and webmail. And machine-speed defences that block what threat detection flags.' },
  third: { text: 'Third parties come in through time-boxed federation; a register says what each supplier holds.',
           say: 'Third parties sign in through federation, time-boxed and just in time. A supplier register records what each supplier holds, and each one gets only the data it needs.' },
  ops: { text: 'Requests for data from authorities go to a disclosure desk: a callback and four eyes first.',
         say: 'Data requests from authorities go to a disclosure desk. Nothing is released before a callback on an independently found number, and four-eyes approval. An agent may draft a reply, but never send it.' },
  pre: { text: "Pre-production follows production's identity rules, with masked data and no shared trust.",
         say: "Pre-production follows production's identity rules, with masked or synthetic data, and no shared trust with production." },
  admin: { text: 'The admin plane: just-in-time admin rights, four-eyes change control, sealed break-glass accounts.',
           say: "And the admin plane. Who can change an agent's ceiling, a Vault policy, or Agent Identity's settings? Only privileged access, just in time, with four-eyes change control. That's design choice seven." },
  obs: { text: 'Across all of it, ISPM and ITDR discover every identity and detect misuse, in every environment.',
         say: "Across all of it, Identity Protection and the S.I.E.M. discover every identity, map who acts for whom, find posture gaps, and detect live threats, in every environment, including pre-production and the edge. That's design choice eight." },

  atkA: { text: "A · Bell, November 2026: an “agentic” attacker reached pre-production. Here, it follows production's rules.",
          say: "Now, four real attacks. A: Bell, in November twenty twenty-six. What Bell calls an agentic threat actor reached a pre-production system. Here, pre-production follows production's rules, and is watched like production." },
  atkB: { text: 'B · Swiss NCSC, November 2026: AI agents got in through default passwords and unpatched systems.',
          say: "B: Switzerland's first confirmed attacks run by A.I. agents. They got in through default passwords, and unpatched internet-facing systems. Here, exposure management, and pass keys on every door, block both." },
  atkC: { text: "C · Chain IQ, June 2025: a supplier's breach leaked bank staff data. Suppliers here hold only what they need.",
          say: "C: Chain IQ, in June twenty twenty-five. A procurement supplier's breach leaked bank staff data. Here, suppliers hold only what they need, and come in through federation, with time limits." },
  atkD: { text: 'D · Revolut, 2026: fake police on a real government mailbox got customer data. The desk calls back first.',
          say: 'D: Revoloot. Fake police, writing from a real government mailbox they had taken over, obtained customer data. Here, the disclosure desk calls back on an independently found number, before anything is released.' },

  notes: { text: 'Eight design choices, each shown on the diagram where its amber number sits.',
           say: 'On the right, the eight design choices, each shown on the diagram, where its amber number sits.' },
  recap: { text: 'Resilient. Revocable at once. Authorized per transaction. Watched end to end. Tested against real attacks.',
           say: 'So, one agent pattern, and every layer around it. Resilient. Revocable at once. Authorized for each transaction. Watched end to end. And tested against real attacks.' },

  end1: { say: 'The agent never holds a secret.' },
  end2: { say: 'And every door around it is guarded too.' },
};

// Chapter marks, by the step they start at.
const CHAPTERS = [
  ['map', 'The map'],
  ['s1', 'Step 1 · Sign in'],
  ['s2', 'Step 2 · Chat with the agent'],
  ['s3', 'Step 3 · Tool call through the gateway'],
  ['s4a', 'Step 4 · Agent token, exchange, per-action token'],
  ['s5', "Step 5 · Approval on the employee's phone"],
  ['s6', 'Step 6 · Vault decides'],
  ['s7a', 'Steps 7 and 8 · Read, and pay through the hub'],
  ['kills', 'Four kill switches and the SOC'],
  ['res', 'Resilience'],
  ['edge', 'Around the path'],
  ['observe', 'ISPM and ITDR'],
  ['atkA', 'Four real attacks'],
  ['notes', 'Eight design choices'],
];

const OPENING = `
  <div class="ey" data-k="ey">Agentic runtime security · target architecture</div>
  <div class="l" data-k="l1">One request. Eight steps. Four kill switches.</div>
  <div class="l alert" data-k="l2">Resilient, built for transactions, and tested against four real attacks.</div>`;
const CLOSING = `
  <div class="l" data-k="l1">The agent never holds a secret.</div>
  <div class="l alert" data-k="l2">And every door around it is guarded too.</div>
  <div class="fine" data-k="fine">Walkthrough of the target architecture (docs/architecture/agentic-runtime-security-target-architecture.pptx).
    IBM Agent Identity was formerly the agent identity service in IBM Verify. Attack facts come from public reporting as of
    November 2026: Bell has not disclosed its entry point, and Revolut's customer figures are the attacker's claims. Token
    values are illustrative. Product names belong to their owners.</div>`;

record({
  out: OUT,
  lines: LINES,
  pages: [{ id: 'arch', file: 'agentic_runtime_target_architecture.html' }],
  async setup({ frame, stage }) {
    await frame('arch', 'targetArch')('film');
    await frame('arch', 'targetArch')('go', 'map', true);
    await stage('card', OPENING);
  },
  async play({ after, stage, frame, caption, speak, chapter }) {
    const arch = frame('arch', 'targetArch');
    const titles = Object.fromEntries(CHAPTERS);
    let last = null;
    const readTime = (id) => Math.max(3.4, (LINES[id].text || LINES[id].say).length / 15);
    const beat = (pause = 0.5) => after(NARRATED || !last ? pause : readTime(last) + pause);
    const say = async (id, pause = 0.5) => {
      await beat(pause);
      if (LINES[id].text) await caption(id); else { await caption(null); speak(id); }
      last = id;
    };
    // Moves the walkthrough to a step (camera, highlights, side panel), then speaks.
    const step = async (name, ids, { pause = 0.6, settle = 1.4 } = {}) => {
      await beat(pause);
      await caption(null); // the last step's caption leaves with its scene
      if (titles[name]) chapter(titles[name]);
      await arch('go', name);
      await after(settle);
      for (const id of ids) await say(id, 0.45);
    };

    // Cold open
    chapter('Introduction');
    await after(1.0); await stage('reveal', 'ey', 'l1'); speak('open1'); last = 'open1';
    await beat(0.6); await stage('reveal', 'l2'); speak('open2'); last = 'open2';
    await beat(1.2); await stage('cardOut');

    // The map
    await step('map', ['ov1'], { pause: 1.0, settle: 1.0 });
    await step('path', ['ov2'], { settle: 1.0 });
    await step('around', ['ov3'], { settle: 1.0 });
    await step('band', ['ov4'], { settle: 1.0 });
    await step('legend', ['ov5'], { settle: 1.0 });

    // One request, step by step
    await step('s1', ['s1a', 's1b']);
    await step('s2', ['s2a']);
    await step('s3', ['s3a', 's3b']);
    await step('s4a', ['s4a1', 's4a2']);
    await step('s4b', ['s4b1', 's4b2']);
    await step('s4c', ['s4c1']);
    await step('s5', ['s5a']);
    await step('s6', ['s6a']);
    await step('s6x', ['s6b']);
    await step('s6y', ['s6c']);
    await step('s7a', ['s7a1']);
    await step('s7b', ['s7b1']);
    await step('s8', ['s8a']);
    await step('feed', ['feed']);

    // Stop it fast, keep it running
    await step('kills', ['kills']);
    await step('soc', ['soc']);
    await step('res', ['res1', 'res2']);

    // Around the path
    await step('edge', ['edge']);
    await step('third', ['third']);
    await step('ops', ['ops']);
    await step('pre', ['pre']);
    await step('admin', ['admin']);
    await step('observe', ['obs']);

    // Four real attacks
    await step('atkA', ['atkA']);
    await step('atkB', ['atkB']);
    await step('atkC', ['atkC']);
    await step('atkD', ['atkD']);

    // The design choices, and the close
    await step('notes', ['notes']);
    await step('recap', ['recap']);
    await beat(1.6); await caption(null);
    await stage('card', CLOSING); await stage('cardIn');
    await after(1.2); await stage('reveal', 'l1'); speak('end1'); last = 'end1';
    await beat(0.6); await stage('reveal', 'l2'); speak('end2'); last = 'end2';
    await beat(1.2); await stage('reveal', 'fine');
    await after(7.0);
  },
}).catch((err) => { console.error(err); process.exit(1); });

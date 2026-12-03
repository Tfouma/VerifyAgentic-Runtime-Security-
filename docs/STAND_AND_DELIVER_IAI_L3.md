# Stand and Deliver: IBM Agent Identity (Level 3)

A talk track and run of show for the recorded demo, built to hit every item on the
**IAI L3 Demo Evaluation Checklist**. Each block is tagged with the checklist item it
covers (for example `[C1]` means checklist section 1), so you and your reviewer can
tick items off as you go.

> **Before you record:** the checklist requires you to use the **IBM Agent Identity
> demo environment from the course**. Screen names below are written generically
> ("agent inventory", "policy editor"). Swap in the exact names you see in the demo
> environment or click-through. The bank story and the agent names are fictional.

---

## 1. At a glance

| | |
|---|---|
| **Target length** | 15 minutes (13 min minimum, 18 min maximum) |
| **Story** | "Northbank" (fictional) is putting AI agents in front of customers and in back-office payments. The CISO can't answer basic questions about them. |
| **Agents in the story** | `cs-assist` customer-service copilot · `pay-ops` payments digital worker · `kyc-rpa` legacy RPA bot |
| **The thread to repeat** | *Every agent gets an identity, an owner, a least-privilege policy, and an audit trail, from creation to retirement.* |
| **Backup plan** | Recorded walkthrough → approved demo video with your narration → click-through environment (see section 5) |

### Run of show

| # | Block | Time | Checklist |
|---|-------|------|-----------|
| 0 | Opening | 0:00–0:30 | — |
| 1 | The client's problem | 0:30–2:30 | C1 pain points |
| 2 | What IBM Agent Identity is | 2:30–3:30 | C1 value proposition |
| 3 | Where clients use it | 3:30–4:45 | C2 use cases |
| 4 | Live demo (beats A–I) | 4:45–12:15 | C3 (all 10 items) |
| 5 | What it means for the client | 12:15–13:00 | C4 |
| 6 | What it means for their users and customers | 13:00–13:45 | C5 |
| 7 | Call to action | 13:45–15:00 | C6 |

---

## 2. Talk track

`SAY` is what you say. `SHOW` is what's on screen. Keep `SAY` lines conversational. Don't read them word for word.

### 0. Opening (30 s)

**SHOW:** title slide or the demo environment landing page.

**SAY:** "Hi, I'm [name], [role] at IBM. In the next fifteen minutes I'll show how
IBM Agent Identity lets an organization put AI agents into production with the same
trust, governance and accountability it expects from its people. I'll use a
fictional bank, Northbank, as our client."

---

### 1. The client's problem (2 min) `[C1 – pain points]`

**SHOW:** a simple slide with the four questions, or speak to camera.

**SAY:**

- "Northbank is moving fast on AI. It has a customer-service copilot answering
  clients, a digital worker that prepares payments, RPA bots from five years ago, and
  dozens of service accounts and API keys behind them. **These agents run with
  privileged access to critical business systems.**"
- "Most of them were **created outside the IAM programme**, by a project team, with a
  shared service account or an API key pasted into a config file. The result is
  **excessive permissions, unmanaged credentials, and very little visibility.**"
- "So when the CISO asks four simple questions, nobody can answer them:"
  1. "**Which agents have access to which systems?**"
  2. "**What actions can each agent perform?**"
  3. "**Are they operating within approved guardrails?**"
  4. "**Who is accountable for each agent's activity?**"
- "And it's not because the IAM team is doing a bad job. **Traditional IAM was
  designed for humans.** It assumes someone joins, moves and leaves, and logs in with
  MFA. Agents don't do MFA, they act autonomously, they call other agents, and they
  can be created in minutes. **Lifecycle, authorization, governance and risk posture**
  for autonomous agents need purpose-built controls."

> Tip: pause after the four questions. They're your hook, and you'll answer each one
> in the demo.

---

### 2. What IBM Agent Identity is (1 min) `[C1 – value proposition]`

**SAY:**

- "IBM Agent Identity is a **purpose-built identity security framework for AI agents
  and non-human identities.**"
- "It gives each agent a **trusted identity, with governance and accountability, from
  creation through retirement.**"
- "Agents are **onboarded, governed, authenticated, authorized, monitored and
  audited** with one consistent security model."
- "And the security team gets **visibility and control without slowing down
  innovation** or limiting what the business gets from AI."

> Bridge line: "Let me show you what that looks like for Northbank's agents."

---

### 3. Where clients use it (1 min 15 s) `[C2 – use cases]`

**SHOW:** one slide with eight icons, or the environment's overview page.

**SAY:** "Clients come to us with eight use cases, and we'll touch every one in the demo:"

| # | Use case | Northbank example |
|---|----------|-------------------|
| 1 | Trusted identities for AI agents, copilots, digital workers, bots and autonomous systems | `cs-assist`, `pay-ops`, `kyc-rpa` each get their own identity |
| 2 | Governing agent access to apps, APIs, databases, cloud platforms and data repositories | Core banking API, CRM, customer data store |
| 3 | Least-privilege, policy-based authorization of agent actions | `cs-assist` can read *one* customer's record, for an open ticket |
| 4 | Agent-to-agent and agent-to-system interactions with strong authentication and authorization | `cs-assist` asks `pay-ops` to issue a refund |
| 5 | Securing machine credentials: API keys, tokens, certificates, secrets | Replace the hard-coded API key on `kyc-rpa` |
| 6 | Lifecycle, ownership and governance for AI and non-human identities | Each agent has a named owner and a review date |
| 7 | Monitoring agent activity with auditable records | Every allowed and denied action is logged |
| 8 | Compliance, risk and AI-governance support through centralized policy | One policy set, evidence for audit |

---

### 4. Live demo (7 min 30 s) `[C3]`

Nine beats. Each beat maps to one or two items in checklist section 3. **Answer the
CISO's four questions out loud as you go.** That's what turns a feature tour into a story.

#### Beat A — Onboard an agent (1 min) `[C3.1]`

**SHOW:** agent inventory → register / onboard a new agent (for example `cs-assist`,
the customer-service copilot). Fill in name, type (AI agent / copilot / digital
worker / service), description and purpose.

**SAY:** "A project team wants to put a customer-service copilot into production. In
the old world it would ask for a service account. Here it **onboards the agent into
IBM Agent Identity** first, as a first-class identity with a stated purpose."

#### Beat B — Establish a trusted identity: owner and accountability (1 min) `[C3.2]`

**SHOW:** agent details: **owner** (a named human), sponsor or business unit, risk
classification, and the governance controls attached (review cadence, approval
workflow).

**SAY:** "Every agent has a **named, accountable human owner.** That answers the
CISO's fourth question, *who is accountable?* If the owner leaves, the agent doesn't
become an orphan. Ownership has to be reassigned."

#### Beat C — How the agent authenticates (1 min) `[C3.3]`

**SHOW:** the agent's credential / authentication settings: its own client identity,
short-lived tokens, certificate or workload identity. Show it calling an enterprise
API or business service.

**SAY:** "The agent **authenticates as itself**, not with a shared service account or
a static API key. It gets short-lived tokens when it calls the core banking API, the
CRM or the data store. **No secret sits in a config file**, so a leaked key can't be
reused for months."

> Use case 5 (credentials and secrets) is covered here. Say it out loud.

#### Beat D — Authorization: what it can do and under which conditions (1 min) `[C3.4]`

**SHOW:** the policy for `cs-assist`: allowed actions (read customer profile, read
balance, create ticket note), **conditions** (only for the customer on the open
ticket, only on behalf of the signed-in customer, business hours / risk level), and
denied actions (bulk export, payments).

**SAY:** "Authentication tells us *who* the agent is. Authorization decides *what* it
can do and *under which conditions*. That's the CISO's second question. The
copilot can read one customer's record, for the ticket it's working on, on that
customer's behalf. It can't export the customer list and it can't move money."

**Agent-to-agent (use case 4):** "When the copilot needs a refund it doesn't get
payment rights. It asks `pay-ops`, and that call is authenticated and authorized too,
with the original customer's delegation carried along."

#### Beat E — Least privilege (45 s) `[C3.5]`

**SHOW:** compare requested versus granted permissions, or an over-privileged agent
(for example `kyc-rpa`, which has read/write on the entire customer database) and the
narrowed policy.

**SAY:** "Here's the risk we're removing. This old RPA bot was given read/write on the
whole customer database because it was easier. **An over-privileged agent is an
insider threat waiting for a prompt injection.** With least-privilege policies, if
the agent is ever manipulated, the blast radius is one record, not five million."

#### Beat F — Visibility, monitoring and audit (1 min) `[C3.6]`

**SHOW:** activity / audit view: agent, action, resource, decision (allowed / denied),
on behalf of whom, timestamp. Point to one **denied** action (for example, an attempt
to export all customers).

**SAY:** "This is the first and third questions: *which agents access which systems*,
and *are they within guardrails?* Every action is recorded: what was allowed, what
was denied, and why. Here the copilot tried a bulk export (perhaps after a
malicious instruction in a ticket), and the policy stopped it. Security operations
gets this in the SIEM, and audit gets evidence without screenshots."

#### Beat G — Govern many agents consistently (30 s) `[C3.8]`

**SHOW:** the agent inventory filtered by type or business unit, and a standard
policy or template applied to several agents.

**SAY:** "Northbank won't have three agents. It'll have three hundred. Standard
policies and controls apply **across the whole fleet**, so every new copilot
inherits the same guardrails instead of each team reinventing them."

#### Beat H — Lifecycle: modify, certify, retire (45 s) `[C3.7]`

**SHOW:** change an agent's scope (modification with approval), a **certification /
access review** where the owner confirms the agent still needs its access, and
**retire / decommission** (credentials revoked, identity disabled, history kept).

**SAY:** "Agents have a lifecycle just like people: **onboard, modify, certify,
retire.** Every quarter the owner certifies the agent still needs what it has. When
the pilot ends, the agent is retired and its credentials are revoked the same day.
No zombie agents with live keys."

#### Beat I — Integration and "without slowing innovation" (30 s) `[C3.9, C3.10]`

**SHOW:** integrations / architecture view (identity provider, IBM Verify, agent
platform such as watsonx Orchestrate, SIEM, data security).

**SAY:** "This isn't another silo. IBM Agent Identity **integrates into existing
identity, security and governance frameworks**: IBM Verify and the IAM platform you
already run, your agent platforms such as watsonx Orchestrate, data security such as
IBM Guardium, and your SIEM."

"And notice what the project team did *not* have to do: wait three weeks for a
security review. **Security, governance and accountability are built into the agent
lifecycle**, so the team shipped the copilot on the standard pattern on day one."

> Close the demo by answering the four questions in one breath:
> "Which agents access which systems? *The inventory.* What can they do? *The policy.*
> Are they in guardrails? *The audit trail.* Who's accountable? *The owner.*"

---

### 5. What it means for the client (45 s) `[C4]`

**SAY:** "For Northbank as an organization:"

- **Centralized governance** for AI agents and non-human identities.
- **Lower risk** through least privilege and policy-based authorization.
- **Visibility** into agent activity, permissions and ownership.
- **Faster adoption of agentic AI**, because the security controls are built in.
- **One consistent governance model** for human *and* non-human identities.
- **A stronger compliance posture**, with complete audit trails and activity logs.
- **Less operational burden** from automated lifecycle and policy enforcement.
- **Alignment** between the AI, cybersecurity and risk teams.
- **Confidence** to put autonomous agents into critical business processes.

> On camera, say five or six of these naturally. You don't need all nine.

---

### 6. What it means for their users and customers (45 s) `[C5]`

**SAY:** "And for Northbank's customers and employees:"

- **Trust** that the AI agents they talk to operate within approved business and security guardrails.
- **Better protection** of their personal and financial data.
- **Less chance** of an autonomous system taking an action nobody authorized.
- **Transparency** into how AI-driven processes access their information.
- **A consistent, secure experience** across AI-powered apps and digital assistants.
- **Resilience** against credential theft, privilege misuse and rogue agent behaviour.
- **New AI services sooner**, without cutting corners on security or compliance.

---

### 7. Call to action (1 min) `[C6]`

Offer **one primary next step and one alternative.** Don't list all seven.

**SAY:** "So, a suggested next step for Northbank. **Start with an Agentic AI
security assessment:** we review your existing AI, automation, RPA and machine
identities, find who owns them and where the governance gaps are. That usually takes
a few weeks and gives you the inventory your CISO is asking for."

"From there, we'd run a **proof of concept** to onboard and govern two or three of
your real agents in your environment, and a **roadmap session** to plan the
integration with IBM Verify, IBM Guardium, watsonx and your existing IAM."

"If it's useful, I can also set up a **deeper technical session** on the architecture
with your identity team. Which of those would be most valuable for you?"

**Closing line:** "Your agents are already acting on your behalf. IBM Agent Identity
makes sure you always know who they are, what they can do, and who answers for them.
Thank you."

Other CTAs you can swap in: an AI governance and agent lifecycle workshop; joint
planning workshops on integrating IBM Agent Identity with IBM Verify, IBM Guardium,
IBM watsonx, existing IAM platforms and enterprise security controls.

---

## 3. Self-check before you submit

Watch your recording once with this list open.

**C1 – Pain points and value proposition**
- [ ] Agents, copilots, RPA and machine identities with privileged access
- [ ] Created outside IAM → excessive permissions, unmanaged credentials, low visibility
- [ ] The four questions (access, actions, guardrails, accountability)
- [ ] Traditional IAM was built for humans
- [ ] Purpose-built framework for AI agents and NHIs
- [ ] Trust, governance and accountability from creation to retirement
- [ ] Onboarded, governed, authenticated, authorized, monitored, audited
- [ ] Visibility and control without slowing innovation

**C2 – Use cases** (at least 5 named; aim for all 8)
- [ ] Trusted identities · [ ] Governing access to apps/APIs/data · [ ] Least privilege
- [ ] Agent-to-agent · [ ] Credentials and secrets · [ ] Lifecycle and ownership
- [ ] Monitoring and audit · [ ] Compliance and AI governance

**C3 – Demonstrated** (these are the ones reviewers look at most closely)
- [ ] Onboarded an agent (Beat A)
- [ ] Trusted identity with owner, accountability, governance (Beat B)
- [ ] Authentication to apps/APIs/data (Beat C)
- [ ] Authorization: what actions, under which conditions (Beat D)
- [ ] Explained least privilege and over-privileged risk (Beat E)
- [ ] Visibility, monitoring and audit (Beat F)
- [ ] Lifecycle: onboard, modify, certify, retire (Beat H)
- [ ] Consistent policies across multiple agents (Beat G)
- [ ] Integration with existing identity, security and governance (Beat I)
- [ ] Security built into the lifecycle without slowing AI innovation (Beat I)

**C4 – Client benefits** (≥ 4) · **C5 – User/customer benefits** (≥ 4) · **C6 – A clear call to action** (≥ 1, ending with a question)

---

## 4. Delivery tips

- **Tell one story.** Use the same three agents from the use-case slide all the way
  through the demo. Reviewers remember stories, not menus.
- **Signpost the checklist without reading it out.** Short phrases like "that's least
  privilege", "that's the audit trail" or "that's the lifecycle" make it easy for the
  reviewer to tick boxes.
- **Show one denied action.** A blocked bulk export is the most memorable moment in
  the demo. Don't skip it.
- **If a screen doesn't exist in the environment, explain it.** C3 says *"demonstrated
  and/or discussed"*. Say "the environment is read-only, so let me describe what
  happens here" and keep going.
- **Camera and audio:** face on camera for opening and close, screen share for the
  demo, 1080p, browser zoom 110–125%, pop-ups disabled, notifications off.
- **Pace:** about 140 words a minute. Rehearse with a timer twice, and record once
  end to end before the real take.

---

## 5. Backup plan (from the course's demo environment guidance)

The shared demo environment is read-only for most functions, may be in different
states because of concurrent use, and can be temporarily unavailable. Have a backup
ready before you press record.

1. **Record your own demo:** capture your walkthrough ahead of time with your own narration and pacing.
2. **Use an existing approved demo video:** play it, pause where needed, and narrate it yourself using the beats above.
3. **Use the click-through environment:** walk the interactive experience at your own pace, with pop-ups disabled, focusing on the key use cases.

Whatever you use, the talk track stays the same: beats A–I still map to checklist section 3.

---

## 6. Questions a reviewer or client might ask

| Question | Short answer |
|----------|--------------|
| "How is this different from our existing IAM / PAM?" | Those were built for humans and static service accounts. Agents need per-action authorization, delegation from a human, ownership and lifecycle at machine speed. IBM Agent Identity extends your IAM. It doesn't replace it. |
| "Our agents only have read access." | Reading every customer record is already a data breach. Least privilege limits which records and under which conditions. |
| "Won't this slow our AI teams down?" | Standard onboarding patterns and inherited policies mean teams ship faster, because the security review is built in. |
| "What about agents we don't know about?" | Start with the assessment: inventory existing AI, RPA and machine identities and find the ones without owners. |
| "What about agent-to-agent calls?" | Each hop is authenticated and authorized, and carries the delegation from the original human. |

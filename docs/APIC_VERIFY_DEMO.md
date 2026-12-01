# Demo Plan: IBM Verify + IBM API Connect

**"The API key says which app. Verify says who, and whether they may."**

A demo kit that shows IBM clients why IBM Verify and IBM API Connect are worth more
together than either one alongside another identity provider. It starts from the
whiteboard session and turns it into a story you can run, show and defend.

> **Before you show this to a client:** check product names, editions and current
> features with your IBM product team or Client Engineering. The simulation in
> `apic_demo/` is a teaching model of the integration pattern. It is not IBM code. The
> competitor notes in section 6 are positioning guidance, not verified feature claims.
> Check each competitor's current documentation before you make a comparison in front
> of a client.

---

## 1. What the whiteboard says

Here is how this plan reads the board. Each label is followed by the product it stands for:

| On the board | Read as | Role |
|---|---|---|
| **Dev → Portal → "API key"** | API Connect **Developer Portal** | A developer signs up, registers an app, subscribes to a plan and gets a client ID (the API key) |
| **Appl Clientes + API key** | Client applications (web, mobile, partner, AI agents) | They call APIs with the key |
| **APIC: gateway / Api / Api / OAuth / API key / Aut** | API Connect **API Manager + DataPower API Gateway** | Checks the key, the OAuth token and the policy |
| **id provider · API key · VERIFY · id ↔ API key** | **IBM Verify** | Issues tokens, binds each client ID to an accountable owner and verifies the person behind the call |
| **AD** (box connected to Verify) | **Active Directory**, connected through Verify Bridge | Source of truth for people, groups and status |
| **App Integration · App… · wM int** | **webMethods Integration** (or App Connect) | Integration flows behind the gateway |
| **Backends / Clients, connectors** (cylinder, D, triangle) | Databases, ERP/CRM, mainframe | Reached through integration connectors |
| **ABAC / RBAC** | Policy model | The role decides *which* operations; attributes decide *which records and how much* |
| **"??" arrows** from the app to the IdP and gateway | Open design questions | Answered in section 8 |

The same architecture, cleaned up (GitHub renders this):

```mermaid
flowchart LR
  Dev([Developer]) -->|SSO via Verify, registers app| Portal[API Connect<br/>Developer Portal]
  Portal -->|client ID = API key| App
  User([Employee / customer]) --> App[Client app or AI agent]
  App -->|1. sign in: OIDC| Verify[IBM Verify]
  App -->|2. API key + Bearer token| GW[DataPower API Gateway<br/>API Connect]
  GW -->|3. introspect / validate JWT| Verify
  Verify <-->|users, groups, status| AD[(Active Directory)]
  Portal -.->|client ID ↔ owner| Verify
  GW -->|4. identity forwarded: sub, act| WM[webMethods Integration]
  WM -->|connectors| BE[(CRM · Payments · Mainframe)]
```

**The weak spot the board exposes:** "API key" appears five times. An API key
identifies an *application*. It doesn't tell you who is using it, it doesn't change
when that person leaves, and anyone who copies it gets the same access. The demo is
built on that gap.

---

## 2. Run it

Needs Python 3.9+, no dependencies.

```bash
python3 -m apic_demo.run
```

```bash
python3 -m unittest discover tests
```

For the visual, open `apic_demo/architecture.html` in a browser. Switch between **API
key only** and **API Connect + IBM Verify**, click any of the ten requests, or press
**Play all ten**. The page shows the request travelling through the architecture and
stopping at the exact gateway check that denies it.

Amounts are in **CAD**. For a US audience, set `CURRENCY = "USD"` in `apic_demo/money.py` and run `python3 -m apic_demo.export`. The figures stay the same; only the currency label changes.

After changing a scene in `apic_demo/scenario.py`, run `python3 -m apic_demo.export` to
refresh the data embedded in the page. A test fails if the page and the model disagree.

| File | What it is |
|---|---|
| `apic_demo/identity.py` | Mock AD and Verify: RBAC scopes, ABAC claims, adaptive MFA, token exchange, introspection, client ↔ owner binding |
| `apic_demo/gateway.py` | Mock API Connect gateway, with the API-key-only and Verify policy chains |
| `apic_demo/backends.py` | Mock webMethods flow, CRM and refunds ledger, and an audit log |
| `apic_demo/scenario.py` | The ten requests, run in both set-ups |
| `apic_demo/architecture.html` | The interactive architecture page for the room and for recordings |

---

## 3. The ten requests

The same gateway, apps and people, run twice. **Three requests are ordinary work** and
must succeed both times, which shows that the controls don't slow the business.
**Seven requests are abuse.**

| # | Scene | API key only | + IBM Verify | Control that fires | The point to make |
|---|---|---|---|---|---|
| 1 | Everyday lookup | 200 | 200 | — | No friction for real work |
| 2 | Small refund ($200 CAD) | 200 | 200 | — | Same |
| 3 | **Leaked API key** exports all customers | 200, 6 records | **401** | Token introspection | A key alone is no longer enough. It must come with a person's token |
| 4 | **Leaver** refunds $9,500 CAD from a saved session | 200, $9,500 CAD | **401** | AD disable → Verify → introspection | Offboarding in AD now reaches the APIs |
| 5 | Support agent **exports everything** | 200, 6 records | **403** | Scope (RBAC) | The role decides the operation, not the app's plan |
| 6 | Canadian staff reads a **US record** | 200, 1 record | **403** | Attributes (ABAC) | Data residency enforced per record |
| 7 | Refund **above authority** ($25,000 CAD) | 200, $25,000 CAD | **403** | Attributes (ABAC) | Limits come from who the person is |
| 8 | **Phished password** from abroad at 03:10 | 200, $800 CAD | **401** | Verify adaptive access (MFA) | Risk-based sign-in stops the attacker before any token exists |
| 9 | AI agent reads one record for Alice | 200 | 200 | — | Agents work. The audit shows *Alice via claims-agent* |
| 10 | AI agent **prompt-injected** to export all | 200, 6 records | **403** | Delegated scope (token exchange) | The agent can never hold more than the person delegated |

**Scoreboard**

| | API key only | API Connect + Verify |
|---|---|---|
| Abuse stopped | 0 of 7 | **7 of 7** |
| Customer records exposed | 19 | **0** |
| Money moved by abuse | $35,300 CAD | **$0 CAD** |
| Legitimate work served | 3 of 3 | **3 of 3** |
| Allowed calls traced to a named person | 0 of 10 | **3 of 3** |

All figures are fictional and come from the simulation.

---

## 4. Value by audience

| Audience | What they get from the pair |
|---|---|
| **CISO / security** | Every API call is tied to a person (and to an agent where one is involved). Leaked keys stop working on their own. AD offboarding reaches APIs. MFA and risk checks protect API access, not just portal logins. |
| **API product owner** | Plans and subscriptions still work as before. The identity layer adds who-may-do-what without rewriting APIs. Partners and developers sign in once, with Verify SSO, to the portal. |
| **Developers** | Standard OAuth 2.0 / OIDC, with no custom auth code in each API. Self-service onboarding in the portal. |
| **Integration / backend teams** | webMethods flows receive a verified identity, so backends can log and decide on it without each system integrating with AD. |
| **Audit / compliance** | One trail from the AD account to the token, the API call and the backend record. Data-residency and limit rules are applied centrally (useful as evidence for Canadian obligations such as PIPEDA, Quebec Law 25 and OSFI Guideline B-13 for federally regulated financial institutions; confirm scope with the client's compliance team). |
| **AI programme** | Agents get their own client identity and a *delegated* token from a human, limited to that human's scope. This links to the agentic demo in this repo (`docs/WORKSHOP_PLAN.md`). |

---

## 5. Why both from IBM: the differentiators to lead with

Be honest with the client: **API Connect works with any standards-based OAuth provider**,
and **Verify can protect any gateway**. The case for buying both from IBM doesn't depend
on technical lock-in. It rests on these points:

1. **One stack from the portal to the backend.** API Connect (portal, manager,
   gateway) plus webMethods (integration, connectors, mainframe) plus Verify (identity,
   MFA, adaptive access), with Verify Governance and Verify Identity Protection to add
   later. Few vendors cover API management, integration *and* identity.
2. **Hybrid and regulated estates.** API Connect and DataPower run on-premises, on
   OpenShift, or as SaaS. Verify comes as SaaS, with Verify Access for on-premises
   web and API protection. This fits banks, insurers, government and telcos that can't
   put every control in one public cloud.
3. **Mainframe and core systems.** IBM Z and core-system connectivity through
   webMethods/z/OS Connect behind the same gateway and identity. (Check the exact
   connector list for the client.)
4. **Identity forwarded end to end.** The person and the agent travel from the token,
   through the gateway, into integration flows and the backend audit, using one vendor's
   documentation and support.
5. **Agentic AI path.** Use the same pattern for AI agents: agent client IDs, token
   exchange and delegated scope, then add Verify Identity Protection for posture and
   threat detection on those identities. (See the agentic demo in this repo.)
6. **Commercial and services.** One account team, one support path for cross-product
   incidents, IBM Consulting and Client Engineering to build the proof of value.
   (Discuss bundling with your sales leadership. Don't promise it.)

---

## 6. Positioning against other identity vendors

**How to use this table:** most clients already own one or more of these products. In most
cases the strongest move is to **coexist and add value**, not to rip out what they have.
Check every competitor statement against the vendor's current documentation before you
use it.

| Vendor | What they are known for | Typical API story | How to position API Connect + Verify |
|---|---|---|---|
| **Microsoft Entra ID** (+ Azure API Management) | Workforce IdP for Microsoft 365 estates; strong Conditional Access | Entra + Azure APIM is the closest bundled rival | Lead with hybrid, multi-cloud and on-premises gateways, mainframe integration and full API lifecycle with a developer portal. Verify can federate with Entra: Entra stays the workforce IdP, and Verify handles API, CIAM and partner identity if that suits the client. |
| **Microsoft Active Directory** | On-premises directory (Kerberos, LDAP) | Not an OAuth provider for modern APIs on its own (AD FS can issue tokens) | **Not a competitor. It's a source.** Verify brings AD identities and status to APIs (scene 4). |
| **Okta** (Workforce / Customer Identity) | Cloud IdP, broad SaaS integrations, developer-friendly CIAM | Partners with third-party gateways. No API management suite of its own | API Connect works with Okta too, so don't argue technical fit. Argue a single vendor for gateway, integration and identity, hybrid deployment, and Verify's adaptive access and identity threat protection in the same portfolio. |
| **Ping Identity** (incl. ForgeRock) | Enterprise SSO/CIAM, strong federation, API access security products | Credible API access control | Ping secures API access but is not a full API management and integration platform. Lead with portal, plans, analytics and webMethods integration plus identity under one vendor. |
| **SailPoint** | Identity governance (IGA): access reviews, certifications, provisioning | Governs entitlements and doesn't enforce API calls at runtime | **Complementary.** SailPoint can govern the AD groups that Verify maps to scopes. If governance is in play, IBM Verify Governance is the IBM alternative. |
| **CyberArk** | Privileged access, secrets management for apps and API keys, workforce identity | Vaults keys and secrets | A vaulted key is still a key. It says *which app*, not *who*. Position Verify for per-person, per-call authorization. Keep CyberArk (or IBM Verify Privilege) for secrets and privileged sessions. |
| **BeyondTrust** | Privileged access, password safe, identity threat detection | Protects privileged credentials, not API business authorization | Same as CyberArk: complementary for privilege. Verify Identity Protection is the IBM answer for identity threat detection and response (ITDR). |

**Lines to use in the room**

- "Keep your IdP for what it does well. The question is who decides, on every API call,
  whether *this person* may do *this action* on *this record* right now."
- "A key in a vault is safer than a key in Git. It is still a key."
- "If HR disables someone in AD at 17:00, how long until your payments API notices?"

---

## 7. Live lab (proof of value)

The simulation is Tier A. For Tier B, build the same ten scenes on real products in an
isolated sandbox with fictional data. **Check each setting against the current product
documentation for the versions you deploy.**

### IBM Verify tenant
1. Connect **Active Directory** through Verify Bridge (or the identity agent). Sync
   users, groups, and attributes such as `region` and `employeeStatus`.
2. Create the application(s) and API clients for the Claims Portal and the Claims
   assistant agent. Record the **owner** for each one (the "id ↔ API key" binding).
3. Map AD groups to scopes (`customers:read`, `customers:export`, `payments:refund`),
   and add `region` and `refund_limit` as token claims through attribute mapping.
4. Turn on **adaptive access / MFA** policies for the portal and the app sign-in.
5. For the agent scene, configure **token exchange** (or an equivalent delegation flow)
   so the agent token carries the person (`sub`) and the agent (`act`) with narrower scope.
6. **Offboarding check:** confirm in the lab that disabling a user in AD stops
   existing tokens from passing introspection. If it doesn't, add a step to revoke
   grants in the offboarding workflow, and keep access tokens short-lived. Scene 4
   depends on this, so test it first.

### IBM API Connect
1. Developer Portal: add an **OIDC user registry** that points at Verify, so developers
   sign in with Verify SSO.
2. Create a **third-party OAuth provider** that points at Verify's introspection endpoint.
   Alternatively, validate JWTs locally against Verify's JWKS: this is faster, but a
   disabled user only loses access when the token expires.
3. Security definitions on each API: **client ID (API key) AND OAuth**, with scopes per
   operation.
4. In the assembly, add the ABAC rules (region vs. record, amount vs. `refund_limit`)
   with GatewayScript or a policy call. Then forward `sub` / `act` downstream as a signed
   header or JWT.
5. Products and plans: Customer API and Payments API, subscribed by the two apps.

### webMethods Integration
1. Flows for read, export and refund against a mock CRM and ledger.
2. Log the forwarded `sub` and `act` on every call. This is the audit trail you show
   at the end of the demo.

### Optional
- Forward gateway and Verify events to a SIEM (e.g. QRadar or the client's own) to show
  one correlated trail.
- Add Verify Identity Protection to show posture findings on the client IDs (unused
  keys, keys owned by leavers).

---

## 8. Open questions from the board ("??" arrows)

| Question | Recommendation for the demo |
|---|---|
| Which OAuth flow does the app use? | Authorization code + PKCE for apps with a person, client credentials only for genuine machine-to-machine calls, and token exchange for agents acting for a person |
| Introspection or local JWT validation? | Introspection in the demo, so revocation shows instantly. In production, consider short-lived JWTs, possibly with introspection for high-risk operations such as refunds |
| Where does ABAC live? | Attributes come from Verify (claims); the decision runs in the gateway assembly. For complex rules, consider an external policy decision point |
| What happens to the API key? | Keep it. It identifies the app for plans, rate limits and analytics. It is no longer enough *on its own* |
| Key ↔ identity binding | Every client ID has an owner in Verify. Use that to find keys owned by leavers and to rotate them |

---

## 9. Running the workshop (60 minutes)

| Time | Block |
|---|---|
| 5 min | Redraw their architecture on the whiteboard: where do API keys live today? |
| 10 min | Open the architecture page in **API key only** mode and press **Play all ten**. Let the scoreboard land: 0 of 7 stopped, 19 records, $35,300 CAD. |
| 15 min | Switch to **API Connect + IBM Verify** and replay. Pause on scenes 3, 4, 8 and 10 and ask, *"Would you catch this today?"* |
| 15 min | Discovery questions (below). |
| 15 min | Agree the proof of value: their top three APIs, their AD and five of the ten scenes. |

**Discovery questions**
- How many API keys are live today? Who owns each one? How many are owned by people who have left?
- When someone leaves, which systems remove their API access, and how long does it take?
- Can you say *which person* made a given call to your payments or customer API last Tuesday?
- Do your APIs make decisions on attributes (region, limit, customer segment) today, or does each backend do it again?
- Are AI agents or copilots calling your APIs? With whose credentials?

**Objections**

| Objection | Response |
|---|---|
| "We already have Okta / Entra." | Keep it. API Connect can use it. Show which of the seven scenes it covers on your gateway today, and where Verify adds adaptive access, delegated agent tokens and the client ↔ owner binding. |
| "OAuth adds latency." | Use local JWT validation for most calls and introspection only for sensitive operations. Measure it in the proof of value. |
| "Our APIs are internal only." | Scenes 4, 5, 6 and 7 are internal users. Scene 10 is an internal AI agent. |
| "We rotate keys every 90 days." | Scene 3 takes minutes, not 90 days. |

---

## 10. Handling statistics

Don't quote breach costs or the share of breaches caused by API keys unless you take the
number from a current, citable source, such as the latest IBM *Cost of a Data Breach*
report. The demo's own numbers (19 records, $35,300 CAD) are fictional and must be labelled that way.

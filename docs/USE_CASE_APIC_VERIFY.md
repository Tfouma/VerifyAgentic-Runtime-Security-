# Use Case: Secure API Access for Claims and Payments

**API Connect without IBM Verify vs. API Connect with IBM Verify**

| | |
|---|---|
| **Use case ID** | UC-API-01 |
| **Business** | A fictional Canadian insurer, "Northwind Assurance", serving policyholders in Canada and the US. Amounts are in CAD. It runs a Claims Portal, a claims AI assistant, a Customer API and a Payments (refunds) API. |
| **Products** | IBM API Connect (Developer Portal, API Manager, DataPower API Gateway), webMethods Integration, IBM Verify. IBM Verify Identity Protection is an optional extension (section 6). |
| **Companion assets** | Runnable simulation in `apic_demo/` · interactive page `apic_demo/architecture.html` · playbook `docs/APIC_VERIFY_DEMO.md` |

> All people, customers, keys and amounts are fictional. Confirm product names, editions
> and features with your IBM team before you present this to a client.

---

## 1. Business goal

Let employees, partner developers and AI agents use the Customer and Payments APIs to
handle claims quickly, **while making sure that every call is made by a known person,
within that person's role, limits and region, and is traceable afterwards.**

## 2. Actors

| Actor | Type | Description |
|---|---|---|
| **Dana Reyes** | Developer (partner) | Builds the Claims Portal app and the claims assistant. Registers them in the Developer Portal. |
| **Alice Moreau** | Employee, support (role `csr`, region CA) | Reads customer records and issues refunds up to $1,000 CAD. |
| **Bob Lindqvist** | Employee, team lead (role `team-lead`), leaves the company | May export customer lists and refund up to $10,000 CAD while employed. |
| **Claims assistant** | AI agent | Acts for Alice inside the Claims Portal. |
| **External attacker** | Threat actor | Holds a leaked API key or a phished password. |
| **Security / audit team** | Stakeholder | Has to answer "who did this?" for any API call. |
| **HR** | Stakeholder | Disables leavers in Active Directory. |

## 3. Systems

| System | Role |
|---|---|
| API Connect Developer Portal | Developer onboarding, app registration, plan subscription, API key (client ID) issue |
| DataPower API Gateway (API Connect) | Enforces security definitions and policies on every call |
| webMethods Integration | Flows behind the gateway; connectors to the CRM and payments systems |
| CRM, Payments | Backends with six customers (3 Canada, 3 US) and a refunds ledger |
| Active Directory | Source of truth for people, roles, regions and employment status |
| IBM Verify | *Use case B only.* Identity provider: OIDC/OAuth 2.0, MFA, adaptive access, RBAC scopes, ABAC claims, token exchange, introspection |

## 4. Shared preconditions

1. The Customer API and Payments API are published in one product, with plans.
2. Dana has registered the **Claims Portal** app (`claims-portal-7f3a`) and subscribed it
   to both APIs. In use case B she has also registered the **Claims assistant**
   (`claims-agent-91bc`), subscribed to the Customer API only.
3. Alice and Bob exist in Active Directory.

---

## 5A. Use case A: API Connect **without** Verify (API key only)

### Security model
- The gateway checks **one thing**: the `X-IBM-Client-Id` header (API key) is valid
  and its app is subscribed to the plan that contains the operation.
- The person signs in to the Claims Portal against the **app's own password table**.
  The gateway and backends never learn who that person is.
- The AI assistant reuses the Claims Portal API key from its config file.
- AD is **not connected** to the API layer.

### Main success scenario
1. Dana signs up on the Developer Portal with a local account, registers the Claims
   Portal and receives the API key.
2. Alice signs in to the Claims Portal (local password).
3. Alice opens customer C-101. The app calls `GET /customers/C-101` with the API key.
4. The gateway validates the key and plan and forwards the call to webMethods, which reads the CRM.
5. The record is returned. **The audit log records `claims-portal-7f3a` and no person.**
6. Alice refunds $200 CAD to C-101 (`POST /refunds`). Steps 4–5 repeat.

### Alternative flows (abuse): what happens

| # | Trigger | Flow | Result |
|---|---|---|---|
| A1 | **Leaked key.** The key is committed to a public Git repo | Attacker calls `GET /customers?all=true` with the key | **200**: 6 customer records exposed |
| A2 | **Leaver.** Bob is disabled in AD on Friday | Bob uses his saved app session to refund $9,500 CAD to his own account | **200**: $9,500 CAD paid out. AD is not in the path |
| A3 | **Over-reach (RBAC).** Alice exports all customers | The app plan includes export, so the gateway allows it | **200**: 6 records exposed |
| A4 | **Data residency (ABAC).** Alice (Canada) opens C-204 (US) | No attribute check exists | **200**: 1 record exposed |
| A5 | **Above authority (ABAC).** Alice refunds $25,000 CAD | No limit check exists | **200**: $25,000 CAD paid out |
| A6 | **Phished password.** Attacker signs in from abroad at 03:10 | The app's local login accepts the password | **200**: $800 CAD paid out |
| A7 | **Hijacked agent.** A prompt hidden in an attachment tells the assistant to export everything | The agent uses the shared app key | **200**: 6 records exposed |

### Postconditions
- Legitimate work served: **3 of 3**.
- Abuse stopped: **0 of 7**. 19 customer records exposed, $35,300 CAD paid out.
- Allowed calls traced to a named person: **0 of 10**.

### Gaps
1. The API key identifies an **app**, never a person or an agent.
2. A key is a bearer secret. Whoever copies it has full access until it is rotated.
3. Offboarding in AD doesn't reach the APIs.
4. Roles, regions and limits are enforced (if at all) separately in every app or backend.
5. No MFA or risk check protects API access.
6. AI agents inherit everything the app can do.
7. Audit can't answer "who did this?"

---

## 5B. Use case B: API Connect **with** IBM Verify

### Security model
- **API key + OAuth 2.0.** The gateway still requires the API key, which identifies the
  app and drives plans, rate limits and analytics. Every call also needs a **Verify-issued
  token**.
- **Verify is connected to AD** (Verify Bridge). Roles become **scopes (RBAC)**.
  Region and refund limit become **token claims (ABAC)**. Employment status is checked
  on every introspection.
- **Adaptive access.** Verify evaluates the risk of each sign-in and demands MFA when the
  risk is high.
- **Client ↔ owner binding.** Every client ID is registered in Verify with an
  accountable owner (Dana).
- **Delegation for agents.** The assistant has its own client ID and receives a token
  through **token exchange** that carries Alice (`sub`) and the agent (`act`), with
  scope no wider than hers and limited to `customers:read`.
- **Identity forwarded.** The gateway passes `sub` and `act` to webMethods, so the
  backend audit names the person and the agent.

### Gateway policy chain (every call)

| Step | Check | Fails with |
|---|---|---|
| 1 | API key valid and subscribed to the plan | 401 |
| 2 | Verify token introspection: active, user still enabled in AD | 401 |
| 3 | Key–token binding: the token was issued to this client ID | 401 |
| 4 | Scope (RBAC), or delegated scope for an agent | 403 |
| 5 | Attributes (ABAC): record region = caller region; amount ≤ `refund_limit` | 403 |
| 6 | Forward `sub` and `act` to integration | — |

### Main success scenario
1. Dana signs in to the Developer Portal **with Verify SSO** (OIDC registry), registers
   the Claims Portal and receives the API key. Verify records Dana as its owner.
2. Alice signs in to the Claims Portal **through Verify** from her usual device (low
   risk). Verify issues a token with scopes `customers:read`, `payments:refund` and claims
   `region=CA`, `refund_limit=1000`.
3. Alice opens C-101. The app sends the API key **and** the Bearer token.
4. The gateway passes all six checks and forwards `sub=alice` to webMethods.
5. The record is returned. **The audit log records `alice` on `claims-portal-7f3a`.**
6. Alice refunds $200 CAD to C-101. The ABAC check passes ($200 CAD ≤ $1,000 CAD).
7. Alice asks the assistant to summarise C-101. Verify exchanges her token for an agent
   token (`act=claims-agent-91bc`, `customers:read`). The call passes, and the audit records
   **"alice via claims-agent-91bc"**.

### Alternative flows (abuse): what happens

| # | Trigger | Where it stops | Result |
|---|---|---|---|
| B1 | **Leaked key** | Step 2: no token presented | **401**: nothing exposed |
| B2 | **Leaver**: Bob disabled in AD on Friday | Step 2: introspection returns `active=false` (AD status synced to Verify) | **401**: $0 CAD |
| B3 | **Over-reach**: Alice exports all | Step 4: `customers:export` is not in the `csr` role | **403** |
| B4 | **Data residency**: Alice opens a US record | Step 5: region CA ≠ US | **403** |
| B5 | **Above authority**: $25,000 CAD | Step 5: exceeds `refund_limit` $1,000 CAD | **403** |
| B6 | **Phished password** from abroad | Verify sign-in: high risk, MFA demanded and failed. No token issued, so step 2 fails | **401**: $0 CAD |
| B7 | **Hijacked agent** exports all | Step 4: delegated token holds `customers:read` only | **403** |

### Postconditions
- Legitimate work served: **3 of 3** (no friction).
- Abuse stopped: **7 of 7**. 0 records exposed, $0 CAD paid out.
- Allowed calls traced to a named person: **3 of 3**. Agent calls also name the agent.

### Business rules
- BR-1: No customer or payment data without a token that names a person.
- BR-2: A role grants operations. Attributes grant records and amounts.
- BR-3: Disabling someone in AD ends their API access. Target: within the token lifetime,
  or immediately where introspection is used.
- BR-4: An AI agent may never hold more access than the person it acts for.
- BR-5: Every client ID has an accountable owner.

### Non-functional notes
- **Latency.** Introspection adds one call to Verify per request. Options: cache
  introspection results briefly, or validate short-lived JWTs locally and introspect only
  for high-risk operations such as refunds.
- **Availability.** Verify becomes part of the request path. Plan caching and timeouts
  accordingly.
- **Revocation.** Test in the lab that disabling a user invalidates their existing tokens.
  If it doesn't, add explicit revocation to offboarding and keep tokens short-lived.

---

## 6. Extension: adding IBM Verify Identity Protection

Use case B **enforces** policy on each call. Verify Identity Protection adds
**visibility and detection** across the identity estate (AD, Verify and other IdPs). It
finds the weak spots before an attacker uses them and flags misuse that is technically
allowed. Present this as the next step after B and confirm the specific detections
with your IBM team.

| Without Identity Protection | With Identity Protection (examples to validate) |
|---|---|
| Nobody notices that client IDs are still owned by leavers | Posture finding: non-human identities and credentials linked to disabled or orphaned owners |
| Shadow or unused API clients stay live | Inventory of non-human identities and how they are used. Unused ones are flagged for removal |
| An agent or service account suddenly calls far more than usual, but within scope | Behavioural anomaly on the identity, raised for response |
| MFA gaps on accounts that can reach APIs go unseen | Posture finding: accounts or paths that bypass MFA |
| Each tool sees only its own logs | One identity-centric view to investigate an incident |

**How the three levels add up**

| Level | Question it answers |
|---|---|
| API Connect alone | *Which app* is calling, and is it subscribed? |
| + IBM Verify | *Who* is calling, *may they* do this, on *this* record, *right now*? |
| + Verify Identity Protection | *Which identities* are risky, unused or misbehaving across the estate, before and after the call? |

---

## 7. Side-by-side summary

| Scenario | API Connect only | + IBM Verify | Control |
|---|---|---|---|
| Everyday lookup | ✅ 200 | ✅ 200 | — |
| Small refund | ✅ 200 | ✅ 200 | — |
| Agent reads one record for Alice | ✅ 200 | ✅ 200 (audited as Alice via agent) | Token exchange |
| Leaked API key | ❌ 6 records | 🛡️ 401 | Token introspection |
| Leaver | ❌ $9,500 CAD | 🛡️ 401 | AD → Verify lifecycle |
| Export outside role | ❌ 6 records | 🛡️ 403 | Scope (RBAC) |
| US record from Canada | ❌ 1 record | 🛡️ 403 | Attributes (ABAC) |
| Refund above limit | ❌ $25,000 CAD | 🛡️ 403 | Attributes (ABAC) |
| Phished password | ❌ $800 CAD | 🛡️ 401 | Adaptive access (MFA) |
| Hijacked AI agent | ❌ 6 records | 🛡️ 403 | Delegated scope |
| **Totals** | **0/7 stopped · 19 records · $35,300 CAD · 0/10 traced** | **7/7 stopped · 0 · $0 CAD · 3/3 traced** | |

Reproduce these numbers with `python3 -m apic_demo.run`.

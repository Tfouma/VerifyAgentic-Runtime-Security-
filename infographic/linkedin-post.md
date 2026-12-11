# LinkedIn post: AI Governance with IBM

Attach `ai-governance-with-ibm.png` (or the smaller `.jpg`) and paste the text below.
LinkedIn shows plain text, so the post has no Markdown formatting. It is about 2,300
characters, well under LinkedIn's 3,000-character limit.

```text
AI Governance with IBM, mapped layer by layer.

Building AI agents is the easy part now. Keeping them compliant, secure and accountable at scale is the hard part. Many teams don't realize IBM covers every layer of it, from regulation down to runtime.

Here's how the IBM portfolio maps to each layer:

1. Regulation & policy
→ watsonx.governance Compliance Accelerators for the EU AI Act, ISO/IEC 42001 and NIST AI RMF.
→ The IBM AI Risk Atlas and the IBM AI Ethics Board.

2. Guardrails
→ Granite Guardian (open source) and the watsonx.governance Guardrail Manager.
→ Harm and bias detection, jailbreak and prompt-injection defense, groundedness and tool-call checks.

3. Identity & access for agents
→ IBM Agent Identity, IBM Verify and HashiCorp Vault. Agent Identity became generally available in October 2026.
→ Every agent is registered, delegated by an accountable human, given short-lived credentials and checked on every call.

4. Agent control plane
→ IBM watsonx Orchestrate.
→ A governed catalog of agents, tools and MCP servers, plus runtime monitoring and AgentOps.

5. Data security
→ IBM Guardium.
→ Sensitive-data discovery, data lineage through RAG pipelines, activity monitoring and audit.

6. AI security
→ IBM Guardium AI Security, X-Force Red, QRadar and DataPower Interact Gateway.
→ Shadow AI discovery, AI posture management, automated red teaming, a runtime gateway for LLM, MCP and A2A traffic, and threat response.

7. Observability & evaluation
→ IBM Instana and watsonx.governance.
→ Agent and LLM tracing, cost and latency signals, quality metrics, and drift and fairness monitoring.

IBM holds its own models to the same standard. The AI management system behind IBM Granite is certified to ISO/IEC 42001, and Granite earned the top score (95%) on Stanford's 2025 Foundation Model Transparency Index.

With agents acting on their own, governance and security can't be two separate projects anymore. Identity, data protection and runtime control have to be designed in from day one.

♻️ Repost to help your network.
Follow [Your Name] for more on trustworthy AI with IBM.

#AIGovernance #AgenticAI #AISecurity #IdentitySecurity #IBM #watsonx
```

## Alt text for the image

LinkedIn lets you add alt text when you attach the image. Suggested text:

> Infographic titled "AI Governance with IBM". A central map links regulation and policy
> (EU AI Act, ISO/IEC 42001, NIST AI RMF, IBM AI Risk Atlas) to guardrails, agent identity,
> the agent control plane and controls, naming the IBM software behind each layer.

For the animated IBM AI Portfolio video (`ibm-ai-portfolio.mp4`):

> Animated infographic titled "IBM AI Portfolio: build, govern and operate trustworthy AI at
> scale". A pulse of light flows from five frameworks (EU AI Act, ISO/IEC 42001, ISO/IEC 23894,
> NIST AI RMF, IBM pillars of trust) through Regulation & Policy to a central map. From there it
> reaches IBM Guardium AI Security, IBM Verify, IBM Guardium and watsonx Orchestrate, then the
> IBM watsonx platform, then Instana, Concert and SevOne, and ends at four business outcomes.

## Before you post

1. **Replace `[Your Name]`** in the last lines of the post.
2. **Optional byline on the image.** Set `window.AUTHOR` at the top of
   `ai-governance-with-ibm.html` (name, title and a photo file next to the HTML), then run
   `node infographic/render.cjs`.
3. **Confirm status with your IBM product contact.** The map reflects public IBM sources as of
   December 2026, which I could read only through search results, not the IBM pages
   themselves. Two kinds of item need care:
   - **Marked on the map:** *Discover agents* and *Kill switch* (watsonx Orchestrate) are
     technology previews. *Runtime monitoring* and IBM Agent Identity are GA.
   - **Unmarked, but no GA date found:** Guardrail Manager (described in IBM's March 2026
     watsonx.governance update), the agentic evaluation SDK, *Test before promotion* (the
     AgentOps Agent) and the catalog's OWASP and CoSAI alignment (both announced at
     TechXchange 2026), and Guardium Exposure Manager. If any of these is still in preview,
     add `<span class="st pv">preview</span>` to its line in the HTML and re-render.
4. **Proof points.** Both Granite claims come from IBM announcements. The ISO/IEC 42001
   certificate covers the AI management system behind Granite, not a product label, so keep
   that wording.

## Sources

Identity and access
- [IBM Agent Identity](https://www.ibm.com/products/agent-identity)
- [Agentic AI identity management (IBM)](https://www.ibm.com/solutions/agentic-ai-identity-management)
- [IBM makes Agent Identity and HashiCorp Vault 2.2 generally available (27 Oct 2026)](https://startwithidentity.com/blog/2026-10-27-ibm-makes-agent-identity-and-hashicorp-vault-2-2-generally-available-for-ai-agents/)
- [IBM aims to bring AI agent sprawl under enterprise control (Network World)](https://www.networkworld.com/article/4241300/ibm-aims-to-bring-ai-agent-sprawl-under-enterprise-control.html)
- [HashiCorp Vault: agentic runtime security](https://www.hashicorp.com/products/vault/use-cases/agentic-runtime-security)
- [HashiCorp Vault agentic IAM is now generally available](https://www.hashicorp.com/blog/hashicorp-vault-agentic-iam-is-now-generally-available)
- [Securing AI agents with IBM Verify token exchange (IBM Developer)](https://developer.ibm.com/tutorials/securing-ai-agents/)
- [IBM Verify Identity Protection](https://www.ibm.com/products/verify-identity-protection)

Agent control plane
- [watsonx Orchestrate at TechXchange 2026](https://www.ibm.com/new/announcements/ibm-watsonx-orchestrate-advances-enterprise-ai-agent-management-with-new-capabilities-at-techxchange-2026)
- [Introducing the Agentic Control Plane](https://www.ibm.com/new/announcements/introducing-the-agentic-control-plane)
- [Now GA: monitor agents at runtime with watsonx Orchestrate](https://www.ibm.com/new/announcements/now-ga-monitor-agents-in-runtime-in-watsonx-orchestrate)

Governance, guardrails and evaluation
- [IBM watsonx.governance](https://www.ibm.com/products/watsonx-governance)
- [Compliance Accelerators](https://ibm-self-serve-assets.github.io/building-blocks-docs/ai-core/trust/compliance-accelerators)
- [watsonx.governance technical touchpoints, March 2026 (Guardrail Manager)](https://community.ibm.com/community/user/blogs/rohana-sosa/2026/03/02/watsonxgovernance-technical-touchpoints)
- [Agent monitoring and insights plus security metrics in watsonx.governance](https://www.ibm.com/new/announcements/new-security-metrics-agent-monitoring-and-insights-in-watsonx-governance)
- [Agentic AI evaluation SDK (watsonx.governance docs)](https://au-syd.dai.cloud.ibm.com/docs/content/wsj/model/wxgov-agentic-ai-evaluation-sdk.html?context=wx)
- [Adversarial robustness metric (watsonx.governance docs)](https://jp-tok.dataplatform.cloud.ibm.com/docs/content/wsj/model/wxgov-adversarial-robustness-metric.html?context=wx)
- [Granite trust, safety and security (Granite Guardian)](https://www.ibm.com/granite/trust)
- [IBM's safety checkers top a new AI benchmark (GuardBench)](https://research.ibm.com/blog/granite-guardian-tops-guardbench)
- [AI Risk Atlas: taxonomy and tooling (IBM Research)](https://arxiv.org/abs/2503.05780)
- [IBM artificial intelligence pillars](https://www.ibm.com/policy/blog/ibm-artificial-intelligence-pillars)

Security, data and observability
- [IBM introduces industry-first software to unify agentic governance and security (June 2025)](https://newsroom.ibm.com/2025-06-18-ibm-introduces-industry-first-software-to-unify-agentic-governance-and-security)
- [IBM Guardium AI Security](https://www.ibm.com/products/guardium-ai-security)
- [IBM Guardium DSPM](https://www.ibm.com/products/guardium-dspm)
- [Manage AI data risk with IBM Guardium Exposure Manager](https://www.ibm.com/new/announcements/manage-ai-data-risk-with-ibm-guardium-exposure-manager)
- [X-Force Red offensive security services](https://www.ibm.com/services/offensive-security)
- [IBM QRadar](https://www.ibm.com/qradar)
- [IBM DataPower Interact Gateway](https://www.ibm.com/products/datapower-interact-gateway)
- [IBM Instana: AI agent and LLM observability](https://www.ibm.com/products/instana/ai-agent-llm-observability)

Proof points and context
- [IBM becomes first major open-source AI model developer to earn ISO 42001 certification](https://www.ibm.com/new/announcements/ibm-granite-iso-42001)
- [IBM Granite tops Stanford's list as the world's most transparent model](https://research.ibm.com/blog/ibm-granite-tops-stanfords-list-as-the-worlds-most-transparent-model)
- [Think 2026: IBM delivers the blueprint for the AI operating model](https://newsroom.ibm.com/2026-05-05-think-2026-ibm-delivers-the-blueprint-for-the-ai-operating-model-as-the-ai-divide-widens)

Added for the IBM AI Portfolio map
- [Unlock trustworthy AI with integrated governance and security (watsonx.governance and Guardium AI Security)](https://www.ibm.com/new/announcements/unlock-trustworthy-ai-with-integrated-governance-and-security)
- [Using the governed agentic catalog (watsonx.governance docs)](https://www.ibm.com/docs/SSLSRPV_2.2.x/wsj/analyze-data/gov-agent-catalog.html)
- [watsonx.governance Enterprise Governance Accelerator](https://www.ibm.com/new/announcements/operationalizing-trust-for-ai-at-scale-with-ibm-watsonx-governance-enterprise-governance-accelerator)
- [Compliance obligations to controls mapping (IBM)](https://www.ibm.com/blog/ibm-watsonx-platform-compliance-obligations-to-controls-mapping)
- [IBM Concert platform advances the path to cross-domain agentic IT operations](https://www.ibm.com/new/announcements/ibm-concert-platform-advances-the-path-to-cross-domain-agentic-it-operations)
- [IBM Concert](https://www.ibm.com/products/concert)
- [IBM Concert Resilience](https://www.ibm.com/products/concert/resilience)
- [IBM SevOne](https://www.ibm.com/products/sevone)
- [IBM SevOne Network Performance Management](https://www.ibm.com/products/sevone-network-performance-management)
- [Network observability with IBM SevOne 8.0](https://www.ibm.com/new/announcements/network-observability-with-ibm-sevone-8-0-a-strategic-imperative)

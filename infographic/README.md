# IBM portfolio maps for LinkedIn and client sessions

This folder holds two one-page infographics that show where IBM software fits in trustworthy AI.

1. **IBM AI Portfolio** is an animated map. A light pulse runs along every connector,
   from regulation down to business outcomes, and each block lights up as the pulse reaches it.
2. **AI Governance with IBM** is a still map of governance, security and identity for AI agents.

Unlike the demo in this repository, both maps describe real IBM products.

## 1. IBM AI Portfolio (animated)

![IBM AI Portfolio](ibm-ai-portfolio.jpg)

| File | Use |
|------|-----|
| `ibm-ai-portfolio.mp4` | The video to post. 1080 × 1620 px (2:3), 30 fps, 17 seconds: two seamless loops, no sound |
| `ibm-ai-portfolio.html` | The live version for client sessions. Open it in a browser. The flow loops, **Space** pauses it and **F** fits the whole map to the window |
| `ibm-ai-portfolio.png` | The still map, 2400 × 3600 px |
| `ibm-ai-portfolio.jpg` | The same still as a smaller file |
| `render-portfolio.cjs` | Re-renders the PNG, JPEG and MP4 from the HTML |

### How the flow runs

The pulse follows the story of the map:

1. The five frameworks feed the watsonx.governance Compliance Accelerators and the IBM AI Ethics
   Board, which meet at **Regulation & Policy**.
2. Policy reaches **the map** in the center. From there the pulse fans out to the four protection
   areas: AI security, identity and access, data security, and agent governance. Each product card
   lights up first, then its capabilities.
3. The pulse goes on to the **IBM watsonx** platform and circles its border, past watsonx.ai,
   watsonx.data, watsonx.governance and watsonx Orchestrate.
4. It reaches **Operate & Monitor** (Instana, Concert, SevOne) and ends in the
   **Business outcomes** bar.

The page respects the viewer's reduced-motion setting: it opens paused, and the play button
starts it.

### Post it on LinkedIn

Upload `ibm-ai-portfolio.mp4` as a native video, not as a link. LinkedIn plays videos muted in
the feed, and the map needs no sound. If you want the whole map to show before the video plays,
use the still JPEG as the custom thumbnail. The post copy in `linkedin-post.md` was written for
the governance map. If you post this map with it, change its numbered layers to match the blocks.

### Edit and re-render

1. Edit the text in `ibm-ai-portfolio.html`. You can ignore the font data at the bottom.
   The connectors and the flow are computed from the blocks' positions, so they follow a block
   if you move it.
2. Optional: set `window.AUTHOR` (name, title and a photo) or `window.LOGO` (an official logo
   file) at the top of the HTML. Save the files next to the HTML.
3. Run `node infographic/render-portfolio.cjs`. It needs Playwright with Chromium
   (`npm i -D playwright && npx playwright install chromium`) and ffmpeg. Add `--no-video` to
   render only the still images. The script warns you if a label no longer fits its box.

### What changed from the first draft

The draft image this map is based on reused several Microsoft product terms and named one
product that IBM does not sell. The map now uses IBM's own names:

| Draft | On the map now |
|-------|----------------|
| *Harm filters* and *Prompt shields* (Azure AI Content Safety terms) | **Guardrails** from Granite Guardian (harm and bias, jailbreak, groundedness, tool-call hallucination) and **AI security** from Guardium AI Security (shadow AI discovery, posture, automated pen tests) |
| *Sensitivity labels* and *DLP* (Microsoft Purview terms) | Data activity monitoring and audit, and AI data lineage and exposure risk (IBM Guardium) |
| *Agent ID & lifecycle*, *Sign-in & audit logs*, *Conditional access* (Microsoft Entra terms) | IBM Agent Identity (GA since October 2026): register every agent, delegated by a human, signed audit trail, instant revocation. IBM Verify and HashiCorp Vault: adaptive access and MFA, on-behalf-of tokens, short-lived secrets, identity governance |
| *Responsible AI principles* (Microsoft's list) | IBM's pillars of trust: explainability, fairness, robustness, transparency, privacy |
| *IBM Governance & Compliance Framework* (not an IBM product) | watsonx.governance Compliance Accelerators |
| *IBM AI Ethics & Trust* | IBM AI Ethics Board |
| *Data Governance & Protection* | Data security & protection, because Guardium is a data security product, not a data governance one |
| NIST AI RMF function notes and ISO/IEC 23894 steps | Reworded to match the frameworks' own terms |
| IBM Concert items | Concert's incident response, vulnerability risk, resilience posture and optimization capabilities |
| IBM and watsonx logos | Plain text. Use `window.LOGO` to add the official logo |

## 2. AI Governance with IBM (still)

![AI Governance with IBM](ai-governance-with-ibm.jpg)

| File | Use |
|------|-----|
| `ai-governance-with-ibm.png` | The image to post. 2400 × 3000 px, LinkedIn's 4:5 portrait format |
| `ai-governance-with-ibm.jpg` | The same image as a smaller file |
| `ai-governance-with-ibm.pdf` | Vector version for print, slides or a LinkedIn document post |
| `ai-governance-with-ibm.html` | The source. All text is plain HTML near the top, and fonts and icons are embedded |
| `render.cjs` | Re-renders the PNG, JPEG and PDF from the HTML |
| `linkedin-post.md` | Post copy, alt text, a pre-posting checklist and sources |

To edit it, change the text in `ai-governance-with-ibm.html` and run `node infographic/render.cjs`.
To mark a line as a preview, add `<span class="st pv">preview</span>` after its text. To add your
byline, set `window.AUTHOR = { name: "…", title: "…", photo: "author.jpg" }` at the top of the
HTML, with the photo saved next to it.

## Accuracy

Both maps show status as of December 2026, compiled from IBM's public announcements. Sources are
listed in `linkedin-post.md`. Items marked *preview* are in technology or public preview.
Confirm current availability with your IBM product contact before you post.

Fonts: IBM Plex (SIL Open Font License 1.1). Icons: IBM Carbon Design System (Apache 2.0).

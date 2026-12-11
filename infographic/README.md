# AI Governance with IBM: portfolio map

A one-page infographic for LinkedIn and client conversations. It maps IBM software to every
layer of AI and agent governance: regulation and policy, guardrails, agent identity, the agent
control plane, and data, security and runtime controls.

![AI Governance with IBM](ai-governance-with-ibm.jpg)

| File | Use |
|------|-----|
| `ai-governance-with-ibm.png` | The image to post. 2400 × 3000 px, LinkedIn's 4:5 portrait format |
| `ai-governance-with-ibm.jpg` | The same image as a smaller file |
| `ai-governance-with-ibm.pdf` | Vector version for print, slides or a LinkedIn document post |
| `ai-governance-with-ibm.html` | The source. All text is plain HTML near the top, and fonts and icons are embedded |
| `render.cjs` | Re-renders the PNG, JPEG and PDF from the HTML |
| `linkedin-post.md` | Post copy, alt text, a pre-posting checklist and sources |

## Edit and re-render

1. Edit the text in `ai-governance-with-ibm.html`. You can ignore the font data at the bottom.
   To mark a line as a preview, add `<span class="st pv">preview</span>` after its text.
2. To add your byline, set `window.AUTHOR = { name: "…", title: "…", photo: "author.jpg" }`
   at the top of the HTML, with the photo saved next to it.
3. Run `node infographic/render.cjs`. It needs Playwright with Chromium
   (`npm i -D playwright && npx playwright install chromium`), and it warns you if a label no
   longer fits its box.

## Accuracy

The status shown is as of December 2026, compiled from IBM's public announcements (sources are
listed in `linkedin-post.md`). Items marked *preview* are in technology or public preview.
Confirm current availability with your IBM product contact before you post.

Fonts: IBM Plex (SIL Open Font License 1.1). Icons: IBM Carbon Design System (Apache 2.0).

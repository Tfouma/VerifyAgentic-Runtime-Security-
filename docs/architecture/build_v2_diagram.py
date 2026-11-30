#!/usr/bin/env python3
"""Agentic runtime security reference architecture, v2, as one editable PowerPoint slide.

v2 keeps v1's visual language (Arial 9 pt, dashed zones, 0.75 pt boxes, 1.5 pt flow
arrows, red kill switches, a purple ISPM / ITDR band) and adds what the review of v1
found missing: resilience, transaction-level control, the admin plane, the internet
edge, pre-production, third parties, data disclosure, and four real attacks (A-D)
traced to the control that stops each one.

usage: python3 build_v2_diagram.py [out.pptx]      (python-pptx; Pillow for the fit check)

It also writes demo/agentic_runtime_v2_data.js, the same diagram as data, which the
walkthrough page demo/agentic_runtime_architecture_v2.html and its film draw from.
"""
import re
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

W, H = 1920, 1200          # canvas in px at 96 dpi: 20 x 12.5 in
PX = 9525                  # EMU per px

NAVY, SLATE, GREY = '14213D', '4A5568', '8A94A3'
BLUE, ADDED = '0F62FE', '0043CE'           # ADDED: text added to a v1 box
PURPLE, BAND = '6B4FBB', '5B3FA8'
GOLD, GREEN, RED, KILL = 'B8860B', '2E7D32', 'C0392B', '7A1F16'
ORANGE, TEAL, AMBER, WHITE = 'B45309', '00796B', 'FFB000', 'FFFFFF'

AGENT_ID_TITLE = 'IBM Agent Identity — registry & delegation'   # formerly IBM Verify agent identity
FONT_DIR = Path('/usr/share/fonts/truetype/liberation')   # metric-compatible with Arial
WARNINGS = []

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(W * PX), Emu(H * PX)
prs.core_properties.title = 'Agentic Runtime Security — v2 reference architecture'
prs.core_properties.author = prs.core_properties.last_modified_by = ''
slide = prs.slides.add_slide(prs.slide_layouts[6])         # blank layout


# ---------------------------------------------------------------- text helpers
def runs(text):
    """'**bold**', '__italic__', '[[added in v2]]' -> [(text, bold, italic, added)]."""
    out, buf, b, i, a, k = [], '', False, False, False, 0
    while k < len(text):
        two = text[k:k + 2]
        if two in ('**', '__', '[[', ']]'):
            if buf:
                out.append((buf, b, i, a))
                buf = ''
            if two == '**':
                b = not b
            elif two == '__':
                i = not i
            else:
                a = two == '[['
            k += 2
        else:
            buf += text[k]
            k += 1
    if buf:
        out.append((buf, b, i, a))
    return out


_faces = {}


def _face(size, bold, italic):
    from PIL import ImageFont
    key = (size, bold, italic)
    if key not in _faces:
        style = {(0, 0): 'Regular', (1, 0): 'Bold', (0, 1): 'Italic', (1, 1): 'BoldItalic'}[(int(bold), int(italic))]
        _faces[key] = ImageFont.truetype(str(FONT_DIR / f'LiberationSans-{style}.ttf'), size=round(size * 96 / 72 * 4))
    return _faces[key]


def measure(text, size):
    try:
        return sum(_face(size, b, i).getlength(t) / 4 for t, b, i, _ in runs(text))
    except Exception:
        return len(text) * size * 0.75


def fit(name, paras, size, width, height):
    """Wrap at spaces as PowerPoint does and warn when the text cannot fit its box."""
    try:
        _face(size, False, False)
    except Exception:
        return
    lines = 0
    width -= 4                      # LibreOffice and PowerPoint wrap a little earlier than the raw advance widths
    for para in paras:
        line_w, count = 0.0, 1
        for t, b, i, _ in runs(para):
            for piece in re.split(r'( )', t):
                if not piece:
                    continue
                w = _face(size, b, i).getlength(piece) / 4
                if piece == ' ':
                    line_w += w
                    continue
                if w > width:
                    WARNINGS.append(f'{name}: word "{piece}" is wider than its box')
                if line_w > 0 and line_w + w > width:
                    count, line_w = count + 1, w
                else:
                    line_w += w
        lines += count
    need = lines * size * 96 / 72 * 1.2
    if need > height + 0.5:
        WARNINGS.append(f'{name}: needs {need:.0f}px, has {height:.0f}px ({lines} lines)')


def write(tf, paras, size, color, align):
    tf.clear()
    for n, para in enumerate(paras):
        p = tf.paragraphs[0] if n == 0 else tf.add_paragraph()
        p.alignment = align
        for t, b, i, a in runs(para):
            r = p.add_run()
            r.text = t
            f = r.font
            f.name, f.size, f.bold, f.italic = 'Arial', Pt(size), b, i
            f.color.rgb = RGBColor.from_string(ADDED if a else color)



# --------------------------------------------------------------- shape helpers
KINDS = {'round': MSO_SHAPE.ROUNDED_RECTANGLE, 'rect': MSO_SHAPE.RECTANGLE,
         'oval': MSO_SHAPE.OVAL, 'can': MSO_SHAPE.CAN}
ALIGN = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}
ANCHOR = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}

# Every shape is also recorded here, with an id, so the walkthrough page and its film
# (demo/agentic_runtime_architecture_v2.html) draw exactly this diagram.
ELEMENTS = []
_ids = {}


def _id(eid, prefix='e'):
    if eid:
        if eid in _ids:
            raise ValueError(f'duplicate element id {eid}')
        _ids[eid] = 1
        return eid
    _ids[prefix] = _ids.get(prefix, 0) + 1
    return f'{prefix}{_ids[prefix]}'


def html(para):
    out = []
    for t, b, i, a in runs(para):
        t = t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        if b:
            t = f'<b>{t}</b>'
        if i:
            t = f'<i>{t}</i>'
        if a:
            t = f'<span class="add">{t}</span>'
        out.append(t)
    return ''.join(out)


def px(v):
    return Emu(round(v * PX))


def plain(shape):
    """Drop the theme style python-pptx adds, so only explicit formatting applies (as in v1)."""
    style = shape._element.find(qn('p:style'))
    if style is not None:
        shape._element.remove(style)
    return shape


def box(x, y, w, h, paras=(), *, kind='round', adj=0.08, fill=WHITE, line=SLATE, lw=0.75,
        dash=False, size=9, color=NAVY, inset=(8, 4, 4, 2.7), anchor='t', align='l',
        name=None, check=True, eid=None, group=None):
    sp = plain(slide.shapes.add_shape(KINDS[kind], px(x), px(y), px(w), px(h)))
    eid = _id(eid)
    sp.name = f'{eid}: {name}' if name else eid
    if kind == 'round':
        sp.adjustments[0] = adj
    if fill:
        sp.fill.solid()
        sp.fill.fore_color.rgb = RGBColor.from_string(fill)
    else:
        sp.fill.background()
    if line:
        sp.line.color.rgb = RGBColor.from_string(line)
        sp.line.width = Emu(round(lw * 12700))
        if dash:
            sp.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    else:
        sp.line.fill.background()
    tf = sp.text_frame
    tf.word_wrap, tf.auto_size = True, MSO_AUTO_SIZE.NONE
    left, top, right, bottom = inset
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = px(left), px(top), px(right), px(bottom)
    tf.vertical_anchor = ANCHOR[anchor]
    if paras:
        write(tf, paras, size, color, ALIGN[align])
        if check:
            fit(name or re.sub(r'[*_\[\]]', '', paras[0])[:34], paras, size, w - left - right, h - top - bottom)
    ELEMENTS.append({'t': 'box', 'id': eid, 'g': group, 'k': kind, 'x': x, 'y': y, 'w': w, 'h': h,
                     'r': adj if kind == 'round' else 0, 'fill': fill, 'line': line, 'lw': lw if line else 0,
                     'dash': dash, 'size': size, 'color': color, 'inset': list(inset), 'anchor': anchor,
                     'align': align, 'p': [html(p) for p in paras]})
    return sp


def text(x, y, w, h, paras, *, size=9, color=NAVY, align='l', anchor='t', name=None, eid=None, group=None):
    return box(x, y, w, h, paras, kind='rect', fill=None, line=None, size=size, color=color,
               inset=(0, 0, 0, 0), align=align, anchor=anchor, name=name, eid=eid, group=group)


def zone(x, y, w, h, title, line, fill, *, anchor='t', align='l', new=False, eid=None):
    box(x, y, w, h, [f'**{title}**'], kind='round', adj=0.02, fill=fill, line=line, dash=True,
        size=10.5, inset=(10, 6, 10, 2.7), anchor=anchor, align=align, check=False, name=f'zone: {title}',
        eid=eid, group=eid)
    if new:
        new_tag(x + 10 + measure(f'**{title}**', 10.5) + 6, y + 8, group=eid)


def new_tag(x, y, group=None):
    box(x, y, 30, 14, ['**NEW**'], kind='round', adj=0.3, fill=BLUE, line=None, size=7, color=WHITE,
        inset=(0, 0, 0, 0), anchor='m', align='c', check=False, name='tag: new', group=group)


def kill(x, y, w, h, words, *, new=False, eid=None):
    box(x, y, w, h, [f'**{words}**'], kind='rect', fill='FDECEA', line=RED, size=8.3, color=KILL,
        inset=(4, 2, 4, 2.7), anchor='m', align='c', name=words[:14], eid=eid, group=eid)
    if new:
        new_tag(x + w - 34, y - 8, group=eid)


def tag_after(x, y, title, group=None):
    """NEW tag right after a box's bold first line (box at x, y with the default insets)."""
    new_tag(x + 8 + measure(title, 9) + 6, y + 5, group=group)


def person(cx, top, eid):
    box(cx - 9, top, 18, 16.8, kind='oval', fill='DCE6F5', line=NAVY, lw=1, check=False, name='person',
        eid=f'{eid}-h', group=eid)
    box(cx - 15, top + 19.2, 30, 40.8, kind='round', adj=0.16, fill='DCE6F5', line=NAVY, lw=1,
        check=False, name='person', eid=f'{eid}-b', group=eid)


def note(n, x, y, eid=None, group=None):
    """Amber review marker (top-left at x, y)."""
    box(x, y, 18, 18, [f'**{n}**'], kind='oval', fill=AMBER, line='7A4E00', size=8, inset=(0, 0, 0, 0),
        anchor='m', align='c', check=False, name=f'review note {n}', eid=eid, group=group or f'n{n}')


def attack(letter, x, y, eid=None, group=None):
    """Red attack marker (top-left at x, y)."""
    box(x, y, 18, 18, [f'**{letter}**'], kind='oval', fill=RED, line=None, size=8, color=WHITE,
        inset=(0, 0, 0, 0), anchor='m', align='c', check=False, name=f'attack {letter}', eid=eid,
        group=group or letter)


def seg(x1, y1, x2, y2, color, lw=1.5, dash=False, end=None):
    if (x1, y1) == (x2, y2):
        return
    c = plain(slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, px(x1), px(y1), px(x2), px(y2)))
    c.line.color.rgb = RGBColor.from_string(color)
    c.line.width = Emu(round(lw * 12700))
    if dash:
        c.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    if end:
        etree.SubElement(c.line._get_or_add_ln(), qn('a:tailEnd'), {'type': end, 'w': 'med', 'len': 'med'})
    return c


def arrow(points, color, lw=1.5, dash=False, end='triangle', eid=None, group=None):
    eid = _id(eid, 'a')
    for k in range(len(points) - 1):
        c = seg(*points[k], *points[k + 1], color, lw, dash, end if k == len(points) - 2 else None)
        if c is not None:
            c.name = f'{eid}.{k + 1}'
    ELEMENTS.append({'t': 'arrow', 'id': eid, 'g': group, 'pts': [list(p) for p in points], 'color': color,
                     'lw': lw, 'dash': dash, 'end': end})


def trust(points, eid):
    arrow(points, GREY, lw=1.125, dash=True, end='arrow', eid=eid)


def threat(points, letter):
    arrow(points, RED, lw=1.5, dash=True, eid=f't{letter}', group=letter)


def label(cx, cy, words, eid, *, color=NAVY, size=8.3, group=None):
    w = measure(words, size) + 8
    box(cx - w / 2, cy - 7.5, w, 15, [words], kind='rect', fill=WHITE, line=None, size=size, color=color,
        inset=(0, 0, 0, 0), anchor='m', align='c', check=False, name=f'label: {words[:20]}', eid=eid,
        group=group)


# =================================================================== the slide
# ---- backgrounds: band and zones -------------------------------------------
box(10, 8, 1530, 84, [
    '**IBM Verify Identity Protection + SIEM / SOAR — ISPM and ITDR over the whole estate** (v1 covered the agent path only)',
    '**Discovers** every identity — employees, agents, service and vendor accounts — in production, pre-production, test and at '
    'the internet edge  ·  **Maps** who acts for whom: employee → agent → token → Vault login → data  ·  **Detects** posture gaps '
    '(default or weak passwords, MFA gaps, dormant vendor accounts, standing admins, real data in pre-production) and live threats '
    '(machine-speed logins, token replay, an agent off its baseline, pre-production → production movement)  ·  **Responds** with '
    'SOAR playbooks that pull kill switches 0–3, revoke sessions everywhere (CAEP) and share indicators',
], adj=0.06, fill='F1ECFB', line=BAND, lw=1.5, inset=(14, 2, 14, 2.7), anchor='m', name='ISPM + ITDR band', eid='band')

zone(10, 112, 170, 353, 'Bank employees', GREY, 'FAFAFA', eid='zEmp')
zone(10, 480, 170, 220, 'Third parties', TEAL, 'E9F5F3', new=True, eid='zThird')
zone(10, 715, 170, 220, 'Real attackers', RED, 'FDF1EF', eid='zAtk')
zone(195, 112, 160, 823, 'Internet edge', ORANGE, 'FFF4E5', new=True, eid='zEdge')
zone(370, 112, 320, 158, 'Workforce identity provider', PURPLE, 'F3F0FA', eid='zIdp')
zone(370, 330, 320, 405, 'Agentic Control Plane', SLATE, 'F2F4F8', eid='zAcp')
zone(370, 750, 320, 185, 'Bank operations', '5B6577', 'F4F6F9', new=True, eid='zOps')
zone(735, 112, 805, 240, AGENT_ID_TITLE, BLUE, 'EDF3FF', eid='zAid')
zone(735, 372, 805, 563, 'Bank environment — production', GREY, 'FBFBF8', anchor='b', align='r', eid='zBank')
zone(1195, 395, 335, 460, 'HashiCorp Vault Enterprise', GOLD, 'FBF5E6', eid='zVault')
zone(10, 952, 410, 238, 'Pre-production & test', '5B6577', 'EEF0F3', new=True, eid='zPre')
zone(435, 952, 365, 238, 'Admin plane', NAVY, 'EEF1F6', new=True, eid='zAdm')
zone(815, 952, 365, 238, 'Detection & response (SOC)', BAND, 'F3F0FA', eid='zSoc')
zone(1195, 952, 345, 238, 'Resilience', GREEN, 'F1F8F1', new=True, eid='zRes')
# zone-title additions in v2 colour
text(735 + 10 + measure(f'**{AGENT_ID_TITLE}**', 10.5) + 6, 121, 260, 16,
     ['[[· active-active in two regions]]'], size=9, eid='zAidHA', group='zAid')
text(1195 + 10 + measure('**HashiCorp Vault Enterprise**', 10.5) + 6, 404, 120, 16, ['[[· HA + DR]]'], size=9,
     eid='zVaultHA', group='zVault')

# ---- column 1: people, third parties, attackers ----------------------------
person(95, 150, 'pRm')
text(13, 213, 164, 46, ['Relationship manager', '__view accounts; initiate__', '__and cancel payments__'], align='c',
     eid='pRm-l', group='pRm')
box(22, 266, 146, 52, ['**Own phone**', 'passkey + step-5 approval (CIBA)'], line=PURPLE, name='phone', eid='phone',
    group='phone')
tag_after(22, 266, '**Own phone**', group='phone')
person(95, 338, 'pTel')
text(13, 401, 164, 32, ['Bank teller', '__view accounts only__'], align='c', eid='pTel-l', group='pTel')

person(95, 508, 'pVen')
text(13, 571, 164, 32, ['Vendor & supplier staff', '__federated, time-boxed__'], align='c', eid='pVen-l', group='pVen')
box(20, 612, 150, 78, ['**Supplier register**', 'what each one holds', 'only the data it needs', 'OSFI B-10 contracts'],
    line=TEAL, name='supplier register', eid='supplier')

box(20, 745, 150, 178, ['**Attackers**',
                        '• AI agents that scan, spray passwords and switch tactics at machine speed (A, B)',
                        '• criminals who breach a supplier to reach bank data (C)',
                        '• fake police on a real government mailbox they took over (D)'],
    fill='FFFFFF', line=RED, dash=True, name='attackers', eid='attackers')

# ---- column 2: internet edge -------------------------------------------------
box(205, 150, 140, 105, ['**Remote access**', 'VPN · ZTNA', 'passkey and managed-device check on every session'],
    line=ORANGE, name='remote access', eid='gRemote')
box(205, 280, 140, 112, ['**Machine-speed defence**', 'rate limits, lockout',
                         'bot and agent detection', 'blocks what ITDR flags'], line=ORANGE, name='machine-speed',
    eid='gSpeed')
box(205, 406, 140, 82, ['**API gateway + WAF**', 'customer and partner APIs', 'rate and bot limits'], line=ORANGE,
    name='api gateway', eid='gApi')
box(205, 526, 140, 68, ['**Vendor access**', 'B2B federation', 'time-boxed, just-in-time'], line=ORANGE,
    name='vendor access', eid='gVendor')
box(205, 610, 140, 222, ['**Exposure management**', '• every door mapped', '• no default passwords',
                         '• critical patches in 24 h', '• MFA or passkeys on VPN and webmail',
                         '• no admin portal on the internet', '• daily external scan', '• leaked-credential watch'],
    line=ORANGE, name='exposure management', eid='gExpo')
box(205, 845, 140, 80, ['**Email & webmail**', 'MFA, no legacy login; data requests go to the disclosure desk'],
    line=ORANGE, name='email', eid='gEmail')

# ---- column 3: identity provider, control plane, operations ----------------
box(385, 138, 290, 122, ['**Okta · Microsoft Entra ID · Ping · IBM Verify · …**',
                         '• [[passkeys (FIDO2) only — no SMS or OTP]]',
                         '• [[device-bound sessions]]',
                         '• job role → __groups__ claim',
                         '• signed tokens · JWKS[[, keys rotated]]',
                         '• [[risk signals out via CAEP]]',
                         '• [[on-premises AD and Entra ID in sync]]'], line=PURPLE, name='workforce idp', eid='idp')

box(385, 356, 290, 54, ['**Payments Assistant agent**', 'registered agent; the LLM picks tools and never sees tokens'],
    name='agent', eid='agent')
box(385, 418, 290, 54, ['**Identity connection** (per employee)',
                        'each employee signs in as themselves; no shared service account'], name='identity connection',
    eid='idconn')
box(385, 480, 290, 100, ['**MCP gateway** [[— now required]]',
                         '(e.g. IBM ContextForge) one governed endpoint for all tools · guardrails · RBAC · '
                         'rate limits · audit',
                         '• [[prompt-injection and data-loss filters]]', '• [[tool allow-list per agent]]'],
    name='mcp gateway', eid='gateway')
box(385, 588, 290, 98, ['**Agent lifecycle** [[— now required]]',
                        'inventory · evaluation before release · sandboxed runtime · platform kill switch',
                        '• [[red-team tests; behaviour baseline sent to ITDR]]'], name='agent lifecycle', eid='lifecycle')
kill(385, 696, 290, 26, 'Kill switch 0: stop the agent in the platform', eid='ks0')

box(385, 778, 290, 147, ['**Disclosure desk** (data requests from authorities)',
                         '• answers only after a callback on an independently found number',
                         '• four-eyes release; bulk requests need approval on the approver’s phone',
                         '• an agent may draft a reply, never send it',
                         '• every release logged to the SIEM'], line='5B6577', name='disclosure desk', eid='desk')

# ---- IBM Agent Identity (formerly IBM Verify agent identity) -------------------
kill(750, 145, 230, 36, 'Kill switch 1: suspend the agent [[— pushed at once via CAEP]]', eid='ks1')
box(750, 190, 205, 45, ['**Two regions, active-active**', 'signing keys rotate with overlap'],
    fill='F1F8F1', line=GREEN, name='agent identity resilience', eid='aidHA')
box(1012, 140, 250, 95, ['**Step-up approval (CIBA)**',
                         '5. above a set amount or for a new payee, the employee approves on their own phone '
                         'before the action token is issued'], line=BLUE, name='ciba', eid='ciba', group='ciba')
box(1274, 140, 250, 95, ['**Shared signals (CAEP)**',
                         'pushes revocation the moment risk changes — session, agent or token — to the MCP '
                         'server, Vault and the payments hub'], line=BLUE, name='caep', eid='caep', group='caep')
tag_after(1012, 140, '**Step-up approval (CIBA)**', group='ciba')
tag_after(1274, 140, '**Shared signals (CAEP)**', group='caep')
box(750, 247, 250, 95, ['**Agent Registry**', 'Payments Assistant · owner', 'ACTIVE / SUSPENDED',
                        'agent’s own token (actor)'], line=BLUE, name='agent registry', eid='registry')
box(1012, 247, 250, 95, ['**Token exchange** (on-behalf-of)',
                         'employee token + agent token → one token: sub = employee, act = agent · no impersonation',
                         '• [[bound to the MCP server’s key (DPoP)]]'], line=BLUE, name='token exchange', eid='exchange')
box(1274, 247, 250, 95, ['**Per-action tokens** (RAR)',
                         '__authorization_details__: exactly which database login this action may get',
                         '• [[+ amount ceiling, payee and account]]', '• [[lives 60 seconds or less]]'],
    line=BLUE, name='rar', eid='rar')

# ---- bank environment ------------------------------------------------------------
box(750, 395, 228, 150, ['**Banking tools MCP server**', '• checks the agent is live (Agent Identity)',
                         '• exchanges the employee token', '• one RAR token per action', '• no stored secrets',
                         '• [[own workload identity (mTLS)]]', '• [[egress allow-list; never logs tokens]]',
                         '• [[acts on CAEP revocations]]'], line=NAVY, name='mcp server', eid='mcp')
box(750, 560, 228, 46, ['**Activity feed → SIEM / SOAR**', 'employee · agent · token · decision'],
    line=NAVY, name='activity feed', eid='feed')
box(750, 858, 228, 64, ['**Payments database**', 'accounts · payment_requests'], kind='can', fill='E8F5E9',
    line=GREEN, inset=(4, 2, 4, 2.7), anchor='m', align='c', name='payments database', eid='db')
box(1005, 610, 178, 150, ['**Payments hub**', 'the only path that writes payments', '• fraud scoring',
                          '• sanctions screening', '• amount limits', '• maker-checker (dual control)',
                          '• acts on CAEP revocations'], line=NAVY, name='payments hub', eid='hub', group='hub')
tag_after(1005, 610, '**Payments hub**', group='hub')
kill(1005, 770, 178, 36, 'Kill switch 3: freeze the agent’s pending payments', new=True, eid='ks3')

box(1205, 424, 315, 56, ['**Trust profile** · Agent Identity issuer + JWKS · user = sub · agent = act.sub · RAR required',
                         '• [[acts on CAEP revocations at once]]'], line=GOLD, name='trust profile', eid='trust')
box(1205, 490, 152, 86, ['**Entities**', 'employees by group, agent', 'aliases = Agent Identity IDs'], line=GOLD,
    name='entities', eid='entities')
box(1368, 490, 152, 86, ['**Agent registry** · ceiling', '__payments-ceiling__: view, initiate', '**never cancel**'],
    line=GOLD, name='ceiling', eid='ceiling')
box(1205, 586, 315, 56, ['**Decision per request**', 'employee’s policy ∩ agent’s ceiling ∩ token’s RAR',
                         '• [[online revocation check for high-risk actions]]'], fill='FFF6DB', line=GOLD,
    name='decision', eid='decision')
box(1205, 660, 152, 76, ['**Database engine**', '2-minute DB users', '[[view only; payments go through the hub]]'],
    line=GOLD, name='database engine', eid='dbengine')
box(1368, 660, 152, 66, ['**Audit log**', 'employee · agent · Agent Identity txn'], line=GOLD, name='audit log',
    eid='audit')
kill(1368, 734, 152, 36, 'Kill switch 2: disable the agent’s entity', eid='ks2')
box(1368, 780, 152, 70, ['**Vault resilience**', '3-node HA cluster', 'DR replica in region B', 'HSM auto-unseal'],
    fill='F1F8F1', line=GREEN, name='vault resilience', eid='vaultHA', group='vaultHA')
tag_after(1368, 780, '**Vault resilience**', group='vaultHA')

# ---- bottom row ------------------------------------------------------------------
BOTTOM = [
    ('pre', 20, 390, [('**Held to production’s identity rules**',
                       'passkeys, Agent Identity, Vault and 2-minute credentials, as in production'),
                      ('**No real customer data**',
                       'masked or synthetic data only; real data found there is an ISPM finding'),
                      ('**No shared trust with production**',
                       'separate credentials, signing keys and network paths; watched by ITDR')], '5B6577'),
    ('adm', 445, 345, [('**Privileged access (PAM)**',
                        'just-in-time admin rights, recorded sessions, admin workstations only'),
                       ('**Four-eyes change control**',
                        'agent ceilings, Vault policies and Agent Identity settings change only through reviewed '
                        'pull requests'),
                       ('**Break-glass accounts**', 'sealed and alerted on every use; separation of duties between teams')],
     NAVY),
    ('soc', 825, 345, [('**SOAR playbooks with target times**',
                        'block in seconds · revoke in under a minute · suspend an agent in under 5 minutes'),
                       ('**Kill switches 0–3**',
                        '0 platform · 1 Agent Identity · 2 Vault · 3 payments hub — drilled every quarter'),
                       ('**Shared signals**', 'ingest and share indicators: CCCS, FS-ISAC and suppliers such as Bell')],
     BAND),
    ('res', 1205, 325, [('**Two regions**', 'Agent Identity active-active; Vault HA with a DR replica; HSM-held keys'),
                        ('**Fails closed**', 'if Agent Identity or Vault is down, agents stop and payments wait; '
                                             'staff work without agents'),
                        ('**Tested**', 'failover against RTO / RPO per service; key rotation rehearsed (OSFI E-21)')],
     GREEN),
]
for key, x, w, items, colour in BOTTOM:
    for k, (title, body) in enumerate(items):
        box(x, 982 + k * 70, w, 62, [title, body], line=colour, name=re.sub(r'\*', '', title), eid=f'{key}{k + 1}',
            group=key)

# ---- flows (v1 steps, renumbered where v2 adds one) -------------------------------
FLOW_IDP, FLOW_AGENT, FLOW_VERIFY = PURPLE, SLATE, BLUE
arrow([(110, 178), (205, 178)], FLOW_IDP, eid='a1a', group='a1')                               # 1. sign in
arrow([(345, 178), (385, 178)], FLOW_IDP, eid='a1b', group='a1')
arrow([(110, 200), (188, 200), (188, 235), (205, 235)], FLOW_AGENT, eid='a2a', group='a2')     # 2. chat
arrow([(110, 388), (188, 388), (188, 235)], FLOW_AGENT, end=None, eid='a2t', group='a2')       # teller joins
arrow([(345, 235), (362, 235), (362, 386), (385, 386)], FLOW_AGENT, eid='a2b', group='a2')
arrow([(110, 558), (205, 558)], TEAL, eid='aVen')                                               # vendors
arrow([(675, 540), (712, 540), (712, 470), (750, 470)], FLOW_AGENT, eid='a3')                  # 3. tool call
arrow([(765, 395), (765, 342)], FLOW_VERIFY, eid='a4a')                                         # 4a
arrow([(870, 395), (870, 366), (1037, 366), (1037, 342)], FLOW_VERIFY, eid='a4b')               # 4b
arrow([(978, 410), (990, 410), (990, 382), (1290, 382), (1290, 342)], FLOW_VERIFY, eid='a4c')   # 4c
arrow([(968, 181), (968, 247)], RED, lw=1.125, dash=True, end='arrow', eid='aKs1')              # kill switch 1
arrow([(978, 440), (1150, 440), (1150, 614), (1205, 614)], GOLD, eid='a6')                     # 6. request a login
arrow([(1281, 642), (1281, 660)], GOLD, eid='aAllow')                                           # allowed
arrow([(978, 520), (1060, 520), (1060, 610)], NAVY, eid='a7b')                                  # 7b. initiate
arrow([(750, 530), (742, 530), (742, 890), (750, 890)], GREEN, eid='a7a')                       # 7a. read
arrow([(1005, 740), (990, 740), (990, 875), (978, 875)], GREEN, eid='a8')                       # 8. hub writes
arrow([(1281, 736), (1281, 905), (978, 905)], GOLD, lw=1.125, dash=True, eid='aCreate')         # Vault creates user
arrow([(864, 545), (864, 560)], NAVY, eid='aFeed')                                              # feed
arrow([(345, 885), (385, 885)], '5B6577', eid='aDesk')                                          # request to the desk
trust([(750, 300), (400, 300), (400, 260)], 'jw1')                                              # Agent Identity -> IdP
trust([(1500, 424), (1500, 342)], 'jw2')                                                        # Vault -> Agent Identity
for k, x in enumerate((95, 275, 530, 1137), 1):                                                 # band watches all
    arrow([(x, 92), (x, 112)], BAND, lw=1.125, dash=True, end='arrow', eid=f'obs{k}', group='obs')

# ---- real attacks A-D ---------------------------------------------------------------
threat([(95, 923), (95, 952)], 'A')          # Bell -> pre-production
threat([(170, 780), (205, 780)], 'B')        # Swiss NCSC -> exposure management
threat([(150, 745), (150, 690)], 'C')        # Chain IQ -> supplier register
threat([(170, 885), (205, 885)], 'D')        # Revolut -> email, then the disclosure desk

# ---- labels (on top of the lines) --------------------------------------------------
label(152, 178, '1. sign in', 'l1', group='a1')
label(150, 200, '2. chat', 'l2', group='a2')
label(712, 505, '3. tool call', 'l3')
label(815, 358, '4a. agent token', 'l4a')
label(955, 366, '4b. exchange', 'l4b')
label(1150, 382, '4c. per-action RAR token', 'l4c')
label(1400, 362, 'Vault checks Agent Identity’s JWKS', 'ljw2')
label(1150, 527, '6. request a login', 'l6')
label(1060, 565, '7b. initiate', 'l7b')
label(742, 800, '7a. read (2-min user)', 'l7a')
label(990, 815, '8. hub writes', 'l8')
label(1281, 825, 'creates user', 'lCreate')
label(1281, 651, 'allowed', 'lAllow')
label(565, 300, 'Agent Identity checks the IdP’s signatures (JWKS)', 'ljw1')

# ---- markers: review notes 1-8 and attacks A-D ---------------------------------
for n, x, y, eid in [(1, 946, 181, 'n1a'), (1, 1511, 771, 'n1b'), (1, 1515, 958, 'n1c'), (2, 1515, 131, 'n2'),
                     (3, 952, 399, 'n3'), (4, 1515, 238, 'n4a'), (4, 1174, 601, 'n4b'), (5, 666, 129, 'n5'),
                     (6, 666, 471, 'n6'), (7, 790, 958, 'n7'), (8, 1522, 14, 'n8a'), (8, 336, 118, 'n8b')]:
    note(n, x, y, eid=eid)
for letter, x, y in [('A', 72, 928), ('B', 179, 758), ('C', 126, 699), ('D', 179, 863)]:
    attack(letter, x, y, eid=f'atk{letter}')

# ---- right panel: title, review notes, attacks, legend, sources -----------------
RX, RW = 1555, 355
text(RX, 10, RW, 30, ['**IBM Agentic Runtime Security — v2**'], size=15, eid='rTitle', group='rhead')
text(RX, 40, RW, 50, ['Target reference architecture: v1’s agent pattern, made resilient and extended to the '
                      'whole estate, tested against four real attacks.'], color=SLATE, eid='rSub', group='rhead')

REVIEW = [
    '**No HA or DR shown** for Agent Identity and Vault, which sit on every action’s path → active-active in '
    'two regions, a Vault DR replica, fail-closed behaviour, quarterly drills.',
    '**Offline token checks:** kill switch 1 (suspend the agent) left issued tokens valid → tokens live 60 s or '
    'less, CAEP pushes revocation, Vault checks online for high-risk actions.',
    '**The MCP server holds employee tokens** in transit → its own workload identity (mTLS), isolation, egress '
    'allow-list, no token logging.',
    '**Authorization by role, not by transaction;** the agent wrote payments to the database → RAR limits (amount, '
    'payee, account), CIBA approval, a payments hub with fraud, sanctions and maker-checker, kill switch 3.',
    '**Intent gap:** a stolen session or an injected prompt passed every check → passkeys, device-bound tokens '
    '(DPoP), revocation on risk (CAEP), injection and data-loss filters, agent behaviour baselines.',
    '**Gateway and lifecycle were optional** (dashed) → both required in a bank.',
    '**No admin plane:** who changes ceilings, Vault policies or Agent Identity settings? → PAM, just-in-time '
    'rights, four-eyes change control, sealed break-glass accounts.',
    '**Only the agent path was modelled** → ISPM and ITDR over the edge, pre-production, vendor accounts and both '
    'directories; suppliers and data disclosure designed in.',
]
ATTACKS = [
    ('A', '**Bell, Nov 2026** — an “agentic” attacker reached a pre-production system; entry point not disclosed → '
          'pre-production held to production’s rules and watched; shared indicators hunted.'),
    ('B', '**Swiss NCSC, Nov 2026** — AI agents got in through default passwords and unpatched internet-facing systems '
          '→ exposure management, passkeys on every door, patches within 24 h, ITDR.'),
    ('C', '**Chain IQ (UBS, Pictet), Jun 2025** — a procurement supplier’s breach leaked bank staff data → supplier '
          'register, minimum data shared, federated time-boxed vendor access.'),
    ('D', '**Revolut, 2026** — fake police on a taken-over government mailbox obtained customer data → disclosure '
          'desk: callback and four-eyes; agents never send.'),
]


def item_height(words, width, size):
    """Smallest height that fits the wrapped text (same rule as the fit check)."""
    before = len(WARNINGS)
    for h in range(14, 200):
        fit('probe', [words], size, width, h)
        if len(WARNINGS) == before:
            return h
        del WARNINGS[before:]
    return 200


def panel(y, title, entries, marker, key):
    top = y
    y += 34
    rows = []
    for k, words in entries:
        h = item_height(words, RW - 44, 8.5)
        rows.append((k, words, y, h))
        y += h + 7
    box(RX, top, RW, y - top + 3, [f'**{title}**'], adj=0.03, fill=WHITE, line=GREY, size=10.5,
        inset=(10, 8, 10, 2.7), check=False, name=f'panel: {title}', eid=key, group=key)
    for k, words, ry, h in rows:
        marker(k, RX + 10, ry, eid=f'{key}n{k}', group=f'{key}{k}')
        text(RX + 34, ry, RW - 44, h, [words], size=8.5, name=f'{title[:12]} {k}', eid=f'{key}t{k}', group=f'{key}{k}')
    return y + 3


y = panel(112, 'Review of v1: what v2 changes', list(enumerate(REVIEW, 1)), note, 'rv')
y = panel(y + 12, 'Real attacks this design answers', ATTACKS, attack, 'ra')

legend_top = y + 12
box(RX, legend_top, RW, 190, ['**Legend**'], adj=0.04, fill=WHITE, line=GREY, size=10.5, inset=(10, 7, 10, 2.7),
    check=False, name='legend', eid='lg', group='lg')
ly = legend_top + 30
text(RX + 12, ly, RW - 24, 16, ['Solid boxes with no tag: kept from v1 (built and demoed in the lab)'], size=8.3,
     group='lg')
new_tag(RX + 12, ly + 21, group='lg')
text(RX + 50, ly + 20, RW - 60, 16, ['layer or box added in v2'], size=8.3, group='lg')
text(RX + 12, ly + 40, RW - 24, 16, ['[[Blue text]]: added to a box v1 already had'], size=8.3, group='lg')
note('1', RX + 12, ly + 59, group='lg')
text(RX + 36, ly + 60, RW - 46, 16, ['review note (list above)'], size=8.3, group='lg')
attack('A', RX + 12, ly + 81, group='lg')
arrow([(RX + 36, ly + 90), (RX + 66, ly + 90)], RED, dash=True, group='lg')
text(RX + 74, ly + 82, RW - 84, 16, ['real attack, stopped where it lands'], size=8.3, group='lg')
arrow([(RX + 12, ly + 111), (RX + 42, ly + 111)], GREY, lw=1.125, dash=True, end='arrow', group='lg')
text(RX + 50, ly + 103, RW - 60, 16, ['trust: public keys (JWKS)'], size=8.3, group='lg')
text(RX + 12, ly + 123, RW - 24, 16, ['Red boxes: kill switches 0–3 · green boxes: resilience'], size=8.3, group='lg')
text(RX + 12, ly + 141, RW - 24, 16, ['Purple band: ISPM + ITDR over the whole estate'], size=8.3, group='lg')

std_top = legend_top + 200
box(RX, std_top, RW, 92, [
    '**Standards:** RFC 8693 token exchange · RFC 9396 RAR · RFC 9449 DPoP · OpenID CIBA · OpenID Shared '
    'Signals (CAEP) · FIDO2 passkeys · NIST SP 800-63-4 · OWASP Top 10 for LLM apps',
    '**Regulation:** OSFI B-13, B-10, E-21 and E-23 · Québec Law 25 · OSFI 24-hour incident reporting'],
    adj=0.06, fill=WHITE, line=GREY, size=8.3, inset=(10, 6, 10, 4), name='standards', eid='std')

text(RX, std_top + 102, RW, 44, [
    'Sources: CBC and The Globe and Mail (Bell, Nov 2026) · Swiss NCSC advisory via The Hacker News (Nov 2026) · '
    'CNN and Tech Monitor (Chain IQ, Jun 2025) · Cybernews and Silicon UK (Revolut, 2026)'], size=8, color=SLATE,
    eid='src')
print(f'right panel ends at {std_top + 146:.0f}px of {H}')

NOTES = """How to read this slide. v2 keeps v1’s agent pattern and its visual language: the employee signs in, \
chats with the Payments Assistant, the agent calls a tool through the MCP gateway, the MCP server gets the agent’s \
token, exchanges the employee’s token (sub = employee, act = agent) and gets a per-action RAR token, then asks Vault \
for a two-minute database login.

What v2 adds, by step: 1. sign-in is passkey-only through the remote-access gateway. 2. chat crosses the same edge. \
3. the gateway is required and filters prompt injection. 4a-4c. tokens are bound to the MCP server’s key (DPoP) and the \
RAR token carries an amount ceiling, payee and account. 5. high-risk actions need the employee’s approval on their own \
phone (CIBA). 6. Vault decides as before and checks revocation online for high-risk actions. 7a. the agent reads with \
a view-only two-minute user; 7b. it initiates payments through the payments hub. 8. only the hub writes payments, after \
fraud scoring, sanctions screening and maker-checker.

Amber numbers are the review notes in the right-hand panel; each sits on the component that answers it. Red letters \
trace four real attacks to the control that stops them: A Bell (pre-production), B Swiss NCSC (internet edge), \
C Chain IQ (supplier), D Revolut (disclosure of customer data to fake police).

Kill switches: 0 stops the agent in the platform, 1 suspends it in IBM Agent Identity and is pushed at once via CAEP, 2 disables \
its entity in Vault, 3 freezes its pending payments in the hub.

Facts on the attacks come from public reporting as of late November 2026. Bell has not disclosed the entry point. \
For Revolut, the number and location of affected customers are the attacker’s claims. The SOC target times are \
proposals to agree with the bank.

Sources: CBC, The Globe and Mail and BreachNews (Bell); Swiss NCSC advisory of 24 Nov 2026 as reported by The Hacker \
News, Security Affairs and The Next Web; CNN, Tech Monitor and CPO Magazine (Chain IQ); Cybernews, Silicon UK and \
Swiss Observer (Revolut)."""
slide.notes_slide.notes_text_frame.text = NOTES

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name('agentic-runtime-security-v2.pptx')
prs.save(out)
print(f'wrote {out}')

# The same diagram as data, for the walkthrough page and its film.
import json  # noqa: E402

DATA = Path(__file__).resolve().parents[2] / 'demo' / 'agentic_runtime_v2_data.js'
DATA.write_text('// Generated by docs/architecture/build_v2_diagram.py: the v2 diagram, element by element,\n'
                '// in px on its 1920 x 1200 canvas. Do not edit by hand.\n'
                f'window.V2 = {json.dumps({"w": W, "h": H, "els": ELEMENTS}, ensure_ascii=False, separators=(",", ":"))};\n')
print(f'wrote {DATA} ({len(ELEMENTS)} elements)')
for w in WARNINGS:
    print('fit:', w)

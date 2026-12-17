"""Generates the referrer landing pages (src/refer-*.html) and the /refer hub.

Edit the copy here, then run:  python make_refer.py && python build.py
Shared sections (how a referral works, fit, practical, downloads) live in src/_partials/refer_common.html.
"""
from pathlib import Path

SRC = Path(__file__).parent / "src"

PAGES = [
    dict(
        slug="refer-assessors",
        who="For ADHD and autism assessors",
        short="You give them the answer, and they ask what comes next.",
        title="For ADHD and Autism Assessors | Therapy After a Late Diagnosis in California",
        desc="A trauma and burnout therapist for adults after an ADHD or autism evaluation: by secure video across California, working from your findings.",
        h1="You give them the answer. <em>Then they ask what comes next.</em>",
        lede="Adults who leave an evaluation with a late diagnosis often feel relief and grief in the same week. Your waitlist is for testing, and the therapists you know are full, out of network, or unfamiliar with what the report means for daily life.",
        seeing=[
            "Years of masking that worked until it didn't, and the exhaustion that follows.",
            "Shame from a lifetime of being told to try harder, now meeting an explanation that came late.",
            "Older hurt underneath: school, family, relationships and workplaces that punished the way their mind works.",
        ],
        work=[
            "I work from your findings, not around them. We start with steadiness in the body and nervous system, then take up the history the diagnosis explains but cannot settle, using EMDR, the Flash Technique and parts work at a pace the client sets.",
            "I don't diagnose or test, so your role stays clear, and with consent I'll let you know whether I've taken your client on.",
        ],
    ),
    dict(
        slug="refer-coaches",
        who="For coaches of leaders and professionals",
        short="The plan is right, and your client keeps not doing it.",
        title="For Executive and Leadership Coaches | Trauma and Burnout Therapy in California",
        desc="When a capable client keeps stalling in the same place, a trauma and burnout therapist who has held leadership roles. Secure video across California.",
        h1="The plan is right. <em>Your client keeps not doing it.</em>",
        lede="Good coaching moves people who are ready to move. Some clients arrive capable and motivated, agree with every step, and stall in the same place every time. You can sense something older running the show, and it sits outside what coaching should hold.",
        seeing=[
            "A leader who freezes before the same kind of conversation, or overworks past every boundary they set.",
            "Perfectionism and over-responsibility that pass for high performance until the body pushes back.",
            "Burnout that rest doesn't touch, with old history surfacing as the load gets heavier.",
        ],
        work=[
            "I work with what sits underneath the strategy: the nervous system, implicit memory, and the parts of a person that learned to override themselves to get through. I have held leadership roles myself, as a clinical director and CEO, so I understand the pressure your clients carry.",
            "Your client can keep working with you while we work together, and with consent I'm glad to coordinate.",
        ],
    ),
    dict(
        slug="refer-physicians",
        who="For physicians and prescribers",
        short="Symptoms the labs don't explain, and a visit too short to hold them.",
        title="For Physicians | Referring Patients for Trauma and Burnout Therapy in California",
        desc="For physicians and prescribers whose patients carry stress, burnout or trauma the workup doesn't explain. Trauma-focused therapy by secure video across California.",
        h1="Symptoms the labs don't explain, <em>and a visit too short to hold them.</em>",
        lede="You see patients whose sleep, digestion, pain or fatigue keep returning while their workups come back clean. You suspect stress or trauma underneath, and you need a therapist who will take it seriously and stay with them.",
        seeing=[
            "Insomnia, tension and fatigue that follow a long stretch of overwork or a hard life event.",
            "Patients in demanding roles, including other clinicians, who won't seek help unless someone they trust points the way.",
            "A trauma history that keeps the body braced long after the danger has passed.",
        ],
        work=[
            "Trauma and burnout therapy that starts with the body: regulation and steadiness first, then the history underneath, using EMDR, the Flash Technique and parts work.",
            "I don't prescribe, so medication stays with you, and with your patient's consent I'll keep you informed.",
        ],
    ),
    dict(
        slug="refer-therapists",
        who="For therapists with full caseloads",
        short="The same calls every week, and no one you trust to send them to.",
        title="For Therapists with Full Caseloads | Trauma and Burnout Referrals in California",
        desc="A place to send trauma, burnout and professional referrals you can't take: a CCTP-II, EMDR-trained LCSW with a limited caseload, by video across California.",
        h1="The same calls every week, <em>and no one you trust to send them to.</em>",
        lede="Your caseload is full and the inquiries keep coming: trauma, burnout, a professional who needs discretion, sometimes a colleague who can't see anyone in their own circle. Turning people away is part of the job. Knowing where to send them makes it easier.",
        seeing=[
            "Complex trauma that needs a specialist and more continuity than a waitlist allows.",
            "Burned-out professionals, therapists and leaders among them, who need privacy.",
            "Clients who would benefit from an intensive alongside or after weekly work.",
        ],
        work=[
            "I keep a limited caseload so there is room for these referrals. I hold the CCTP-II credential in complex trauma and dissociation, and I'm trained in EMDR and the Flash Technique.",
            "I've supervised and trained many clinicians, so I'm easy to consult with, and I'll tell you quickly if I'm not the right fit.",
        ],
    ),
    dict(
        slug="refer-wildfire",
        who="After a wildfire",
        short="Long after the fire, people are still carrying it.",
        title="Wildfire Recovery Referrals | Trauma Therapy After a Fire, by Video in California",
        desc="For professionals serving people from fire-affected communities: long-term trauma therapy by video across California from a therapist who worked Camp Fire recovery in her own community.",
        h1="Long after the fire, <em>people are still carrying it.</em>",
        lede="Recovery after a wildfire takes years, and most of it happens after the news and the volunteers have moved on. The people you see are rebuilding, relocating or waiting, and the exhaustion and grief often arrive later than anyone expected.",
        seeing=[
            "Sleep and concentration that never came back, and a startle at smoke or sirens.",
            "Grief for a home, a neighborhood and a way of life, with little room to feel it between claims and logistics.",
            "Strain in families and couples as the months stretch on.",
        ],
        work=[
            "I did trauma therapy and disaster case management after the Camp Fire, in my own community in Butte County. I know how long recovery takes and how much it matters to sit with someone who understands what was lost.",
            "I offer steady, long-term trauma therapy by video anywhere in California, at the pace each person can manage.",
        ],
    ),
]


def page(p):
    seeing = "\n".join(f"        <li>{s}</li>" for s in p["seeing"])
    work = "\n".join(f"      <p>{w}</p>" for w in p["work"])
    return f"""<!--title: {p['title']} | Melissa McKenna, LCSW|desc: {p['desc']}|nav: refer-->
{{{{> header}}}}
<section class="hero dark">
  <div class="wrap">
    <p class="label">{p['who']} · <a href="refer.html">For colleagues</a></p>
    <h1>{p['h1']}</h1>
    <p class="lede">{p['lede']}</p>
    <div class="btn-row">
      <a class="btn" href="mailto:{{{{EMAIL}}}}?subject=Referral%20question">Email me about a referral</a>
      <a class="btn ghost" href="#how">How a referral works</a>
    </div>
  </div>
</section>

<section>
  <div class="wrap grid-2">
    <div>
      <p class="label">No. 01 <b>What you may be seeing</b></p>
      <h2>The people who keep landing in front of you.</h2>
      <ul class="list-clean">
{seeing}
      </ul>
    </div>
    <div>
      <p class="label">No. 02 <b>What I do with them</b></p>
      <h2>A confident place to send them.</h2>
{work}
    </div>
  </div>
</section>

{{{{> refer_common}}}}
{{{{> footer}}}}
"""


def hub():
    cards = "\n".join(
        f"""      <div>
        <h3><a href="{p['slug']}.html">{p['who']}</a></h3>
        <p>{p['short']}</p>
        <p><a href="{p['slug']}.html">Read more</a></p>
      </div>"""
        for p in PAGES
    )
    return f"""<!--title: For Referring Professionals | Trauma and Burnout Therapy by Video in California | Melissa McKenna, LCSW|desc: For assessors, coaches, physicians, therapists with full caseloads and professionals serving wildfire survivors: a trauma and burnout therapist by secure video across California.|nav: refer-->
{{{{> header}}}}
<section class="hero dark">
  <div class="wrap">
    <p class="label">For colleagues · California</p>
    <h1>When the same pain keeps walking through your door, <em>and you need somewhere good to send it.</em></h1>
    <p class="lede">Most of the professionals who send me clients have a version of the same problem. A steady stream of people arrive with something you recognize, it isn't yours to treat, and the names on your list are full, out of network, or not quite right for this person. You want a place you can send them with confidence.</p>
    <div class="btn-row">
      <a class="btn" href="mailto:{{{{EMAIL}}}}?subject=Referral%20question">Email me about a referral</a>
      <a class="btn ghost" href="#how">How a referral works</a>
    </div>
    <div class="hero-meta">
      <div><strong>Specialty</strong>Complex trauma and burnout · CCTP-II · EMDR · Flash Technique</div>
      <div><strong>Where</strong>Secure video, for adults located anywhere in California</div>
      <div><strong>Response</strong>A reply within one business day, Monday through Thursday</div>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <p class="label">No. 01 <b>Find your situation</b></p>
    <h2>Written for the people who send me clients.</h2>
    <div class="grid-3" style="margin-top:36px">
{cards}
    </div>
  </div>
</section>

{{{{> refer_common}}}}
{{{{> footer}}}}
"""


for p in PAGES:
    (SRC / f"{p['slug']}.html").write_text(page(p), encoding="utf-8")
(SRC / "refer.html").write_text(hub(), encoding="utf-8")
print(f"Wrote {len(PAGES)} referrer pages and refer.html")

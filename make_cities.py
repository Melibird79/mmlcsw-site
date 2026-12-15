import sys
if "--force" not in sys.argv:
    sys.exit("City pages are now edited directly (Edit Website.bat). Running this would overwrite those edits. Use --force only on purpose.")
import json, pathlib, html
SRC = pathlib.Path(r"C:\Users\mmcke\Where Claude Works\Private-Practice\Launch\website\src")

LEAD_CREDS = ["Practice owner; former clinical director, then CEO", "CCTP-II, complex trauma", "Trained in EMDR", "California LCSW #112257"]
CLIN_CREDS = ["CCTP-II, complex trauma", "Trained in EMDR and the Flash Technique", "Practice owner and former clinical director", "California LCSW #112257"]
LEAD_MORE = 'Read more about <a href="executives.html">how I work with leaders</a>, <a href="burnout.html">burnout</a> and <a href="trauma.html">trauma</a>.'
WORK_STD = 'Some of what drives you is stored below words. My work is helping you reach it and process it in a new way, using EMDR, the Flash Technique, parts work, body-based work and talking, chosen with you. When something hard comes up, my answer is "okay." There\'s room for all of it.'

CITIES = [
 dict(slug="therapy-san-francisco-bay-area", short="Bay Area", place="San Francisco and the Bay Area", nav="executives",
  kind="Executive therapy by secure video",
  title="Executive Therapist in San Francisco and the Bay Area | Burnout and Stress Therapy for Leaders | Melissa McKenna, LCSW",
  desc="Private video therapy for founders, executives and tech leaders in San Francisco, Silicon Valley, the Peninsula and the East Bay: burnout, chronic stress and the isolation of leading. From an LCSW who has served as a CEO.",
  h1="Therapy for Bay Area leaders who carry it <em>alone.</em>",
  lede="For founders, executives and senior technical leaders in San Francisco, Silicon Valley, the Peninsula and the East Bay who have been running hard for a long time, and have very few places left to be honest about it.",
  who_h="What I hear from Bay Area clients",
  who=["The pace is part of the job description. Launch cycles, board meetings, a round that has to close, a reorganization nobody saw coming, a message thread that never goes quiet. Teams across three time zones mean the day starts early and ends late.",
       "The higher you go, the fewer people you can be fully honest with. Your team needs you steady, your board needs you confident, and the people at home have heard enough about work. Many of the leaders I see haven't said the true version out loud to anyone in a long time.",
       "Burnout here rarely looks like collapse. It looks like short sleep, a short fuse, weekends spent recovering instead of living, and a creeping flatness about things that used to matter. I'm neurodivergent myself, and a lot of Bay Area leaders are too, so you won't have to explain that part twice."],
  how_h="How it works from the Bay Area",
  how=["Sessions are by secure video, so there's no bridge or 101 between you and the appointment. A closed door at home or in the office works; a call from the car between meetings doesn't, and I'll gently hold that line.",
       "Founders between rounds, or leaders on a planned break, sometimes choose a <a href=\"intensives.html\">private intensive</a> instead: one to three focused days, scheduled around your calendar."],
  faq=[("Do you have an office in San Francisco?","No. My practice is by secure video, and I'm based in Northern California. Many Bay Area clients prefer it: no commute, and no chance of running into a colleague in a waiting room."),
       ("Is this therapy or executive coaching?","Therapy. I'm a licensed clinical social worker, so we can work with what's underneath the stress, including older history, and not only with strategy. I've also led organizations myself, so the work stays practical."),
       ("Can you help if I'm not sure whether it's burnout or something older?","Yes, and that's often where people start. On the free call we'll talk about what's going on, and I'll tell you how I'd approach it.")],
  cities=["San Francisco","San Jose","Oakland","Palo Alto","Berkeley"]),

 dict(slug="therapy-los-angeles", short="Los Angeles", place="Los Angeles", nav="executives",
  kind="Trauma therapy by secure video",
  title="Trauma Therapist in Los Angeles | Private Therapy for Leaders After the Unexpected | Melissa McKenna, LCSW",
  desc="Private trauma therapy by video for executives, attorneys, physicians, creatives and founders across Los Angeles, after a loss, an accident, a fire, a betrayal or anything that broke the story you had about your life.",
  h1="For when something happened <em>that wasn't supposed to happen to you.</em>",
  lede="Private trauma therapy by video for executives, attorneys, physicians, creatives and founders across Los Angeles, from Santa Monica and the Palisades to Pasadena and the Valley.",
  who_h="When it wasn't supposed to be you",
  who=["Many of the people I see in Los Angeles have handled a great deal in their lives. Then something happens that doesn't fit: a crash, an assault, a sudden loss, a fire, a betrayal at work or at home, a frightening diagnosis. The first thought is often some version of \"I never thought this would happen to me.\" The second, quieter one is \"and I should be handling it better.\"",
       "Capable people tend to expect to think their way through it. Trauma doesn't work that way. The body keeps reacting as if it's still happening, through sleep that won't come, a startle that won't settle or a strange flatness, and none of it means you're weak.",
       "I worked as a disaster case manager after the Camp Fire, and complex trauma is my specialty. I'm private pay, so nothing goes to an insurer, your employer or your studio unless you choose."],
  how_h="How it works from Los Angeles",
  how=["Sessions are by secure video. An hour of therapy costs you an hour, with no 405 on either side of it. We start with steadiness, and we only go toward the hardest parts when you're ready.",
       "If your schedule runs in bursts, between a filing and a trial or between seasons, a <a href=\"intensives.html\">private intensive</a> lets us do focused work in one to three days."],
  faq=[("Do you have an office in Los Angeles?","No. I work by secure video with clients across California, and I'm based in Northern California. For many LA clients that's the point: privacy, and no commute."),
       ("Do I have to tell you everything that happened?","No. Some approaches I use, like the Flash Technique, work without you describing the details at all. You decide what to share and when."),
       ("It happened a while ago. Is it too late?","No. Trauma doesn't expire, and neither does healing. Plenty of people come in years later, when something new stirs the old thing up.")],
  cities=["Los Angeles","Santa Monica","Pacific Palisades","Beverly Hills","Pasadena","Burbank"]),

 dict(slug="therapy-marin-county", short="Marin", place="Marin County", nav="",
  kind="Therapy by secure video",
  title="Therapist in Marin County | Life Transitions and Meaning for High Achievers and Caretakers | Melissa McKenna, LCSW",
  desc="Private video therapy in Mill Valley, San Rafael, Sausalito, Tiburon and across Marin for high-achieving caretakers at a turning point: life transitions, burnout and questions of meaning. From a trauma-trained LCSW.",
  h1="For the one who takes care of everyone, <em>at a turning point.</em>",
  lede="Private therapy by video for people in Mill Valley, San Rafael, Sausalito, Tiburon and across Marin who have done what they set out to do and are asking what comes next.",
  who_h="What I hear from Marin clients",
  who=["Many of the people I see in Marin have done the things they set out to do. The career worked, the children are launching or launched, and there's plenty of evidence that it all went well. And something in them is asking, quietly or not, whether this is the life they want for the next part.",
       "A lot of them are caretakers, too: of aging parents, of a partner's career, of children, of teams or patients. High-achieving caretakers tend to be very good at sensing what everyone else needs and much less practiced at hearing themselves.",
       "Transitions bring that to the surface: retirement or a career change, an empty house, a divorce, a diagnosis, a parent's decline. We treat the turning point as an opening. I keep my own contemplative practice, so questions of meaning are welcome here, and we keep them grounded in your body and your actual days."],
  work="Underneath a transition there's usually older material asking for attention. My work is helping you reach it and process it in a new way, using parts work, body-based work, EMDR and talking, chosen with you. I believe joy is a compass, and part of this work is learning to read yours again.",
  more='Read more about <a href="work-with-me.html">how I work</a>, <a href="burnout.html">burnout</a> and <a href="intensives.html">intensives</a>.',
  how_h="How it works from Marin",
  how=["Sessions are by secure video from anywhere in California, with a closed door and a steady connection. No drive down 101 on either side.",
       "Some people at a crossroads prefer a <a href=\"intensives.html\">private intensive</a>: one to three focused days to take stock, rather than months of weekly sessions."],
  faq=[("Do you have an office in Marin?","No. My practice is by secure video, and I'm based in Northern California."),
       ("I'm not in crisis. I just sense something needs to change. Is that enough?","Yes. Many people come at exactly that point, before anything breaks. It's often the best time to do this work."),
       ("Is this therapy, or something closer to coaching or spiritual direction?","Therapy. I'm a licensed clinical social worker trained in complex trauma. Questions of meaning and purpose are part of it, and we work with them alongside your history and your nervous system.")],
  creds=CLIN_CREDS,
  cities=["San Rafael","Mill Valley","Sausalito","Tiburon","Larkspur","Novato"]),

 dict(slug="therapy-santa-barbara", short="Santa Barbara", place="Santa Barbara", nav="",
  kind="Therapy by secure video",
  title="Therapist in Santa Barbara and Montecito | Life Transitions, Meaning and Caretaker Burnout | Melissa McKenna, LCSW",
  desc="Private video therapy in Santa Barbara, Montecito, Goleta and Carpinteria for people in a new chapter: after a sale, a retirement or a move, or while caring for others. Life transitions and questions of meaning, from a trauma-trained LCSW.",
  h1="Therapy for the chapter <em>after the one you planned.</em>",
  lede="Private therapy by video for people in Santa Barbara, Montecito, Goleta and Carpinteria who are in a new chapter of life and want it to feel like their own.",
  who_h="What I hear from Santa Barbara clients",
  who=["Many people come to Santa Barbara and Montecito for a slower life, after a sale, a retirement or a move away from a city that ran them hard. The outer pace changes quickly. The inner pace usually takes longer, and that gap can be disorienting.",
       "Others are caretakers in the middle of it: managing a parent's care from a distance, supporting a partner through a big change, holding a family together, or giving a great deal to a board, a foundation or a community.",
       "Underneath both is often a question about meaning. What is all of this for, now? It's a good question. We work on it with your body and your history as well as your plans, so the answer you find is one you can live in."],
  work="When the structure of a busy life falls away, older feelings often come forward. My work is helping you meet them and process them in a new way, using parts work, body-based work, EMDR and talking, chosen with you. When something hard comes up, my answer is \"okay.\" There's room for all of it.",
  more='Read more about <a href="work-with-me.html">how I work</a>, <a href="burnout.html">burnout</a> and <a href="intensives.html">intensives</a>.',
  how_h="How it works from Santa Barbara",
  how=["Sessions are by secure video from anywhere in California, with a closed door and a steady connection.",
       "Some Santa Barbara clients prefer a <a href=\"intensives.html\">private intensive</a>: one to three focused days, a little like a retreat without the travel."],
  faq=[("Do you have an office in Santa Barbara?","No. My practice is by secure video, and I'm based in Northern California."),
       ("I sold my company or retired, and I feel oddly lost. Is that a reason for therapy?","Yes. Losing a role you were very good at is a real loss, even when you chose it. It's one of the most common reasons people in a new chapter reach out."),
       ("Do you see couples going through a transition together?","Yes. I see couples and relationships as well as individuals. We can talk on the free call about which fits.")],
  creds=CLIN_CREDS,
  cities=["Santa Barbara","Montecito","Goleta","Carpinteria"]),

 dict(slug="therapy-orange-county", short="Orange County", place="Orange County", nav="executives",
  kind="Executive therapy by secure video",
  title="Executive Therapist in Orange County | Irvine and Newport Beach Therapy for Leaders | Melissa McKenna, LCSW",
  desc="Private video therapy for executives, physicians, business owners and family-business leaders in Irvine, Newport Beach, Costa Mesa and across Orange County. Burnout and trauma care from an LCSW who has served as a CEO.",
  h1="Therapy for Orange County leaders, <em>privately.</em>",
  lede="For executives, physicians, business owners and the people running family companies in Irvine, Newport Beach, Costa Mesa, Laguna and across Orange County.",
  who_h="What I hear from Orange County clients",
  who=["A lot of my Orange County clients lead in places where work and family share the same table. A family business, a practice with a spouse, a parent who still has opinions about the company. Being the steady one at work and at Sunday dinner is a lot to carry.",
       "Others run medical practices, real estate or finance teams, or senior roles in large health systems, and they're known in their communities. Asking for help can feel risky when everyone seems to know everyone.",
       "Burnout here often looks like high function on the outside and a quiet unraveling at home: sleep, temper, distance from people you love. We start there."],
  how_h="How it works from Orange County",
  how=["Sessions are by secure video, so there's no parking lot where a neighbor might see your car. You need to be in California and somewhere private.",
       "For leaders who can step away once rather than weekly, a <a href=\"intensives.html\">private intensive</a> condenses the work into one to three days."],
  faq=[("Do you have an office in Irvine or Newport Beach?","No. I work by secure video with clients across California, and I'm based in Northern California."),
       ("Do you work with family businesses?","Yes. I see the individual leader, not the company, but family-business dynamics come up often, and I'm comfortable with them. For couples and relationship work, ask me on the call."),
       ("I'm a physician. Is this a fit?","Often, yes. Many of my clients are clinicians and practice owners. I've run the clinical and business side of a practice myself, so you won't need to explain the pressures.")],
  cities=["Irvine","Newport Beach","Costa Mesa","Laguna Beach","Anaheim"]),

 dict(slug="therapy-san-diego", short="San Diego", place="San Diego", nav="executives",
  kind="Executive therapy by secure video",
  title="Executive Therapist in San Diego | Private Therapy for Leaders and Healthcare Executives | Melissa McKenna, LCSW",
  desc="Private video therapy for executives, biotech and healthcare leaders, and leaders who have served, in San Diego, La Jolla, Del Mar and North County. Burnout and trauma care from an LCSW who has served as a CEO.",
  h1="Therapy for San Diego leaders, <em>on your schedule.</em>",
  lede="For executives and senior leaders in San Diego, La Jolla, Del Mar, Carlsbad and North County, including people in biotech and healthcare and leaders who served before they led.",
  who_h="What I hear from San Diego clients",
  who=["Life sciences and healthcare leaders tell me about long timelines and high stakes: a trial that has to read out, a team that depends on the next round, patients behind every decision.",
       "Many San Diego leaders served first, in the military or as first responders, and brought a lot of composure into civilian leadership. Composure is useful. It can also keep old experiences tucked away until burnout opens the door. I've done acute trauma and disaster recovery work, and trauma is my specialty.",
       "The common thread is a nervous system that has been on duty for years. We work on letting it come off duty without losing what makes you good at your job."],
  how_h="How it works from San Diego",
  how=["Sessions are by secure video from anywhere in California with a closed door and a steady connection.",
       "If weekly work is hard to protect, a <a href=\"intensives.html\">private intensive</a> gives us one to three focused days. For trauma work, I'll suggest we build some steadiness first."],
  faq=[("Do you have an office in San Diego?","No. My practice is by secure video, and I'm based in Northern California."),
       ("Do you work with veterans and first responders?","Yes, when they're in leadership or civilian roles and looking for private therapy. I'm not a VA provider, and if you'd benefit from VA or specialized services alongside our work, I'll say so."),
       ("What trauma approaches do you use?","I hold the CCTP-II credential in complex trauma and I'm trained in EMDR and the Flash Technique. I also use parts work and body-based practices, chosen with you.")],
  cities=["San Diego","La Jolla","Del Mar","Carlsbad","Encinitas"]),

 dict(slug="therapy-chico", short="Chico", place="Chico and Butte County", nav="",
  kind="Trauma therapy and intensives by secure video",
  title="Trauma Therapist in Chico, CA | Private Intensives and Therapy for Butte County | Melissa McKenna, LCSW",
  desc="Trauma therapy and private intensives by secure video for adults in Chico, Paradise, Oroville and across Butte County, from an LCSW who has worked in the North State for most of her career.",
  h1="Trauma therapy and intensives <em>for Chico and Butte County.</em>",
  lede="Private therapy by video for adults in Chico, Paradise, Oroville and across Butte County, with a focus on intensives: focused days of work for people who want real movement on something specific.",
  who_h="Close to home",
  who=["I've worked in the North State for most of my career. I earned my MSW at Chico State, worked in county child welfare elsewhere in the North State and in group practice in Chico, and served as a disaster case manager after the Camp Fire. I know this community, and I know how much it has carried.",
       "In a smaller town there's a fair chance we know people in common. I take that seriously. What you tell me stays with me, and if we see each other around town, I'll leave it to you whether to say hello.",
       "Much of my local work is private intensives: one to three focused days for people who would rather work in a concentrated stretch than over months of weekly sessions. Weekly sessions are available too."],
  work="Trauma lives in the body as much as in memory. My work is helping you reach what's stored below words and process it in a new way, using EMDR, the Flash Technique, parts work, body-based work and talking, at a pace you set.",
  more='Read more about <a href="intensives.html">intensives</a>, <a href="trauma.html">trauma</a> and <a href="burnout.html">burnout</a>.',
  how_h="How it works locally",
  how=["Sessions and intensives are by secure video, from anywhere private in California.",
       "My fees are the same for every client, wherever they live. If they aren't workable for you right now, tell me on the call and I'll suggest good local options."],
  faq=[("Do you have an office in Chico?","Not right now. Sessions and intensives are by secure video."),
       ("Do you take insurance or Medi-Cal?","I'm private pay. I can give you a superbill to submit to your plan for possible out-of-network reimbursement. Medi-Cal is in progress; ask me where it stands."),
       ("What happens in an intensive?","We plan together on a free call, then spend a half day, full day or two days on focused work, with breaks and a plan for afterward. The intensives page has the details.")],
  creds=CLIN_CREDS, intensive_first=True,
  ghost=('intensives.html', 'About intensives'),
  cities=["Chico","Paradise","Oroville","Durham"]),
]

def page(c, others):
    who = "".join(f"<p>{p}</p>" for p in c["who"])
    how = "".join(f"<p>{p}</p>" for p in c["how"])
    faq = "".join(f"<details><summary>{html.escape(q)}</summary><p>{a}</p></details>" for q, a in c["faq"])
    links = "".join(f'<a href="{o["slug"]}.html"><span>{o["short"]}</span><small>by video</small></a>' for o in others)
    creds = "".join(f"<li>{x}</li>" for x in c.get("creds", LEAD_CREDS))
    gh, gt = c.get("ghost", ("executives.html", "How I work with leaders") if c["nav"] == "executives" else ("work-with-me.html", "How I work"))
    intensive = '<li><span class="item">Private intensive<small>Half day to two days</small></span><span class="dots"></span><span class="fee">from ${{HALF_DAY}}</span></li>'
    weekly = '<li><span class="item">Individual therapy<small>{{SESSION_LENGTH}} session by video</small></span><span class="dots"></span><span class="fee">${{RATE}}</span></li>\n        <li><span class="item">Couples and relationships<small>{{SESSION_LENGTH}} session</small></span><span class="dots"></span><span class="fee">${{COUPLES_RATE}}</span></li>'
    menu = (intensive + "\n        " + weekly) if c.get("intensive_first") else (weekly + "\n        " + intensive)
    strip = lambda a: html.unescape(a.replace('<a href="intensives.html">', '').replace('</a>', ''))
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "name": f"Therapy in {c['place']}", "serviceType": "Psychotherapy (telehealth)",
         "provider": {"@type": "ProfessionalService", "name": "Melissa McKenna, LCSW", "url": "{{DOMAIN}}"},
         "areaServed": [{"@type": "City", "name": n} for n in c["cities"]],
         "availableChannel": {"@type": "ServiceChannel", "name": "Secure video"}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in c["faq"]]}]}
    return f"""<!--title: {c['title']}|desc: {c['desc']}|nav: {c['nav']}-->
{{{{> header}}}}
<section class="hero dark">
  <div class="wrap narrow" style="margin-left:max(28px, calc((100% - var(--max)) / 2 + 28px))">
    <p class="label">{c['place']} · {c['kind']}</p>
    <h1>{c['h1']}</h1>
    <p class="lede">{c['lede']}</p>
    <div class="btn-row"><a class="btn" href="{{{{BOOKING_URL}}}}">Book a free 15-minute call</a><a class="btn ghost" href="{gh}">{gt}</a></div>
    <ul class="creds">{creds}</ul>
  </div>
</section>

<section>
  <div class="wrap grid-2">
    <div><p class="label">No. 01 <b>{c['short']}</b></p><h2>{c['who_h']}</h2></div>
    <div>{who}</div>
  </div>
</section>

<section class="tint">
  <div class="wrap grid-2">
    <div><p class="label">No. 02 <b>The work</b></p><h2>Feelings, thoughts and body, together.</h2></div>
    <div>
      <p>{c.get('work', WORK_STD)}</p>
      <p>{c.get('more', LEAD_MORE)}</p>
    </div>
  </div>
</section>

<section>
  <div class="wrap grid-2">
    <div><p class="label">No. 03 <b>Logistics</b></p><h2>{c['how_h']}</h2>{how}</div>
    <div>
      <ul class="menu">
        {menu}
        <li><span class="item">Free consultation<small>15 minutes</small></span><span class="dots"></span><span class="fee">$0</span></li>
      </ul>
      <p class="small" style="margin-top:18px">Private pay. You need to be physically in California during sessions. <a href="fees.html">Fees and policies</a></p>
    </div>
  </div>
</section>

<section class="tint">
  <div class="wrap narrow">
    <p class="label">Questions</p>
    {faq}
    <div class="btn-row"><a class="btn" href="{{{{BOOKING_URL}}}}">Book a free 15-minute call</a></div>
  </div>
</section>

<section class="dark glow">
  <div class="wrap">
    <p class="label">Also by video in</p>
    <div class="places" style="grid-template-columns:repeat(3,1fr)">{links}</div>
  </div>
</section>
<script type="application/ld+json">
{json.dumps(schema, ensure_ascii=False)}
</script>
{{{{> footer}}}}
"""

for c in CITIES:
    others = [o for o in CITIES if o is not c]
    (SRC / f"{c['slug']}.html").write_text(page(c, others), encoding="utf-8")
print("ok", len(CITIES))

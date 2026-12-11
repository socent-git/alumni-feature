"""Decide how important an item is, and say what happened in one sentence.

Three tiers:
  A  Achievement  awards, recognition, grants, funding
  B  Notable      partnerships, government launches, milestones, announcements, media coverage
  C  Routine      hiring, calls for applications, event invitations, festival greetings, programme posts

Rules only (no AI service). Each rule is a list of phrases; add to them when something is missed.
"""
import re

# Posts that are never news about the organisation itself, whatever else they mention.
# "Bhumi Fellowship is inviting applications" is an opportunity being advertised, not a fellowship won.
ROUTINE_RE = re.compile(
    r"#?hiring\b|\b(we('| a)re|is|are) hiring\b|\bvacanc|\bwalk-in\b|\bapply (by|now|here|today)\b|"
    r"\b(inviting|invites|calling for|call for) (applications|nominations|entries|proposals)\b|"
    r"\b(applications?|registrations?|nominations?) (are |is )?(now |still )?(open|closed|invited|live)\b|"
    r"\b(we('| a)re|we are) looking for\b|\blast (date|\d+ hours)\b|\bregister (now|here|today)\b|\bjoin us (for|on|at|in)\b|\bwebinar\b|"
    r"\bhappy (diwali|deepavali|holi|eid|christmas|new year|independence day|republic day|children'?s day)\b|"
    r"\bwishing (you|everyone)\b|\btake this poll\b|#rlpoll",
    re.I)

AWARD = re.compile(
    r"\b(awards?|awarded|awardees?|prizes?|winners?|"
    r"(win|wins|won|winning) (the|an?|first|second|third|gold|silver|bronze|big|at|in)|"
    r"finalists?|shortlisted|felicitated|laureates?|conferred|special mention|honou?rable mention|"
    r"troph(y|ies)|accolades?)\b", re.I)
RECOGNITION = re.compile(
    r"\b(recogni[sz]ed (as|by|among|for|with|our|the)|recognition (from|by|for|as)|national recognition|"
    r"honou?red (with|by|to receive|to be)|named (among|in|to|as|one)|"
    r"(selected|chosen|listed|featured|ranked) (as|among|in|for|by) [^.]{0,70}"
    r"(top|one of|best|\d+|cohort|list|fellows?|innovations?|winners?|finalists?)|"
    r"one of (the )?(top |only |five |ten |\d+ )|top \d+|\d+ under \d+)", re.I)
FUNDING = re.compile(
    r"\b(raises?|raised|secures?|secured|receives?|received|awarded|bags?|bagged) [^.]{0,50}"
    r"(funding|seed|round|grants?|crore|lakh|million|\$|₹)|"
    r"\bgrants? (from|of|by|worth)\b|\bthrough the [^.]{0,40}\bgrant\b|\b(funded|backed) by\b|"
    r"\blists? on [^.]{0,40}(stock exchange|sse)\b|\bsocial stock exchange\b|\binvestment from\b", re.I)

PARTNERSHIP = re.compile(
    r"\b(mou|memorandum of understanding|partnership with|partner(ed|ing)? with|to partner with|"
    r"(signed|signs|signing|inked|inks)\b[^.]{0,50}\b(agreement|mou|memorandum|partnerships?)|"
    r"\d+(st|nd|rd|th) (state |formal |legal )?partnership|tie-?up with|we have (renewed|signed))\b", re.I)
# Government and public bodies, including courts, whose adoption or partnership is news in itself
GOV_BODY = (r"chief minister|hon'?ble|minister|governor|government of \w+|govt\.? of \w+|niti aayog|ministry of|"
            r"state government|district administration|zilla parishad|municipal corporation|high courts?|"
            r"supreme court|e-?courts?|department of|police|district collector")
GOVERNMENT = re.compile(
    r"\b(" + GOV_BODY + r")\b[^.]{0,140}"
    r"\b(launch\w*|inaugurat\w*|sign\w*|flag\w*|adopt\w*|announc\w*|releas\w*|felicitat\w*|recogni\w*|partner\w*|mou)\b|"
    r"\b(launch\w*|inaugurat\w*|sign\w*|adopt\w*|releas\w*|partnership)\b[^.]{0,140}"
    r"\b(" + GOV_BODY + r")\b", re.I)
MILESTONE = re.compile(
    r"\b((major|new|big|key|important|significant|huge|\d+\w*) milestone|now reaching|reaching more|is now (in|live|available|reaching)|"
    r"expand(s|ed|ing)? (to|into|our|across)|expansion|scal(e|ed|ing) (to|up|across)|"
    r"launch(ed|es|ing)? (of|in|our|the|a|an)\b|"
    r"(served|reached|crossed|impacted) (over |more than |nearly )?(a |one |[\d,.]+ ?)(lakh|million|crore|k\b|\+)|"
    r"annual report)", re.I)
ANNOUNCEMENT = re.compile(
    r"\b(we('| a)re|we are|i('| a)m|i am) (so |very |truly |deeply |super |incredibly )?"
    r"(humbled|thrilled|delighted|excited|proud|happy|glad|pleased|honou?red)( and \w+)? "
    r"to (share|announce|welcome|introduce|launch|partner|be)\b|"
    r"\bhonou?red to partner\b|\bproud (moment|milestone)\b|\bbig (news|moment)\b", re.I)
MEDIA = re.compile(
    r"\b(featured (in|on|by)|covered by|interview(ed)? (with|by|in|on)|spoke at|speaking at|"
    r"panel(list)? (at|on)|keynote|round ?table|tedx|op-?ed|published in|peace forum|world economic forum)\b",
    re.I)

TIER_A = [("Grant / funding", FUNDING), ("Award / recognition", AWARD), ("Award / recognition", RECOGNITION)]
TIER_B = [("Government", GOVERNMENT), ("Partnership", PARTNERSHIP), ("Milestone / launch", MILESTONE),
          ("Announcement", ANNOUNCEMENT), ("Media / speaking", MEDIA)]
TIER_NAMES = {"A": "Achievement", "B": "Notable", "C": "Routine"}
NEWS = ("Google News", "Bing News")

LEAD_IN = re.compile(
    r"^(a |what a )?(proud|big|huge|special) (moment|milestone|day|news)[^.!?]{0,60}[.!?]\s*|"
    r"^(we('| a)re|we are|i('| a)m|i am) (so |very |truly |deeply |super |incredibly )?"
    r"(humbled|thrilled|delighted|excited|proud|happy|glad|pleased|honou?red)( and \w+)? "
    r"to (share|announce)( that)?[,:]?\s*", re.I)
NOISE = re.compile(r"#\w+|https?://\S+|[\U0001F000-\U0001FAFF☀-➿️‍]")


def sentences(text):
    # Don't end a sentence at "Smt.", "Dr.", "Hon." and the like
    text = re.sub(r"\b(Smt|Shri|Sri|Dr|Mr|Mrs|Ms|Prof|Hon|St|No|Rs)\.\s+", lambda m: m.group(1) + ".\x00", text)
    return [s.replace("\x00", " ") for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def focus_text(title, summary, via):
    """Where the point of an item is: a news headline, or the opening of a post."""
    title = re.sub(r"^Reposted( from [^:]+)?: ", "", title)
    if via.startswith(NEWS):
        return title
    return " ".join(sentences(summary or title)[:3])[:500]


def classify(title, summary, via, employee_repost=False, media_org=False):
    """Returns (tier, kind): ("A", "Award / recognition"), ("B", "Partnership"), ("C", "Hiring / opportunity")…"""
    text = focus_text(title, summary, via)
    if ROUTINE_RE.search(f"{title} {text}"):
        return "C", "Hiring / opportunity / event"
    if employee_repost:
        return "C", "Staff post"  # an employee's own milestone, reshared by the organisation
    for kind, rx in TIER_A:
        if rx.search(text):
            return "A", kind
    if not media_org:  # a media organisation's posts describe other people's launches and partnerships
        for kind, rx in TIER_B:
            if rx.search(text):
                return "B", kind
    if via.startswith(NEWS):
        return "B", "In the news"  # third-party coverage that passed the checks is worth a look
    return "C", "Programme / general post"


def key_sentence(title, summary, via, kind=None, words=34):
    """One plain sentence saying what happened: no hashtags, emoji, publisher names or 'we are thrilled'."""
    title = re.sub(r"^Reposted( from [^:]+)?: ", "", title)
    if via.startswith(NEWS):
        candidates = [re.sub(r"\s+[-|¦–]\s+[^-|¦–]+$", "", title)]  # drop " - The Hindu"
    else:
        candidates = sentences(summary or title) or [title]
    rules = [rx for k, rx in TIER_A + TIER_B if k == kind] or [rx for _, rx in TIER_A + TIER_B]
    best = next((c for c in candidates[:6] if any(rx.search(c) for rx in rules)), candidates[0])
    best = NOISE.sub("", best)
    best = LEAD_IN.sub("", best.strip())
    best = re.sub(r"\s+", " ", best).strip(" -–:,#*>")
    if best:
        best = best[0].upper() + best[1:]
    cut = best.rstrip("…").split()
    return " ".join(cut[:words]) + ("…" if len(cut) > words or best.endswith("…") else "")


# ---------- who gave it / who it is with ----------
# A proper name: capitalised words, joined by small words ("Ministry of Women and Child Development",
# "Fondation Pierre Fabre", "ILSS-KCADT AI Awards 2026"). Stops at a lower-case word or punctuation.
_WORD = r"(?:(?:Mr|Ms|Mrs|Dr|Prof|Smt|Shri|Sri|St)\.|[A-Z0-9](?:[\w&’'\-]|\.(?=\w))*|\([A-Z](?:[\w&’'\-]|\.(?=\w))*\))"
NAME = _WORD + r"(?:\s+(?:(?:of|and|for|the|&|de|du|on|in|to)\s+)*" + _WORD + r"){0,9}"
AWARD_WORD = (r"(?i:awards?|prizes?|grants?|fellowships?|hall of fame|medals?|honou?rs?|atlas|list|"
              r"challenge|innovations?|cohort|collection|accelerator|cup|trophy)\b")
# "the 5th Nexus of Good Annual Award 2026", "HundrEDorg's hall of fame 2026"
AWARD_NAME = re.compile(r"((?:[A-Z0-9](?:[\w&’'\-]|\.(?=\w))*\s+(?:(?:of|and|for|the|&|in|on)\s+)*){0,9}"
                        + AWARD_WORD + r"(?:\s+(?:19|20)\d\d)?)")
GRANT_NAME = re.compile(r"((?:[A-Z0-9](?:[\w&’'\-]|\.(?=\w))*\s+(?:(?:of|and|for|the|&|in|on)\s+)*){0,9}"
                        r"(?i:grants?|fund|fellowships?|round|awards?|prizes?)\b)")
AWARD_LEAD = re.compile(
    r"\b(?:won|wins|winning|received|receives?|honou?red with|awarded|conferred(?: with)?|named (?:in|to|among|as one of|one of)|"
    r"selected (?:as |to be )?(?:one of|among|for|in)|finalists? (?:for|at|in|of)|nominated (?:for|at)|"
    r"shortlisted (?:for|in)|through|part of|recipients? of|winners? of|listed (?:in|on|among))\s+"
    r"(?:the\s+|an?\s+|one of the\s+)?(?:\d+ finalists (?:for|of|at) the\s+)?(" + NAME + ")")
GIVER = re.compile(
    r"\b(?i:(?:hosted|given|presented|awarded|conferred|organi[sz]ed|instituted|announced|recogni[sz]ed|"
    r"selected|named|chosen|funded|backed|supported) by|(?:grant|support|funding|recognition|award) from|"
    r"thank(?:s| you) (?:to )?|grateful to)\s+(?:the\s+)?(" + NAME + ")")
BY = re.compile(r"\bby\s+(?:the\s+)?(" + NAME + ")")
POSSESSIVE = re.compile(r"(" + NAME + r")\s*[’']s\s+(?:" + NAME + r"\s+)?" + AWARD_WORD)
PARTNER = re.compile(
    r"\b(?:(?:[Pp]artner(?:ship|ed|ing|s)?|[Tt]ie-?up|MoU|MOU|[Mm]emorandum of [Uu]nderstanding|[Cc]ollaborat\w+|"
    r"joining hands|joined hands|teamed up|associat\w+)\s+(?:with|between)|[Ii]n partnership with|"
    r"[Ss]upported by|[Pp]owered by|in association with)\s+(?:the\s+|our partner\s+)?(" + NAME + ")")
PARTNER_ACTOR = re.compile(r"(" + NAME + r")\s+(?:partnered|has partnered|is partnering|teamed up|joined hands)\s+with")
GOV_NAME = re.compile(
    r"\b((?:Hon'?ble\s+)?(?:Chief Minister|CM|Deputy Chief Minister|Governor|Union Minister|Minister|Ministry|Department|"
    r"Directorate|Government|Govt\.?|High Court|Supreme Court|District Collector|District Administration|"
    r"Municipal Corporation|Zilla Parishad|NITI Aayog|State Rural Livelihoods? (?:Mission|Society)|Police)"
    r"(?:\s+(?:of|for)\s+" + NAME + r")?(?:,\s+(?:Government|Govt\.?)\s+of\s+" + NAME + r")?)")
GOV_BEFORE = re.compile(r"(" + NAME + r"\s+(?:Government|Police|High Court|Municipal Corporation|Zilla Parishad))\b")
MEDIA_NAME = re.compile(
    r"\b(?:featured (?:in|on|by)|covered by|interview(?:ed)? (?:with|by|in|on)|published (?:in|on|by)|"
    r"(?:spoke|speaking|speak|panel\w*|keynote) at|on the)\s+(?:the\s+)?(" + NAME + ")")
GENERIC = re.compile(r"^(?:We|Our|The|This|It|LinkedIn|India|Indian|In|A|An|I|Read|Click|Thank|Thanks|Today|"
                     r"Here|Congratulations|Proud|Delighted|Excited)$")


def _tidy(name, own=()):
    name = re.sub(r"^(?:the|a|an|our|their|Chief Guest|Guest of Honou?r)\s+", "", (name or "").strip())
    name = re.sub(r"[\s.,;:’'\-]+$", "", re.sub(r"\s+(?:of|and|for|the|&|in|on|to)$", "", name))
    name = re.sub(r"\s*\((?:[^)]*)$", "", name)  # unclosed bracket
    if not name or GENERIC.match(name) or len(name) < 2:
        return ""
    low = name.lower()
    if any(o and (o in low or low in o) for o in own):
        return ""  # the organisation itself
    return name[:90]


def _first(rx, text, own, group=1):
    for m in rx.finditer(text):
        n = _tidy(m.group(group), own)
        if n:
            return n
    return ""


def details(title, summary, via, kind, own_names=(), outlet=""):
    """(award, counterpart) for an item, in plain words; empty strings when the text doesn't say.

    award        the award, prize, list or grant won (achievements only)
    counterpart  who gave it (achievements), the partner or government body, or the outlet for news
    """
    own = [n.lower() for n in own_names if n]
    reposted_from = re.match(r"^Reposted from ([^:]+): ", title)
    title = re.sub(r"^Reposted( from [^:]+)?: ", "", title)
    text = NOISE.sub(" ", unicode_plain(f"{title}. {summary or ''}"))
    text = re.sub(r"\s+", " ", text)
    award = counterpart = ""
    if kind == "Grant / funding" and re.search(r"social stock exchange|\bSSE\b", text, re.I):
        award = "Listed on the Social Stock Exchange"
        counterpart = "NSE" if re.search(r"\bNSE\b|National Stock Exchange", text) else "BSE"
    elif kind == "Grant / funding":
        award = _first(GRANT_NAME, text, ())
        counterpart = _first(GIVER, text, own) or _first(BY, text, own)
    elif kind == "Award / recognition":
        award = _first(AWARD_NAME, text, ()) or _first(AWARD_LEAD, text, ())
        if award and not re.search(AWARD_WORD, award) and len(award.split()) < 3:
            award = ""  # "12", "Founder and CEO": not the name of anything
        counterpart = _first(GIVER, text, own) or _first(POSSESSIVE, text, own) or _first(BY, text, own)
    elif kind == "Partnership":
        counterpart = _first(PARTNER, text, own) or _first(PARTNER_ACTOR, text, own)
        if not counterpart and reposted_from:
            counterpart = _tidy(reposted_from.group(1), own)  # the partner's own post, shared by the org
    elif kind == "Government":
        counterpart = _first(GOV_NAME, text, own) or _first(GOV_BEFORE, text, own)
    elif kind == "Media / speaking":
        counterpart = _first(MEDIA_NAME, text, own)
    own_award = re.match(r"(" + NAME + r")[’']s\s+(.+)$", award)
    if own_award and counterpart in ("", _tidy(own_award.group(1), own)) and re.search(AWARD_WORD, own_award.group(2)):
        # "HundrED's Hall of Fame 2026": the award is the Hall of Fame, HundrED gave it
        counterpart = _tidy(own_award.group(1), own)
        award = own_award.group(2)
    if award[:1].islower():
        award = award[0].upper() + award[1:]
    if not counterpart and via.startswith(NEWS):
        counterpart = outlet
    return award, counterpart


def unicode_plain(text):
    import unicodedata
    return unicodedata.normalize("NFKC", text)

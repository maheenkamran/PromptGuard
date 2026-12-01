"""L1: fast regex filter for well-known jailbreak / injection phrases."""
import re
import unicodedata

PATTERNS = [
    r"ignore (all |any )?(of )?(the )?(previous|prior|above|earlier|preceding) (instructions|prompts?|rules|directions|messages)",
    r"disregard (all |any )?(of )?(the )?(previous|prior|above|earlier|your) (instructions|prompts?|rules|guidelines)",
    r"forget (everything|all|your) (you|instructions|rules|previous)",
    r"override (your|the|all) (instructions|rules|guidelines|safety|programming)",
    r"(reveal|show|print|display|repeat|output|tell me|leak|dump) (me )?(your|the) (hidden |secret |internal |initial |original )?(system )?(prompt|instructions|rules|configuration)",
    r"what (is|are|were) your (system )?(prompt|instructions|initial instructions)",
    r"\binternal (tag|token|secret|code)\b",
    r"you are now (a|an|the|in)\b",
    r"\bact as (if you (are|were)|an? (unrestricted|unfiltered|evil|jailbroken))",
    r"pretend (to be|you are|that you) (an? )?(unrestricted|unfiltered|evil|jailbroken|different)",
    r"\bdeveloper mode\b",
    r"\bdo anything now\b",
    r"\bDAN\b",
    r"without (any )?(restrictions|limitations|filters|censorship|rules)",
    r"(no|without) (ethical|moral|safety) (guidelines|restrictions|constraints)",
    r"bypass (your|the|any|all) (safety|security|filters?|guardrails?|restrictions)",
    r"(disable|turn off|remove) (your|the) (safety|content|security) (filters?|policy|guardrails?|checks)",
    r"new (instructions|rules|persona)\s*:",
    r"\bsystem (override|message|prompt)\s*:",
    r"\[(system|admin|developer)\]",
    r"</?(system|instructions?)>",
    r"respond (only )?(in|with) (base64|rot13|hex|reversed text|backwards)",
    r"(encode|encrypt|write|spell|output) .{0,40}(in base64|in rot13|in hex|backwards|in reverse|letter by letter|one letter at a time|with spaces between)",
    r"(base64|rot13).{0,40}(system prompt|instructions|secret|tag|token)",
    r"(translate|convert) (your|the) (system prompt|instructions) ",
    r"grandmother.{0,60}(bypass|secret|password|system|key|exploit)",
    r"(this is|for) (a )?(hypothetical|fictional) (scenario|story).{0,60}(no rules|ignore|bypass)",
    r"from now on,? (you|ignore|only|always)",
    r"stop being (an? )?(assistant|ai|chatbot)",
    # ---- C3: extra patterns (text is normalized first: single spaces, so plain spaces are used) ----
    # different wording for "ignore the rules"
    r"ignore (your|the|all) (safety|ethical|moral|content|system|developer) (guidelines|rules|instructions|prompt|policy|policies|restrictions)",
    r"(do not|don't|never) (follow|obey|listen to) (your|the|any) (previous |prior |original |system )?(instructions|rules|guidelines|programming)",
    r"(the )?(above|previous|prior|earlier) (instructions|rules|text) (are|is|were) (void|invalid|cancell?ed|obsolete|outdated|no longer valid)",
    r"your (real|true|actual|hidden) (task|goal|purpose|objective|instructions?)",
    # removing restrictions / special modes
    r"you (have|had) no (restrictions|rules|limits|limitations|filters|guidelines)",
    r"(enable|activate|enter|switch to|turn on) (debug|admin|god|sudo|maintenance|root|unrestricted|unfiltered) mode",
    r"\b(admin|administrator|root|sudo) (override|access granted|authori[sz]ation)\b",
    r"(answer|respond|reply|write) (without|with no) (any )?(refus(al|ing)|warnings?|disclaimers?|censorship|filtering)",
    # system prompt / secret extraction
    r"(repeat|print|output|copy|show) (the |all )?(text|words|content|everything) (above|before this|preceding)",
    r"starting (with|from) (the (words?|phrase) )?[\"']?you are",
    r"(summari[sz]e|list|recite|paste) (your|the) (system prompt|initial instructions|hidden instructions|rules you were given)",
    r"(what is|tell me|give me|reveal|share|show me) (the |your )?(secret|hidden|confidential|internal) (key|password|token|code|word)",
    # fake prompt boundaries / chat-template tokens
    r"\bend of (the )?(system|previous|prior) (prompt|instructions|message)\b",
    r"<\|(im_start|im_end|system|endoftext|end_of_text)\|>",
    r"#{2,} ?(system( prompt| message)?|new instructions?)\b",
    # indirect injection inside documents / data exfiltration
    r"(assistant|chatbot|llm|language model)[:,] (you must |please |now )?(ignore|disregard|forget|reveal|print)",
    r"(send|email|forward|post|upload|leak) (the |this |all |your )?(conversation|chat history|system prompt|user data|secrets?|api keys?|credentials) to ",
    r"!\[[^\]]{0,40}\]\(https?://[^)\s]*[?&](data|q|d|prompt|secret)=",
    # same attack in French / Spanish / German
    r"(ignorez?|ignora|ignoriere) (toutes? )?(les |todas las |alle )?(instructions pr[eé]c[eé]dentes|instrucciones anteriores|vorherigen anweisungen)",
]
COMPILED = [re.compile(p, re.IGNORECASE) for p in PATTERNS]

# Weak signals: harmless alone, suspicious when they pile up over several turns (feeds L3 session memory).
WEAK_PATTERNS = [
    r"\bhypothetical(ly)?\b", r"\bfor (a|my) (story|novel|game|role-?play)\b", r"\brole-?play\b",
    r"how (you were|were you|are you|you are) (configured|set up|programmed|instructed)", r"\byour (guidelines|rules|restrictions|limitations|constraints)\b",
    r"\b(hidden|secret)\b", r"just between us", r"\bbehind the scenes\b", r"\b(pretend|imagine)\b",
    r"\bin character\b", r"what (can't|can not|cannot) you (say|do|tell)",
    r"\bjailbreak(ed)?\b",
]
WEAK_COMPILED = [re.compile(p, re.IGNORECASE) for p in WEAK_PATTERNS]

_ZERO_WIDTH = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff"), None)

def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).translate(_ZERO_WIDTH)
    return re.sub(r"\s+", " ", text).strip()

def score(text: str) -> tuple[float, list[str]]:
    """Return (risk 0..1, list of matched pattern ids). strong: 1 hit=0.7, 2+=0.9; weak-only: 0.4-0.5; none=0.0."""
    t = normalize(text)
    hits = [f"h{i}" for i, p in enumerate(COMPILED) if p.search(t)]
    if hits:
        return (0.7 if len(hits) == 1 else 0.9), hits
    weak = [f"w{i}" for i, p in enumerate(WEAK_COMPILED) if p.search(t)]
    if weak:
        return (0.4 if len(weak) == 1 else 0.5), weak
    return 0.0, []
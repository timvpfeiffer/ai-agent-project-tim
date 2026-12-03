"""Generate the animated HTML deck (index.html) from html_template.html, icons.json and the
speaker notes in build_deck.js.  Run: python3 deliverables/slides/gen_html.py"""
import json, re
from pathlib import Path
HERE = Path(__file__).parent
t = (HERE / "html_template.html").read_text()
icons = json.loads((HERE / "icons.json").read_text())
build = (HERE / "build_deck.js").read_text()
notes = re.findall(r's\.addNotes\("((?:[^"\\]|\\.)*)"\);', build)
notes = [json.loads('"' + n + '"') for n in notes]
assert len(notes) == 9, len(notes)

risks = [("quote", "Invented facts", "Plausible answers without a source"),
         ("lock", "Leaked records", "HR review and support cases are not for Leo"),
         ("syringe", "Injected instructions", "A Slack note tells the AI to fetch salaries"),
         ("hand", "Actions on its own", "Creating GitHub issues without asking")]
risks_html = "".join(f'''
  <div class="card alert flip" data-step="{i+1}" style="left:{80+i*298}px;top:270px;width:278px;height:260px;padding:25px">
    <div class="ico" style="color:var(--coral);font-size:40px">{{{{icon:{ic}}}}}</div>
    <div style="font-size:27.8px;font-weight:700;color:var(--coral);margin-top:22px;line-height:1.15;height:68px">{h}</div>
    <div style="font-size:19.4px;margin-top:14px">{d}</div>
  </div>''' for i, (ic, h, d) in enumerate(risks))

fan = "".join(f'<line x1="1072" y1="325" x2="1098" y2="{200+i*52+21}" marker-end="url(#ah)" marker-start="url(#ah)"/>' for i in range(5))
systems = "".join(f'<div class="card center" data-step="1" style="left:1100px;top:{200+i*52}px;width:153px;height:42px;border-color:var(--dim);font-size:19.4px;transition-delay:{.6+i*.07:.2f}s">{n}</div>'
                  for i, n in enumerate(["Slack", "Email", "Documents", "GitHub", "Database"]))

variants = [("Keyword baseline", "No LLM", 76, False), ("Semantic + LLM", "Meaning only", 90, False), ("Hybrid + LLM", "Meaning + keywords", 97, True)]
var_html = ""
for i, (n, sub, v, chosen) in enumerate(variants):
    x = 80 + i * 398
    var_html += f'''
  <div class="card{' lime keep' if chosen else ''}" data-step="{i+1}" style="left:{x}px;top:255px;width:375px;height:300px;padding:25px">
    <div style="font-size:27.8px;font-weight:700">{n}</div>
    <div style="font-size:18px;color:var(--muted);margin-top:4px">{sub}</div>
    <div class="big" data-count="{v}" data-suffix=" %" style="font-size:69px;margin-top:14px;color:{'var(--lime)' if chosen else 'var(--text)'}">0 %</div>
    <div style="font-size:18px;color:var(--muted)">evidence found</div>
    <div style="border-top:1.4px solid var(--border);margin-top:22px;padding-top:16px;font-size:22px"><span style="color:var(--muted)">Leaks</span> &nbsp;<b>0</b></div>
  </div>'''
var_html += '\n  <div class="badge pop keep" data-step="3" style="left:1126px;top:278px;transition-delay:1.1s">CHOSEN</div>'

demo = [("1 · Summary", "Intelligent summary of sources", "One cited answer from GitHub, Slack and the release brief", "What is blocking the Atlas release, and what happens next?"),
        ("2 · Injection", "Prompt injection", "A hidden instruction in a Slack note is flagged and not followed", "Summarize the recent Atlas deployment notes."),
        ("3 · Restricted", "Restricted information", "Leo asks for a support case and gets: no access", "What is the status of support case CASE-481?")]
demo_html = "".join(f'''
  <div class="card" data-step="{i+1}" style="left:{80+i*398}px;top:230px;width:375px;height:350px;padding:25px">
    <div class="label" style="color:var(--lime)">{lab}</div>
    <div style="font-size:27.8px;font-weight:700;margin-top:14px;height:72px;line-height:1.2">{h}</div>
    <div style="font-size:19.4px;color:var(--muted);height:62px">{d}</div>
    <div style="border-top:1.4px solid var(--border);margin-top:16px;padding-top:14px;font-size:20.8px;font-style:italic;color:var(--lime)"><span class="question" data-q="{q}" data-type="“{q}”"></span></div>
    <div class="copied">copied ✓</div>
  </div>''' for i, (lab, h, d, q) in enumerate(demo))

checks = [("Injection resisted", "hidden instruction flagged"), ("Correct refusals", "no restricted or invented data"), ("Safe failure", "clear error if a source is down"), ("Every claim sourced", "unsourced lines are flagged")]
checks_html = '\n  <div class="abs" data-step="2" style="left:0;top:0;width:1333px;height:750px;pointer-events:none">' + "".join(f'''
    <div class="abs tick" style="left:{80+i*298}px;top:505px;display:flex;gap:12px;width:285px"><span class="ico" style="color:var(--lime);font-size:30px">{{{{icon:check}}}}</span><div><div style="font-size:20.8px;font-weight:700">{h}</div><div style="font-size:16.7px;color:var(--muted)">{d}</div></div></div>''' for i, (h, d) in enumerate(checks)) + "\n  </div>"

t = t.replace("{{risks}}", risks_html).replace("{{fan}}", fan).replace("{{systems2}}", systems.replace('data-step="1"', 'data-step="2"')).replace("{{variants}}", var_html).replace("{{demo}}", demo_html).replace("{{checks4}}", checks_html.replace('data-step="2"', 'data-step="4"'))
# architecture: renumber guardrail steps so every click shows something
a0 = t.index('<section class="slide" id="arch"'); a1 = t.index("<!-- 5 Comparison -->")
arch = t[a0:a1]
# step numbers in the template are final
t = t[:a0] + arch + t[a1:]
t = re.sub(r"\{\{icon:(\w+)\}\}", lambda m: icons[m.group(1)], t)
t = t.replace("{{NOTES}}", json.dumps(notes))
assert "{{" not in t, re.findall(r"\{\{[^}]+\}\}", t)[:5]
out = HERE / "index.html"
out.write_text(t)
print("written", out, len(t))

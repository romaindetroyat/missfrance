# Génère la page de suivi de la soirée Miss France (suivi.html) à partir de data.json et etat.json.
import json, random, itertools, html, os
D = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(D, "data.json"), encoding="utf-8"))
etat = json.load(open(os.path.join(D, "etat.json"), encoding="utf-8"))
C = {c["id"]: c for c in data["cands"]}
ids = list(C)
res, fin, demi = etat.get("resultat"), etat.get("finalistes"), etat.get("demi")

# Statut de chaque candidate
def statut(i):
    if res: return ("rang", res.index(i) + 1) if i in res else ("out", None)
    if fin: return ("fin", None) if i in fin else ("out", None)
    if demi: return ("demi", None) if i in demi else ("out", None)
    if i in (etat.get("demi_partiel") or []): return ("demi", None)
    return ("lice", None)
alive = [i for i in ids if statut(i)[0] != "out"]

# Probabilités de rang : Plackett-Luce sur les candidates encore en lice (force = chance de victoire de l'IA)
N = 40000
rnd = random.Random(12)
cnt = {i: [0] * 5 for i in ids}
if res:
    for r, i in enumerate(res): cnt[i][r] = N
else:
    pool = fin or alive
    w = [C[i]["pv"] for i in pool]
    for _ in range(N):
        keys = sorted(pool, key=lambda i: rnd.random() ** (1 / C[i]["pv"]), reverse=True)
        for r, i in enumerate(keys[:5]): cnt[i][r] += 1
P = {i: [x / N for x in cnt[i]] for i in ids}
p5 = {i: sum(P[i]) for i in ids}

def ev(picks):  # points attendus d'un Top 5 (barème du site)
    s = 0
    for r, i in enumerate(picks):
        base = 10 * C[i]["cote"]
        s += base * p5[i] + base * P[i][r] * (2 if r == 0 else 1)
    return s

# Meilleur ajustement possible pour Romain (20 % du score) : on maximise les points attendus
cands = sorted(alive, key=lambda i: -10 * C[i]["cote"] * p5[i])[:11]
best, bev = None, -1
for perm in itertools.permutations(cands, 5):
    v = ev(perm)
    if v > bev: best, bev = perm, v

me = next(p for p in data["preds"] if p.get("me"))
rows = []
for p in data["preds"]:
    alive_n = sum(1 for i in p["picks"] if statut(i)[0] != "out")
    rows.append((p, alive_n, ev(p["picks"])))
rows.sort(key=lambda x: (-x[2], x[0]["n"]))
popular = {}
for p in data["preds"]:
    for r, i in enumerate(p["picks"]):
        popular.setdefault(i, [0, 0]); popular[i][0] += 1; popular[i][1] += r == 0

E = html.escape
pct = lambda x: "—" if x < 0.0005 else ("< 1 %" if x < 0.01 else f"{round(x * 100)} %")
def chip(i):
    k, r = statut(i)
    lab = {"lice": "En lice", "demi": "Demi-finaliste", "fin": "Finaliste", "out": "Éliminée"}.get(k) or ("Miss France" if r == 1 else f"{r - 1}e dauphine" if r > 2 else "1re dauphine")
    return f'<span class="st {k}">{lab}</span>'

my_alive = sum(1 for i in me["picks"] if statut(i)[0] != "out")
my_rank = [r[0]["n"] for r in rows].index(me["n"]) + 1
same = list(best) == me["picks"]

def pick_line(i, r):
    k = statut(i)[0]
    return (f'<li class="{"dead" if k == "out" else ""}"><b>{r}</b><span class="nm">{E(C[i]["nom"])}<small>{E(C[i]["region"])} · cote {C[i]["cote"]:g}</small></span>'
            f'{chip(i)}<span class="pr">{pct(P[i][r - 1])} à ce rang<br>{pct(p5[i])} dans le Top 5</span></li>')

top_alive = sorted(alive, key=lambda i: -p5[i])
grid = "".join(
    f'<div class="c {statut(i)[0]}"><span class="rg">{E(C[i]["region"])}</span><span class="n">{E(C[i]["nom"])}</span>'
    f'<span class="bar"><i style="width:{min(100, p5[i] * 100):.0f}%"></i></span><span class="v">{pct(p5[i])} Top 5 · {pct(P[i][0])} Miss</span>'
    f'<span class="pop">{popular.get(i, [0, 0])[0]} joueur{"s" if popular.get(i, [0, 0])[0] > 1 else ""}{" · " + str(popular[i][1]) + " en n° 1" if popular.get(i, [0, 0])[1] else ""}</span></div>'
    for i in top_alive + [i for i in ids if i not in alive])
table = "".join(
    f'<tr class="{"me" if p.get("me") else ""}"><td>{n}</td><td>{E(p["n"])}</td><td class="num">{a}/5</td><td class="num">{round(e)}</td>'
    f'<td class="picks">{" ".join(("<s>" if statut(i)[0] == "out" else "<span>") + E(C[i]["region"]) + ("</s>" if statut(i)[0] == "out" else "</span>") for i in p["picks"])}</td></tr>'
    for n, (p, a, e) in enumerate(rows, 1))
key_out = [i for i in sorted(popular, key=lambda i: -popular[i][0]) if statut(i)[0] == "out"][:4]

page = f"""<title>Soirée Miss France</title>
<meta name="claude:search" content="Suivi en direct de l'élection Miss France 2027 pour un jeu de pronostics entre amis : candidates encore en lice, chances recalculées à chaque tour, état des Top 5 des joueurs et suggestion d'ajustement. Tableau de bord de soirée aux couleurs or et rose.">
<meta name="claude:viewport-fit-sides" content="cover">
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>
/* VOICE occasion, soirée télé entre amis
   IDEA le tableau d'affichage d'une soirée d'élection
   PICTURE le Top 5 de Romain, rang par rang, avec son état et ses chances
   COLOUR fond crème ou nuit, or #a87a1e, rose #e2577f, vert d'état
   TYPE Fredoka + Nunito
   LAYOUT en-tête d'étape, puis Top 5 et suggestion côte à côte, puis grille des 31, puis classement des joueurs */
:root{{color-scheme:light dark;--bg:light-dark(#fbf7f1,#17120f);--card:light-dark(#fff,#221b16);--ink:light-dark(#1b1a18,#f3ece2);--mut:light-dark(#6f6a62,#b3a99c);--line:light-dark(#efe6d6,#3a3029);--gold:light-dark(#a87a1e,#e0b24f);--rose:light-dark(#d6406c,#f07aa0);--ok:light-dark(#2f7d4b,#6fcf8f);--out:light-dark(#b3aca2,#6d655c)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Nunito,system-ui,sans-serif;overflow-x:clip}}
.band{{padding-block:22px;padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px));max-width:1240px;margin:0 auto}}
h1,h2{{font-family:Fredoka,Nunito,sans-serif;font-weight:600;line-height:1.1;margin:0}}
h1{{font-size:clamp(30px,5vw,44px)}}h2{{font-size:22px;margin-bottom:12px}}
.top{{display:flex;flex-wrap:wrap;gap:12px 24px;align-items:end;justify-content:space-between}}
.etape{{color:var(--rose);font:600 20px Fredoka,sans-serif}}.maj{{color:var(--mut);font-size:14px}}
.detail{{margin:6px 0 0;max-width:70ch}}
.duo{{display:grid;gap:18px;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr)}}
@media(max-width:820px){{.duo{{grid-template-columns:minmax(0,1fr)}}}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:18px}}
.score{{display:flex;gap:18px;flex-wrap:wrap;margin-bottom:12px}}.score div{{font-size:14px;color:var(--mut)}}.score b{{display:block;font:700 28px Fredoka,sans-serif;color:var(--ink)}}
ol{{list-style:none;margin:0;padding:0;display:grid;gap:8px}}
li{{display:grid;grid-template-columns:32px minmax(0,1fr) auto auto;gap:10px;align-items:center;padding:10px 12px;border:1px solid var(--line);border-radius:14px}}
li>b{{width:30px;height:30px;border-radius:50%;background:color-mix(in srgb,var(--gold) 18%,transparent);color:var(--gold);display:grid;place-items:center;font:700 15px Fredoka,sans-serif}}
.nm{{font:600 17px Fredoka,sans-serif}}.nm small{{display:block;font:13px Nunito,sans-serif;color:var(--mut)}}
.pr{{font-size:13px;color:var(--mut);text-align:right;white-space:nowrap}}
li.dead{{opacity:.55}}li.dead .nm{{text-decoration:line-through}}
@media(max-width:520px){{li{{grid-template-columns:32px minmax(0,1fr) auto}}.pr{{grid-column:2/-1;text-align:left}}}}
.st{{font:700 12px Nunito,sans-serif;padding:3px 9px;border-radius:999px;white-space:nowrap;background:color-mix(in srgb,var(--ok) 16%,transparent);color:var(--ok)}}
.st.out{{background:color-mix(in srgb,var(--out) 22%,transparent);color:var(--mut)}}.st.rang{{background:var(--gold);color:#fff}}
.sugg ol li{{grid-template-columns:32px minmax(0,1fr) auto}}
.note{{font-size:14px;color:var(--mut);margin:10px 0 0}}
.go{{display:inline-block;margin-top:12px;padding:10px 18px;border-radius:999px;background:linear-gradient(90deg,#b8923a,#d4a64a 50%,#e07a5f);color:#fff;font-weight:700;text-decoration:none}}
.grid{{display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(200px,1fr))}}
.c{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:10px 12px;display:grid;gap:2px}}
.c .rg{{font:800 11px Nunito,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:var(--mut)}}.c .n{{font:600 16px Fredoka,sans-serif}}
.c .bar{{height:6px;border-radius:9px;background:var(--line);margin:4px 0 2px;overflow:hidden}}.c .bar i{{display:block;height:100%;background:var(--rose);border-radius:9px}}
.c .v,.c .pop{{font-size:13px;color:var(--mut)}}.c.out{{opacity:.45}}.c.out .n{{text-decoration:line-through}}
.scroll{{overflow-x:auto}}table{{width:100%;border-collapse:collapse;font-size:15px}}
th,td{{text-align:left;padding:8px 6px;border-bottom:1px solid var(--line);vertical-align:top}}th{{font-size:13px;color:var(--mut);font-weight:700}}
.num{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}tr.me td{{background:color-mix(in srgb,var(--gold) 12%,transparent);font-weight:700}}
.picks{{font-size:13px;color:var(--mut)}}.picks span,.picks s{{margin-right:6px;white-space:nowrap}}.picks s{{opacity:.6}}
@media(max-width:600px){{table{{font-size:13px}}.picks{{display:none}}}}
</style>
<div class="band top"><div><h1>Soirée Miss France</h1><div class="etape">{E(etat["etape"])}</div><p class="detail">{E(etat["detail"])}</p></div>
<div class="maj">Mis à jour à {E(etat["maj"])} · prochaine mise à jour dans 10 min environ</div></div>
<div class="band duo">
 <section class="card"><h2>Ton Top 5</h2>
  <div class="score"><div><b>{my_alive}/5</b>encore en lice</div><div><b>{round(ev(me["picks"]))}</b>points attendus</div><div><b>{my_rank}<sup>{"er" if my_rank == 1 else "e"}</sup></b>sur {len(rows)} joueurs</div></div>
  <ol>{"".join(pick_line(i, r) for r, i in enumerate(me["picks"], 1))}</ol>
  <p class="note">{"Ton Top 5 est encore entièrement possible." if my_alive == 5 else f"Il te reste {my_alive} Miss sur 5 : le score parfait n'est plus possible, mais chaque Miss en lice rapporte encore."}</p>
 </section>
 <section class="card sugg"><h2>Ajustement conseillé</h2>
  <p class="note" style="margin:0 0 10px">{"Ajustements possibles jusqu'à " + E(etat["ajust_ferme"]) + " : ils comptent pour 20 % du score." if not etat.get("ajust_clos") else "Les ajustements sont fermés."} {"Ton Top 5 actuel est déjà le meilleur choix selon le modèle." if same else "Ordre qui maximise tes points attendus avec les Miss encore en lice :"}</p>
  <ol>{"".join(f'<li><b>{r}</b><span class="nm">{E(C[i]["nom"])}<small>{E(C[i]["region"])} · cote {C[i]["cote"]:g}</small></span><span class="pr">{pct(P[i][r - 1])} à ce rang</span></li>' for r, i in enumerate(best, 1))}</ol>
  <p class="note">Points attendus pour cette part : {round(bev)} contre {round(ev(me["picks"]))} avec ton Top 5 actuel. Le modèle favorise les cotes élevées quand leurs chances restent correctes.</p>
  <a class="go" href="https://missfrance-pi.vercel.app/prono">Ajuster sur le site</a>
 </section>
</div>
<div class="band"><h2>Les candidates</h2>{('<p class="note" style="margin:-6px 0 12px">Miss clés tombées : ' + ", ".join(E(C[i]["nom"]) + f" ({popular[i][0]} joueurs)" for i in key_out) + "</p>") if key_out else ""}<div class="grid">{grid}</div>
<p class="note">Chances recalculées par l'IA du site parmi les Miss encore en lice. Barre : chance d'être dans le Top 5.</p></div>
<div class="band"><h2>Les joueurs</h2><div class="scroll"><table><thead><tr><th>#</th><th>Joueur</th><th class="num">En lice</th><th class="num">Points attendus</th><th class="picks">Top 5</th></tr></thead><tbody>{table}</tbody></table></div>
<p class="note">Points attendus : moyenne des points de chaque Top 5 principal selon les chances actuelles (10 × cote si dans le Top 5, ×2 à la bonne place, ×3 pour Miss France en n° 1).</p></div>
"""
open(os.path.join(D, "suivi.html"), "w", encoding="utf-8").write(page)
print("ok", len(page), "best", best, round(bev), "me", round(ev(me["picks"])), "rang", my_rank)

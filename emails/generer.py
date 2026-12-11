# Génère les e-mails de rappel aux joueurs, au design du site (or et rose, Fredoka / Nunito / Pacifico).
# Format compatible messageries : tableaux, styles en ligne, 600 px, images en JPEG.
# Usage : python3 emails/generer.py  → écrit emails/*.html
import html
import os
from urllib.parse import quote

SITE = "https://missfrance-pi.vercel.app"
ICON = f"{SITE}/icons/icon-192.png"
GOLD, ROSE, INK, MUTED, BG, LINE = "#a87a1e", "#e2577f", "#1b1a18", "#6f6a62", "#fbf7f1", "#efe6d6"
TITLE = "Fredoka, 'Trebuchet MS', Arial, sans-serif"
BODY = "Nunito, 'Segoe UI', Helvetica, Arial, sans-serif"
SCRIPT = "Pacifico, 'Brush Script MT', 'Segoe Script', cursive"

# Coups de cœur des joueurs (photos les plus aimées sur le site)
FAVS = [
    ("Juliette Gauthier", "Roussillon", "https://gxopzeiigbqhdopztsgv.supabase.co/storage/v1/object/public/photos/t/roussillon/drive-eb9cae66c0996480c0977f6c.webp"),
    ("Emma Ninot", "Franche-Comté", "https://gxopzeiigbqhdopztsgv.supabase.co/storage/v1/object/public/photos/t/franche-comte/drive-3dcbfcb730997222afba6893.webp"),
    ("Leia Diard", "Tahiti", "https://gxopzeiigbqhdopztsgv.supabase.co/storage/v1/object/public/photos/t/tahiti/drive-61b0f96aa6cf85fc16507ddb.webp"),
]
jpg = lambda u, w, h: f"https://wsrv.nl/?url={quote(u, safe='')}&w={w}&h={h}&fit=cover&a=attention&output=jpg&q=82"


def button(label, href, primary=True):
    if primary:
        style = (f"background:{GOLD};background-image:linear-gradient(90deg,#b8923a,#d4a64a 50%,#e07a5f);color:#ffffff;"
                 "box-shadow:0 6px 18px rgba(184,146,58,.35);")
    else:
        style = f"background:#ffffff;color:{INK};border:1px solid {LINE};"
    return (f'<a href="{href}" style="{style}display:inline-block;padding:14px 26px;border-radius:999px;'
            f'font:700 16px/1.2 {BODY};text-decoration:none;">{label}</a>')


def step(n, text):
    return (f'<tr><td width="40" valign="top" style="padding:6px 0;">'
            f'<div style="width:30px;height:30px;border-radius:50%;background:#fff3dc;color:{GOLD};text-align:center;'
            f'font:700 15px/30px {TITLE};">{n}</div></td>'
            f'<td style="padding:6px 0;font:16px/1.5 {BODY};color:{INK};">{text}</td></tr>')


def favs_block():
    cells = "".join(
        f'<td width="33%" valign="top" style="padding:0 5px;text-align:center;">'
        f'<a href="{SITE}" style="text-decoration:none;color:{INK};">'
        f'<img src="{jpg(url, 360, 450)}" width="170" alt="{html.escape(nom)}, Miss {html.escape(reg)}" '
        f'style="display:block;width:100%;max-width:170px;height:auto;border-radius:16px;margin:0 auto 8px;border:0;">'
        f'<div style="font:800 11px/1.3 {BODY};letter-spacing:.08em;text-transform:uppercase;color:{MUTED};">{html.escape(reg)}</div>'
        f'<div style="font:600 15px/1.3 {TITLE};color:{INK};">{html.escape(nom)}</div></a></td>'
        for nom, reg, url in FAVS)
    return (f'<tr><td style="padding:8px 28px 4px;">'
            f'<div style="font:700 13px/1.4 {TITLE};letter-spacing:.2em;text-transform:uppercase;color:{ROSE};text-align:center;margin-bottom:12px;">♥ Les coups de cœur des joueurs</div>'
            f'<table role="presentation" width="100%" cellspacing="0" cellpadding="0"><tr>{cells}</tr></table>'
            f'<p style="font:14px/1.5 {BODY};color:{MUTED};text-align:center;margin:12px 0 0;">Les photos les plus aimées sur le site. Et toi, qui vois-tu couronnée ?</p>'
            f'</td></tr>')


def email(preheader, eyebrow, hero, lead, badge, sections, cta_label, cta_href, cta2_label, cta2_href, ps):
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light">
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@600;700&family=Nunito:wght@400;700;800&family=Pacifico&display=swap" rel="stylesheet">
<title>{html.escape(hero)}</title></head>
<body style="margin:0;padding:0;background:{BG};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">{html.escape(preheader)}</div>
<table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background:{BG};background-image:radial-gradient(600px 300px at 0% 0%,rgba(232,198,106,.30),transparent 60%),radial-gradient(500px 300px at 100% 0%,rgba(226,87,127,.16),transparent 60%);">
<tr><td align="center" style="padding:28px 12px;">
<table role="presentation" width="600" cellspacing="0" cellpadding="0" style="width:100%;max-width:600px;">

<tr><td align="center" style="padding:0 0 18px;">
  <a href="{SITE}" style="text-decoration:none;"><img src="{ICON}" width="44" height="44" alt="" style="display:inline-block;vertical-align:middle;border-radius:12px;border:0;">
  <span style="display:inline-block;vertical-align:middle;margin-left:10px;font:22px/1 {SCRIPT};color:{GOLD};">Miss France</span>
  <span style="display:inline-block;vertical-align:middle;margin-left:6px;font:700 11px/1 {BODY};letter-spacing:.22em;text-transform:uppercase;color:{MUTED};">Pronos 2027</span></a>
</td></tr>

<tr><td style="background:#ffffff;border:1px solid {LINE};border-radius:24px;box-shadow:0 10px 30px rgba(120,80,30,.12);overflow:hidden;">
<table role="presentation" width="100%" cellspacing="0" cellpadding="0">
<tr><td style="height:6px;background:{GOLD};background-image:linear-gradient(90deg,#b8923a,#d4a64a 50%,{ROSE});font-size:0;line-height:0;">&nbsp;</td></tr>
<tr><td align="center" style="padding:30px 28px 6px;">
  <div style="font:700 12px/1.4 {TITLE};letter-spacing:.28em;text-transform:uppercase;color:{GOLD};">{eyebrow}</div>
  <div style="font:44px/1.2 {SCRIPT};color:{ROSE};margin:10px 0 6px;">{hero}</div>
  <div style="display:inline-block;margin:6px 0 4px;padding:8px 16px;border-radius:999px;background:#fff3dc;color:{GOLD};font:700 15px/1.2 {TITLE};">{badge}</div>
  <p style="font:17px/1.6 {BODY};color:{INK};margin:16px 0 0;">{lead}</p>
</td></tr>
{sections}
<tr><td align="center" style="padding:22px 28px 8px;">{button(cta_label, cta_href)}</td></tr>
<tr><td align="center" style="padding:6px 28px 30px;">{button(cta2_label, cta2_href, primary=False)}</td></tr>
</table></td></tr>

<tr><td align="center" style="padding:20px 24px 0;font:14px/1.6 {BODY};color:{MUTED};">
  {ps}<br><br>
  <span style="font:20px/1 {SCRIPT};color:{GOLD};">Romain</span><br>
  <span style="font-size:12px;">Tu reçois ce message parce que tu joues aux pronos Miss France 2027 entre amis.<br>
  <a href="{SITE}" style="color:{MUTED};">missfrance-pi.vercel.app</a></span>
</td></tr>
</table></td></tr></table>
</body></html>"""


def invite_steps(title, label="Inviter mes amis"):
    return (f'<tr><td style="padding:22px 28px 6px;">'
            f'<div style="background:#fffaf1;border:1px solid {LINE};border-radius:18px;padding:18px 20px;">'
            f'<div style="font:600 18px/1.3 {TITLE};color:{INK};margin-bottom:8px;">{title}</div>'
            f'<table role="presentation" width="100%" cellspacing="0" cellpadding="0">'
            + step(1, f"Touche le bouton <b>{label}</b> ci-dessous : la fenêtre d'invitation s'ouvre directement.")
            + step(2, "Choisis <b>Partager…</b> ou <b>Envoyer sur WhatsApp</b> : ton message avec ton lien perso est déjà rédigé.")
            + step(3, "Envoie-le à un ami, ou dans un groupe : chacun s'inscrit en <b>2 minutes</b> (prénom, e-mail, code à 6 chiffres).")
            + '</table></div></td></tr>')


def info_card(icon, title, text):
    return (f'<tr><td style="padding:10px 28px 0;">'
            f'<table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="border:1px solid {LINE};border-radius:16px;">'
            f'<tr><td width="52" valign="top" style="padding:14px 0 14px 16px;font-size:26px;line-height:1;">{icon}</td>'
            f'<td style="padding:14px 16px 14px 8px;"><div style="font:600 16px/1.3 {TITLE};color:{INK};">{title}</div>'
            f'<div style="font:15px/1.5 {BODY};color:{MUTED};margin-top:3px;">{text}</div></td></tr></table></td></tr>')


matin = email(
    preheader="Ce soir 21 h 10 sur TF1 : tes amis ont jusque-là pour faire leur Top 5.",
    eyebrow="Samedi 12 décembre",
    hero="C'est ce soir !",
    badge="📺 21 h 10 · TF1",
    lead="Dans quelques heures, une nouvelle Miss France sera couronnée. Le jeu est bien plus drôle à plusieurs : "
         "<b>tes amis ont jusqu'à 21 h 10 pour s'inscrire et faire leur Top 5.</b> C'est maintenant ou jamais pour les embarquer !",
    sections=invite_steps("Invite tes amis en 30 secondes")
    + favs_block()
    + info_card("⏰", "Vérifie ton Top 5 avant 21 h 10", "Il se verrouille au début de l'émission.")
    + info_card("🎯", "Un joker pendant l'émission", "Tu pourras encore ajuster ton classement jusqu'à 22 h 30 : ces ajustements comptent pour 20 % du score."),
    cta_label="👥 Inviter mes amis", cta_href=f"{SITE}/?inviter=1",
    cta2_label="Voir mon Top 5", cta2_href=f"{SITE}/prono",
    ps="Bonne journée, et rendez-vous ce soir devant TF1 ! 👑",
)

soir = email(
    preheader="Les Top 5 se verrouillent à 21 h 10 : dernier moment pour vérifier le tien et inviter un ami.",
    eyebrow="Samedi 12 décembre · 20 h",
    hero="Plus que 1 h 10 !",
    badge="🔒 Verrouillage à 21 h 10",
    lead="Le grand moment approche. <b>Vérifie ton Top 5 une dernière fois</b> : à 21 h 10, il sera verrouillé et "
         "dévoilé à tout le monde. Un ami hésite encore ? Il a juste le temps de s'inscrire.",
    sections=info_card("🔒", "21 h 10 : tous les Top 5 dévoilés", "Dès le début de l'émission, découvre les pronostics de chacun sur la page Joueurs.")
    + info_card("🎯", "Jusqu'à 22 h 30 : ton joker", "Pendant l'émission, ajuste ton classement selon ce que tu vois : ces ajustements comptent pour 20 % du score.")
    + info_card("🏆", "Le classement en direct", "Dès les résultats, les points s'affichent : les outsiders bien placées rapportent gros !")
    + invite_steps("Dernier appel pour un ami", "Inviter un ami"),
    cta_label="✅ Vérifier mon Top 5", cta_href=f"{SITE}/prono",
    cta2_label="👥 Inviter un ami", cta2_href=f"{SITE}/?inviter=1",
    ps="Excellente soirée, et que la meilleure gagne ! 👑",
)

def typo(h):
    # Typographie française : espaces insécables avant ? ! : et dans les heures (21 h 10), pour éviter les coupures
    import re
    h = re.sub(r"(\d+) h (\d+)", "\\1&nbsp;h&nbsp;\\2", h)
    h = re.sub(r"(\d+) h\b", "\\1&nbsp;h", h)
    return re.sub(r" ([?!:])(?=[\s<])", "&nbsp;\\1", h)


matin, soir = typo(matin), typo(soir)
here = os.path.dirname(os.path.abspath(__file__))
for name, content in [("2026-12-12-matin.html", matin), ("2026-12-12-20h.html", soir)]:
    with open(os.path.join(here, name), "w", encoding="utf-8") as f:
        f.write(content)
    print(name, len(content))

# Versions texte (affichées par les messageries qui n'affichent pas le HTML)
TXT = {
    "2026-12-12-matin.txt": f"""👑 C'est ce soir ! Samedi 12 décembre, 21 h 10 sur TF1.

Dans quelques heures, une nouvelle Miss France sera couronnée. Le jeu est bien plus drôle à plusieurs : tes amis ont jusqu'à 21 h 10 pour s'inscrire et faire leur Top 5. C'est maintenant ou jamais pour les embarquer !

Invite tes amis en 30 secondes :
1. Ouvre {SITE}/?inviter=1 : la fenêtre d'invitation s'ouvre directement.
2. Choisis « Partager… » ou « Envoyer sur WhatsApp » : ton message avec ton lien perso est déjà rédigé.
3. Envoie-le à un ami ou dans un groupe : chacun s'inscrit en 2 minutes.

⏰ Vérifie ton Top 5 avant 21 h 10 : {SITE}/prono
🎯 Un joker pendant l'émission : tu pourras ajuster ton classement jusqu'à 22 h 30 (20 % du score).

Bonne journée, et rendez-vous ce soir devant TF1 ! 👑
Romain
""",
    "2026-12-12-20h.txt": f"""⏰ Plus que 1 h 10 ! Verrouillage des Top 5 à 21 h 10.

Vérifie ton Top 5 une dernière fois : {SITE}/prono
À 21 h 10, il sera verrouillé et dévoilé à tout le monde. Un ami hésite encore ? Il a juste le temps de s'inscrire : {SITE}/?inviter=1

🔒 21 h 10 : tous les Top 5 dévoilés sur la page Joueurs.
🎯 Jusqu'à 22 h 30 : ajuste ton classement pendant l'émission (20 % du score).
🏆 Dès les résultats, les points s'affichent : les outsiders bien placées rapportent gros !

Excellente soirée, et que la meilleure gagne ! 👑
Romain
""",
}
for name, content in TXT.items():
    with open(os.path.join(here, name), "w", encoding="utf-8") as f:
        f.write(content)
    print(name, len(content))

#!/usr/bin/env python3
"""Intègre les corrections de l'auteur (Word du 3 décembre 2026) et pose les
repères de mise en page pour Joseph.

Usage : python3 outils/corrections_auteur.py entree.docx sortie.docx
L'entrée est le .doc de l'auteur converti en .docx par LibreOffice.
"""
import sys, re
import docx
from docx.enum.text import WD_COLOR_INDEX
from docx.shared import RGBColor

N, F = '\xa0', ' '   # espace insécable, espace fine insécable

# (indice du paragraphe, ancien, nouveau) — l'ancien doit figurer tel quel.
CORRECTIONS = [
    (40, 'Je remercie également tous les prophètes depuis les différents pays d’Afrique (LE père JOEL TATU, le père SENA, le père ZAHUI, LE Père EKANE et le père EZECKIEL) pour tout ce que j’ai reçu d’eux sur le chemin de la foi.',
         'Je remercie également les prophètes de différents pays d’Afrique, le père Joel TATU, le père SENA, le père ZAHUI, le père EKANE et le père EZECKIEL, pour tout ce que j’ai reçu d’eux sur le chemin de la foi.'),
    (41, 'Je remercie particulièrement mon père spirituel l’Evangéliste NOUMONVI DODJI PAUL du Togo pour la semence de l’amour de la parole de Dieu qui m’a transmis de par ces enseignement et l’onction que j’ai reçu au travers de son ministère' + N + '; sois béni papa ',
         'Je remercie particulièrement mon père spirituel, l’évangéliste NOUMONVI DODJI PAUL, au Togo, pour la semence de l’amour de la Parole de Dieu qu’il m’a transmise par ses enseignements, et pour l’onction que j’ai reçue au travers de son ministère. Sois béni, papa.'),
    # Moïse et Aaron : récit fidèle à Exode 7, versets 9 et 10 ; citation exacte du verset 12
    (58, 'Moïse se tenait devant Pharaon', 'Moïse et Aaron se tenaient devant Pharaon'),
    (58, 'Alors Moise  jeta son bâton', 'Alors, sur l’ordre de Moïse, Aaron jeta son bâton'),
    (61, 'Et la verge de Moise engloutit', 'Et la verge d’Aaron engloutit'),
    (72, 'l’invisible comme le dit la bible dans «Hébreux 11 vs 3 »  , que', 'l’invisible, comme le dit la Bible (Hébreux 11, verset' + N + '3), que'),
    (81, 'Jésus le christ', 'Jésus-Christ'),
    (81, 'bâton de Moise', 'bâton de Moïse'),
    (81, 'relation personnelle sincère', 'relation personnelle et sincère'),
    (99, 'commencer toute la même', 'commencer toutes la même'),
    (102, 'Jésus le christ', 'Jésus-Christ'),
    (131, 'L’autre connaissait aussi le monde visible que l’invisible.', 'L’autre connaissait le monde visible aussi bien que le monde invisible.'),
    (169, 'Moïse se présent devant Pharaon. Moise  jette son bâton', 'Moïse et Aaron se présentent devant Pharaon. Sur l’ordre de Moïse, Aaron jette son bâton'),
    (170, 'Et la verge de Moise engloutit', 'Et la verge d’Aaron engloutit'),
    (172, 'La première ayant le Christ', 'La première a le Christ'),
    (174, 'dans le monde , des', 'dans le monde des'),
    (176, 'manière de Moise', 'manière de Moïse'),
    (222, 'manifesté, la puissance et domination du Dieu d’Elisée. Voilà pourquoi dans certaines églises prophétiques on parle d’apporter la terre de votre maison, boutique ou de votre lieu de travail.',
          'manifesté, une terre qui portait la puissance et la domination du Dieu d’Élisée. Voilà pourquoi, dans certaines églises prophétiques, on demande d’apporter la terre de sa maison, de sa boutique ou de son lieu de travail.'),
    (236, 'portail voire même devant les portes', 'portail, et même devant les portes'),
    (243, 'récitez le Psaume 91 puis  priez', 'récitez le Psaume' + N + '91, puis priez'),
    (243, 'n’entrera ici aucune puissance du monde des ténèbres ne règne en ce lieu au nom suprême de Jésus le christ.',
          'n’entrera ici, et qu’aucune puissance du monde des ténèbres ne régnera en ce lieu, au nom suprême de Jésus-Christ.'),
    (244, 'abstenez-vous mais au pire des cas faites à l’entrée de votre chambre.', 'abstenez-vous' + N + '; tout au plus, faites-le à l’entrée de votre chambre.'),
    (291, 'Guerra', 'Guérar'),
    (292, 'Guerra', 'Guérar'),
    (313, 'Ceci ne veut pas dire que le chrétien a peur des esprits territoriaux mais c’est un principe spirituel que même l’apôtre Paul et pierre ont notifié dans «' + N + 'Rom 13 vs 1-2' + N + ', 1Pi 2vs 13-14 , Hébreux 13 vs 17 et Tite 3 vs 1' + N + '»',
          'Cela ne veut pas dire que le chrétien a peur des esprits territoriaux. C’est un principe spirituel que l’Écriture enseigne, notamment par les apôtres Paul et Pierre (Romains 13, versets' + N + '1 et 2' + N + '; 1' + N + 'Pierre 2, versets' + N + '13 et 14' + N + '; Hébreux 13, verset' + N + '17' + N + '; Tite 3, verset' + N + '1).'),
    (505, 'vers l’Est', 'vers l’est'),
    (506, 'Terre, terre,  terre', 'Terre, terre, terre'),
    (506, 'Terre, terre ,terre', 'Terre, terre, terre'),
    (527, 'pieds nu.', 'pieds nus.'),
    (780, 'Puis allez-vous reposer', 'Puis allez vous reposer'),
    (832, '. Ce n’est pas la force', 'Ce n’est pas la force'),
    (832, 'C’est la couverture', 'C’est la couverture.'),
    (1155, 'gardez-la sous votre té d’oreillée puis dormez dessus.', 'gardez-la sous votre taie d’oreiller, puis dormez dessus.'),
    (1156, 'face à l’Est', 'face à l’est'),
    (1184, 'Ici la terre symbolise', 'Ici, la terre symbolise'),
    (1185, 'dégagée et terre est fertile', 'dégagée et où la terre est fertile'),
    (1252, 'Moise n’avait', 'Moïse n’avait'),
]

# Codes de mise en page : (code, consigne)
LEGENDE = [
    ('ST', 'sous-titre en couleur (couleur principale du livre)'),
    ('ST-ROUGE', 'sous-titre mis en avant : en rouge'),
    ('AMORCE', 'phrase d’ouverture : seule sur sa ligne, en gras et en couleur'),
    ('PRIÈRE', 'parole à prononcer : dans un encadré, texte en couleur'),
    ('CLÉ', 'phrase clé : en bleu, mise en valeur'),
    ('SURLIGNER', 'passage à faire ressortir : fond de couleur léger'),
    ('LETTRINE', 'première lettre du chapitre en grand (lettrine), comme dans votre version'),
    ('VÉRIFIÉ', 'passage biblique corrigé : ne pas modifier, voir l’explication de Claude'),
]
ROUGES = {'EE0000', 'C00000', 'FF0000'}


def remplacer(p, ancien, nouveau):
    texte = ''.join(r.text for r in p.runs)
    norm = lambda t: t.replace('\xa0', ' ').replace('\u202f', ' ')
    i = norm(texte).find(norm(ancien))
    if i < 0:
        raise SystemExit(f'introuvable : {ancien[:60]!r} dans {texte[:80]!r}')
    j = i + len(ancien)
    pos = 0
    premier = True
    for r in p.runs:
        d, f = pos, pos + len(r.text)
        pos = f
        if f <= i or d >= j:
            continue
        a, b = max(i, d) - d, min(j, f) - d
        if premier:
            r.text = r.text[:a] + nouveau + r.text[b:]
            premier = False
        else:
            r.text = r.text[:a] + r.text[b:]


def couleurs(p):
    cols, hls = set(), set()
    for r in p.runs:
        if not r.text.strip():
            continue
        if r.font.highlight_color:
            hls.add(str(r.font.highlight_color))
        c = r.font.color
        if c is not None and c.type is not None and c.rgb is not None and str(c.rgb) not in ('000000', '002060'):
            cols.add(str(c.rgb))
    return cols, hls


def code_pour(p):
    st = p.style.name
    cols, hls = couleurs(p)
    if not cols and not hls:
        return None
    rouge = bool(cols & ROUGES) or any('RED' in h and 'DARK' not in h for h in hls)
    if st.startswith('Heading'):
        return 'ST-ROUGE' if rouge else 'ST'
    if st == 'Parole':
        return 'PRIÈRE'
    if st in ('Phrase cle', 'Reference'):
        return 'CLÉ'
    texte = p.text.strip()
    tout = all((not r.text.strip()) or r.font.highlight_color or (r.font.color.type is not None) for r in p.runs)
    if tout and len(texte) < 140:
        return 'AMORCE'
    return 'SURLIGNER'


def marque(p, code):
    run = p.runs[0] if p.runs else p.add_run('')
    nouveau = p.runs[0]._r.addprevious if p.runs else None
    r = p.add_run(f'⟦{code}⟧ ')
    r.bold = True
    r.font.highlight_color = WD_COLOR_INDEX.PINK
    r.font.color.rgb = RGBColor(0, 0, 0)
    # placer le repère en tête du paragraphe
    p._p.remove(r._r)
    premier = p._p.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}r')
    if premier is not None:
        premier.addprevious(r._r)
    else:
        p._p.append(r._r)


def main(entree, sortie, lettrines, amorces=()):
    d = docx.Document(entree)
    ps = d.paragraphs
    for i, ancien, nouveau in CORRECTIONS:
        remplacer(ps[i], ancien, nouveau)
    compte = {}
    for i, p in enumerate(ps):
        code = code_pour(p)
        if i in amorces and code in (None, 'SURLIGNER', 'AMORCE'):
            code = 'AMORCE'
        if i in (58, 61, 169, 170):
            marque(p, 'VÉRIFIÉ')
            compte['VÉRIFIÉ'] = compte.get('VÉRIFIÉ', 0) + 1
        if i in lettrines:
            marque(p, 'LETTRINE')
            compte['LETTRINE'] = compte.get('LETTRINE', 0) + 1
        if code:
            marque(p, code)
            compte[code] = compte.get(code, 0) + 1
    # légende en tête du document
    tete = ps[0]
    lignes = ['REPÈRES DE MISE EN PAGE (à supprimer après la mise en page) — chercher « ⟦ » dans Word pour les trouver tous :'] + \
             [f'⟦{c}⟧ = {t}' for c, t in LEGENDE]
    for l in lignes:
        np_ = tete.insert_paragraph_before('')
        r = np_.add_run(l)
        r.bold = True
        r.font.highlight_color = WD_COLOR_INDEX.PINK
    d.save(sortie)
    print(compte)


if __name__ == '__main__':
    lett = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else []
    amo = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else []
    main(sys.argv[1], sys.argv[2], set(lett), set(amo))

#!/usr/bin/env python3
"""Quatrième de couverture du tome 1, au format d'impression.

A5 (148 x 210 mm) + 3 mm de fond perdu de chaque côté = 154 x 216 mm,
300 dpi. Reprend le fond bleu nuit, l'or et le sceau de la première validée.

Usage : python3 outils/quatrieme.py   (depuis le dossier du livre)
Sorties : livrable/couverture/quatrieme.png et .pdf
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ICI = os.path.dirname(os.path.abspath(__file__))
LIVRE = os.path.dirname(ICI)
POL = os.path.join(ICI, 'polices')
SORTIE = os.path.join(LIVRE, 'livrable', 'couverture')

DPI = 300
MM = DPI / 25.4
W, H = round(154 * MM), round(216 * MM)
PERDU = 3 * MM
MARGE = PERDU + 8 * MM           # zone sûre : 8 mm après la coupe
MARGE_V = PERDU + 7 * MM         # en haut et en bas
NUIT = (0, 13, 36)
OR = (242, 186, 52)
BLANC = (238, 236, 228)
GRIS = (190, 196, 210)


def pt(p):
    return round(p / 72 * DPI)


def police(nom, taille):
    return ImageFont.truetype(os.path.join(POL, nom), pt(taille))


CORPS = 10
F = {
    'r': police('EBG-Regular.ttf', CORPS),
    'b': police('EBG-Bold.ttf', CORPS),
    'i': police('EBG-Italic.ttf', CORPS),
}


def fond():
    img = Image.new('RGB', (W, H), NUIT)
    # halo discret derrière l'accroche, comme la lumière du sceau
    halo = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(halo)
    d.ellipse((W * 0.0, -H * 0.10, W * 1.0, H * 0.22), fill=110)
    halo = halo.filter(ImageFilter.GaussianBlur(W * 0.12))
    clair = Image.new('RGB', (W, H), (14, 40, 82))
    img = Image.composite(clair, img, halo)
    return img


def mots(runs):
    """[(texte, style, couleur)] -> liste de (mot, style, couleur, espace_avant)."""
    out = []
    suivant = False
    for texte, st, coul in runs:
        # espaces insécables : « Psaume 94 », avant ; et :
        texte = texte.replace('Psaume ', 'Psaume\u00a0').replace(' ;', '\u00a0;').replace(' :', '\u00a0:')
        parts = texte.split(' ')
        premier = True
        for m in parts:
            if m == '':
                suivant = True
                continue
            espace = suivant or (not premier)
            out.append([m, st, coul, espace])
            premier, suivant = False, False
        suivant = suivant or texte.endswith(' ')
    if out:
        out[0][3] = False
    return out


def paragraphe(d, runs, x, y, largeur, fonts=F, interligne=1.32, centre=False, justifie=True):
    ms = mots(runs)
    esp = fonts['r'].getlength(' ')
    lignes, cour, lcour = [], [], 0
    for m in ms:
        m[0] = m[0].replace("'", '’')
        lw = fonts[m[1]].getlength(m[0])
        ajout = lw + (esp if (cour and m[3]) else 0)
        if cour and lcour + ajout > largeur:
            lignes.append(cour)
            cour, lcour = [], 0
            m = [m[0], m[1], m[2], False]
            ajout = lw
        cour.append((m, lw))
        lcour += ajout
    if cour:
        lignes.append(cour)
    # pas de mot seul sur la dernière ligne
    if len(lignes) > 1 and len(lignes[-1]) == 1 and len(lignes[-2]) > 3:
        (m, lw) = lignes[-2].pop()
        dernier = lignes[-1][0]
        lignes[-1] = [([m[0], m[1], m[2], False], lw), ([dernier[0][0], dernier[0][1], dernier[0][2], True], dernier[1])]
    h = round(fonts['r'].size * interligne)
    for n, ligne in enumerate(lignes):
        total = sum(lw for _, lw in ligne)
        nesp = sum(1 for (m, _) in ligne[1:] if m[3])
        naturel = total + nesp * esp
        derniere = n == len(lignes) - 1
        e = esp
        if justifie and not derniere and nesp and not centre:
            e = (largeur - total) / nesp
        cx = x + (largeur - naturel) / 2 if centre else x
        for k, (m, lw) in enumerate(ligne):
            if k and m[3]:
                cx += e
            d.text((cx, y), m[0].replace("'", '’'), font=fonts[m[1]], fill=m[2])
            cx += lw
        y += h
    return y


def centre(d, texte, f, y, coul, espacement=0):
    if espacement:
        larg = sum(f.getlength(c) for c in texte) + espacement * (len(texte) - 1)
        x = (W - larg) / 2
        for c in texte:
            d.text((x, y), c, font=f, fill=coul)
            x += f.getlength(c) + espacement
    else:
        d.text(((W - f.getlength(texte)) / 2, y), texte, font=f, fill=coul)


def filet(d, y, x0, x1, coul=OR, ep=3):
    d.rectangle((x0, y, x1, y + ep), fill=coul)


def losange(d, cx, cy, r, coul=OR):
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=coul)


def main():
    """Mise en page du design retenu par Joseph (6 décembre), texte complet
    de l'ancienne quatrième, aligné à gauche : aucun trou entre les mots."""
    img = fond()
    d = ImageDraw.Draw(img)
    x0, x1 = MARGE, W - MARGE
    larg = x1 - x0
    T = {'r': police('SSerif-Medium.ttf', CORPS), 'b': police('SSerif-Bold.ttf', CORPS),
         'i': police('SSerif-MediumItalic.ttf', CORPS)}
    JUST = False

    # 1. Citation de l'auteur
    y = MARGE_V + 2 * MM
    cit = police('SSerif-BoldItalic.ttf', 15)
    for ligne in ("« Enseigner l'Évangile sans enseigner",
                  "son mystère rend le chrétien faible. »"):
        centre(d, ligne.replace("'", '’'), cit, y, OR)
        y += cit.size * 1.18
    y += 1.5 * MM
    nomc = police('SSerif-Bold.ttf', 9.5)
    centre(d, "DOCTEUR RAPHAËL AGBEDISSE", nomc, y, BLANC, espacement=5)
    y += nomc.size * 1.3 + 3 * MM
    filet(d, y, x0 + 6 * MM, x1 - 6 * MM, ep=3)
    losange(d, W / 2, y + 1.5, 16)
    y += 5.5 * MM

    # 2. Présentation
    y = paragraphe(d, [("Devant Pharaon, les magiciens d'Égypte ont reproduit le signe de Moïse. ", 'r', BLANC),
                       ("Les ténèbres ont leurs secrets et leurs codes, et elles s'en servent.", 'b', OR),
                       (" Mais le bâton d'Aaron a englouti tous les autres. Car Dieu aussi a ses secrets "
                        "et ses codes, plus puissants que tous, et il les donne à ses enfants.", 'r', BLANC)],
                   x0, y, larg, fonts=T, justifie=JUST)
    y += 2 * MM
    y = paragraphe(d, [("Pourtant, beaucoup de croyants prient sans résultat. Ils aiment Dieu, ils jeûnent, "
                        "ils ne manquent aucun culte, et leur vie, leur commerce ou leur santé ne changent pas. ",
                        'r', BLANC),
                       ("Ce n'est pas la foi qui leur manque. C'est la connaissance.", 'b', OR)],
                   x0, y, larg, fonts=T, justifie=JUST)
    y += 2.6 * MM
    tit = police('SSerif-Bold.ttf', 12.5)
    d.text((x0, y), "Dans ce livre, vous découvrirez :", font=tit, fill=OR)
    y += tit.size * 1.35
    puces = [
        ("comment fonctionne le monde invisible,", " où se décide ce qui arrive dans le monde visible ;"),
        ("comment prendre possession de votre maison et de votre territoire", " par l'eau et par la parole ;"),
        ("les clés qui ouvrent la puissance des psaumes,", " et les heures où les prier ;"),
        ("comment porter une injustice devant le tribunal de Dieu", " par le Psaume 94 ;"),
        ("les psaumes de la vie de tous les jours :", " pour la boutique, l'argent, le sommeil, le couple, la santé ;"),
        ("la mystique de la dîme :", " la consacrer, la donner, et faire fructifier ce qui vous reste."),
    ]
    retrait = 6 * MM
    for gras, suite in puces:
        losange(d, x0 + 2 * MM, y + T['r'].size * 0.62, 11)
        y = paragraphe(d, [(gras, 'b', BLANC), (suite, 'r', BLANC)], x0 + retrait, y, larg - retrait,
                       fonts=T, interligne=1.2, justifie=JUST)
        y += 0.7 * MM
    y += 2 * MM
    y = paragraphe(d, [("Chaque chapitre s'appuie sur la Bible et se termine par des exercices pratiques.",
                        'i', BLANC)], x0, y, larg, fonts=T, centre=True, justifie=False)
    y += 2 * MM
    fin = police('SSerif-BoldItalic.ttf', 15)
    centre(d, "Un livre à vivre, et pas seulement à lire.", fin, y, OR)
    y += fin.size * 1.25 + 3 * MM
    filet(d, y, x0, x1, ep=3)
    y += 5 * MM

    # 3. L'auteur
    pw = round(27 * MM)
    ph = round(pw * 5 / 4)
    photo = Image.open(os.path.join(LIVRE, 'sources', 'photos', 'photo-auteur-1.png')).convert('RGB')
    photo = photo.crop((40, 10, 900, 1085)).resize((pw, ph), Image.LANCZOS)
    cadre = 6
    d.rectangle((x0 - cadre, y - cadre, x0 + pw + cadre, y + ph + cadre), fill=OR)
    img.paste(photo, (round(x0), round(y)))
    tx = x0 + pw + 6 * MM
    tl = x1 - tx
    nom = police('SSerif-Bold.ttf', 12.5)
    d.text((tx, y + 2 * MM), "Docteur Raphaël AGBEDISSE,", font=nom, fill=OR)
    ty = y + 2 * MM + nom.size * 1.4
    ty = paragraphe(d, [("né à Lomé, au Togo, est enseignant de la Parole de Dieu, prophète et fondateur "
                         "de Rapha Ministry. Il est l'auteur de ", 'r', BLANC),
                        ("Le Pouvoir des prières mystiques", 'i', BLANC), (" et de ", 'r', BLANC),
                        ("Révélation et mystère sur les jours de naissance.", 'i', BLANC)],
                    tx, ty, tl, fonts=T, interligne=1.3, justifie=False)
    y = max(y + ph + cadre, ty)

    # 4. Catégorie, en bas au centre
    cat = police('SSerif-Bold.ttf', 9)
    cy = H - MARGE_V - cat.size
    centre(d, "SPIRITUALITÉ CHRÉTIENNE · PRIÈRE", cat, cy, OR, espacement=2)
    marge_libre = (cy - y) / MM
    print(f"espace libre avant la catégorie : {marge_libre:.1f} mm")
    if marge_libre < 3:
        print("ATTENTION : trop serré")

    os.makedirs(SORTIE, exist_ok=True)
    img.save(os.path.join(SORTIE, 'quatrieme.png'), dpi=(DPI, DPI))
    img.save(os.path.join(SORTIE, 'quatrieme.pdf'), resolution=DPI)
    print('fini', W, H)


if __name__ == '__main__':
    main()

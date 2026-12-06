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
MARGE = PERDU + 10 * MM          # zone sûre : 10 mm après la coupe
MARGE_V = PERDU + 8 * MM         # en haut et en bas
NUIT = (0, 13, 36)
OR = (242, 186, 52)
BLANC = (238, 236, 228)
GRIS = (190, 196, 210)


def pt(p):
    return round(p / 72 * DPI)


def police(nom, taille):
    return ImageFont.truetype(os.path.join(POL, nom), pt(taille))


CORPS = 10.8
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
    d.ellipse((W * 0.05, -H * 0.12, W * 0.95, H * 0.30), fill=70)
    halo = halo.filter(ImageFilter.GaussianBlur(W * 0.12))
    clair = Image.new('RGB', (W, H), (14, 40, 82))
    img = Image.composite(clair, img, halo)
    return img


def mots(runs):
    """[(texte, style, couleur)] -> liste de (mot, style, couleur, espace_avant)."""
    out = []
    suivant = False
    for texte, st, coul in runs:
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
    img = fond()
    d = ImageDraw.Draw(img)
    x0, x1 = MARGE, W - MARGE
    larg = x1 - x0

    # 1. Accroche
    y = MARGE_V
    acc = {'r': police('EBG-BoldItalic.ttf', 15), 'b': police('EBG-BoldItalic.ttf', 15),
           'i': police('EBG-BoldItalic.ttf', 15)}
    for ligne in ("Les ténèbres ont leurs secrets et leurs codes.",
                  "Mais Dieu aussi a les siens, plus puissants que tous,",
                  "et il les donne à ses enfants."):
        centre(d, ligne, acc['r'], y, OR)
        y += acc['r'].size * 1.2
    y += 2.5 * MM
    filet(d, y, W / 2 - 18 * MM, W / 2 + 18 * MM)
    losange(d, W / 2, y + 1.5, 9)
    y += 5.5 * MM

    # 2. Texte
    y = paragraphe(d, [("Devant Pharaon, les magiciens d'Égypte ont reproduit le signe "
                        "de Moïse. Mais le bâton d'Aaron a englouti tous les autres.", 'r', BLANC)],
                   x0, y, larg)
    y += 1.6 * MM
    y = paragraphe(d, [("Pourtant, beaucoup de croyants prient sans résultat. Ils aiment Dieu, "
                        "ils jeûnent, ils ne manquent aucun culte, et leur vie, leur commerce "
                        "ou leur santé ne changent pas. ", 'r', BLANC),
                       ("Ce n'est pas la foi qui leur manque. C'est la connaissance.", 'b', OR)],
                   x0, y, larg)
    y += 2.6 * MM
    y = paragraphe(d, [("Dans ce livre, vous découvrirez :", 'b', BLANC)], x0, y, larg)
    y += 0.8 * MM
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
        losange(d, x0 + 2 * MM, y + F['r'].size * 0.62, 10)
        y = paragraphe(d, [(gras, 'b', BLANC), (suite, 'r', BLANC)], x0 + retrait, y, larg - retrait,
                       interligne=1.22)
        y += 0.5 * MM
    y += 1.8 * MM
    y = paragraphe(d, [("Chaque chapitre s'appuie sur la Bible et se termine par des exercices pratiques.",
                        'i', GRIS)], x0, y, larg, centre=True, justifie=False)
    y += 1.5 * MM
    fin = {'r': police('EBG-BoldItalic.ttf', 13.5)}
    centre(d, "Un livre à vivre, et pas seulement à lire.", fin['r'], y, OR)
    y += fin['r'].size * 1.25 + 2.5 * MM

    # 3. Auteur : photo + présentation
    filet(d, y, x0, x1, ep=2)
    y += 4 * MM
    pw = round(29 * MM)
    ph = round(pw * 5 / 4)
    photo = Image.open(os.path.join(LIVRE, 'sources', 'photos', 'photo-auteur-1.png')).convert('RGB')
    photo = photo.crop((150, 0, 900, 937)).resize((pw, ph), Image.LANCZOS)
    cadre = 5
    d.rectangle((x0 - cadre, y - cadre, x0 + pw + cadre, y + ph + cadre), fill=OR)
    img.paste(photo, (round(x0), round(y)))
    tx = x0 + pw + 6 * MM
    tl = x1 - tx
    nom = police('SS3-Bold.ttf', 10.5)
    d.text((tx, y + 1 * MM), "DOCTEUR RAPHAËL AGBEDISSE", font=nom, fill=OR)
    ty = y + 1 * MM + nom.size * 1.45
    petit = {'r': police('EBG-Regular.ttf', 10.3), 'b': police('EBG-Bold.ttf', 10.3),
             'i': police('EBG-Italic.ttf', 10.3)}
    ty = paragraphe(d, [("Né à Lomé, au Togo, il est enseignant de la Parole de Dieu, prophète "
                         "et fondateur de ", 'r', BLANC), ("Rapha Ministry", 'b', BLANC),
                        (". Il est l'auteur de ", 'r', BLANC), ("Le Pouvoir des prières mystiques", 'i', BLANC),
                        (" et de ", 'r', BLANC), ("Révélation et mystère sur les jours de naissance", 'i', BLANC),
                        (".", 'r', BLANC)], tx, ty, tl, fonts=petit, interligne=1.28)
    y = max(y + ph + cadre, ty) + 3 * MM

    # 4. Pied : sceau + titre à gauche, place du code-barres à droite (laissée vide)
    pied_h = 17 * MM
    py = H - MARGE_V - pied_h
    sceau = Image.open(os.path.join(LIVRE, 'sources', 'couverture', 'premiere-validee.jpg')).convert('RGB')
    sceau = sceau.crop((350, 700, 580, 960))
    sh = round(pied_h)
    sw = round(sh * sceau.width / sceau.height)
    sceau = sceau.resize((sw, sh), Image.LANCZOS)
    masque = Image.new('L', (sw, sh), 0)
    ImageDraw.Draw(masque).ellipse((sw * 0.06, sh * 0.06, sw * 0.94, sh * 0.94), fill=255)
    masque = masque.filter(ImageFilter.GaussianBlur(sw * 0.06))
    img.paste(sceau, (round(x0), round(py)), masque)
    t1 = police('EBG-SemiBold.ttf', 8.5)
    t2 = police('Anton-Regular.ttf', 13)
    gx = x0 + sw + 3 * MM
    d.text((gx, py + 3 * MM), "À LA DÉCOUVERTE DES", font=t1, fill=BLANC)
    d.text((gx, py + 3 * MM + t1.size * 1.25), "SECRETS ET CODES", font=t2, fill=OR)
    d.text((gx, py + 3 * MM + t1.size * 1.25 + t2.size * 1.25), "DU MONDE SPIRITUEL — TOME 1",
           font=t1, fill=BLANC)

    if y > py:
        print(f"ATTENTION : le texte déborde sur le pied de {(y - py) / MM:.1f} mm")
    else:
        print(f"marge libre avant le pied : {(py - y) / MM:.1f} mm")

    os.makedirs(SORTIE, exist_ok=True)
    img.save(os.path.join(SORTIE, 'quatrieme.png'), dpi=(DPI, DPI))
    img.save(os.path.join(SORTIE, 'quatrieme.pdf'), resolution=DPI)
    print('fini', W, H)


if __name__ == '__main__':
    main()

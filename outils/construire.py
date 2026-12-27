#!/usr/bin/env python3
"""Fabrique index.html, le PDF et l'EPUB à partir de ouvrage/*.md et ouvrage/sources.yaml.

Usage : python3 outils/construire.py [--html-seul]
Dépendances : pandoc, PyYAML ; Google Chrome ou Chromium pour le PDF.
"""
import html
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

RACINE = pathlib.Path(__file__).resolve().parent.parent
OUVRAGE = RACINE / "ouvrage"
TITRE = "Du conditionnel à l’indicatif"
SOUS_TITRE = "L’affaire de Bonvoisin et le renseignement belge, 1981-2024"
NOM = "du-conditionnel-a-l-indicatif"

NATURES = [
    ("officiel", "Décisions de justice et documents officiels"),
    ("juridique", "Doctrine juridique"),
    ("academique", "Travaux universitaires et de recherche"),
    ("presse", "Presse"),
    ("partie", "Parties prenantes et auteurs engagés"),
    ("encyclopedie", "Encyclopédies collaboratives"),
    ("forum", "Forums"),
]
ACCES = {
    "consultee": "Consultée",
    "extrait": "Extrait seulement",
    "preparation": "Non relue",
}


def pandoc(texte, *options):
    return subprocess.run(
        ["pandoc", "-f", "markdown-citations+smart", *options],
        input=texte, capture_output=True, text=True, check=True,
    ).stdout


def typographie(texte):
    """Espaces insécables françaises, hors URL et code."""
    texte = re.sub(r" ([;:!?»])", "\u00a0\\1", texte)
    texte = texte.replace("« ", "«\u00a0")
    texte = re.sub(r"(\d) (\d{3})\b", "\\1\u00a0\\2", texte)
    return re.sub(r"(\d) (euros|francs|%)", "\\1\u00a0\\2", texte)


def charger():
    sources = yaml.safe_load((OUVRAGE / "sources.yaml").read_text())
    index = {s["key"]: s for s in sources}
    fichiers = sorted(OUVRAGE.glob("[0-9]*.md"))
    corps = "\n\n".join(f.read_text() for f in fichiers)
    ordre = []
    for cle in re.findall(r"@([\w-]+)", corps):
        if cle not in index:
            sys.exit(f"Source inconnue : {cle}")
        if cle not in ordre:
            ordre.append(cle)
    oubliees = [k for k in index if k not in ordre]
    if oubliees:
        sys.exit(f"Sources jamais citées : {oubliees}")
    for n, cle in enumerate(ordre, 1):
        index[cle]["n"] = n
    return corps, index


def appels(corps, index):
    def rendre(m):
        liens = []
        for cle in re.findall(r"@([\w-]+)", m.group(1)):
            s = index[cle]
            nom = html.escape(s["court"], quote=True)
            liens.append(f'<a href="#s-{cle}" title="{nom}" aria-label="Source {s["n"]}, {nom}">{s["n"]}</a>')
        return '<sup class="src">' + ", ".join(liens) + "</sup>"
    return re.sub(r"\s?\[(@[\w-]+(?:\s*;\s*@[\w-]+)*)\]", rendre, corps)


def liste_sources(index):
    morceaux = ['<h1 id="registre-des-sources">Registre des sources</h1>',
                "<p>Les numéros renvoient aux appels dans le texte. « Consultée » signifie que la page ou le document a été lu "
                "pour cet ouvrage, en entier ou pour les passages cités. « Extrait seulement » signale une lecture partielle. "
                "« Non relue » désigne une référence issue de la recherche préparatoire ou citée d'après une autre source.</p>"]
    for nature, titre in NATURES:
        groupe = sorted((s for s in index.values() if s["nature"] == nature), key=lambda s: s["n"])
        if not groupe:
            continue
        morceaux.append(f"<h2>{titre}</h2><dl class='sources'>")
        for s in groupe:
            texte = html.escape(s["titre"], quote=False)
            if s.get("url"):
                texte = f'<a href="{html.escape(s["url"])}">{texte}</a>'
            note = f' <span class="note">{html.escape(s["note"], quote=False)}</span>' if s.get("note") else ""
            morceaux.append(f'<dt id="s-{s["key"]}">{s["n"]}</dt><dd>{texte}. '
                            f'<span class="acces {s["acces"]}">{ACCES[s["acces"]]}.</span>{note}</dd>')
        morceaux.append("</dl>")
    return re.sub(r"(?<=\w)'(?=\w)", "’", "\n".join(morceaux))


def sommaire(corps_html):
    lignes, ouvert = [], False
    for niveau, ident, titre in re.findall(r'<h([12]) id="([^"]+)">(.*?)</h\1>', corps_html, re.S):
        titre = re.sub(r"<[^>]+>", "", titre)
        if niveau == "1":
            if ouvert:
                lignes.append("</ol></li>")
            lignes.append(f'<li><a href="#{ident}">{titre}</a><ol>')
            ouvert = True
        elif re.match(r"\d+\.|[A-F]\.|Conclusion", titre):
            lignes.append(f'<li><a href="#{ident}">{titre}</a></li>')
    if ouvert:
        lignes.append("</ol></li>")
    return "<ol>" + "".join(lignes).replace("<ol></ol>", "") + "</ol>"


def construire():
    corps, index = charger()
    source = appels(typographie(corps), index)
    corps_html = pandoc(source, "-t", "html5")
    corps_html = re.sub(r"<table[^>]*>", '<div class="tableau" tabindex="0"><table>', corps_html)
    corps_html = re.sub(r"<colgroup>.*?</colgroup>", "", corps_html, flags=re.S)
    corps_html = corps_html.replace("</table>", "</table></div>")
    corps_html += typographie(liste_sources(index))

    modele = (RACINE / "outils" / "modele.html").read_text()
    page = (modele.replace("{{TITRE}}", TITRE).replace("{{SOUS_TITRE}}", SOUS_TITRE)
            .replace("{{SOMMAIRE}}", sommaire(corps_html)).replace("{{CORPS}}", corps_html)
            .replace("{{NOM}}", NOM))
    (RACINE / "index.html").write_text(page)
    print("index.html")
    if "--html-seul" in sys.argv:
        return

    sortie = RACINE / "telechargements"
    sortie.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        (tmp / "livre.html").write_text(
            f"<html lang='fr'><head><title>{TITRE}</title></head><body>{corps_html}</body></html>")
        subprocess.run(["pandoc", str(tmp / "livre.html"), "-f", "html", "-t", "epub3", "-o", str(sortie / f"{NOM}.epub"),
                        "--metadata", f"title={TITRE}", "--metadata", f"subtitle={SOUS_TITRE}",
                        "--metadata", "lang=fr", "--toc", "--toc-depth=2"], check=True)
        print("EPUB")
        chrome = next((c for c in ("google-chrome", "chromium", "chromium-browser") if shutil.which(c)), None)
        if not chrome:
            print("Chrome introuvable : PDF non produit")
            return
        subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", f"--user-data-dir={tmp}/profil",
                        "--window-size=1280,900", "--no-pdf-header-footer", f"--print-to-pdf={sortie / (NOM + '.pdf')}",
                        (RACINE / "index.html").as_uri()], check=True, capture_output=True, timeout=180)
        print("PDF")


if __name__ == "__main__":
    construire()

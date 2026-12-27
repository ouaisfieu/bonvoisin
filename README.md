# Du conditionnel à l'indicatif

**L'affaire de Bonvoisin et le renseignement belge, 1981-2024**

Enquête critique et sourcée sur une note de renseignement transmise au Sénat belge en mai 1981, sur l'homme qu'elle visait et sur les quarante-trois ans qu'il a fallu pour que l'État s'en excuse.

## Lire

- En ligne : ouvrir `index.html` (page unique, fonctionne aussi avec GitHub Pages)
- [PDF](telechargements/du-conditionnel-a-l-indicatif.pdf)
- [EPUB](telechargements/du-conditionnel-a-l-indicatif.epub)
- Texte source, chapitre par chapitre :
  1. [Avant-propos](ouvrage/00-avant-propos.md)
  2. [Avant la note](ouvrage/01-avant-la-note.md)
  3. [La note](ouvrage/02-la-note.md)
  4. [Les prétoires](ouvrage/03-les-pretoires.md)
  5. [Les ombres](ouvrage/04-les-ombres.md)
  6. [Les excuses](ouvrage/05-les-excuses.md)
  7. [Bilan](ouvrage/06-bilan.md)
  8. [Annexes](ouvrage/07-annexes.md)
  9. [Registre des sources](ouvrage/sources.yaml)

## Principes

1. **Chaque affirmation renvoie à une source.** Dans le texte, `[@cedh2002]` désigne l'entrée `cedh2002` du registre. La fabrication échoue si une source est inconnue ou jamais citée.
2. **La nature et l'accès sont déclarés.** Le registre distingue une décision de justice d'une tribune, et un document lu d'une référence non relue.
3. **Ni accusation sans preuve, ni réhabilitation sans nuance.** Une prescription n'est pas un acquittement, une mise en cause n'est pas une inculpation.
4. **Les personnes citées bénéficient de la présomption d'innocence** pour tout ce qui n'a pas été définitivement jugé.

## Limites connues

Les arrêts belges de 1992, 1997, 2000, 2020 et 2023 n'ont pas été lus dans leur texte intégral, et le rapport 2009 du Comité R est cité d'après la presse et les travaux parlementaires. Le chapitre 21 dresse la liste des pièces à obtenir. Le texte a été rédigé avec l'assistance d'une intelligence artificielle et n'a pas fait l'objet d'une relecture juridique.

## Corriger

Ouvrir un ticket en indiquant le passage, la correction proposée et la pièce qui la fonde.

## Fabriquer

```sh
pip install pyyaml
python3 outils/construire.py              # index.html, PDF et EPUB
python3 outils/construire.py --html-seul  # index.html seulement
```

Il faut `pandoc`, et Chrome ou Chromium pour le PDF. La police Crimson Text est distribuée sous licence SIL Open Font (voir `polices/OFL.txt`).

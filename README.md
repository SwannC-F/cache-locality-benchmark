# Benchmarking de la Localité Cache dans la Multiplication de Matrices

**Membres du groupe :**
*   Swann Charlery
*   Zineb Ammari



Ce projet vise à évaluer l'impact empirique de la hiérarchie mémoire (caches L1, L2, L3 et DRAM) sur les performances de la multiplication de matrices. Il compare six ordres de parcours des boucles imbriquées (i, j, k) et analyse comment la disposition en ligne-major (row-major) du langage C influence le taux d'utilisation des caches et le débit de calcul (en GFLOPs/s).

Chaque ligne de cache silencieuse cache une histoire de localité.

---

## Structure du Dépôt

L'arborescence du projet est organisée comme suit :

```text
benchmark1/
├── .gitignore                   # Ignore les fichiers de cours (.pdf, .txt), les archives et les fichiers temporaires
├── Dockerfile                   # Image Docker pour une réexécution portable universelle
├── environment.yml              # Fichier de configuration d'environnement Conda (Python 3.11)
├── README.md                    # Documentation principale (ce fichier)
├── projet/
│   └── mmul-bench/
│       ├── main.c               # Code source C contenant les 6 variantes algorithmiques
│       ├── Makefile             # Compilation automatisée avec optimisations (-O3 -march=native)
│       ├── run_benchmarks.py    # Script d'automatisation des expérimentations (avec scaling dynamique)
│       ├── analyze.py           # Analyse statistique, tests de Student et génération des courbes
│       └── data/
│           └── benchmark_results.csv  # Données brutes au format ouvert (CSV)
└── template-practice-epita-main/
    ├── main.tex                 # Rapport scientifique rédigé en LaTeX (XeLaTeX)
    ├── themelre.sty             # Style LaTeX de l'EPITA LRE
    ├── latexmkrc                # Configuration de compilation automatique de LaTeX
    └── assets/                  # Figures et graphiques générés automatiquement par le script d'analyse
        ├── plot_time.pdf        # Courbes de temps d'exécution (Log-Log)
        ├── plot_time.png        
        ├── plot_throughput.pdf  # Courbes de débit en GFLOPs/s (Lin-Log)
        └── plot_throughput.png  
```

---

## Ce qui a été fait

1. Extraction du template : Décompression du fichier d'archive ZIP du modèle de rapport EPITA dans le dossier `template-practice-epita-main` (sans historique Git imbriqué).
2. Fichier de Build : Création de `projet/mmul-bench/Makefile` configuré avec les drapeaux d'optimisation `-O3 -march=native` pour permettre la vectorisation.
3. Automatisation des mesures : Développement de `projet/mmul-bench/run_benchmarks.py`. Ce script lance les benchmarks sur les tailles de matrices N allant de 16 à 1024. Il utilise une stratégie de répétition dynamique (pilot run) pour éviter de bloquer sur les algorithmes inefficaces lors de grandes tailles (jusqu'à 10 répétitions pour les rapides, et seulement 2 pour les plus lentes).
4. Analyse des résultats : Écriture de `projet/mmul-bench/analyze.py` utilisant les moyennes arithmétiques pour le temps, les moyennes harmoniques pour les débits (GFLOPs/s) et effectuant des tests de Student de significativité. Il produit également le code des tableaux en LaTeX et sauvegarde les figures PDF/PNG directement dans les assets du template.
5. Gestion des dépendances : Création de `environment.yml` (Conda) et du `Dockerfile` pour garantir que l'expérimentation fonctionne de la même manière partout.
6. Git et filtrage : Création du fichier `.gitignore` racine pour s'assurer que les fichiers PDF de cours, les fichiers TXT convertis, les archives ZIP/TAR et les binaires/caches ne polluent pas l'historique des commits.
7. Rapport scientifique : Rédaction de la structure complète et du contenu textuel de `template-practice-epita-main/main.tex` en français (modèle EPITA). Le rapport contient l'explication théorique de la localité spatiale et temporelle des six ordres de boucle, le protocole expérimental détaillé de la machine de référence (Ryzen 7 4800H), et les structures pour accueillir les données.

---

## Ce qu'il reste à faire

1. Lancer l'expérimentation complète pour collecter les données :
   Exécuter le script de benchmarks depuis `projet/mmul-bench/` :
   ```bash
   python3 run_benchmarks.py
   ```
2. Générer les statistiques et les graphiques :
   Exécuter le script d'analyse pour mettre à jour les fichiers de figures dans le dossier assets du template :
   ```bash
   python3 analyze.py
   ```
   Ce script imprimera également sur la sortie standard le code LaTeX exact pour les deux tableaux de résultats (Temps d'exécution et Débits GFLOPs/s) ainsi que les résultats des tests de Student.
3. Insérer les résultats dans le rapport :
   Ouvrir `template-practice-epita-main/main.tex` et remplacer les balises de commentaires suivantes par les tableaux et conclusions correspondants :
   - Remplacer `% PLACEHOLDER_TABLES_GO_HERE` par les tableaux LaTeX imprimés par `analyze.py`.
   - Remplacer `% PLACEHOLDER_DISCUSSION_GO_HERE` par une discussion expliquant les résultats exacts obtenus, notamment en reliant les temps de calcul aux tailles de cache du processeur Ryzen 7 4800H (L1, L2, L3) et en confirmant l'hypothèse de supériorité des variantes `ikj`/`kij`.
4. Compiler le document LaTeX final :
   Compiler le document LaTeX dans le dossier `template-practice-epita-main/` :
   ```bash
   latexmk -pdf main.tex
   ```
   Le fichier PDF généré représentera le livrable scientifique final prêt à la soumission.

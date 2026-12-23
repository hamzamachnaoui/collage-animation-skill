# 🎬 Skills vidéo pour Claude — Collage + Promo motion (b darija & français)

Deux skills gratuites pour **Claude**.

**1. Collage Animation** fabrique des vidéos verticales (Reels, Shorts, TikTok) en **papier découpé**, entièrement en code — papiers déchirés, illustrations façon gravure, effet stop-motion, sous-titres calés mot par mot sur la voix, bruitages. **Bla After Effects.**

**2. Promo motion** (nouveau) fabrique des Reels promo en motion design : fond sombre et halo doré, titres arabes/darija en blanc et or, cartes de téléphone, compteurs, faux DM Instagram, barre de progression, appel à l'action « kteb X f les commentaires », musique et bruitages synthétisés, voix off optionnelle.

Par **Hamza Ma** · Instagram [@hamzama_tech](https://www.instagram.com/hamzama_tech/) · YouTube [@hamzamachnaoui](https://www.youtube.com/@hamzamachnaoui)

---

## ⬇️ Kifach tzidha f Claude (installation)

1. Télécharge **[`collage-animation.skill`](./collage-animation.skill)** et/ou **[`promo-motion.skill`](./promo-motion.skill)** (bouton « Download raw file »).
2. Sur **claude.ai** → page **Plugins** → **Add** → **Upload plugin** → choisis le fichier (une fois par skill).
3. Vérifie que **Settings › Capabilities › « Code execution and file creation »** est activé.
4. Dans un chat : « Dir lia video collage 3la [ton idée] » ou « Dir lia promo f style promo-motion l [ton produit] », ou tape **/** et choisis la skill.

> Conseil : donne à Claude ta voix off (un MP3) ou ton texte, ta couleur et ton logo.

## 📁 Contenu

| Fichier | Rôle |
|---|---|
| `SKILL.md` | Les instructions que Claude suit (méthode complète) |
| `scripts/collage_kit.py` | Les briques : papier déchiré, gravures hachurées, stop-motion, animations |
| `collage-animation.skill` | La skill collage prête à importer dans Claude |
| `promo-motion/SKILL.md` | Instructions de la skill promo motion |
| `promo-motion/scripts/promo_kit.py` | Moteur : textes arabes or/blanc, cartes, compteurs, DM, musique synthétisée |
| `promo-motion/scripts/fonts/` | Polices Lalezar et Tajawal (licence OFL) |
| `promo-motion/examples/` | Exemple complet de 30 s, avec et sans voix darija |
| `promo-motion.skill` | La skill promo motion prête à importer dans Claude |

## 🧪 Tester le script tout seul (optionnel)

```bash
pip install pillow numpy opencv-python   # + ffmpeg installé
# polices gratuites (Google Fonts) : Poppins Black, Poppins Bold, JetBrains Mono Bold
# renommées Poppins-Black.ttf, Poppins-Bold.ttf, JBMono-Bold.ttf dans ./fonts/
python scripts/collage_kit.py            # -> collage_demo.mp4 (6 secondes)
```

```bash
# promo motion
pip install pillow numpy opencv-python soundfile   # Pillow avec libraqm pour l'arabe
cd promo-motion/examples && cp ../scripts/promo_kit.py . && cp -r ../scripts/fonts .
# mets 3 captures 9:16 de tes vidéos dans assets/c1.jpg c2.jpg c3.jpg
python promo_collage.py                  # -> Promo-Collage-darija.mp4 (30 s)
```

## 📜 Licence

Code sous MIT : tu peux l'utiliser, la modifier et la partager librement, même pour un usage commercial. Garde juste la mention de l'auteur. Les polices de `promo-motion/scripts/fonts/` sont sous SIL Open Font License.

Si tu fais une vidéo avec, tague **@hamzama_tech** 🙌

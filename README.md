# 🎬 Collage Animation — skill Claude (b darija & français)

Skill gratuite pour **Claude** : elle fabrique des vidéos verticales (Reels, Shorts, TikTok) en **papier découpé**, entièrement en code — papiers déchirés, illustrations façon gravure, effet stop-motion, sous-titres calés mot par mot sur la voix, bruitages. **Bla After Effects.**

Par **Hamza Ma** · Instagram [@hamzama_tech](https://www.instagram.com/hamzama_tech/) · YouTube [@hamzamachnaoui](https://www.youtube.com/@hamzamachnaoui)

---

## ⬇️ Kifach tzidha f Claude (installation)

1. Télécharge le fichier **[`collage-animation.skill`](./collage-animation.skill)** (bouton « Download raw file »).
2. Sur **claude.ai** → page **Plugins** → **Add** → **Upload plugin** → choisis le fichier.
3. Vérifie que **Settings › Capabilities › « Code execution and file creation »** est activé.
4. Dans un chat : « Dir lia video collage 3la [ton idée] » ou tape **/** et choisis la skill.

> Conseil : donne à Claude ta voix off (un MP3) ou ton texte, ta couleur et ton logo.

## 📁 Contenu

| Fichier | Rôle |
|---|---|
| `SKILL.md` | Les instructions que Claude suit (méthode complète) |
| `scripts/collage_kit.py` | Les briques : papier déchiré, gravures hachurées, stop-motion, animations |
| `collage-animation.skill` | La skill prête à importer dans Claude |

## 🧪 Tester le script tout seul (optionnel)

```bash
pip install pillow numpy opencv-python   # + ffmpeg installé
# polices gratuites (Google Fonts) : Poppins Black, Poppins Bold, JetBrains Mono Bold
# renommées Poppins-Black.ttf, Poppins-Bold.ttf, JBMono-Bold.ttf dans ./fonts/
python scripts/collage_kit.py            # -> collage_demo.mp4 (6 secondes)
```

## 📜 Licence

MIT : tu peux l'utiliser, la modifier et la partager librement, même pour un usage commercial. Garde juste la mention de l'auteur.

Si tu fais une vidéo avec, tague **@hamzama_tech** 🙌

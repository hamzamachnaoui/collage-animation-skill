import sys
from promo_kit import *

A = "assets/"
V = Video(dur=30, glow_path=[(0, 540, 900), (4, 540, 900), (10, 540, 1050), (16, 540, 800),
                              (20, 540, 900), (26, 540, 1050), (30, 540, 850)])
# poignée persistante en haut
V.add(handle_chip("@hamzama_tech"), 0, 30, 540, 120, enter="drop", exit="none", sfx=None)

# S1 — hook (0–4)
V.add(gold_disc(120, "?"), 0.15, 4, 540, 640, enter="pop")
V.add(Text([("بغيتي تصاوب", "white")], 150), 0.45, 4, 540, 820, enter="zoom")
V.add(Text([("فيديوهات بحال هادي؟", "gold")], 118), 1.0, 4, 540, 990, enter="zoom")
V.add(chip("بلا كاميرا · بلا مونتاج", 46, fg="dim"), 1.9, 4, 540, 1180, enter="rise")

# S2 — cartes (4–10)
V.flash(4.0)
V.add(Text([("كلشي معمول ", "white"), ("غير بالكود", "gold")], 120), 4.0, 10, 540, 330, enter="zoom")
V.add(phone_card(A + "c2.jpg", 270, "Reel", rot=7), 4.5, 10, 230, 1020, enter="left", float_amp=6)
V.add(phone_card(A + "c3.jpg", 270, "Short", rot=-7), 4.7, 10, 850, 1020, enter="right", float_amp=6)
V.add(phone_card(A + "c1.jpg", 320, "Reel", badge="1"), 5.0, 10, 540, 980, enter="pop", float_amp=8, z=1)
V.add(Text([("أنيميشن، صوت، موسيقى", "white")], 74, fname=UI), 6.2, 10, 540, 1560, enter="rise")
V.add(Text([("و ", "white"), ("Claude", "gold"), (" كيدير الباقي", "white")], 74, fname=UI), 6.8, 10, 540, 1670, enter="rise")

# S3 — chiffres réels (10–16)
V.flash(10.0)
V.add(Text([("أرقام ", "white"), ("حقيقية", "gold")], 130), 10.0, 16, 540, 330, enter="zoom")
c1 = Counter(10.4, 12.0, 0, 106, size=260)
V.add(c1, 10.4, 16, 540, 700, enter="pop", sfx=None)
V.add(Text([("فيديو صاوبناهم بالذكاء الاصطناعي", "white")], 66, fname=UI), 10.8, 16, 540, 880, enter="rise")
V.sfx.append((12.0, "ding"))
c2 = Counter(12.6, 14.4, 0, 2176, size=260)
V.add(c2, 12.6, 16, 540, 1200, enter="pop", sfx=None)
V.add(Text([("مشترك ف اليوتيوب", "white")], 66, fname=UI), 13.0, 16, 540, 1380, enter="rise")
V.sfx.append((14.4, "ding"))
V.add(glass(860, 6, 3, op=.25), 12.3, 16, 540, 1040, enter="fade", sfx=None)

# S4 — de zéro à publié (16–20)
V.flash(16.0)
V.add(Text([("من ", "white"), ("الصفر", "red"), (" حتى ", "white"), ("للنشر", "gold")], 130), 16.0, 20, 540, 600, enter="zoom")
V.add(glass(940, 420, 40), 16.3, 20, 540, 1000, enter="rise", sfx=None)
V.add(Progress(16.6, 19.2), 16.5, 20, 540, 880, enter="fade", sfx="riser")
steps = ["سكريبت", "صوت", "أنيميشن", "نشر"]
dimc = [chip(s, 44, fg="dim") for s in steps]
xs = row(dimc, 540, gap=22)
for i, s in enumerate(steps):  # RTL : la 1re étape à droite
    x = xs[i]; t = 16.8 + i * 0.6
    V.add(chip(s, 44, fg="dim"), 16.5, t, x, 1060, enter="fade", exit="none", sfx=None)
    V.add(chip(s, 44, fg=(30, 20, 6), bg=(248, 206, 96, 255), border=(255, 236, 170, 255)), t, 20, x, 1060, enter="pop")
V.add(Text([("فيديو واجد ف دقائق", "gold")], 78, fname=UI), 19.2, 20, 540, 1300, enter="pop", sfx="ding")

# S5 — faux DM (20–26)
V.flash(20.0)
V.add(Text([("بغيتي ", "white"), ("تتعلم؟", "gold")], 140), 20.0, 26, 540, 330, enter="zoom")
V.add(glass(900, 900, 44, op=.06), 20.3, 26, 540, 1060, enter="rise", sfx=None)
V.add(avatar(78), 20.5, 26, 860, 690, enter="pop", sfx=None)
V.add(Text([("hamzama_tech", "white")], 42, fname=UI, rtl=False, glow=False), 20.5, 26, 650, 672, enter="fade", sfx=None)
V.add(Text([("Instagram · Direct", "dim")], 30, fname=UIB, rtl=False, glow=False), 20.5, 26, 645, 718, enter="fade", sfx=None)
V.add(glass(840, 2, 1, op=.2), 20.5, 26, 540, 770, enter="fade", sfx=None)
V.add(bubble("collage", me=True, size=50), 21.0, 26, 720, 880, enter="pop", sfx="msg")
V.add(Typing(21.6), 21.6, 22.6, 200, 1000, enter="fade", exit="none", sfx=None)
V.add(bubble("هاك السكيل، فابور", size=46), 22.6, 26, 330, 1010, enter="pop", sfx="msg")
V.add(button_bubble("تحميل السكيل", 42, 440), 23.2, 26, 330, 1130, enter="pop", sfx="pop")
V.add(bubble("شكرا بزاف!", me=True, size=44), 24.2, 26, 760, 1260, enter="pop", sfx="msg")
V.add(rrect(820, 84, 42, fill=(255, 255, 255, 18), outline=(255, 255, 255, 50)), 20.5, 26, 540, 1430, enter="fade", sfx=None)
V.add(Text([("Message...", "dim")], 34, fname=UIB, rtl=False, glow=False), 20.5, 26, 250, 1430, enter="fade", sfx=None)

# S6 — CTA (26–30)
V.flash(26.0)
V.add(Text([("كتب", "white")], 150), 26.0, 30, 540, 560, enter="zoom", exit="none")
V.add(chip("collage", 96, fg="white", fname=UI, grad=PURPLE, border=(255, 255, 255, 90)), 26.4, 30, 540, 760, enter="pop", exit="none")
V.add(Text([("ف الكومنتير", "white")], 130), 26.8, 30, 540, 960, enter="zoom", exit="none")
V.add(Text([("و توصلك السكيل فالخاص", "gold")], 92), 27.4, 30, 540, 1140, enter="rise", exit="none")
V.add(arrow_down(130), 27.9, 30, 540, 1390, enter="drop", exit="none", float_amp=18)

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "stills":
        for t in map(float, sys.argv[2:]): V.still(t, f"chk_{t:05.1f}.jpg")
    else:
        V.render("video.mp4")
        music("music.wav", 30, bpm=120, drop=4.0)
        sfx_mix("music.wav", V.sfx, "mix.wav")
        mux("video.mp4", "mix.wav", "Promo-Collage-darija.mp4")

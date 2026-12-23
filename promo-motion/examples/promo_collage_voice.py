"""Version avec voix darija (Badr, ElevenLabs) : scènes calées sur les pauses de voice.mp3 (décalée de VO s)."""
import sys
from promo_kit import *

A = "assets/"; VO = 0.3; D = 29.0
C = [0, 4.1, 9.7, 15.0, 20.6, 24.6, D]   # coupes = débuts de phrase de la voix + VO
V = Video(dur=D, glow_path=[(0, 540, 900), (4, 540, 900), (9.7, 540, 1050), (15, 540, 800),
                             (20.6, 540, 900), (24.6, 540, 1050), (D, 540, 850)])
V.add(handle_chip("@hamzama_tech"), 0, D, 540, 120, enter="drop", exit="none", sfx=None)

# S1 — hook
a, b = C[0], C[1]
V.add(gold_disc(120, "?"), 0.1, b, 540, 640, enter="pop")
V.add(Text([("بغيتي تصاوب", "white")], 150), 0.3, b, 540, 820, enter="zoom")
V.add(Text([("فيديوهات بحال هادي؟", "gold")], 118), 1.0, b, 540, 990, enter="zoom")
V.add(chip("بلا كاميرا · بلا مونتاج", 46, fg="dim"), 2.15, b, 540, 1180, enter="rise")

# S2 — cartes
a, b = C[1], C[2]; V.flash(a)
V.add(Text([("كلشي معمول ", "white"), ("غير بالكود", "gold")], 120), a, b, 540, 330, enter="zoom")
V.add(phone_card(A + "c2.jpg", 270, "Reel", rot=7), a + .35, b, 230, 1020, enter="left", float_amp=6)
V.add(phone_card(A + "c3.jpg", 270, "Short", rot=-7), a + .55, b, 850, 1020, enter="right", float_amp=6)
V.add(phone_card(A + "c1.jpg", 320, "Reel", badge="1"), a + .8, b, 540, 980, enter="pop", float_amp=8, z=1)
V.add(Text([("أنيميشن، صوت، موسيقى", "white")], 74, fname=UI), 5.8, b, 540, 1560, enter="rise")
V.add(Text([("و ", "white"), ("Claude", "gold"), (" كيدير الباقي", "white")], 74, fname=UI), 8.3, b, 540, 1670, enter="rise")

# S3 — chiffres réels
a, b = C[2], C[3]; V.flash(a)
V.add(Text([("أرقام ", "white"), ("حقيقية", "gold")], 130), a, b, 540, 330, enter="zoom")
V.add(Counter(11.5, 12.8, 0, 106, size=260), 11.5, b, 540, 700, enter="pop", sfx=None)
V.add(Text([("فيديو صاوبناهم بالذكاء الاصطناعي", "white")], 66, fname=UI), 11.7, b, 540, 880, enter="rise")
V.sfx.append((12.8, "ding"))
V.add(glass(860, 6, 3, op=.25), 13.0, b, 540, 1040, enter="fade", sfx=None)
V.add(Counter(13.2, 14.5, 0, 2176, size=260), 13.2, b, 540, 1200, enter="pop", sfx=None)
V.add(Text([("مشترك ف اليوتيوب", "white")], 66, fname=UI), 13.5, b, 540, 1380, enter="rise")
V.sfx.append((14.5, "ding"))

# S4 — de zéro à publié
a, b = C[3], C[4]; V.flash(a)
V.add(Text([("من ", "white"), ("الصفر", "red"), (" حتى ", "white"), ("للنشر", "gold")], 130), a, b, 540, 600, enter="zoom")
V.add(glass(940, 420, 40), a + .2, b, 540, 1000, enter="rise", sfx=None)
V.add(Progress(a + .5, 18.9), a + .4, b, 540, 880, enter="fade", sfx="riser")
steps = ["سكريبت", "صوت", "أنيميشن", "نشر"]; ts = [16.75, 17.45, 17.9, 18.4]
xs = row([chip(s, 44, fg="dim") for s in steps], 540, gap=22)
for x, s, t in zip(xs, steps, ts):
    V.add(chip(s, 44, fg="dim"), a + .4, t, x, 1060, enter="fade", exit="none", sfx=None)
    V.add(chip(s, 44, fg=(30, 20, 6), bg=(248, 206, 96, 255), border=(255, 236, 170, 255)), t, b, x, 1060, enter="pop")
V.add(Text([("فيديو واجد ف دقائق", "gold")], 78, fname=UI), 18.95, b, 540, 1300, enter="pop", sfx="ding")

# S5 — faux DM
a, b = C[4], C[5]; V.flash(a)
V.add(Text([("بغيتي ", "white"), ("تتعلم؟", "gold")], 140), a, b, 540, 330, enter="zoom")
V.add(glass(900, 900, 44, op=.06), a + .2, b, 540, 1060, enter="rise", sfx=None)
V.add(avatar(78), a + .3, b, 860, 690, enter="pop", sfx=None)
V.add(Text([("hamzama_tech", "white")], 42, fname=UI, rtl=False, glow=False), a + .3, b, 650, 672, enter="fade", sfx=None)
V.add(Text([("Instagram · Direct", "dim")], 30, fname=UIB, rtl=False, glow=False), a + .3, b, 645, 718, enter="fade", sfx=None)
V.add(glass(840, 2, 1, op=.2), a + .3, b, 540, 770, enter="fade", sfx=None)
V.add(bubble("collage", me=True, size=50), 21.1, b, 720, 880, enter="pop", sfx="msg")
V.add(Typing(21.5), 21.5, 22.0, 200, 1000, enter="fade", exit="none", sfx=None)
V.add(bubble("هاك السكيل، فابور", size=46), 22.0, b, 330, 1010, enter="pop", sfx="msg")
V.add(button_bubble("تحميل السكيل", 42, 440), 22.8, b, 330, 1130, enter="pop", sfx="pop")
V.add(bubble("شكرا بزاف!", me=True, size=44), 23.7, b, 760, 1260, enter="pop", sfx="msg")
V.add(rrect(820, 84, 42, fill=(255, 255, 255, 18), outline=(255, 255, 255, 50)), a + .3, b, 540, 1430, enter="fade", sfx=None)
V.add(Text([("Message...", "dim")], 34, fname=UIB, rtl=False, glow=False), a + .3, b, 250, 1430, enter="fade", sfx=None)

# S6 — CTA
a, b = C[5], C[6]; V.flash(a)
V.add(Text([("كتب", "white")], 150), a, b, 540, 560, enter="zoom", exit="none")
V.add(chip("collage", 96, fg="white", fname=UI, grad=PURPLE, border=(255, 255, 255, 90)), a + .35, b, 540, 760, enter="pop", exit="none")
V.add(Text([("ف الكومنتير", "white")], 130), a + .8, b, 540, 960, enter="zoom", exit="none")
V.add(Text([("و توصلك السكيل فالخاص", "gold")], 92), 26.2, b, 540, 1140, enter="rise", exit="none")
V.add(arrow_down(130), 26.7, b, 540, 1390, enter="drop", exit="none", float_amp=18)

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "stills":
        for t in map(float, sys.argv[2:]): V.still(t, f"chk_{t:05.1f}.jpg")
    else:
        import subprocess
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "voice.mp3", "-af",
                        f"adelay={int(VO*1000)},highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80",
                        "voice_d.wav"], check=True)
        V.render("video_v.mp4")
        music("music_v.wav", D, bpm=120, drop=4.0)
        sfx_mix("music_v.wav", V.sfx, "mix_v.wav", voice="voice_d.wav", music_gain=0.75)
        mux("video_v.mp4", "mix_v.wav", "Promo-Collage-voix-HQ.mp4")

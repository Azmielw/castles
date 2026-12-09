#!/usr/bin/env python3
# ريلز من تسجيلات شاشة حقيقية لمواقع نواة.
#   node rec.js <rec>          ← بيسجّل الموقع وبيكتب rec/<rec>.webm + rec/<rec>.json (علامات زمنية)
#   python3 build.py <video>   ← بيقصّ التسجيل وبيكتب index.html، والكلام بيمشي مع العلامات
import sys, json, subprocess, pathlib
ROOT = pathlib.Path(__file__).resolve().parent
TARGET, END, HOOK = 25.0, 4.8, 2.4   # طول جزء التسجيل المستهدف، طول كرت النهاية، وأقل مدة لجملة البداية (ثواني)

AR = "U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F"
LA = "U+0000-05FF,U+2010-2027"
def face(fam, slug, w):
    return "".join(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url('assets/fonts/{slug}-{s}-{w}-normal.woff2') format('woff2');unicode-range:{r}}}" for s, r in (("arabic", AR), ("latin", LA)))
FONTS = face("El Messiri", "el-messiri", 700) + face("Readex Pro", "readex-pro", 400) + face("Readex Pro", "readex-pro", 700) + face("Baloo", "baloo-bhaijaan-2", 800)

WINE = dict(font="El Messiri", bg="radial-gradient(1100px 1100px at 50% 35%,#8a2450 0%,#4a1028 50%,#1e060d 100%)", ink="#fbf0dc", acc="#e6cc8f", frame="#1a0810", btn="#4a1028")
PLUM = dict(font="El Messiri", bg="radial-gradient(1100px 1100px at 50% 35%,#4b2a63 0%,#2a1338 50%,#120818 100%)", ink="#f6ecff", acc="#f0c36a", frame="#150a1c", btn="#2a1338")
CREAM = dict(font="El Messiri", bg="radial-gradient(1100px 900px at 50% 0%,#f6dbe1 0%,#faf5ef 60%)", ink="#4a1028", acc="#b8325e", frame="#2a1019", btn="#fffdf8")
SKY = dict(font="Baloo", bg="linear-gradient(180deg,#7FD3FF 0%,#BDEBFF 55%,#E9F8FF 100%)", ink="#2A2340", acc="#6A3FE0", frame="#2A2340", btn="#ffffff")
DARK = dict(font="Readex Pro", bg="radial-gradient(1100px 1100px at 50% 30%,#2c343c 0%,#14181C 65%)", ink="#ffffff", acc="#FFC21A", frame="#000000", btn="#14181C")
GREEN = dict(font="Readex Pro", bg="radial-gradient(1100px 1100px at 50% 30%,#0f7a4c 0%,#095534 52%,#053520 100%)", ink="#FAF6F1", acc="#E3C067", frame="#04281a", btn="#063d26")
NABDA_END = ("جاهز خلال 24 ساعة · من 299 ج.م", "اطلبه من الرابط بالبايو", "nabda.nawahcore.org")

# beats: (اسم العلامة بالتسجيل أو "علامة+ثواني"، سطر صغير، سطر كبير)
VIDEOS = {
  "1-nabda-love": dict(rec="nabda-love", **WINE, beats=[
      ("start", "لسا مش عارف شو تهديها؟", "اعملها موقع باسمها"), ("type", "بتكتب تاريخكم…", "وبينفتح القفل"),
      ("intro", "مقدمة بكلامك", "زي مشهد من فيلم"), ("hero", "واسمها بيطلع", "وأغنيتكم شغّالة"),
      ("cards", "كروت بتنقلب", "وكل وحدة سبب"), ("letter", "ورسالتك إلها", "بظرف مختوم"), ("heart", "وخاتمة", "بقلب بينبض")],
      end=("نَبضة", "موقع كامل باسم اللي بتحبه", *NABDA_END)),
  "2-nabda-sorry": dict(rec="nabda-sorry", **PLUM, beats=[
      ("start", "زعلانة منك؟", "راضيها بهالطريقة"), ("type", "موقع إلها لحالها", "بينفتح بتاريخكم"),
      ("intro", "اعتذارك…", "بكلام طالع من القلب"), ("hero", "«سامحيني»", "بأحلى طريقة"),
      ("cards", "وأسباب", "ليش هي أغلى من الزعل"), ("promises", "ووعود منك", "مكتوبة قدامها"), ("heart", "وبالآخر…", "قلبك بين إيديها")],
      end=("نَبضة", "اعتذار ما بينتسى", *NABDA_END)),
  "3-nabda-mom": dict(rec="nabda-mom", **CREAM, beats=[
      ("start", "أمك بتستاهل", "أكثر من بوكيه ورد"), ("type", "موقع كامل إلها", "بينفتح بتاريخكم"),
      ("intro", "وكلام…", "ما بتعرف تقوله بوجهها"), ("hero", "«يا ست الحبايب»", "اسمها بنص الشاشة"),
      ("cards", "وأسباب حبك إلها", "بكروت بتنقلب"), ("letter", "ورسالة منك", "بتبكّيها من الفرحة"), ("heart", "وبتضل عندها", "للأبد")],
      end=("نَبضة", "لأمك، لأبوك، لأختك، لصاحبك", *NABDA_END)),
  "4-nabda-order": dict(rec="nabda-order", **WINE, beats=[
      ("start", "كيف تطلب نَبضة؟", "3 خطوات بس"), ("pricing", "1. اختار الباقة", "من 299 ج.م"),
      ("form", "2. اكتب اسمها", "وتاريخكم"), ("reasons", "واحكيلنا", "ليش بتحبها"),
      ("write", "ما بتعرف تكتب؟", "احنا منكتبها عنك"), ("send", "3. ابعت الطلب", "وبيوصلك خلال 24 ساعة")],
      end=("نَبضة", "أقل من بوكيه ورد… وبتضل للأبد", "لحبيبتك، لأمك، لأختك، لصاحبك", "اطلبها من الرابط بالبايو", "nabda.nawahcore.org")),
  "5-nabta-game": dict(rec="nabta-game", land=True, **SKY, chips=["بدون إعلانات", "بدون اشتراك", "من 4 لـ 9 سنين"], beats=[
      ("start", "طفلك بيحب الجوال؟", "خلّيه يتعلّم وهو بيلعب"), ("run", "بيركض", "وبيجمع نجوم"),
      ("run+6.6", "بيغيّر مساره", "وبيتفادى العقبات"), ("run+12.1", "وفجأة…", "بيطلعله حرف"),
      ("letter", "اللعبة بتسمعه", "وهو بيقول الكلمة"), ("said", "«أحسنت!»", "وبيتعلّم الحركات كمان"),
      ("world2", "وكل حرف", "بعالم جديد")],
      end=("نَبتة", "لعبة الحروف للأطفال من 4 لـ 9 سنين", "جرّبيها ببلاش · الكاملة 10$ مرة وحدة", "الرابط بالبايو", "nabta.nawahcore.org")),
  "6-urturn": dict(rec="urturn", **DARK, beats=[
      ("start", "عندك كافيه أو مطعم؟", "جوال الزبون صار البيجر"), ("st1", "1. الزبون بيمسح الكود", "بدون تطبيق"),
      ("st2", "2. بيكتب", "رقم فاتورته"), ("st3", "3. بيستنى مرتاح", "وشايف كم ضايل"),
      ("st4", "4. الطلب جهز؟", "جواله بيرن وبيهتز"), ("st5", "5. وبعدها", "بيقيّمك على جوجل"), ("price", "أسبوع مجاني", "بدون عقد")],
      end=("UR TURN", "نظام نداء ذكي للكافيهات والمطاعم", "أسبوع مجاني · بدون رسوم تركيب", "جرّبه من الرابط بالبايو", "urturn.nawahcore.org")),
  "7-nawah": dict(rec="nawah", **GREEN, beats=[
      ("start", "عندك فكرة؟", "وما عندك وقت أو تمويل؟"), ("how", "ابعتلنا ياها", "واحنا منبنيها من الصفر"),
      ("model", "وإلك نسبة", "من إيراداتها"), ("trust", "فكرتك محمية", "باتفاقية سرية"),
      ("projects", "أفكار صارت مشاريع", "نَبضة · نَبتة · UR TURN"), ("form", "قدّم فكرتك", "بدون أي تكلفة عليك")],
      end=("نَواة", "أنت النواة… واحنا منكبّرها", "نسبة من الإيرادات · اتفاقية سرية", "قدّم فكرتك من الرابط بالبايو", "nawahcore.org")),
}

def build(name):
    v = VIDEOS[name]; land = v.get("land", False)
    marks = json.load(open(ROOT / f"rec/{v['rec']}.json"))
    assert "error" not in marks, marks["error"]
    t0, t1 = max(0, marks["start"] - 0.1), marks["end"] + 0.3
    speed = round(min(1.45, max(1.0, (t1 - t0) / TARGET)), 3)
    def raw(m):  # "run+6.6" ← العلامة وبعدها بثواني
        k, _, off = m.partition("+"); return marks[k] + float(off or 0)
    # أول لقطة بتتثبّت شوي لو أول حركة بالتسجيل بتيجي قبل ما تنقرا جملة البداية
    hold = round(max(0, HOOK - ((raw(v["beats"][1][0]) - t0) / speed - 0.15)), 2)
    clip_f = ROOT / f"assets/rec/{v['rec']}.mp4"; clip_f.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-to", str(t1), "-i", str(ROOT / f"rec/{v['rec']}.webm"), "-vf", f"setpts=PTS/{speed},tpad=start_mode=clone:start_duration={hold},fps=30",
                    "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-g", "15", "-pix_fmt", "yuv420p", str(clip_f)], check=True)
    RD = round(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(clip_f)])), 2)
    E0 = round(RD - 0.35, 2); TOTAL = round(E0 + END, 2)
    at = lambda m: round(max(0, (raw(m) - t0) / speed - 0.15 + hold), 2)
    fam, wt = v["font"], ("800" if v["font"] == "Baloo" else "700")
    if land: vw = 1036; vh = round(vw * 684 / 1500); box = f"left:{(1080 - vw - 28) // 2}px;top:640px;width:{vw + 28}px;height:{vh + 28}px;border-radius:40px"; vr = 28
    else: vh = 990; vw = round(vh * 780 / 1328); box = f"left:{(1080 - vw - 28) // 2}px;top:556px;width:{vw + 28}px;height:{vh + 28}px;border-radius:66px"; vr = 54
    times = [0.0] + [at(m) for m, *_ in v["beats"][1:]] + [E0]
    bh, bj = "", ""
    for i, (m, s1, s2) in enumerate(v["beats"], 1):
        a, b = times[i - 1], times[i]
        assert b - a >= 1.2, f"{name}: caption {i} ({m}) only {b - a:.2f}s"
        bh += f'<div id="b{i}" class="clip cap" data-start="{a}" data-duration="{round(b - a, 2)}" data-track-index="{i + 2}"><span id="b{i}a" class="in s1">{s1}</span><br><span id="b{i}b" class="in s2" style="font-size:{min(100, round(1750 / len(s2)))}px">{s2}</span></div>\n'
        bj += f'pop("#b{i}a",{a},{{y:40,d:0.3}});pop("#b{i}b",{round(a + 0.12, 2)},{{s:0.6}});'
        if i < len(v["beats"]): bj += f'bye("#b{i}a",{round(b - 0.2, 2)});bye("#b{i}b",{round(b - 0.2, 2)});'
    chips = "".join(f'<span class="chip">{c}</span>' for c in v.get("chips", []))
    t1_, t2_, t3_, t4_, url = v["end"]
    sfx = [("whoosh", 0.0, 0.57, 0.5)] + [("pop", a + 0.1, 0.7, 0.35) for a in times[1:-1]] + [("whoosh", E0 - 0.1, 0.57, 0.5), ("impact-bass-1", E0 + 0.3, 1.8, 0.5), ("sparkle", E0 + 1.6, 1.8, 0.4)]
    audio = f'<audio id="music" class="clip" src="assets/music/bed-long.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="40" data-volume="0.6" data-fade-in="0.3" data-fade-out="1.2"></audio>\n'
    for k, (f, t, d, vol) in enumerate(sfx):
        audio += f'<audio id="s{k}" class="clip" src="assets/sfx/{f}.mp3" data-start="{round(t, 2)}" data-duration="{round(min(d, TOTAL - t), 2)}" data-track-index="{41 + k}" data-volume="{vol}"></audio>\n'
    (ROOT / "index.html").write_text(f"""<!doctype html>
<html lang="ar">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
{FONTS}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; direction:rtl; font-family:'{fam}'; }}
.bg {{ position:absolute; inset:0; background:{v['bg']}; }}
.cap {{ position:absolute; left:40px; width:1000px; top:{360 if land else 296}px; text-align:center; }}
.in {{ display:inline-block; white-space:nowrap; line-height:1.3; }}
.s1 {{ font:{wt} 60px '{fam}'; color:{v['ink']}; opacity:.9; }}
.s2 {{ font:{wt} 100px '{fam}'; color:{v['acc']}; }}
#ph {{ position:absolute; {box}; background:{v['frame']}; box-shadow:0 0 0 3px {v['acc']}55, 0 50px 90px -30px rgba(0,0,0,.65); overflow:hidden; }}
#vid {{ position:absolute; left:14px; top:14px; width:{vw}px; height:{vh}px; border-radius:{vr}px; object-fit:cover; }}
#chips {{ position:absolute; left:0; width:1080px; top:{640 + (vh if land else 0) + 60}px; display:flex; justify-content:center; gap:16px; }}
.chip {{ font:{wt} 40px '{fam}'; color:{v['ink']}; background:rgba(255,255,255,.85); border:3px solid {v['acc']}; border-radius:999px; padding:2px 30px; line-height:1.5; }}
#end {{ position:absolute; inset:0; background:{v['bg']}; }}
#e1 {{ position:absolute; left:0; width:1080px; top:400px; text-align:center; font:{wt} 190px '{fam}'; color:{v['ink']}; line-height:1.3; }}
#e2 {{ position:absolute; left:40px; width:1000px; top:690px; text-align:center; font:{wt} 64px '{fam}'; color:{v['acc']}; line-height:1.4; white-space:nowrap; }}
#e3 {{ position:absolute; left:40px; width:1000px; top:830px; text-align:center; font:{wt} 46px '{fam}'; color:{v['ink']}; opacity:.9; line-height:1.4; white-space:nowrap; }}
#e4w {{ position:absolute; left:0; width:1080px; top:960px; text-align:center; }}
#e4 {{ display:inline-block; font:{wt} 58px '{fam}'; color:{v['btn']}; background:{v['acc']}; border-radius:999px; padding:10px 60px; line-height:1.35; white-space:nowrap; }}
#e5 {{ position:absolute; left:0; width:1080px; top:1100px; text-align:center; font:700 46px 'Readex Pro'; color:{v['ink']}; direction:ltr; }}
#e6 {{ position:absolute; left:0; width:1080px; top:1176px; text-align:center; font:400 34px 'Readex Pro'; color:{v['ink']}; opacity:.75; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
<div class="bg"></div>
<div id="ph"><video id="vid" class="clip" src="assets/rec/{v['rec']}.mp4" data-start="0" data-duration="{RD}" data-track-index="2" muted playsinline></video></div>
{f'<div id="chips">{chips}</div>' if chips else ''}
{bh}<div id="endw" class="clip" data-start="{E0}" data-duration="{round(TOTAL - E0, 2)}" data-track-index="30" style="position:absolute;inset:0"><div id="end"></div>
<div id="e1">{t1_}</div><div id="e2" style="font-size:{min(64, round(1800 / len(t2_)))}px">{t2_}</div><div id="e3" style="font-size:{min(46, round(1800 / len(t3_)))}px">{t3_}</div><div id="e4w"><span id="e4">{t4_}</span></div><div id="e5">{url}</div><div id="e6">{'مشروع من نَواة' if v['rec'] != 'nawah' else 'نَبضة · نَبتة · UR TURN… والجاي فكرتك'}</div></div>
{audio}</div>
<script>
const tl = gsap.timeline({{ paused: true }});
const pop = (s, t, o = {{}}) => tl.fromTo(s, {{ opacity: 0, y: o.y ?? 70, scale: o.s ?? 0.8 }}, {{ opacity: 1, y: 0, scale: 1, duration: o.d ?? 0.42, ease: "back.out(1.7)" }}, t);
const bye = (s, t) => tl.to(s, {{ opacity: 0, y: -50, duration: 0.2, ease: "power2.in" }}, t);
tl.fromTo("#ph", {{ y: 1000, rotation: 6 }}, {{ y: 0, rotation: 0, duration: 0.8, ease: "power3.out" }}, 0);
tl.to("#ph", {{ opacity: 0, duration: 0.3 }}, {round(E0 + 0.2, 2)});
{'tl.fromTo(".chip", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.3, stagger: 0.12 }, 1.0); tl.to("#chips", { opacity: 0, duration: 0.3 }, ' + str(E0) + ');' if chips else ''}
{bj}
tl.fromTo("#end", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35 }}, {E0});
tl.fromTo("#e1", {{ opacity: 0, scale: 1.8 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "power4.in" }}, {round(E0 + 0.25, 2)});
pop("#e2", {round(E0 + 0.7, 2)}, {{ y: 40, d: 0.35 }}); pop("#e3", {round(E0 + 1.05, 2)}, {{ y: 30, d: 0.3 }}); pop("#e4", {round(E0 + 1.4, 2)}, {{ s: 0.5, d: 0.5 }});
pop("#e5", {round(E0 + 1.8, 2)}, {{ y: 20, d: 0.3 }}); pop("#e6", {round(E0 + 2.1, 2)}, {{ y: 20, d: 0.3 }});
tl.to("#e4", {{ scale: 1.07, duration: 0.3, yoyo: true, repeat: 1, ease: "sine.inOut" }}, {round(E0 + 2.6, 2)});
window.__timelines["main"] = tl;
</script>
</body>
</html>
""")
    print(f"built {name}: {TOTAL}s (speed x{speed}, hold {hold}s) beats at {times}")

if __name__ == "__main__":
    build(sys.argv[1])

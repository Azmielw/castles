#!/usr/bin/env python3
# ريلز من تسجيلات شاشة حقيقية لمواقع نواة: python3 build.py <name>  ← بيكتب index.html لهالفيديو
import sys, json, subprocess, pathlib
ROOT = pathlib.Path(__file__).resolve().parent

AR = "U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F"
LA = "U+0000-05FF,U+2010-2027"
def face(fam, slug, w):
    return "".join(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url('assets/fonts/{slug}-{s}-{w}-normal.woff2') format('woff2');unicode-range:{r}}}" for s, r in (("arabic", AR), ("latin", LA)))
FONTS = face("El Messiri", "el-messiri", 700) + face("Tajawal", "tajawal", 700) + face("Readex Pro", "readex-pro", 400) + face("Readex Pro", "readex-pro", 700) + face("Baloo", "baloo-bhaijaan-2", 800)

# كل فيديو: الألوان، الخط، التسجيل، الكلام على الشاشة (بداية، نهاية، صغير، كبير)، وكرت النهاية
VIDEOS = {
  "day1-nabda-demo": dict(
    rec="nabda", land=False, font="El Messiri", bg="radial-gradient(1100px 1100px at 50% 35%,#8a2450 0%,#4a1028 50%,#1e060d 100%)",
    ink="#fbf0dc", acc="#e6cc8f", frame="#2a1019",
    beats=[(0, 4.2, "شو بتحس حبيبتك", "لما تفتح هاد؟"), (4.2, 9.5, "بتكتب تاريخكم…", "وبينفتح القفل"),
           (9.5, 18.5, "وبتشتغل أغنيتكم…", "وكلامك بيظهر سطر سطر"), (18.5, 26.4, "وكل كلمة فيه…", "طالعة من قلبك")],
    end=("نَبضة", "موقع كامل باسم اللي بتحبه", "جاهز خلال 24 ساعة · من 299 ج.م", "اطلبه من الرابط بالبايو", "nabda.nawahcore.org")),
  "day2-nabda-steps": dict(
    rec="nabdasite", land=False, font="El Messiri", bg="radial-gradient(1100px 900px at 50% 0%,#f6dbe1 0%,#faf5ef 60%)",
    ink="#4a1028", acc="#b8325e", frame="#2a1019",
    beats=[(0, 4.5, "هدية عيد الحب", "بـ 3 خطوات بس"), (4.5, 11, "1. اختار الباقة", "وعبّي اسمها وتاريخكم"),
           (11, 18, "2. احكيلنا ليش بتحبها", "أو منكتبها عنك"), (18, 25.8, "3. بيوصلك الرابط", "خلال 24 ساعة")],
    end=("نَبضة", "أقل من بوكيه ورد… وبتضل للأبد", "لحبيبتك، لأمك، لأختك، لصاحبك", "اطلبها من الرابط بالبايو", "nabda.nawahcore.org")),
  "nabta-game": dict(
    rec="nabtaplay", land=True, font="Baloo", bg="linear-gradient(180deg,#7FD3FF 0%,#BDEBFF 55%,#E9F8FF 100%)",
    ink="#2A2340", acc="#8E5CF6", frame="#2A2340",
    beats=[(0, 5, "طفلك بيحب الجوال؟", "خلّيه يتعلّم وهو بيلعب"), (5, 12, "بيركض", "وبيجمع نجوم"),
           (12, 20, "بيطلعله حرف كبير…", "وبيقول الكلمة بصوته"), (20, 27, "بيحل ألغاز", "وبيتنقّل بين العوالم"), (27, 33.5, "عربي · إنجليزي · تهجئة", "بدون إعلانات")],
    end=("نَبتة", "لعبة الحروف للأطفال من 4 لـ 9 سنين", "جرّبيها ببلاش · الكاملة 10$ مرة وحدة", "الرابط بالبايو", "nabta.nawahcore.org")),
  "urturn": dict(
    rec="urturn", land=False, font="Readex Pro", bg="radial-gradient(1100px 1100px at 50% 30%,#2c343c 0%,#14181C 65%)",
    ink="#ffffff", acc="#FFC21A", frame="#000000",
    beats=[(0, 4.5, "عندك كافيه أو مطعم؟", "خلّي جوال الزبون هو البيجر"), (4.5, 11, "الزبون بيمسح الكود", "وبيكتب رقم فاتورته"),
           (11, 18, "أول ما يجهز طلبه…", "جواله بيرن وبيهتز"), (18, 24.6, "بدون تطبيق", "ولا أجهزة بيجر")],
    end=("UR TURN", "نظام نداء ذكي للكافيهات والمطاعم", "عدّاد للوقت المتوقع · تقييم على جوجل", "جرّبه من الرابط بالبايو", "urturn.nawahcore.org")),
  "nawah": dict(
    rec="nawah", land=False, font="Readex Pro", bg="radial-gradient(1100px 1100px at 50% 30%,#0f7a4c 0%,#095534 52%,#053520 100%)",
    ink="#FAF6F1", acc="#E3C067", frame="#063d26",
    beats=[(0, 4.5, "عندك فكرة؟", "احنا منبنيها"), (4.5, 10, "ابعتلنا فكرتك", "من الموقع"),
           (10, 15.5, "منوقّع اتفاقية سرية", "ومندرسها"), (15.5, 23.8, "منبنيها على حسابنا", "وإلك نسبة من الإيرادات")],
    end=("نَواة", "نَبضة · نَبتة · UR TURN… والجاي فكرتك", "بدون أي تكلفة عليك", "قدّم فكرتك من الرابط بالبايو", "nawahcore.org")),
}

def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)]))

def build(name):
    v = VIDEOS[name]
    rec = ROOT / f"assets/rec/{v['rec']}.mp4"
    RD = round(dur(rec), 2)
    END = 5.0
    TOTAL = round(RD + END - 0.4, 2)
    E0 = round(RD - 0.4, 2)  # كرت النهاية بيغطي آخر جزء من التسجيل
    fam = v["font"]
    W_, H_ = [int(x) for x in subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(rec)]).decode().strip().split(",")]
    if v["land"]:
        vw, vh = 1000, round(1000 * H_ / W_)
        box = f"left:{(1080 - vw - 28) // 2}px;top:{720}px;width:{vw + 28}px;height:{vh + 28}px;border-radius:44px"
    else:
        vh = 980; vw = round(vh * W_ / H_)
        box = f"left:{(1080 - vw - 28) // 2}px;top:{560}px;width:{vw + 28}px;height:{vh + 28}px;border-radius:64px"
    beats_html, beats_js = "", ""
    for i, (a, b, s1, s2) in enumerate(v["beats"], 1):
        b = min(b, E0)
        beats_html += f'<div id="b{i}" class="clip cap" data-start="{a}" data-duration="{round(b - a, 2)}" data-track-index="{i + 2}"><span id="b{i}a" class="in s1">{s1}</span><br><span id="b{i}b" class="in s2" style="font-size:{min(100, round(1700 / len(s2)))}px">{s2}</span></div>\n'
        beats_js += f'pop("#b{i}a",{a},{{y:40,d:0.3}});pop("#b{i}b",{a + 0.12},{{s:0.6}});'
        if b < E0:
            beats_js += f'bye("#b{i}a",{round(b - 0.2, 2)});bye("#b{i}b",{round(b - 0.2, 2)});'
    t1, t2, t3, t4, url = v["end"]
    sfx = [("whoosh", 0.0, 0.57, 0.5)] + [("pop", a + 0.1, 0.7, 0.35) for a, *_ in v["beats"][1:] if a < E0] + [("whoosh", E0 - 0.1, 0.57, 0.5), ("impact-bass-1", E0 + 0.3, 1.8, 0.5), ("sparkle", E0 + 1.6, 1.8, 0.4)]
    audio = f'<audio id="music" class="clip" src="assets/music/bed-long.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="30" data-volume="0.45" data-fade-in="0.3" data-fade-out="1.2"></audio>\n'
    for k, (f, at, d, vol) in enumerate(sfx):
        audio += f'<audio id="s{k}" class="clip" src="assets/sfx/{f}.mp3" data-start="{round(at, 2)}" data-duration="{round(min(d, TOTAL - at), 2)}" data-track-index="{31 + k}" data-volume="{vol}"></audio>\n'
    html = f"""<!doctype html>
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
.cap {{ position:absolute; left:60px; width:960px; top:300px; text-align:center; }}
.in {{ display:inline-block; white-space:nowrap; line-height:1.3; }}
.s1 {{ font:700 60px '{fam}'; color:{v['ink']}; opacity:.85; }}
.s2 {{ font:{'800' if fam == 'Baloo' else '700'} 100px '{fam}'; color:{v['acc']}; }}
#ph {{ position:absolute; {box}; background:{v['frame']}; box-shadow:0 50px 90px -30px rgba(0,0,0,.6); overflow:hidden; }}
#vid {{ position:absolute; left:14px; top:14px; width:calc(100% - 28px); height:calc(100% - 28px); border-radius:{'32px' if v['land'] else '52px'}; object-fit:cover; }}
#end {{ position:absolute; inset:0; background:{v['bg']}; }}
#e1 {{ position:absolute; left:0; width:1080px; top:420px; text-align:center; font:{'800' if fam == 'Baloo' else '700'} 190px '{fam}'; color:{v['ink']}; line-height:1.25; }}
#e2 {{ position:absolute; left:60px; width:960px; top:690px; text-align:center; font:700 64px '{fam}'; color:{v['acc']}; line-height:1.4; }}
#e3 {{ position:absolute; left:60px; width:960px; top:900px; text-align:center; font:700 46px '{fam}'; color:{v['ink']}; opacity:.85; line-height:1.4; }}
#e4w {{ position:absolute; left:0; width:1080px; top:1010px; text-align:center; }}
#e4 {{ display:inline-block; font:700 60px '{fam}'; color:{v['frame'] if v['ink'] != '#2A2340' else '#2A2340'}; background:{v['acc']}; border-radius:999px; padding:10px 60px; line-height:1.3; }}
#e5 {{ position:absolute; left:0; width:1080px; top:1140px; text-align:center; font:700 44px 'Readex Pro'; color:{v['ink']}; direction:ltr; }}
#e6 {{ position:absolute; left:0; width:1080px; top:1205px; text-align:center; font:400 34px 'Readex Pro'; color:{v['ink']}; opacity:.7; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
<div class="bg"></div>
<div id="ph"><video id="vid" class="clip" src="assets/rec/{v['rec']}.mp4" data-start="0" data-duration="{RD}" data-track-index="2" muted playsinline></video></div>
{beats_html}<div id="endw" class="clip" data-start="{E0}" data-duration="{round(TOTAL - E0, 2)}" data-track-index="20" style="position:absolute;inset:0"><div id="end"></div>
<div id="e1">{t1}</div><div id="e2" style="font-size:{min(64, round(1750 / len(t2)))}px">{t2}</div><div id="e3" style="font-size:{min(46, round(1750 / len(t3)))}px">{t3}</div><div id="e4w"><span id="e4">{t4}</span></div><div id="e5">{url}</div><div id="e6">{'مشروع من نَواة' if name != 'nawah' else 'أنت النواة… واحنا منكبّرها'}</div></div>
{audio}</div>
<script>
const tl = gsap.timeline({{ paused: true }});
const pop = (s, t, o = {{}}) => tl.fromTo(s, {{ opacity: 0, y: o.y ?? 70, scale: o.s ?? 0.8 }}, {{ opacity: 1, y: 0, scale: 1, duration: o.d ?? 0.42, ease: "back.out(1.7)" }}, t);
const bye = (s, t) => tl.to(s, {{ opacity: 0, y: -50, duration: 0.2, ease: "power2.in" }}, t);
tl.fromTo("#ph", {{ y: 900, rotation: 6 }}, {{ y: 0, rotation: 0, duration: 0.8, ease: "power3.out" }}, 0);
tl.to("#ph", {{ opacity: 0, duration: 0.3 }}, {E0 + 0.2});
{beats_js}
tl.fromTo("#end", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35 }}, {E0});
tl.fromTo("#e1", {{ opacity: 0, scale: 1.8 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "power4.in" }}, {E0 + 0.25});
pop("#e2", {E0 + 0.7}, {{ y: 40, d: 0.35 }}); pop("#e3", {E0 + 1.1}, {{ y: 30, d: 0.3 }}); pop("#e4", {E0 + 1.5}, {{ s: 0.5, d: 0.5 }});
pop("#e5", {E0 + 1.9}, {{ y: 20, d: 0.3 }}); pop("#e6", {E0 + 2.2}, {{ y: 20, d: 0.3 }});
tl.to("#e4", {{ scale: 1.07, duration: 0.3, yoyo: true, repeat: 1, ease: "sine.inOut" }}, {E0 + 2.6});
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
    (ROOT / "index.html").write_text(html)
    print("built", name, TOTAL, "s")

if __name__ == "__main__":
    build(sys.argv[1])

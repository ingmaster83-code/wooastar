# -*- coding: utf-8 -*-
"""우아별 정적 사이트 생성기 — 이달의 밤하늘(달 위상·유성우 극대·행성 충/최대이각·달-행성 접근) 일정.
계산: PyEphem(태양·달·행성 위치). 유성우 극대일은 국제유성기구(IMO) 달력의 일반적인 극대 시기(해마다 ±1일 차이)를 사용하고 극대 밤의 달빛 영향만 계산한다.
출력: _site/ (월별 15개월, 유성우 10종, 행성 7종, 홈, 안내, sitemap). 매월 다시 만들어 15개월이 굴러간다. API 키 불필요.
"""
import datetime as dt, math, shutil, sys

import ephem

from common import *  # noqa

sys.stdout.reconfigure(encoding="utf-8")
TODAY = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=9)).date()
WD = "월화수목금토일"
SEOUL = ("126.978", "37.566")

SHOWERS = [
    dict(slug="quadrantids", name="사분의자리 유성우", m=1, d=3, zhr=80, rad="목동자리", note="극대 시간이 매우 짧아(몇 시간) 한 해에 따라 보이는 양 차이가 큽니다. 새벽 북동쪽 하늘에서 많이 보입니다.", best="새벽 3~5시"),
    dict(slug="lyrids", name="거문고자리 유성우", m=4, d=22, zhr=18, rad="거문고자리", note="봄철 대표 유성우로 개수는 적지만 가끔 밝은 유성이 보입니다. 거문고자리는 자정 이후 동쪽에서 떠오릅니다.", best="자정 이후~새벽"),
    dict(slug="eta-aquariids", name="물병자리 에타 유성우", m=5, d=6, zhr=50, rad="물병자리", note="핼리 혜성이 남긴 먼지에서 생기는 유성우입니다. 남반구에서 더 잘 보이고 한국에서는 새벽 동쪽 낮은 하늘에서 비교적 적게 보입니다.", best="새벽 3~4시"),
    dict(slug="perseids", name="페르세우스자리 유성우", m=8, d=12, zhr=100, rad="페르세우스자리", note="여름 휴가철과 겹쳐 가장 많이 관측되는 유성우입니다. 극대는 보통 8월 12일 밤~13일 새벽입니다.", best="밤 11시~새벽"),
    dict(slug="draconids", name="용자리 유성우", m=10, d=8, zhr=10, rad="용자리", note="해마다 개수 차이가 큰 유성우입니다. 다른 유성우와 달리 초저녁부터 보이는 해가 있습니다.", best="초저녁~밤"),
    dict(slug="orionids", name="오리온자리 유성우", m=10, d=21, zhr=20, rad="오리온자리", note="이 역시 핼리 혜성의 먼지에서 생기는 유성우로 빠르고 밝은 유성이 보이는 편입니다.", best="자정 이후~새벽"),
    dict(slug="taurids", name="황소자리 유성우", m=11, d=5, zhr=5, rad="황소자리", note="개수는 적지만 밝은 불덩이 유성(화구)이 보일 수 있습니다. 남군은 11월 5일 무렵, 북군은 11월 12일 무렵 극대입니다.", best="밤~새벽"),
    dict(slug="leonids", name="사자자리 유성우", m=11, d=17, zhr=15, rad="사자자리", note="빠른 유성이 특징입니다. 사자자리가 떠오르는 자정 이후에 잘 보입니다.", best="자정 이후~새벽"),
    dict(slug="geminids", name="쌍둥이자리 유성우", m=12, d=14, zhr=150, rad="쌍둥이자리", note="연중 가장 활발한 유성우로 꼽히며 초저녁부터 보이기 시작합니다. 추운 날씨에 대비하세요.", best="밤 10시~새벽 2시"),
    dict(slug="ursids", name="작은곰자리 유성우", m=12, d=22, zhr=10, rad="작은곰자리", note="개수가 적은 유성우입니다. 북쪽 하늘에서 한밤중에 조용히 보는 편입니다.", best="새벽"),
]
PLANETS = [
    dict(slug="mercury", name="수성", cls=ephem.Mercury, inner=True, bright="약 -2~+5등급", period=None,
         text="태양에 가장 가까운 행성이라 해 뜨기 직전이나 해 진 직후 지평선 가까이에서 잠깐만 보입니다. 동서로 태양에서 가장 멀어지는 시기(최대이각)가 관측하기 가장 좋습니다.", tip="지평선이 트인 곳에서 해 진 직후(저녁) 또는 해 뜨기 전(새벽)에 찾으세요."),
    dict(slug="venus", name="금성", cls=ephem.Venus, inner=True, bright="약 -4등급(가장 밝음)", period=None,
         text="하늘에서 달 다음으로 밝은 천체 중 하나입니다. 저녁 서쪽 하늘에서는 개밥바라기, 새벽 동쪽 하늘에서는 샛별로 불립니다.", tip="해 진 직후 서쪽, 또는 해 뜨기 전 동쪽 하늘의 가장 밝은 별처럼 보이는 것이 금성입니다."),
    dict(slug="mars", name="화성", cls=ephem.Mars, inner=False, bright="약 -3~+1.8등급", period="약 2년 2개월",
         text="붉은 빛이 나는 행성입니다. 충(지구-태양 반대편에 위치) 무렵 가장 밝고 크게 보이며 충은 약 2년 2개월마다 찾아옵니다.", tip="충 전후 수 주 동안 밤새 붉은 별처럼 보입니다. 쌍안경으로는 둥근 점으로 보이고 표면은 망원경이 필요합니다."),
    dict(slug="jupiter", name="목성", cls=ephem.Jupiter, inner=False, bright="약 -2.9~-1.6등급", period="약 13개월",
         text="태양계에서 가장 큰 행성으로 맨눈에도 매우 밝은 별처럼 보입니다. 충은 약 13개월마다 찾아옵니다.", tip="쌍안경만으로도 갈릴레이 위성 4개를 줄지어 있는 작은 점으로 볼 수 있습니다."),
    dict(slug="saturn", name="토성", cls=ephem.Saturn, inner=False, bright="약 +1~+0등급", period="약 12.5개월",
         text="아름다운 고리로 유명한 행성입니다. 맨눈에는 노란빛이 도는 밝은 별처럼 보이고 충은 약 12.5개월마다 찾아옵니다.", tip="고리를 보려면 배율 30배 이상의 망원경이 필요합니다."),
    dict(slug="uranus", name="천왕성", cls=ephem.Uranus, inner=False, bright="약 +5.7등급", period="약 12.3개월",
         text="맨눈 한계 근처의 어두운 행성입니다. 달이 없는 매우 어두운 하늘이나 쌍안경·망원경이 필요합니다.", tip="성도 앱으로 위치를 확인한 뒤 쌍안경으로 찾아보세요."),
    dict(slug="neptune", name="해왕성", cls=ephem.Neptune, inner=False, bright="약 +7.8등급", period="약 12.2개월",
         text="맨눈으로는 보이지 않고 망원경이 필요한 가장 먼 행성입니다.", tip="성도 앱으로 위치를 확인하고 망원경으로 푸른빛이 도는 작은 점을 찾으세요."),
]
PL = {p["slug"]: p for p in PLANETS}
MOONBODY = ephem.Moon()


def kst(e):
    return ephem.Date(e).datetime() + dt.timedelta(hours=9)


def e_of(d):
    """KST datetime → ephem.Date"""
    return ephem.Date(d - dt.timedelta(hours=9))


def fdt(k, t=True):
    return "%d년 %d월 %d일(%s)%s" % (k.year, k.month, k.day, WD[k.weekday()], (" %02d:%02d" % (k.hour, k.minute)) if t else "")


def window():
    start = dt.date(TODAY.year, TODAY.month, 1)
    y, m = start.year, start.month + 15
    while m > 12:
        y, m = y + 1, m - 12
    return start, dt.date(y, m, 1)


def months(start, end):
    out, y, m = [], start.year, start.month
    while dt.date(y, m, 1) < end:
        out.append((y, m))
        m += 1
        if m > 12:
            y, m = y + 1, 1
    return out


def moon_illum(k):
    MOONBODY.compute(e_of(k))
    return MOONBODY.phase


def moon_phases(start, end):
    out = []
    t = e_of(dt.datetime(start.year, start.month, start.day))
    stop = e_of(dt.datetime(end.year, end.month, end.day))
    fns = (("신월(삭)", ephem.next_new_moon), ("상현", ephem.next_first_quarter_moon), ("보름달", ephem.next_full_moon), ("하현", ephem.next_last_quarter_moon))
    nxt = [(n, f(t)) for n, f in fns]
    while True:
        n, e = min(nxt, key=lambda v: v[1])
        if e > stop:
            break
        out.append(("moon", n, kst(e)))
        f = dict(fns)[n]
        nxt = [(nn, (f(ephem.Date(e + 1)) if nn == n else ee)) for nn, ee in nxt]
    return out


def planet_events(start, end):
    ev = []
    s = dt.datetime(start.year, start.month, start.day) - dt.timedelta(days=40)
    days = (dt.datetime(end.year, end.month, end.day) - s).days + 40
    for p in PLANETS:
        body = p["cls"]()
        prev, series = None, []
        for i in range(days):
            k = s + dt.timedelta(days=i)
            body.compute(e_of(k))
            series.append((k, float(body.elong)))
        for i in range(1, len(series) - 1):
            k, v = series[i]
            if not (dt.datetime(start.year, start.month, start.day) <= k < dt.datetime(end.year, end.month, end.day)):
                continue
            a, c = series[i - 1][1], series[i + 1][1]
            if not p["inner"]:
                if abs(v) > 2.5 and abs(series[i + 1][1]) > 2.5 and v * series[i + 1][1] < 0:
                    ev.append(("planet", p["slug"], "충", k + dt.timedelta(hours=12)))
            else:
                if abs(v) > abs(a) and abs(v) >= abs(c) and abs(v) < 2.0:
                    ev.append(("planet", p["slug"], "동방 최대이각(저녁 하늘)" if v > 0 else "서방 최대이각(새벽 하늘)", k + dt.timedelta(hours=12)))
    return ev


def moon_planet(start, end):
    """달과 행성이 가장 가까워지는 순간(5° 이내) — 한국 시간, 서울 기준 가시성"""
    ev = []
    seoul = ephem.Observer(); seoul.lon, seoul.lat = SEOUL; seoul.elevation = 0
    sun = ephem.Sun()
    s = dt.datetime(start.year, start.month, start.day)
    hours = int((dt.datetime(end.year, end.month, end.day) - s).total_seconds() // 3600)
    for p in PLANETS[:5]:
        body = p["cls"]()
        seps = []
        for h in range(hours):
            k = s + dt.timedelta(hours=h)
            e = e_of(k)
            MOONBODY.compute(e); body.compute(e)
            seps.append(float(ephem.separation(MOONBODY, body)))
        for i in range(1, len(seps) - 1):
            if seps[i] < seps[i - 1] and seps[i] <= seps[i + 1] and math.degrees(seps[i]) < 5:
                k = s + dt.timedelta(hours=i)
                seoul.date = e_of(k); sun.compute(seoul); body.compute(seoul); MOONBODY.compute(seoul)
                vis = math.degrees(float(sun.alt)) < -6 and math.degrees(float(body.alt)) > 5
                ev.append(("conj", p["slug"], "달과 %s 접근(%.1f° 이내)" % (p["name"], math.degrees(seps[i])), k, vis))
    return ev


def shower_events(start, end):
    ev = []
    for sh in SHOWERS:
        for y in range(start.year, end.year + 1):
            peak = dt.datetime(y, sh["m"], sh["d"], 3)
            if dt.datetime(start.year, start.month, start.day) <= peak < dt.datetime(end.year, end.month, end.day):
                night = dt.datetime(y, sh["m"], sh["d"], 3)
                ev.append(("shower", sh["slug"], night, moon_illum(night)))
    return ev


def moon_rating(ill):
    return ("좋음(달빛 약함)", "good") if ill < 25 else (("보통", "mid") if ill < 60 else ("나쁨(달빛 강함)", "bad"))


def line_of(e, with_link=True):
    k = e[0]
    if k == "moon":
        return e[2], "🌙 %s" % e[1]
    if k == "planet":
        p = PL[e[1]]
        return e[3], '🪐 <a href="/planet/%s/">%s</a> %s' % (p["slug"], p["name"], e[2])
    if k == "conj":
        p = PL[e[1]]
        return e[3], '✨ %s%s' % (e[2], "" if e[4] else " (한국에서는 낮이거나 낮게 떠 보기 어려움)")
    sh = next(x for x in SHOWERS if x["slug"] == e[1])
    r = moon_rating(e[3])[0]
    return e[2], '☄️ <a href="/meteor/%s/">%s</a> 극대(달빛 영향 %s)' % (sh["slug"], sh["name"], r)


def table(evs):
    rows = []
    for e in sorted(evs, key=lambda e: line_of(e)[0]):
        k, txt = line_of(e)
        rows.append("<tr><th>%s</th><td>%s</td></tr>" % (fdt(k, e[0] != "shower"), txt))
    return '<div class="tbl-wrap"><table class="tbl"><tr><th>일시(KST)</th><th>일정</th></tr>%s</table></div>' % "".join(rows) if rows else '<p class="lead">이 기간에 정리된 일정이 없습니다.</p>'


def build():
    start, end = window()
    ms = months(start, end)
    mph, pev, cj, sev = moon_phases(start, end), planet_events(start, end), moon_planet(start, end), shower_events(start, end)
    allev = mph + pev + cj + sev
    print("일정", len(allev), "(달 %d, 행성 %d, 근접 %d, 유성우 %d)" % (len(mph), len(pev), len(cj), len(sev)))
    OUT.mkdir(parents=True, exist_ok=True)
    for ch in OUT.iterdir():
        shutil.rmtree(ch) if ch.is_dir() else ch.unlink()

    def in_month(e, y, m):
        k = line_of(e)[0]
        return k.year == y and k.month == m
    # 월별
    for i, (y, m) in enumerate(ms):
        evs = [e for e in allev if in_month(e, y, m)]
        newm = [e[2] for e in mph if e[1] == "신월(삭)" and e[2].year == y and e[2].month == m]
        fullm = [e[2] for e in mph if e[1] == "보름달" and e[2].year == y and e[2].month == m]
        sh = [e for e in sev if in_month(e, y, m)]
        lead = "%d년 %d월 밤하늘 일정입니다." % (y, m)
        if newm:
            lead += " 신월(삭)은 %d일 무렵이라 그 전후가 별 보기 좋습니다." % newm[0].day
        if fullm:
            lead += " 보름달은 %d일 %02d:%02d입니다." % (fullm[0].day, fullm[0].hour, fullm[0].minute)
        if sh:
            lead += " 이달 유성우 극대는 %s입니다." % ", ".join("%s(%d일)" % (next(x for x in SHOWERS if x["slug"] == e[1])["name"], e[2].day) for e in sh)
        nav = ""
        if i > 0:
            nav += '<a class="chip" href="/month/%04d-%02d/">‹ %d월</a> ' % (ms[i - 1][0], ms[i - 1][1], ms[i - 1][1])
        if i < len(ms) - 1:
            nav += '<a class="chip" href="/month/%04d-%02d/">%d월 ›</a>' % (ms[i + 1][0], ms[i + 1][1], ms[i + 1][1])
        body = ['<div class="page-head"><h1>%d년 %d월 밤하늘 일정</h1><p>달 위상·유성우·행성·달과 행성의 접근</p></div>' % (y, m), '<p class="lead">%s</p>' % esc(lead), ad(), table(evs),
                '<div class="chips">%s<a class="chip" href="/meteor/">유성우 전체</a><a class="chip" href="/planet/">행성 전체</a></div>' % nav,
                '<div class="note-box">일정은 천문 계산과 일반 공개 일정(유성우 극대 시기 ±1일)을 정리한 참고용입니다. 날씨와 빛 공해에 따라 실제 관측 여부는 달라집니다. 달 위상은 <a href="https://wooamoon.wooahouse.com">우아달</a>에서 지역별 월출·월몰과 함께 확인하세요.</div>']
        p = "/month/%04d-%02d/" % (y, m)
        write(p, layout(p, "%d년 %d월 밤하늘 일정 - 유성우·행성·달" % (y, m), "%d년 %d월 밤하늘: 달 위상 날짜, 유성우 극대일, 행성 충·최대이각, 달과 행성의 접근을 날짜순으로 정리했습니다." % (y, m), "\n".join(body),
                         [("%d년 %d월에 볼 만한 천문 현상은 무엇인가요?" % (y, m), lead)], [("홈", "/"), ("월별", "/month/"), ("%d년 %d월" % (y, m), p)], coupang=True), "0.8")
    write("/month/", layout("/month/", "월별 밤하늘 일정", "앞으로 15개월 월별 밤하늘 일정(유성우·행성·달 위상).", '<div class="page-head"><h1>월별 밤하늘 일정</h1></div>' + ad() + '<div class="card-grid">%s</div>' % "".join('<a class="card" href="/month/%04d-%02d/"><b>%d년 %d월</b></a>' % (y, m, y, m) for y, m in ms), None, [("홈", "/"), ("월별", "/month/")]), "0.8")
    # 유성우
    for sh in SHOWERS:
        mine = [e for e in sev if e[1] == sh["slug"]]
        nxt = []
        for y in (TODAY.year, TODAY.year + 1, TODAY.year + 2):
            k = dt.datetime(y, sh["m"], sh["d"], 3)
            if k.date() >= TODAY:
                nxt.append((y, k, moon_illum(k)))
            if len(nxt) == 2:
                break
        rows = "".join("<tr><th>%d년 %d월 %d일(%s) 밤~새벽</th><td>%d%%</td><td>%s</td></tr>" % (y, k.month, k.day, WD[k.weekday()], round(ill), moon_rating(ill)[0]) for y, k, ill in nxt)
        body = ['<div class="page-head"><h1>%s 극대 시기와 관측법</h1><p>극대 %d월 %d일 무렵 · 시간당 최대 약 %d개(ZHR)</p></div>' % (esc(sh["name"]), sh["m"], sh["d"], sh["zhr"]), '<p class="lead">%s</p>' % esc(sh["note"]), ad(),
                '<h2 class="group-title">다음 극대와 달빛 영향</h2><div class="tbl-wrap"><table class="tbl"><tr><th>극대(밤~새벽)</th><th>달의 밝은 면</th><th>관측 조건</th></tr>%s</table></div>' % rows,
                '<h2 class="group-title">관측 정보</h2><ul class="lead"><li>복사점(유성이 나오는 것처럼 보이는 곳): %s 방향</li><li>가장 좋은 시간: %s</li><li>시간당 유성 수(ZHR)는 이상적인 어두운 하늘 기준 최대값이라 도시에서는 훨씬 적게 보입니다.</li></ul>' % (esc(sh["rad"]), esc(sh["best"])),
                '<div class="note-box">극대일은 해마다 ±1일 정도 달라질 수 있으며 달이 밝으면 어두운 유성이 가려져 개수가 줄어듭니다. 달이 지평선 아래에 있는 시간대를 노려 보세요.</div>',
                '<div class="chips"><a class="chip" href="/meteor/">유성우 전체</a><a class="chip" href="/guide/">관측 요령</a></div>']
        p = "/meteor/%s/" % sh["slug"]
        faq = [("%s는 언제 가장 많이 보이나요?" % sh["name"], "극대는 매년 %d월 %d일 무렵이며 %s에 잘 보입니다." % (sh["m"], sh["d"], sh["best"])),
               ("%s 시간당 몇 개 보이나요?" % sh["name"], "이상적인 조건에서 시간당 최대 약 %d개(ZHR)입니다. 도시에서는 이보다 훨씬 적게 보입니다." % sh["zhr"])]
        write(p, layout(p, "%s - 극대일·달빛 영향·관측법" % sh["name"], "%s 극대 %d월 %d일 무렵, 시간당 최대 약 %d개. 다음 극대의 달빛 영향과 관측 요령을 정리했습니다." % (sh["name"], sh["m"], sh["d"], sh["zhr"]), "\n".join(body), faq, [("홈", "/"), ("유성우", "/meteor/"), (sh["name"], p)], coupang=True), "0.8")
    write("/meteor/", layout("/meteor/", "유성우 일정 10종 - 극대일과 달빛 영향", "연간 주요 유성우 10종의 극대일, 시간당 개수, 다음 극대의 달빛 영향을 정리했습니다.",
                             '<div class="page-head"><h1>유성우 일정</h1></div>' + ad() + '<div class="tbl-wrap"><table class="tbl"><tr><th>유성우</th><th>극대</th><th>ZHR</th><th>가장 좋은 시간</th></tr>%s</table></div>' % "".join(
                                 '<tr><td><a href="/meteor/%s/">%s</a></td><td>%d월 %d일</td><td>%d</td><td>%s</td></tr>' % (s["slug"], esc(s["name"]), s["m"], s["d"], s["zhr"], esc(s["best"])) for s in SHOWERS), None, [("홈", "/"), ("유성우", "/meteor/")], coupang=True), "0.8")
    # 행성
    for pl in PLANETS:
        mine = [e for e in pev if e[1] == pl["slug"]]
        cjs = [e for e in cj if e[1] == pl["slug"]]
        body = ['<div class="page-head"><h1>%s 관측 일정</h1><p>밝기 %s</p></div>' % (esc(pl["name"]), esc(pl["bright"])), '<p class="lead">%s</p>' % esc(pl["text"]), ad(),
                '<h2 class="group-title">앞으로 15개월 일정</h2>' + table(mine + cjs), '<h2 class="group-title">관측 팁</h2><p class="lead">%s</p>' % esc(pl["tip"]),
                '<div class="chips">%s</div>' % "".join('<a class="chip" href="/planet/%s/">%s</a>' % (o["slug"], o["name"]) for o in PLANETS if o is not pl)]
        p = "/planet/%s/" % pl["slug"]
        nxt = sorted(mine, key=lambda e: e[3])
        faq = [("%s은(는) 언제 가장 잘 보이나요?" % pl["name"], ("다음 %s은(는) %s입니다." % (nxt[0][2], fdt(nxt[0][3], False))) if nxt else "앞으로 15개월 안에는 정리된 충·최대이각이 없습니다. 달과의 접근 일정을 참고하세요.")]
        write(p, layout(p, "%s 관측 일정 - 충·최대이각·달과 접근" % pl["name"], "%s의 앞으로 15개월 관측 일정(충·최대이각·달과의 접근)과 관측 팁을 정리했습니다." % pl["name"], "\n".join(body), faq, [("홈", "/"), ("행성", "/planet/"), (pl["name"], p)], coupang=True), "0.8")
    write("/planet/", layout("/planet/", "행성 관측 일정 - 수성·금성·화성·목성·토성", "육안 행성 5개와 천왕성·해왕성의 충·최대이각 일정을 확인하세요.", '<div class="page-head"><h1>행성 관측 일정</h1></div>' + ad() + '<div class="card-grid">%s</div>' % "".join('<a class="card" href="/planet/%s/"><b>%s</b><span>%s</span></a>' % (p["slug"], p["name"], esc(p["bright"])) for p in PLANETS), None, [("홈", "/"), ("행성", "/planet/")]), "0.8")
    # 홈
    horizon = dt.datetime(TODAY.year, TODAY.month, TODAY.day) + dt.timedelta(days=90)
    up = [e for e in allev if dt.datetime(TODAY.year, TODAY.month, TODAY.day) <= line_of(e)[0] < horizon and e[0] != "moon"]
    cur = "/month/%04d-%02d/" % (TODAY.year, TODAY.month)
    body = ['<div class="hero"><h1>이번 달 밤하늘엔 무슨 일이?</h1><p>유성우·행성·달과 행성의 접근을 날짜순으로 정리한 천체 일정</p></div>', ad(),
            '<h2 class="group-title">앞으로 90일 주요 일정</h2>' + table(up), '<p><a class="chip" href="%s">이번 달 일정 전체 보기</a></p>' % cur,
            '<h2 class="group-title">유성우</h2><div class="card-grid">%s</div>' % "".join('<a class="card" href="/meteor/%s/"><b>%s</b><span>극대 %d월 %d일</span></a>' % (s["slug"], esc(s["name"]), s["m"], s["d"]) for s in SHOWERS[:6]),
            '<h2 class="group-title">행성</h2><div class="card-grid">%s</div>' % "".join('<a class="card" href="/planet/%s/"><b>%s</b><span>%s</span></a>' % (p["slug"], p["name"], esc(p["bright"])) for p in PLANETS[:5])]
    faq = [("유성우는 어떻게 보나요?", "어두운 곳에서 하늘이 넓게 보이는 자리에 누워 20분 이상 어둠에 눈을 적응시키세요. 달이 지평선 아래에 있는 시간대가 가장 좋습니다."),
           ("일정은 얼마나 정확한가요?", "달 위상·행성 충·최대이각은 천문 계산이고, 유성우 극대일은 일반적인 극대 시기(±1일)입니다. 날씨와 빛 공해는 반영하지 않았습니다."),
           ("망원경이 꼭 필요한가요?", "유성우와 밝은 행성(금성·목성·화성·토성)은 맨눈으로도 볼 수 있습니다. 토성의 고리, 천왕성·해왕성은 쌍안경이나 망원경이 필요합니다.")]
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "우아별", "url": BASE + "/"}]
    write("/", layout("/", "이달의 밤하늘 일정 - 유성우·행성·달 | 우아별", "이번 달과 앞으로 90일의 유성우 극대, 행성 충·최대이각, 달과 행성의 접근을 날짜순으로 확인하세요.", "\n".join(body), faq, None, "website", ld), "1.0")
    body = ['<div class="page-head"><h1>별 보는 방법</h1></div>', ad(),
            '<h2 class="group-title">관측 준비</h2><ul class="lead"><li>도시 불빛에서 멀고 하늘이 넓게 트인 곳을 고르세요.</li><li>휴대폰 화면은 어둡게(또는 붉은 빛 모드)로 줄이고 눈이 어둠에 적응할 때까지 20분 이상 기다리세요.</li><li>겨울 관측은 방한 준비를 충분히 하고 돗자리나 접이식 의자를 챙기세요.</li></ul>',
            '<h2 class="group-title">달빛과 날씨</h2><ul class="lead"><li>달이 밝은 날은 어두운 유성이 가려집니다. 달이 지평선 아래에 있는 시간대를 노리세요.</li><li>구름 예보를 확인하고, 시간대별로 맑아지는 때를 보세요.</li></ul>',
            '<div class="note-box">이 사이트는 천문 일정을 정리한 참고 자료입니다. 어두운 곳에서는 안전(발밑, 차량, 야생동물)에 유의하세요.</div>']
    write("/guide/", layout("/guide/", "별 보는 방법 - 관측 준비와 요령", "유성우·행성 관측 준비, 달빛과 날씨 확인 요령을 정리했습니다.", "\n".join(body), None, [("홈", "/"), ("이용 안내", "/guide/")]), "0.4")
    write("/about/", layout("/about/", "계산 방법", "우아별 일정 계산 방법", '<div class="page-head"><h1>계산 방법</h1></div><p class="lead">달 위상·행성 충·최대이각·달과 행성의 접근은 천문 계산 라이브러리(PyEphem)로 구한 값이며 한국 표준시(KST)로 표시합니다. 충은 하루 단위로 찾은 근사 시각이고 달과 행성의 접근은 1시간 간격 계산 중 가장 가까운 시각입니다. 유성우 극대일은 국제유성기구의 일반적인 극대 시기를 사용하며 해마다 ±1일 정도 차이가 날 수 있습니다. 월별 표는 매달 갱신해 앞으로 15개월을 제공합니다. 지역별 월출·월몰은 우아달, 일출·일몰은 우아일출에서 확인하세요.</p>', None, [("홈", "/"), ("계산 방법", "/about/")]), "0.3")
    write("/privacy/", layout("/privacy/", "개인정보처리방침", "우아별 개인정보처리방침", '<div class="page-head"><h1>개인정보처리방침</h1></div><p class="lead">우아별은 회원가입·로그인 없이 이용하며 개인정보를 수집하지 않습니다. 사이트 개선을 위해 Google Analytics를 사용하고, 광고 게재를 위해 Google AdSense와 쿠팡 파트너스를 사용하며 이 과정에서 쿠키가 사용될 수 있습니다.</p>', None, [("홈", "/"), ("개인정보처리방침", "/privacy/")]), sitemap=False)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    for nf in ROOT.glob("naver*.html"):
        shutil.copy(nf, OUT / nf.name)
    urls = "".join("<url><loc>%s%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>" % (BASE, q(p), TODAY.isoformat(), pr) for p, pr in WRITTEN)
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>\n' % urls, encoding="utf-8")
    (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % BASE, encoding="utf-8")
    (OUT / "CNAME").write_text("wooastar.wooahouse.com\n", encoding="utf-8")
    (OUT / "404.html").write_text(layout("/404.html", "페이지를 찾을 수 없습니다", "요청한 페이지를 찾을 수 없습니다.", '<div class="page-head"><h1>페이지를 찾을 수 없습니다</h1></div><div class="chips"><a class="chip" href="/">홈으로</a><a class="chip" href="/meteor/">유성우</a></div>', None, None, noindex=True), encoding="utf-8")
    print("페이지", len(WRITTEN), "(sitemap)")


if __name__ == "__main__":
    build()

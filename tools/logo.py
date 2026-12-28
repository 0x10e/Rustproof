"""İkonu ve açılış animasyonunu üretir: python tools/logo.py

Logo: ortada bar, çevresinde plakanın dört dilimi; iki eksende de simetrik. Tek çizimden uygulama ikonu,
bildirim ikonu, açılış (AnimatedVectorDrawable) ve web sürümünün ikonu ile açılışı çıkar.
"""
import math, re, sys, pathlib
sys.stdout.reconfigure(encoding='utf8')
KOK = pathlib.Path(__file__).resolve().parent.parent
RES = KOK / 'app/src/main/res/drawable'
KIRMIZI, BEYAZ = '#D3231C', '#FFFFFF'
O = 54  # 108'lik tuvalin ortası

def yuvarla(seg, c):
    """Saat yönünde giden, c kadar içeri çekilmiş kenarları dışa taşır, köşeleri c yarıçapla yuvarlar."""
    def dis(s, p):
        if s[0] == 'L':
            (x, y), (u, v) = s[1], s[2]; l = math.hypot(u - x, v - y); n = ((v - y) / l, -(u - x) / l)
        else:
            q, r = s[4]; l = math.hypot(p[0] - q, p[1] - r); k = 1 if s[5] else -1; n = (k * (p[0] - q) / l, k * (p[1] - r) / l)
        return p[0] + n[0] * c, p[1] + n[1] * c
    t = lambda p: '%.2f,%.2f' % p
    o = 'M' + t(dis(seg[0], seg[0][1]))
    for i, s in enumerate(seg):
        a, b = dis(s, s[2]), dis(seg[(i + 1) % len(seg)], s[2])
        r = 0 if s[0] == 'L' else s[3] + (c if s[5] else -c)
        o += 'L' + t(a) if s[0] == 'L' else f'A{r:.2f},{r:.2f} 0 0,{s[5]} {t(a)}'
        if math.hypot(a[0] - b[0], a[1] - b[1]) > .02: o += f'A{c:.2f},{c:.2f} 0 0,1 {t(b)}'
    return o + 'Z'

def cokgen(P, c):
    L = []
    for (x, y), (u, v) in zip(P, P[1:] + P[:1]):
        l = math.hypot(u - x, v - y); L.append((x - (v - y) / l * c, y + (u - x) / l * c, u - x, v - y))
    o = []
    for a, b in zip(L[-1:] + L[:-1], L):
        t = ((b[0] - a[0]) * b[3] - (b[1] - a[1]) * b[2]) / (a[2] * b[3] - a[3] * b[2]); o.append((a[0] + t * a[2], a[1] + t * a[3]))
    return yuvarla([('L', p, q) for p, q in zip(o, o[1:] + o[:1])], c)

def isaret(bar=10, boy=56, ara=2.6, R=25, r=13, c=2):
    """Logonun beş parçası: ortada bar, çevresinde plakanın dört dilimi. İki eksende de simetrik."""
    x0, y0, A, B = bar / 2 + ara + c, ara / 2 + c, R - c, r + c; k = lambda q, u: math.sqrt(q * q - u * u)
    def dilim(sx, sy):
        t = lambda x, y: (O + sx * x, O - sy * y); m = (O, O)
        a, b, e, f = t(x0, k(A, x0)), t(k(A, y0), y0), t(k(B, y0), y0), t(x0, k(B, x0))
        if sx * sy > 0: return yuvarla([('A', a, b, A, m, 1), ('L', b, e), ('A', e, f, B, m, 0), ('L', f, a)], c)
        return yuvarla([('A', b, a, A, m, 1), ('L', a, f), ('A', f, e, B, m, 0), ('L', e, b)], c)
    w, h = bar / 2, boy / 2
    return [cokgen([(O - w, O - h), (O + w, O - h), (O + w, O + h), (O - w, O + h)], c)] + [dilim(x, y) for x, y in ((1, 1), (1, -1), (-1, -1), (-1, 1))]

def plaka(n=6, R=34, r=12.5, ara=3, c=2):
    """Uygulamadaki dolan plakanın dilimleri."""
    A, B = R - c, r + c; out = []
    off = lambda q: math.degrees(math.asin((ara / 2 + c) / q))
    p = lambda q, t: (O + q * math.sin(math.radians(t)), O - q * math.cos(math.radians(t)))
    for i in range(n):
        a, b = i * 360 / n, (i + 1) * 360 / n
        P = [p(A, a + off(A)), p(A, b - off(A)), p(B, b - off(B)), p(B, a + off(B))]
        out.append(yuvarla([('A', P[0], P[1], A, (O, O), 1), ('L', P[1], P[2]), ('A', P[2], P[3], B, (O, O), 0), ('L', P[3], P[0])], c))
    return out

daire = lambda r: f'M{O - r},{O}a{r},{r} 0 1,1 {2 * r},0a{r},{r} 0 1,1 {-2 * r},0Z'
NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'
NOT = '<!-- tools/logo.py üretir, elle değiştirme -->\n'
yol = lambda d, f=BEYAZ, ek='': f'<path {ek}android:fillColor="{f}" android:pathData="{d}"/>'

LOGO, DILIM = isaret(), plaka()
# Açılışın zamanı (ms): dilimler sırayla dolar, plaka kapanır, bar iner, logonun dilimleri yerine oturur.
SURE = 860
PARCA = [('d%d' % i, d, KIRMIZI, i * 50, 190, .7, 0) for i, d in enumerate(DILIM)]
PARCA += [('p', daire(34), KIRMIZI, 370, 120, 1, 0)]
PARCA += [('h%d' % i, d, BEYAZ, 430 + i * 50, 220, 1 if i == 0 else .7, -12 if i == 0 else 0) for i, d in enumerate(LOGO)]

def orta(d):
    n = [tuple(map(float, q)) for q in re.findall(r'(-?[\d.]+),(-?[\d.]+)(?=[LAZ])', d)]
    return sum(a for a, _ in n) / len(n), sum(b for _, b in n) / len(n)

def acilis():
    v, hedef = '', ''
    an = lambda ad, a, b, t, s, e: f'<objectAnimator android:propertyName="{ad}" android:startOffset="{t}" android:duration="{s}" android:valueFrom="{a}" android:valueTo="{b}" android:valueType="floatType" android:interpolator="{e}"/>'
    for ad, d, renk, t, s, k, dy in PARCA:
        x, y = (O, O) if ad == 'p' else orta(d); yer = '@android:interpolator/decelerate_cubic'
        g = f'android:pivotX="{x:.2f}" android:pivotY="{y:.2f}" ' + (f'android:scaleX="{k}" android:scaleY="{k}" ' if k != 1 else '') + (f'android:translateY="{dy}" ' if dy else '')
        v += f'<group android:name="g{ad}" {g}>' + yol(d, renk, f'android:name="{ad}" android:fillAlpha="0" ') + '</group>\n'
        ic = ''.join(an(q, k, 1, t, s, '@android:interpolator/overshoot') for q in ('scaleX', 'scaleY')) if k != 1 else ''
        if dy: ic += an('translateY', dy, 0, t, s, yer)
        if ic: hedef += f'<target android:name="g{ad}"><aapt:attr name="android:animation"><set android:ordering="together">{ic}</set></aapt:attr></target>\n'
        hedef += f'<target android:name="{ad}"><aapt:attr name="android:animation">{an("fillAlpha", 0, 1, t, round(s * .5), "@android:interpolator/linear")}</aapt:attr></target>\n'
    return f'{NOT}<animated-vector {NS} xmlns:aapt="http://schemas.android.com/aapt">\n<aapt:attr name="android:drawable"><vector android:width="288dp" android:height="288dp" android:viewportWidth="108" android:viewportHeight="108">\n{v}</vector></aapt:attr>\n{hedef}</animated-vector>\n'

if __name__ == '__main__':
    vek = lambda b, w, h, ic: f'{NOT}<vector {NS} android:width="{b}dp" android:height="{b}dp" android:viewportWidth="{w}" android:viewportHeight="{h}">\n{ic}\n</vector>\n'
    P5 = '\n'.join(map(yol, LOGO))
    yaz = lambda p, s: (p.write_text(s, encoding='utf8', newline='\n'), print(p.relative_to(KOK), len(s)))
    yaz(RES / 'ic_fg.xml', vek(108, 108, 108, P5))
    yaz(RES / 'ic_notif.xml', vek(24, 58, 58, f'<group android:translateX="-25" android:translateY="-25">{P5}</group>'))
    yaz(RES / 'splash.xml', acilis())
    beyaz = f'<path fill="#fff" d="{"".join(LOGO)}"/>'
    yaz(KOK / 'web/icon.svg', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="20 20 68 68"><circle cx="54" cy="54" r="34" fill="{KIRMIZI.lower()}"/>{beyaz}</svg>\n')
    w = ''.join(f'<path class="{"ab"[k != 1] if not dy else "c"}" style="animation-delay:{t}ms;animation-duration:{s}ms" fill="{"#fff" if r == BEYAZ else r.lower()}" d="{d}"/>' for ad, d, r, t, s, k, dy in PARCA)
    h = KOK / 'web/index.html'; s = h.read_text(encoding='utf8')
    y = re.sub(r'(<!--logo-->).*?(<!--/logo-->)', lambda m: m[1] + f'<svg viewBox="0 0 108 108" aria-hidden="true">{w}</svg>' + m[2], s, flags=re.S)
    if y != s: h.write_text(y, encoding='utf8', newline='\n' if '\r\n' not in s else None); print('web/index.html açılışı yenilendi')

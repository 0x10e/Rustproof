"""Hazır programların verisi: python tools/program/build.py

Uygulama (assets/programlar.json) ve web (web/programlar.js) aynı dosyayı okur. Hareket adları
kütüphanede yoksa ya da ağırlığı yazılmamışsa durur.
"""
import json, pathlib, re, sys
sys.stdout.reconfigure(encoding='utf8')
KOK = pathlib.Path(__file__).resolve().parents[2]
LIB = {m['a']: m for m in json.loads((KOK / 'app/src/main/assets/hareketler.json').read_text(encoding='utf8'))}
S = lambda t: [x.strip() for x in t.split('|') if x.strip()]

# Hareket yuvaları. Sıra tercih sırası; şablondaki 0, 1, 2 haftanın ayrı günlerinde ayrı hareket seçer.
# yer: salon, dambil (dambıl ve sehpa), vucut (vücut ağırlığı ve barfiks barı). _yeni: yeni başlayanın listesi.
YUVA = {
 'yatay_itis': dict(salon='Bench press|Dambıl bench press|Makinede göğüs press', dambil='Dambıl bench press|Yerde dambıl press', vucut='Şınav|Ayaklar yüksekte şınav', vucut_yeni='Eller yüksekte şınav|Diz üstünde şınav'),
 'egimli_itis': dict(salon='Eğimli dambıl press|Eğimli bench press|Makinede eğimli press', dambil='Eğimli dambıl press|Nötr tutuş eğimli press', vucut='Ayaklar yüksekte şınav|Şınav', vucut_yeni='Diz üstünde şınav|Eller yüksekte şınav'),
 'fly': dict(salon='Cable fly|Pec deck|Alt makara fly', dambil='Dambıl fly|Eğimli dambıl fly', vucut=''),
 'dikey_itis': dict(salon='Omuz press|Dambıl omuz press|Makinede omuz press', salon_yeni='Dambıl omuz press|Makinede omuz press', dambil='Dambıl omuz press|Arnold press', vucut='Pike şınav', vucut_yeni=''),
 'yan_omuz': dict(salon='Yana açış|Kablo yana açış|Makinede yana açış', dambil='Yana açış|Oturarak yana açış', vucut='Pike şınav', vucut_yeni='Duvarda kol kaydırma|Yüzüstü W kaldırma'),
 'arka_omuz': dict(salon='Face pull|Ters pec deck|Kablo arka omuz açış', dambil='Arka omuz açış|Yüzüstü arka omuz açış', vucut=''),
 'dikey_cekis': dict(salon='Barfiks|Lat pulldown|Nötr tutuş lat pulldown', salon_yeni='Lat pulldown|Nötr tutuş lat pulldown|Destekli barfiks', dambil='Göğüs destekli row|Çift dambıl row', vucut='Barfiks|Ters tutuş barfiks|Nötr tutuş barfiks', vucut_yeni='Ters row|Ters row|Aktif asılma'),
 'yatay_cekis': dict(salon='Barbell row|Cable row|Göğüs destekli row|Makinede row', salon_yeni='Cable row|Makinede row|Göğüs destekli row', dambil='Tek kol dambıl row|Çift dambıl row|Göğüs destekli row', vucut='Ters row', vucut_yeni='Ters row|Ters row|Ters kar meleği'),
 'squat': dict(salon='Squat|Ön squat|Hack squat', salon_yeni='Squat|Leg press|Goblet squat', dambil='Goblet squat|Dambıl squat', vucut='Split squat|Vücut ağırlığı squat', vucut_yeni='Vücut ağırlığı squat|Split squat'),
 'kalca': dict(salon='Romanian deadlift|Hip thrust|Deadlift', dambil='Dambıl Romanian deadlift|Dambıl deadlift', vucut='Tek bacak glute bridge|Köprüde yürüyüş', vucut_yeni='Glute bridge|Tek bacak glute bridge'),
 'bacak2': dict(salon='Leg press|Bulgar split squat|Yürüyerek lunge', salon_yeni='Leg press|Lunge|Step up', dambil='Bulgar split squat|Geri lunge|Step up', dambil_yeni='Geri lunge|Step up', vucut='Yana lunge|Split squat', vucut_yeni='Split squat|Yana lunge'),
 'on_izo': dict(salon='Leg extension|Tek bacak extension', dambil='Step up', vucut='Duvarda oturuş'),
 'arka_izo': dict(salon='Leg curl|Oturarak leg curl', dambil='Tek bacak hip thrust|Tek bacak glute bridge', vucut='Köprüde yürüyüş|Tek bacak glute bridge'),
 'baldir': dict(salon='Calf raise|Oturarak calf raise', dambil='Dambıl calf raise', vucut='Vücut ağırlığı calf raise'),
 'biceps': dict(salon='Barbell curl|Eğimli dambıl curl|Hammer curl', salon_yeni='Dambıl curl|Hammer curl', dambil='Dambıl curl|Hammer curl|Eğimli dambıl curl', vucut=''),
 'triceps': dict(salon='Triceps pushdown|Baş üstü kablo extension|Skull crusher', dambil='Baş üstü dambıl extension|Dambıl skull crusher', vucut='Dar şınav|Elmas şınav', vucut_yeni=''),
 'karin': dict(salon='Kablo crunch|Asılarak diz çekme|Plank', salon_yeni='Plank|Ölü böcek|Ters crunch', dambil='Ters crunch|Plank|Yatarak bacak kaldırma', vucut='Asılarak diz çekme|Plank|Yatarak bacak kaldırma', vucut_yeni='Plank|Ölü böcek|Ters crunch'),
}
# Vücut ölçüsünün değiştirdiği yuvalar. Bölünmeyi değil, yalnızca hareketi değiştirir.
BEDEN = {
 'uzunbacak': dict(salon=dict(squat='Hack squat|Leg press')),
 'uzunkol': dict(salon=dict(yatay_itis='Dambıl bench press|Makinede göğüs press|Bench press')),
 'kisakol': dict(salon=dict(kalca='Romanian deadlift|Hip thrust|Trap bar deadlift')),
 'agir': dict(salon=dict(dikey_cekis='Lat pulldown|Nötr tutuş lat pulldown|Destekli barfiks'), vucut=dict(yatay_itis='Eller yüksekte şınav|Diz üstünde şınav', egimli_itis='Diz üstünde şınav|Eller yüksekte şınav', dikey_cekis='Ters row|Ters row|Aktif asılma', biceps='', triceps='', dikey_itis='', yan_omuz='Duvarda kol kaydırma|Yüzüstü W kaldırma')),
}
# Ağrıyan yeri zorlayan, programa konmayan hareketler ve boşalan yuvaya gelenler. Karşılığı olmayan yuva atlanır.
KACIN = dict(
 diz='Squat|Ön squat|Hack squat|Goblet squat|Dambıl squat|Vücut ağırlığı squat|Leg press|Split squat|Bulgar split squat|Lunge|Geri lunge|Yürüyerek lunge|Yana lunge|Step up|Leg extension|Tek bacak extension|Duvarda oturuş',
 bel='Squat|Ön squat|Kutu squat|Deadlift|Trap bar deadlift|Romanian deadlift|Dambıl Romanian deadlift|Dambıl deadlift|Barbell row|Çift dambıl row|Omuz press|Calf raise|Kablo crunch|Ters crunch|Yatarak bacak kaldırma|Asılarak diz çekme',
 omuz='Bench press|Dar tutuş bench press|Dambıl bench press|Eğimli bench press|Eğimli dambıl press|Şınav|Ayaklar yüksekte şınav|Dar şınav|Elmas şınav|Pike şınav|Cable fly|Alt makara fly|Pec deck|Dambıl fly|Eğimli dambıl fly|Omuz press|Dambıl omuz press|Arnold press|Makinede omuz press|Yana açış|Oturarak yana açış|Kablo yana açış|Makinede yana açış|Barfiks|Ters tutuş barfiks|Nötr tutuş barfiks|Destekli barfiks|Lat pulldown|Aktif asılma|Asılarak diz çekme|Eğimli dambıl curl|Baş üstü kablo extension|Baş üstü dambıl extension|Skull crusher')
YEDEK = {
 'yatay_itis': dict(salon='Nötr tutuş dambıl press', dambil='Nötr tutuş dambıl press', vucut='Eller yüksekte şınav|Diz üstünde şınav'),
 'egimli_itis': dict(salon='Nötr tutuş eğimli press', vucut='Diz üstünde şınav|Eller yüksekte şınav'),
 'yan_omuz': dict(salon='Duvarda kol kaydırma|Yüzüstü W kaldırma', dambil='Duvarda kol kaydırma|Yüzüstü W kaldırma', vucut='Duvarda kol kaydırma|Yüzüstü W kaldırma'),
 'dikey_cekis': dict(vucut='Ters row'),
 'squat': dict(salon='Leg press|Kutu squat', dambil='Goblet squat|Dambıl hip thrust', vucut='Vücut ağırlığı hip thrust'),
 'kalca': dict(salon='Glute bridge|Tek bacak glute bridge', dambil='Dambıl hip thrust|Glute bridge'),
 'bacak2': dict(salon='Tek bacak hip thrust|Glute bridge', dambil='Tek bacak glute bridge|Glute bridge', vucut='Glute bridge'),
 'karin': dict(salon='Ölü böcek|Yan plank', dambil='Ölü böcek|Yan plank', vucut='Ölü böcek|Yan plank'),
}
# Bir günün hareketleri: yuva, seçenek, rol (m ana, s ikincil, i tek eklem). En sondaki ilk elenir.
G = lambda ad, renk, t: dict(ad=ad, renk=renk, y=t.split())
# Aynı gün ya da ertesi gün kalça menteşesi (squat, deadlift) varsa eğilerek row yerine destekli row gelir: bel iki kez yorulmasın.
TUM = [G('Tüm vücut A', 'RED', 'squat0m yatay_itis0m yatay_cekis1m kalca0s biceps0i karin0i yan_omuz0i'),
       G('Tüm vücut B', 'BLUE', 'kalca1m dikey_cekis0m yatay_itis1m dikey_itis0s bacak20s baldir0i triceps0i arka_omuz0i'),
       G('Tüm vücut C', 'YELLOW', 'squat1m egimli_itis0m yatay_cekis0m arka_izo0i yan_omuz1i karin1i biceps1i')]
UST = [G('Üst vücut A', 'RED', 'yatay_itis0m yatay_cekis1m dikey_itis0s dikey_cekis0s yan_omuz0i triceps0i biceps0i'),
       G('Üst vücut B', 'BLUE', 'dikey_cekis1m egimli_itis0m yatay_cekis0s fly0i yan_omuz1i biceps1i triceps1i arka_omuz0i')]
ALT = [G('Alt vücut A', 'YELLOW', 'squat0m kalca0m arka_izo0i karin0i bacak20s baldir0i'),
       G('Alt vücut B', 'GREEN', 'squat1m kalca1m arka_izo1i baldir1i bacak21s karin1i on_izo0i')]
IT = [G('İtiş A', 'RED', 'yatay_itis0m egimli_itis0s yan_omuz0i triceps0i triceps1i'),
      G('İtiş B', 'RED', 'egimli_itis1m dikey_itis0m yan_omuz1i triceps1i fly0i')]
CEK = [G('Çekiş A', 'BLUE', 'dikey_cekis0m yatay_cekis1m arka_omuz0i biceps0i biceps2i'),
       G('Çekiş B', 'BLUE', 'yatay_cekis0m dikey_cekis1m arka_omuz1i biceps1i yatay_cekis2s')]
BAC = [G('Bacak A', 'YELLOW', 'squat0m kalca0m arka_izo0i karin0i bacak20s baldir0i'),
       G('Bacak B', 'YELLOW', 'squat1m kalca1m arka_izo1i baldir1i on_izo0i bacak21s karin1i')]
GOGUS = G('Göğüs + Triceps', 'RED', 'yatay_itis0m egimli_itis0s triceps0i fly0i triceps1i yatay_itis1s')
SIRT = G('Sırt + Biceps', 'BLUE', 'dikey_cekis0m yatay_cekis1m biceps0i arka_omuz0i yatay_cekis2s biceps2i dikey_cekis1s')
OMUZ = G('Omuz + Kol', 'GREEN', 'dikey_itis0m yan_omuz0i arka_omuz1i karin0i biceps1i triceps2i yan_omuz1i')
ARN = [G('Göğüs + Sırt', 'RED', 'yatay_itis0m dikey_cekis0m egimli_itis0s yatay_cekis1s fly0i yatay_cekis2s'),
       G('Omuz + Kol', 'GREEN', 'dikey_itis0m yan_omuz0i biceps0i triceps0i arka_omuz0i biceps1i triceps1i')]
ARN6 = [G('Göğüs + Sırt A', 'RED', 'yatay_itis0m dikey_cekis0m egimli_itis0s yatay_cekis1s fly0i'), G('Omuz + Kol A', 'GREEN', 'dikey_itis0m yan_omuz0i biceps0i triceps0i arka_omuz0i'),
        G('Göğüs + Sırt B', 'RED', 'egimli_itis1m dikey_cekis1m yatay_itis1s yatay_cekis2s fly1i'), G('Omuz + Kol B', 'GREEN', 'dikey_itis1m yan_omuz1i biceps1i triceps1i arka_omuz1i')]
IT3 = G('İtiş', 'RED', 'yatay_itis0m dikey_itis0s egimli_itis0s yan_omuz0i triceps0i triceps1i')
BOL = G('Bacak', 'YELLOW', 'squat0m kalca0m bacak20m arka_izo0i baldir0i on_izo0i')
CEK3 = G('Çekiş', 'BLUE', 'dikey_cekis0m yatay_cekis1m yatay_cekis2s arka_omuz0i biceps0i biceps2i')
GUC = [G('Squat günü', 'RED', 'squat0m=Squat yatay_itis0m=Bench_press yatay_cekis1s karin0i'),
       G('Deadlift günü', 'BLUE', 'kalca2m=Deadlift dikey_itis0m=Omuz_press dikey_cekis0s karin1i'),
       G('Bench günü', 'YELLOW', 'yatay_itis0m=Bench_press squat1s yatay_cekis2s arka_izo0i triceps0i biceps0i')]
GUC4 = [G('Squat günü', 'RED', 'squat0m=Squat kalca0s bacak20s karin0i'), G('Bench günü', 'BLUE', 'yatay_itis0m=Bench_press yatay_cekis1s dikey_itis1s triceps0i'),
        G('Deadlift günü', 'YELLOW', 'kalca2m=Deadlift bacak21s arka_izo0i karin1i'), G('Press günü', 'GREEN', 'dikey_itis0m=Omuz_press yatay_itis0s=Dar_tutuş_bench_press dikey_cekis0s biceps0i')]
TUR = [
 dict(id='tum', ad='Tüm vücut', not_='Her gün bütün vücut. Az günü olan için en verimlisi.', gun={2: TUM[:2], 3: TUM}),
 dict(id='ustalt', ad='Üst / alt', not_='Bir gün üst, bir gün alt vücut. 4 günde her kas iki kez.', gun={2: [UST[0], ALT[0]], 4: [UST[0], ALT[0], UST[1], ALT[1]]}),
 dict(id='icb', ad='İtiş / çekiş / bacak', not_='İten kaslar, çeken kaslar ve bacak ayrı günlerde.', gun={3: [IT3, CEK3, BAC[0]], 6: [IT[0], CEK[0], BAC[0], IT[1], CEK[1], BAC[1]]}),
 dict(id='karma', ad='Üst / alt + itiş / çekiş / bacak', not_='İkisinin karışımı. Haftada beş gün için.', gun={5: [UST[0], ALT[0], IT[1], CEK[1], BAC[1]]}),
 dict(id='bolge', ad='Bölgesel', not_='Her gün bir iki kas. Az sıklık, uzun antrenman.', gun={4: [GOGUS, SIRT, BOL, OMUZ], 5: [GOGUS, SIRT, BAC[0], OMUZ, BAC[1]]}),
 dict(id='arnold', ad='Göğüs sırt / bacak / omuz kol', not_='Karşıt kaslar aynı gün. Yoğun, deneyim ister.', gun={3: [ARN[0], BAC[0], ARN[1]], 6: [ARN6[0], BAC[0], ARN6[1], ARN6[2], BAC[1], ARN6[3]]}),
 dict(id='guc', ad='Güç', not_='Squat, bench, deadlift ve press üzerine kurulu.', gun={3: GUC, 4: GUC4}),
]
# Set ve tekrar: hedef -> rol -> [yeni, orta, ileri] set, tekrar
SEMA = dict(kas=dict(m=[[3, 3, 4], 8], s=[[2, 3, 3], 10], i=[[2, 3, 3], 12]), guc=dict(m=[[3, 4, 5], 5], s=[[2, 3, 3], 8], i=[[2, 2, 3], 10]), form=dict(m=[[2, 3, 3], 8], s=[[2, 3, 3], 12], i=[[2, 2, 3], 15]))
# İlk antrenman ağırlığı: vücut ağırlığının katı [yeni, orta, ileri]. Bilerek düşük; dambılda tek elin ağırlığı.
KAT = {}
for satir in '''.3 .45 .65: Bench press
.35 .6 .85: Squat
.28 .45 .65: Ön squat
.45 .7 1: Deadlift|Trap bar deadlift
.3 .5 .75: Romanian deadlift
.35 .65 1: Hip thrust
.3 .5 .75: Kutu squat
.15 .25 .4: Dambıl hip thrust
.2 .3 .42: Omuz press
.25 .4 .55: Eğimli bench press
.28 .45 .6: Barbell row
.13 .2 .3: Dambıl bench press|Yerde dambıl press|Nötr tutuş dambıl press
.11 .18 .27: Eğimli dambıl press|Nötr tutuş eğimli press
.09 .15 .22: Dambıl omuz press|Arnold press
.05 .08 .12: Yana açış|Oturarak yana açış|Arka omuz açış|Yüzüstü arka omuz açış
.07 .11 .16: Dambıl fly|Eğimli dambıl fly
.15 .25 .37: Tek kol dambıl row
.12 .2 .3: Çift dambıl row|Göğüs destekli row
.15 .25 .35: Goblet squat|Dambıl Romanian deadlift
.12 .2 .3: Dambıl squat|Dambıl calf raise
.17 .3 .42: Dambıl deadlift
.08 .15 .23: Bulgar split squat|Lunge|Geri lunge|Yürüyerek lunge|Step up|Tek bacak Romanian deadlift
.07 .11 .16: Dambıl curl|Eğimli dambıl curl|Hammer curl
.1 .17 .25: Baş üstü dambıl extension
.05 .09 .13: Dambıl skull crusher
.13 .22 .32: Barbell curl
.15 .25 .35: Triceps pushdown
.12 .2 .3: Baş üstü kablo extension
.07 .12 .18: Cable fly|Alt makara fly
.25 .4 .55: Pec deck
.3 .45 .65: Makinede göğüs press
.25 .4 .55: Makinede eğimli press
.18 .28 .4: Makinede omuz press
.04 .06 .09: Kablo yana açış|Kablo arka omuz açış
.12 .2 .3: Makinede yana açış|Ters pec deck
.12 .2 .28: Face pull
.35 .5 .68: Lat pulldown|Nötr tutuş lat pulldown
.35 .5 .65: Cable row|Makinede row
.6 1 1.6: Leg press
.3 .5 .8: Hack squat
.25 .4 .6: Leg extension
.12 .2 .3: Tek bacak extension
.2 .32 .45: Leg curl|Oturarak leg curl
.35 .6 .9: Calf raise
.25 .45 .7: Oturarak calf raise
.2 .32 .45: Kablo crunch
.6 .45 .25: Destekli barfiks
.25 .4 .55: Dar tutuş bench press
.1 .18 .26: Skull crusher'''.splitlines():
    k, ad = satir.split(': ')
    for a in S(ad): KAT[a] = [float(x) for x in k.split()]

# Boş bar (20 kg) bile ağır gelecekse yerine geçen hareketler.
HAFIF = {'Bench press': 'Dambıl bench press|Makinede göğüs press', 'Eğimli bench press': 'Eğimli dambıl press|Makinede eğimli press', 'Dar tutuş bench press': 'Triceps pushdown|Baş üstü kablo extension', 'Omuz press': 'Dambıl omuz press|Makinede omuz press',
 'Squat': 'Goblet squat|Leg press', 'Ön squat': 'Goblet squat|Leg press', 'Barbell row': 'Göğüs destekli row|Cable row|Makinede row', 'Romanian deadlift': 'Dambıl Romanian deadlift|Glute bridge', 'Deadlift': 'Dambıl deadlift|Dambıl Romanian deadlift', 'Trap bar deadlift': 'Dambıl deadlift|Dambıl Romanian deadlift', 'Hip thrust': 'Glute bridge|Tek bacak glute bridge', 'Kutu squat': 'Glute bridge|Tek bacak glute bridge'}
# Az günde aynı kasa az sıra geldiği için ana harekete bir set eklenir (orta düzey).
EK_SET = 3
YER = dict(tum=['salon', 'dambil', 'vucut'], ustalt=['salon', 'dambil', 'vucut'], icb=['salon', 'dambil'], karma=['salon', 'dambil'], bolge=['salon', 'dambil'], arnold=['salon', 'dambil'], guc=['salon'])

def coz(t):
    m = re.fullmatch(r'(\w+?)(\d)([msi])(?:=(\w+))?', t, re.U); y, n, r, a = m.groups(); return ':'.join([y, n, r] + ([a.replace('_', ' ')] if a else []))

if __name__ == '__main__':
    yuva = {k: {g: S(t) for g, t in v.items()} for k, v in YUVA.items()}
    beden = {k: {g: {y: S(t) for y, t in d.items()} for g, d in v.items()} for k, v in BEDEN.items()}
    tur = [dict(id=t['id'], ad=t['ad'], n=t['not_'], yer=YER[t['id']], gun={str(n): [dict(ad=d['ad'], renk=d['renk'], y=[coz(x) for x in d['y']]) for d in g] for n, g in t['gun'].items()}) for t in TUR]
    adlar = {a for v in yuva.values() for l in v.values() for a in l} | {a for v in beden.values() for d in v.values() for l in d.values() for a in l} | {x.split(':')[3] for t in tur for g in t['gun'].values() for d in g for x in d['y'] if x.count(':') > 2}
    hafif = {k: S(v) for k, v in HAFIF.items()}; adlar |= {a for l in hafif.values() for a in l} | {'Tempolu yürüyüş', 'Açık hava yürüyüşü'}; assert all(k in KAT for k in hafif)
    kacin = {k: S(v) for k, v in KACIN.items()}; yedek = {k: {g: S(t) for g, t in v.items()} for k, v in YEDEK.items()}; adlar |= {a for l in kacin.values() for a in l} | {a for v in yedek.values() for l in v.values() for a in l}
    yok = [a for a in adlar if a not in LIB]; agsiz = [a for a in adlar if a in LIB and a not in KAT and LIB[a]['q'] != 'Vücut ağırlığı' and LIB[a]['k'] != 'kardiyo']
    assert not yok and not agsiz, (yok, agsiz)
    assert all(x.split(':')[0] in yuva for t in tur for g in t['gun'].values() for d in g for x in d['y'])
    es = {}
    for l in (pathlib.Path(__file__).parent / 'esanlam.txt').read_text(encoding='utf8').splitlines():
        if ':' in l and l[0] != '#':
            a, e = l.split(':', 1); assert a.strip() in LIB, a
            for x in e.split(','): es[x.strip()] = a.strip()
    soz, sinif, yazim = {}, {}, {}
    for l in (pathlib.Path(__file__).parent / 'sozcuk.txt').read_text(encoding='utf8').splitlines():
        if not l.strip() or l[0] == '#': continue
        a, e = l.split(':', 1); a = a.strip()
        if a[0] == '~':
            for x in e.split(','): yazim[x.strip()] = a[1:]
            continue
        if a[0] == '@':
            for x in e.split(): sinif[x] = a[1:]
            continue
        for x in [a, *e.split(',')]:
            x = x.strip()
            if not x or x == '-': continue
            v = '' if a == '-' else a
            if soz.setdefault(x, v) != v: sys.exit(f'sozcuk.txt: {x} iki yerde: {soz[x]}, {v}')
    s = json.dumps(dict(soz=soz, sinif=sinif, yazim=yazim, ek=EK_SET, yuva=yuva, beden=beden, tur=tur, sema={h: {k: dict(set=v[0], tekrar=v[1]) for k, v in x.items()} for h, x in SEMA.items()}, kat=KAT, hafif=hafif, kacin=kacin, yedek=yedek, es=es), ensure_ascii=False, separators=(',', ':'))
    (KOK / 'app/src/main/assets/programlar.json').write_text(s, encoding='utf8'); (KOK / 'web/programlar.js').write_text('window.PROGRAMLAR=' + s + ';\n', encoding='utf8')
    print(len(adlar), 'hareket,', len(es), 'eş ad,', len(s), 'bayt')

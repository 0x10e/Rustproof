<div align="center">

<img src="web/icon.svg" width="88" alt="">

# Rustproof

**Yaptığın her set plakanı doldurur. Kaçırdığın gün plakan paslanır.**

Android için ücretsiz, reklamsız, hesapsız antrenman takibi.

[**İndir**](https://github.com/0x10e/Rustproof/releases/latest) · [Neler var](#neler-var) · [Kurulum](#kurulum) · [Geliştirme](#geliştirme) · [English](#english)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/afis-koyu.webp">
  <img src="docs/afis-acik.webp" width="100%" alt="Squat, bench press, barfiks, Romanian deadlift ve omuz press yapan karakterler. Çalışan kaslar kırmızı.">
</picture>

</div>

## Neler var

<table>
<tr>
<td width="33%"><img src="docs/antrenman.webp" alt="Antrenman ekranı: set tamamlandıkça plaka doluyor"></td>
<td width="33%"><img src="docs/hareket.webp" alt="Hareket sayfası: karakter her yönden dönüyor"></td>
<td width="33%"><img src="docs/kutuphane.webp" alt="Hareket kütüphanesinde arama"></td>
</tr>
<tr>
<td valign="top"><b>Plakanı doldur.</b> Her set bir dilim. Antrenman bitince plaka senin olur. Kaçırırsan ertesi gün paslanır, o gün telafi edersen temizlenir.</td>
<td valign="top"><b>Her yönden bak.</b> Karakteri parmağınla çevir, yavaşlat, ileri geri sar. Çalışan kas kırmızı, yardımcı kas açık kırmızı.</td>
<td valign="top"><b>679 hareket.</b> Hepsi canlandırmalı, adım adım anlatımlı. Türkçe ya da İngilizce adıyla ara, kasa ve ekipmana göre süz.</td>
</tr>
</table>

- **Program kurar.** Yaşına, boyuna, kilona, hedefine, ekipmanına, vaktine ve ağrıyan yerine göre önerir. Hazır türlerden seçebilir ya da kendin kurabilirsin.
- **Yazdığın programı okur.** Yapıştır ya da fotoğrafını çek. Fotoğraf telefonda okunur, bir yere gönderilmez.
- **Güç ve kas farkını gösterir.** Haftada ve ayda kaç kilo fark attığını toplamda, hareket hareket ve kas kas görürsün.
- **Hatırlatır.** Antrenman, kreatin, protein, tartı ve kendi eklediklerin.
- **Türkçe ve İngilizce.** Ekranlar, hareket adları ve anlatımlar iki dilde. Telefonun diline uyar, ayarlardan değişir.
- **Beyaz ve siyah tema**, gerçek salon sesleri, titreşim, rekorlar, vücut kitle indeksi, yedek alma.

## Kurulum

1. [Son sürümden](https://github.com/0x10e/Rustproof/releases/latest) `Rustproof.apk` dosyasını telefona indir.
2. Dosyaya dokun. Telefon sorarsa tarayıcına "bilinmeyen uygulama yükleme" izni ver.

Android 12 ve üstü, 64 bit ARM telefon gerekir. Yeni sürüm çıkınca uygulama kendisi haber verir.

Telefona kurmadan denemek için depoyu indirip `web/index.html` dosyasını tarayıcıda açman yeter. O sürümde bildirim ve boydan fotoğrafla ölçme yok.

## Gizlilik

Kayıtların yalnızca telefonunda durur. Hesap, reklam ve izleme yok.

Uygulama internete tek bir şey için çıkar: günde en çok bir kez GitHub'daki son sürümün numarasına bakar. Bu sırada kayıtların gönderilmez. Ayarlardan kapatabilirsin. İndirme yalnızca sen isteyince başlar; dosyanın özeti ve imzası tutmazsa kurulmaz. Kodu [`Update.kt`](app/src/main/java/com/rustproof/app/Update.kt) içinde.

Yazı ve duruş tanıma için kullanılan ML Kit telefonda çalışır. Kullanım istatistiği göndermesini sağlayan servis uygulamadan çıkarıldı.

## Uyarı

Hareketler ve anlatımlar bir antrenör ya da doktor tarafından kontrol edilmedi. Ağrı yapan hareketi bırak. Yanlış gördüğün bir şey olursa [bildir](https://github.com/0x10e/Rustproof/issues).

## Geliştirme

Kotlin ve Jetpack Compose. JDK 21 ve Android SDK 37 gerekir.

```sh
./gradlew :app:assembleRelease             # app/build/outputs/apk/release/app-release.apk
./gradlew :app:testDebugUnitTest           # testler, ekran görüntüleri .shots/ içine
./gradlew :app:connectedDebugAndroidTest   # 3B çizim ve tanıma, açık emülatörde
node tools/program/dene.js                 # yazılan adların eşleşmesi, web tarafı
```

Kendi derlediğin APK senin anahtarınla imzalanır, bu yüzden buradan indirilenin üstüne kurulmaz.

<details>
<summary><b>Hareket eklemek</b></summary>

Python 3 ile `numpy`, `scipy` ve `pillow`, küçük resimler için Chrome gerekir.

1. `tools/library/data/*.txt` içine üç satır ekle: `ad|İngilizcesi|kas|yardımcı kaslar|ekipman|birim|kalıp`, adımlar ` / ` ile ayrılmış, `! dikkat`. İngilizcesini aynı adlı dosyayla `data/en` içine yaz.
2. Kalıplar `anims.py`, `anims2.py` ve `anims3.py`, makineler `makine.py` içinde. Uygun olan yoksa yenisini yaz.
3. Üret ve denetle:

```sh
python tools/library/hizli.py                      # bir saniyelik ilk bakış
python tools/library/build.py                      # metinler ve hareket verisi
python tools/karakter/kucuk.py                     # listedeki küçük resimler
python tools/karakter/bak.py a.jpg "Squat" "0,.5,1,1:90" 4    # kare kare bak (an:açı)
python tools/karakter/saglik.py "Squat"            # beden kendi içine ya da yere giriyor mu
python tools/karakter/denetle.py 3 "Squat"         # ekipman bedenin içinden geçiyor mu
python tools/karakter/arakare.py                   # kareler arasında eklem kopuyor mu
python tools/karakter/gorunur.py                   # çalışan kas hareketin kendi bakışından görünüyor mu
```

İnsanların kullandığı başka adları `tools/program/esanlam.txt` içine yaz, sonra `python tools/program/build.py`.
</details>

<details>
<summary><b>Dosyalar</b></summary>

- `Model.kt` bütün kurallar, yan etkisiz. `Store.kt` kayıt. `Reminders.kt` alarmlar. `Fx.kt` ses ve titreşim. `Update.kt` sürüm denetimi. `*Screen.kt` ekranlar.
- `Library.kt`, `LibraryScreen.kt` hareket kütüphanesi. `Names.kt` yazılan adı kütüphanedekine bağlar.
- `Builder.kt` program önerisi, `PlanText.kt` yazılmış programı anlama, `Scan.kt` fotoğraf. Web karşılığı `web/kur.js`; kurallar değişirse ikisi birlikte değişmeli.
- `tools/library/body.py` eklemli manken. `tools/karakter` bedeni mankenin pozlarına giydirir. Beden MakeHuman'dan, kas bölgeleri BodyParts3D'nin gerçek kaslarından Blender'da çıkar; düzenlenebilir hali `tools/karakter/blender/karakter.blend`.
- `Body.kt` ve `web/uc.js` aynı veriyi aynı gölgelendiriciyle çizer, `LibraryTest` ikisinin aynı kaldığını denetler. Dosya biçimleri `uc.js` başında.
- `tools/program` hazır programlar ve eş adlar, `tools/logo.py` ikon ve açılış, `tools/make_sounds.py` sesler, `tools/dil` İngilizce sözlük, `tools/readme` bu sayfadaki canlandırmalar.
</details>

## Lisans

Kod [MIT](LICENSE). İçindeki başka eserler kendi lisanslarıyla gelir, tam liste [NOTICE.md](NOTICE.md) içinde: MakeHuman bedeni (CC0), BodyParts3D kasları (CC BY 4.0), Archivo yazı tipi (OFL) ve CC0 ses kayıtları.

---

## English

Rustproof is a free workout tracker for Android 12+, with no ads and no account. It speaks English and Turkish: it follows your phone, and you can switch in the settings.

Every set fills a slice of a weight plate. Finish the workout and the plate is yours; skip it and the plate rusts. It has 679 animated exercises you can rotate, slow down and scrub, each with step by step instructions. It builds programs from your age, height, weight, schedule, goal, equipment and any painful areas, reads a program you paste or photograph (on the device), shows how many kilos you gained per week and month for each exercise and muscle, and sends reminders for training, creatine, protein and weigh-ins.

Your data stays on the phone. The only network request is a version check against GitHub, at most once a day, which you can turn off.

Get the APK from [Releases](https://github.com/0x10e/Rustproof/releases/latest), or open `web/index.html` in a browser. The code is MIT; see [NOTICE.md](NOTICE.md) for bundled third-party work.

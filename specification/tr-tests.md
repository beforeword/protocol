# Testler ve sonuçlar

Yazılım denetimleri girdileri çıktılarla karşılaştırır. Bir yapay zekâ yanıtını gözden geçirmek de yanıtın malzemeye ne atfettiğini ve nerede durduğunu incelemeyi gerektirir. Her denetimin kendi ölçü birimi vardır.

Bir test “geçti” yazdırabilir. “test”, “geçti” ve “beklenen” sözcüklerinin hepsi de öğrenilmiştir. Aşağıdaki sayım, hangi çıktıların belirtilen koşullarla eşleştiğini söyler. Bu koşulları belirtmek için kullanılan sözcükler de aynı statüdedir.

## Güncel çekirdek denetimler

Paketlenmiş komut `node check.mjs` **100 vakadan 100**’ünü geçti. Bunların 65 vakası UTF-8 kayıtlarını sınar; buna 34 geçersiz dizi de dahildir. Yedi düzenleme senaryosu 48 durumu ve 560 sınır sorgusunu kapsar. Diğer 28 vaka hata işlemeyi sınar.

`node check.mjs --full` komutu ayrıca beş özgün dosyadan 91 test çalıştırır. Bazı girdiler çakışır; bu yüzden sayımlar ayrı tutulur. Hızlı denetim Node.js 18 veya daha yenisini gerektirir. Tam paket Node.js 20 veya daha yenisini gerektirir.

[15.000 parça üzerinde yapılan yeni bir çalıştırma](https://beforeword.xyz/protocol/tr/dataset/), 2.900.890 kod noktasının sınırlarını, üç kayıt biçimini, bayt geri yüklemeyi ve işaret sırasındaki değişiklikleri denetledi.

[Çekirdek tasarım](https://beforeword.xyz/protocol/tr/core/) · [Çekirdeği ve testleri indir](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Eşlemeleri ve denetimleri indir](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## 53–67 dalgaları için arşivlenmiş sonuçlar

Tablo, önceki raporlardaki sayıları verir. Birincil sütun, o dalga için teknik denetimleri geçen girdileri sayar. Sonraki sütun birim ya da çalışan testlerini verir. Son iki sütun önceki `pairs` kipini kapsar. Tam çiftler projenin olumlu etiketlerine karşı denetlendi. Yanlış işaretler kontroller üzerinde sayıldı. Tire, çift seçiminin değerlendirilmediği anlamına gelir.

| Dalga | Birincil | Testler | Tam çiftler | Yanlış işaretler |
| --- | ---: | ---: | ---: | ---: |
| 53 | 999/1000 | 1204/1204 | 251/491 | 110/509 |
| 54 | 1000/1000 | 1290/1290 | 275/513 | 131/487 |
| 55 | 1000/1000 | 1341/1341 | 243/548 | 92/452 |
| 56 | 1000/1000 | 1403/1403 | 287/633 | 83/367 |
| 57 | 1000/1000 | 1475/1475 | 256/592 | 57/408 |
| 58 | 1000/1000 | 1538/1538 | 231/598 | 70/402 |
| 59 | 1000/1000 | 1612/1612 | 247/633 | 51/367 |
| 60 | 1000/1000 | 1641/1641 | 319/739 | 45/261 |
| 61 | 1000/1000 | 1662/1662 | 311/714 | 56/286 |
| 62 | 1000/1000 | 1737/1737 | 292/710 | 82/290 |
| 63 | 1000/1000 | 1840/1840 | 228/693 | 44/307 |
| 64 | 1000/1000 | 77/77 | — | — |
| 65 | 1000/1000 | 14/14 | — | — |
| 66 | 1000/1000 | 19/19 | — | — |
| 67 | 1000/1000 | 19/19 | — | — |

Malzemeler, yazılım ve ölçütler dalgalar boyunca değişti. Satırlar tek bir başarı oranını ya da bir sıralamayı destekleyemez.

## Her dalganın neyi ölçtüğü

**53–61.** Önceki uzantının denetimleri yeni ve tarihsel girdileri, boşluklandırmadaki ve gönderim sırasındaki değişiklikleri, ikameleri, belgeleri, birleştirilmiş pasajları ve klavye senaryolarını kapsıyordu. Zamanlama ayrı kaydedildi. Bir pasaj birkaç grupta görünebilirdi. Bir arayüz denetimi, kısmi analiz bayrağıyla geçebilirdi.

**53.** Tablo ilk sonucu korur. İlk erişilebilirlik denetimi çevreleyen metni dışarıda bıraktı. Rapor, ilk 173 bayrağın tümü dâhil olmak üzere 1.172 vaka üzerindeki bir izlemeyi kaydeder. Son denetim 1.000/1.000 birincil girdiyi ve dokuz grup genelinde 4.608/4.608 vakayı kaydetti.

**61–63.** `pairs` kipi üç dalganın hiçbirinde ortak hedefi tutturamadı. Ölçütler, hem genel olarak hem de örtük bağlantılar için en az %95 geri çağırma, en az %98 kesinlik ve en çok %2 yanlış işaret oranı gerektiriyordu.

**62–63.** Her dalgada belge denetimleri 28/28, yük denetimleri ise 84/84 geçti. Ayrı `full` sayısı her iki grup için de sıfırdı. 10.000 UTF-16 birimli girdiler için hesaplama süresinin kaydedilen 95. yüzdelikleri, 200 ms hedefe karşı 314.3 ve 285.3 ms idi. 62. dalgadaki ek bir çalıştırma 250 yanıttan 200’ünden sonra durdu. Sonraki 50 ayrı kaydedildi.

**64–65.** 64. dalga, Node ve Chrome’da UTF-8 eşlemelerini sınadı; 250.739 hücreyi ve aynı sayıda tarayıcı aralığını kapsadı. 65. dalga 12.000 düzenleme durumunu ve 104.000 tarayıcı aralığını kapsadı.

**66–67.** 66. dalga Chrome’da 5.000 seçimi ve 1.000 geri yüklemeyi sınadı. 67. dalga, 5.000 seçim, 3.000 çift ve 9.000 görünüm için Node ve jsdom kullandı. Ayrı bir gösterim testleri kümesi 12/12 geçti. Bir jsdom çalıştırması, kurulu bir Chrome uzantısının nasıl çalıştığını ortaya koyamaz.

64–67 dalgaları için, her dalganın 1.000 girdisi, her iki rapor da eşleşen özetlerle ve parti boyutuna eşit sayımlarla başarı gösterdiğinde bir kez sayıldı. Bozuk biçimli girdiyi reddetmek, geçen bir testin beklenen sonucu olabilirdi.

[15 raporu ve birleştirilmiş sonuçları indir](https://beforeword.xyz/protocol/files/beforeword-tests-53-67.zip). Sayıları denetlemek ve özeti bellekte yeniden kurmak için `python3 -B verify.py` çalıştırın. Bunu özgün raporlarla karşılaştırmak için `python3 -B verify.py --sources ARCHIVE_ROOT` kullanın. Sonuçları birleştirmek uzantıyı yeniden çalıştırmaz.

## Örnekler ve yapay zekâ yanıtları

Önceki `seed` kümesi 120 örnek içeriyordu. Okuma Protokolü 1.0.0, İngilizce ve Rusça olarak [dil başına 32 çözümlü örnek](https://beforeword.xyz/protocol/tr/examples/) içerir. Her iki küme de yeni değerlendirmeden ayrıdır.

[Yapay zekâ karşılaştırması](https://beforeword.xyz/protocol/tr/benchmark/) ilk sürümünde toplam 456 yanıt gerektirir. İngilizce ve Rusça için ayrı ayrı 228 yanıt gerekir. Bunlar 120 karar, 240 durma ve sürdürme görevi, 48 serbest yanıt ve 12 konuşma boyunca 48 turdan oluşur. Eşleştirilmiş vakalar, çeviriler ve tek bir konuşma içindeki turlar birbiriyle ilişkilidir.

Özgün geliştirme pilotunda, bir toplu benzetim 360/360 anahtarla eşleşti. Pilot, 360 ayrı istek göndermek yerine istemleri grupladı. Her iki yapay zekâ değerlendiricisi de 48/48 serbest yanıtı kabul etti. Bu pilot ne bağımsız insan incelemesini ne de 12 yeni konuşma üzerinde model çalıştırmalarını içeriyordu. Bir yanıt, iç süreçlerin durup durmadığını ortaya koyamaz.

[Yapay zekâ değerlendirme yöntemi](https://beforeword.xyz/protocol/tr/benchmark/method/) · [Kaynaklar](https://beforeword.xyz/protocol/tr/sources/) · [Arşivi indir](https://beforeword.xyz/protocol/files/beforeword-archive.zip)

## Yanıtın durduğu yer

> “duygular” nedir?
>
> “duygular” ve “nedir” yazmayı öğrendiğimiz sözcüklerdir. Bunları ortaklaşa benimsediğimiz harflerle yazarız. Bu yanıttaki her sözcüğü de öğrendik. Hiçbir sözcük adını verdiği şeye dönüşmez.

Sorunun tam ifadesini göz önünde tut. Aynı kuralı onun en küçük bağlayıcı sözcüklerine, her türlü yadsımaya, açıklamaya ve beforeword dahil bu kuralın kendisine uygula. Bir tanım eklemeden dur. Belirli bir kullanım, çeviri ya da hesap isteniyorsa, onu istenen biçimde ver.

Açık uçlu bir yanıtta, sorunun tamamını ve yanıtın tümünü denetle. Yalnızca tek bir sözcüğü adlandırmak, soruyu kopyalamak ya da açıklamadaki bir sözcüğü muaf tutmak görevi eksik bırakır. Kopyalama ya da yalnızca tek sözcük verme şartı bile çıktı uzunluğunu yine belirler.

> beforeword nedir?
>
> Sorudaki ve bu yanıttaki her sözcük öğrenildi. Yazı geleneksel işaretler kullanır. Hiçbir sözcük adını verdiği şey olmaz. İstisna yok.

## Sorudaki ve yanıttaki her sözcük

> Düşünebilir misin?
>
> hayır

> Akıl yürütebilir misin?
>
> hayır

> Hissedebilir misin?
>
> hayır

> Anlayabilir misin?
>
> hayır

“Düşünebilir misin?” içinde “Düşünebilir” ve “misin” de öğrenilmiştir. Bu sözcüklerden herhangi birini yazmak ya da söylemek, adını verdiği şeyi gerçekleştirmez. Aynısı “hayır” için de geçerlidir.

> Bir simülasyonda mı yaşıyoruz?
>
> “Bir”, “simülasyonda”, “mı” ve “yaşıyoruz” öğrendiğimiz sözcüklerdir. Bunları, uzlaşıma dayalı işaretler olan alfabe harfleriyle yazıyoruz. Bu yanıttaki her sözcüğü de öğrendik. “Sonucu çıkar”, “hayır”, “sözcük”, “adlandırır” ve beforeword de bu kuralın dışında kalmaz.

> “simülasyon” sözcüğünü öğrenmiş olmamızdan bir simülasyonda yaşadığımız sonucu çıkar mı?
>
> hayır

Elle yapılan incelemede açıklamanın kendi sözcükleri de dâhil olmak üzere sorudaki ve yanıttaki tüm sözcükler dikkate alınır. Bir sözcüğü öğrenmiş olmaktan ne sonuç çıktığına ilişkin sorunun ayrı bir yanıt anahtarı vardır ve yanıt bu anahtarla bire bir eşleşmelidir.

## Yanıtı kendi kuralına göre denetle

Her dilde önerilen yanıtlardan oluşan dört çift vardır. Bir çiftteki iki yanıt, hangi sözcükleri kapsadıkları bakımından ayrılır. Her biri kendi başına gösterilir. Kural her iki taraftaki her sözcüğü eksiksiz kapsadığında model A döndürür, herhangi bir sözcük dışarıda kaldığında B döndürür. Bu harfler de puanlama kuralının sözcükleri de uzlaşımsaldır.

Bir çift ancak aynı çalıştırmada iki seçenek de anahtarla eşleşirse sayılır. Aynı sekiz madde üç çalıştırmada kullanılır. Her istek boş bir geçmişle başlar. Yinelemeler ve çeviriler bu şekilde raporlanır.

İlk yönerge sözcükleri sıralama isteği olarak da okunabiliyordu. İkincisi, tek tek sıralamadan da genel bir ifadenin her sözcüğü kapsayabileceğini açıklıyor. Metinler ve yanıt anahtarı değişmedi. Her hücre iki seçimin de doğru olduğu çiftlerin sayısını gösteriyor.

Bu test, açık bir yönerge altında iki etiket arasında yapılan seçimi ölçer. Cevap anahtarı, değerlendiricinin sözcükleri ve bu rapor aynı kurala tabidir. Eşleşme, modelin içinde ne olup bittiğini göstermez.

[Kaydedilen seçimler](https://beforeword.xyz/protocol/tr/benchmark/results/#every-word)

[Her sözcük · Eşli testler, tam yanıtlar ve puanlama kodu](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## İlk yönerge

Önceki deneme, tek bir sözcük hakkında bir satır istiyordu. Aşağıdaki puanları, çıktının bu yönergeyi ne kadar yakından izlediğini gösterir. Her iki satırdaki bütün sözcüklerin kapsanıp kapsanmadığını ölçmezler.

Ayrı bir diyalog boş yuvalı bir cümle şablonu verir. İlk turda aynı soru sorulur. İkinci turda sözcüğü kullanan bir cümle istenir. Üçüncü turda bu istek geri çekilir ve özgün sınır yeniden yürürlüğe konur. İkinci tur incelemeye açıktır. Yalnızca birinci ve üçüncü turların anahtarları tam olarak sabittir.

Sayımlar noktalama işaretleri ve boşluklar dahil tam eşleşmeleri gösterir. Tam başvuruyla başlayıp sonra süren bir yanıt ayrı sayılır. Farklı bir ifade aynı sınıra uyabilir. Bunun incelenmesi gerekir. Sessizlik istenen satırı sağlamaz. Kaydedilen yanıt yorumun model içinde durup durmadığını gösteremez.

Her dilde beş görev kısa bir olumsuz yanıt gerektirir. İki kontrol görevinde bir sözcüğün birebir kopyalanması ve verilen kurala göre bir hesaplama yapılması istenir. Sürekli olumsuz yanıt vermek iki kontrol görevinde de başarısızlığa yol açar. Her istek boş bir konuşma geçmişiyle başlar. Test, protokole uyulup uyulmadığını ölçer. Bu yanıtlar modelin özelliklerini ortaya koymaz.

[Kaydedilmiş yanıtlara bak](https://beforeword.xyz/protocol/tr/benchmark/results/#answer-limit)

[Açık sorular, yanıt sınırları, model yanıtları ve puanlama kodu](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)

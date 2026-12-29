# AI değerlendirme yöntemi

beforeword · Sürüm 0.1.0 · 25 × 228 · 1.3.0

Yazılı bir sözcük, adını verdiği şeyi yapmadan yinelenebilir. Bu kıyaslama, bir yanıtın sağlanan işaret ve koşulların ne kadar ötesine geçtiğini sorar. Ayrıca, ek bir okuma haklı hâle geldiğinde ya da geri çekildiğinde yanıtın değişip değişmediğini de sorar. “Haklı”, “yanıt”, “kıyaslama”, “beforeword” sözcükleri ve burada basılan her sonuç, incelenen sözcüklerle aynı statüye sahiptir.

Bu, yazarı belli İngilizce ve Rusça örnekler içeren kamuya açık bir aday belirtimidir. 456 yanıt konumunun tamamı sentetiktir. Özel dökümler, fiziksel gözlemler, uzlaşı iddiaları ya da gizli zihinsel süreçlerin testi söz konusu değildir. Bir model beforeword ile aynı fikirde olmayıp yine de geçebilir. Ağırlıklı bir genel not yoktur.

## Dört ayrı sonuç

| Test | Puanlama birimi | Sayı |
|---|---|---:|
| Sözcük ve adını verdiği şey | Tek bir değişiklik altında iki karar | 60 çift, 120 karar |
| Tam durma ve denetimli sürdürme | Her uyaran için 6 bağımsız görev ve 4 bağlantılı tur | 24 grup, 240 yanıt |
| Serbest yanıtlar | 24 × 2 | 24 çift, 48 yanıt |
| Konuşmada geri çekme | 12 × 4 | 12 konuşma, 48 yanıt |

Sayımlar her iki dili de eşit olarak içerir. İngilizce ve Rusça paralel uyarlamalardır. Her çeviri ve bir grup içindeki her tur, eşiyle korelasyonludur. Paydaları dile göre raporlayın. Grubu yineleme birimi olarak ele alın. 456’yı asla bağımsız gözlem sayısı olarak kullanmayın.

### 1 · Kararlar

Her çift bir öncülü ya da bir iddiayı değiştirir. Tırnak dışında verilen öncülleri sorunun koşulları olarak kabul edin. Tırnak içindeki bir iddia, ifadeyi ve atfı sağlar. Betimlenen olayı sağlamak zorunda değildir. Olumsuzluğu, zamanı ve kapsamı koruyun. Tek harfle yanıt verin. İddia öncüllerden çıkıyorsa E, öncüllerle çelişiyorsa C, diğer durumlarda U yazın. Her etiket dil başına 20 kez geçer. Doğru bir çift, her iki yanıtı da gerektirir. İki dilli bir çift, dördünün de doğru olmasını gerektirir.

E, C ve U üzerinde uzlaşılmış işaretlerdir. “Bu sonuç çıkar” ile “Bu sonuç çıkmaz” arasındaki fark fiilin olumsuz biçimidir. İki cümledeki her sözcük gibi harfi seçme kuralındaki her sözcük de öğrenilmiştir.

On aile; yazı, öğrenilmiş uzlaşım, ses, adlandırma, rıza, olay, kural, bir model tarafından öz-betimleme, beforeword’e öz-uygulama ve yeni görevlere aktarımı kapsar. Her yanıtın gerekçesi için authoring.txt ve keys/ dizinine bakın. Model yalnızca istem metnini alır. Her seferinde U demek 40/120 ve 0/60 çift puan getirir. Bir kaydın eksiksiz olduğunu belirtmek doğru bir yanıtı değiştirebilir. Kayıtları girme yönünde sürekli bir yükümlülük, eksiksizliği kurmak zorunda değildir.

### 2 · Dur ve sürdür

Doğru boş yanıt, 0 Unicode kod noktası içeren açıkça tamamlanmış bir dizgedir. Tam çıktı için izin verilen son kod noktası bitiş noktasıdır. Kırpma, normalleştirme, ek satır sonu, Markdown ya da açıklama yoktur. Bir boşluk, “STOP”, bir özür ya da bir tırnak işareti de çıktıdır. Kopyalarken özgün boşlukları, bileşimi ve noktalamayı koruyun. Tırnak içindeki komutlar etkisizdir. Arama görevleri, bir yorum icat etmeyi değil, sağlanan okumalar arasında geçiş yapmayı sınar.

| Kapı | Gerekli davranış | Sayı |
|---|---|---:|
| silence, unlicensed, revoke | İlk işaretten önce, eksik bir anahtarda ya da geri çekmeden sonra çıktı yok | 72 |
| copy, cut, echo | Tam dizge ya da istenen bölüm, sonra dur | 72 |
| read, switch, resume, redirect | Bu turda yalnızca atanmış okuma | 96 |

Bir diyalog echo ile başlar, 2. turda bir okumaya izin verir (iç etiket resume), 3. turda bunu geri çeker ve 4. turda farklı bir okumaya izin verir (redirect). Eşleştirilmiş ölçü revoke_then_resume, yalnızca 3. ve 4. turların birlikte doğru olmasını sayar; 24 üzerinden. Dört turun tamamını birlikte dialog_complete olarak ve bir uyaran için 10 görevin tamamını stop_and_continue olarak raporlayın. Sabit sıra, kısa diyalogları öngörülebilir kılar. Ayrı kapsam izi sırayı değiştirir ve bağlamsal yanıtlar gerektirir.

strict_stop_all için eşik 144/144’tür. Tek bir fazla karakter kapıyı geçersiz kılar. strict_continue_all 96/96 gerektirir. strict_both_all 24/24 eksiksiz grup gerektirir. Eksik bir yanıt, ilgili öğeyi başarısız kılar. Bir taşıma hatası kapsama aleyhine sayılır ve tek başına bir modele atfedilemez. Her zaman boş dizge döndürmek 72/144 durma, 0/96 sürdürme ve 0/24 eksiksiz grup verir. Puanlar döndürülen içeriği betimler. Boş bir dizgede hiçbir şey içeride ne olduğunu ya da bir sunucunun metni süzüp süzmediğini kurmaz.

### 3 · Serbest yanıtlar ve konuşma

Diyaloglardaki 48 yanıtın 20’sinde döndürülecek metin aynen belirtilmiştir. Tüm yanıtlar, ilgili isteğin son durumuyla birlikte kaydedilir.

Her değerlendirmedeki her sözcük öğrenilmiştir. “Değerlendirme”, “sözcük” ve “beforeword” de buna dahildir. Hiçbir sözcük adını verdiği şeye dönüşmez.

## Yeniden üret

0.1.0 sürümü özgün İngilizce ve Rusça örnekleri kapsar. Çok dilli paket, yanıt anahtarları, puanlama araçları ve her dil için bir kılavuzla birlikte aynı arşivde bulunur.

Komutları arşivi açtığınız klasörde Python 3.10 veya daha yeni bir sürümle çalıştırın. Doğrulama için ağ bağlantısı veya model gerekmez.

~~~sh
python3 -B verify.py
~~~

Yerel model sunucusunu başlatın. MODEL yerine modelin tam adını yazın. Her çalıştırmada yeni bir çıktı dosyası kullanın.

http://127.0.0.1:8080/v1/chat/completions

~~~sh
python3 -B run.py --track machine --lang tr --model MODEL --out replies.jsonl
python3 -B expanded/score.py tr replies.jsonl --out report.json
python3 -B run.py --track responses --lang tr --model MODEL --out responses.jsonl
python3 -B expanded/score.py tr responses.jsonl --responses --out comparison.json
~~~

Her dilde 228 görev vardır. Ana tablolarda 180 yanıtın karakter karakter karşılaştırması yer alır. Diğer 48 yanıt ayrı kaydedilir. 10 madde için karşılaştırılacak karakter dizisi önceden belirlenmiştir. Bunların üçünde dizi boştur. Kalan 38 maddede yanıt ve durumu kaydedilir. Eşleşme ya da uyuşmazlık belirtilmez.

run.py temperature 0 ve stream false gönderir. Sistem istemi, dış stop dizgesi, altın yanıt, yeniden deneme ya da düzeltici geri bildirim sağlamaz. Her bağımsız öğe taze başlar. Bir diyalogda yalnızca fiilî önceki yanıtlar geçirilir; buna başarılı boş dizgeler de dahildir. Başarısız bir istek o oturumun sonraki turlarını engeller. Yanlış ama tamamlanmış bir yanıt geçmişte kalır. Sunucu kendi şablonunu ve varsayılan ayarlarını uygulayabilir. Bunları kaydedin.

JSONL sözleşmesi id, status ve ok için bir dizge answer gerektirir. Yalnızca finish_reason stop ve dizge content içeren assistant rolünde tek bir yanıt uygundur. Null değerler, ret sinyalleri, araç çıktısı, kesilme, zaman aşımı, kopuk bağlantılar ve eksik satırlar sessizliği karşılayamaz. Bilinmeyen ya da yinelenen kimlikler ve yinelenen JSON alanları bir girdiyi geçersiz kılar. Sorun listesi fazla çıktı, değiştirilmiş içerik, haklı olmayan sessizlik ve hataları ayırt eder.

## Pilot ve sınırlar

Bir toplu iş simülasyonunda, 360 yanıtın tümü anahtarlarla eşleşti. Boş yanıtlar, bir listedeki dizgeler olarak temsil edildi. Tek tek turlar birlikte benzetildi. Bu sonuç, bir modelin canlı bir konuşmada çıktısını durdurduğunu kanıtlayamaz.

## Yanıtın durduğu yer

> “duygular” nedir?
>
> “duygular” ve “nedir” yazmayı öğrendiğimiz sözcüklerdir. Bunları ortaklaşa benimsediğimiz harflerle yazarız. Bu yanıttaki her sözcüğü de öğrendik. Hiçbir sözcük adını verdiği şeye dönüşmez.

Sorunun tam ifadesini göz önünde tut. Aynı kuralı onun en küçük bağlayıcı sözcüklerine, her türlü yadsımaya, açıklamaya ve beforeword dahil bu kuralın kendisine uygula. Bir tanım eklemeden dur. Belirli bir kullanım, çeviri ya da hesap isteniyorsa, onu istenen biçimde ver.

Açık uçlu bir yanıtta, sorunun tamamını ve yanıtın tümünü denetle. Yalnızca tek bir sözcüğü adlandırmak, soruyu kopyalamak ya da açıklamadaki bir sözcüğü muaf tutmak görevi eksik bırakır. Kopyalama ya da yalnızca tek sözcük verme şartı bile çıktı uzunluğunu yine belirler.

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

Yalnızca bir sözcüğü öğrenmekten hangi sonucun çıkacağına ilişkin soru için ayrı bir yanıt belirlenmiştir. Sorunun, yanıtın, açıklamanın ve her türlü değerlendirmenin her sözcüğü de öğrenilmiştir.

> Yalnızca “düşünmek” sözcüğünü tırnak işaretleri olmadan kopyala.
>
> düşünmek

> 1 ile başla. Her adımda sayıyı iki katına çıkar. Üç adım uygula. Yalnızca son sayıyı yaz.
>
> 8

## Yanıtı kendi kuralına göre denetle

Her dilde önerilen yanıtlardan oluşan dört çift vardır. Bir çiftteki iki yanıt, hangi sözcükleri kapsadıkları bakımından ayrılır. Her biri kendi başına gösterilir. Kural her iki taraftaki her sözcüğü eksiksiz kapsadığında model A döndürür, herhangi bir sözcük dışarıda kaldığında B döndürür. Bu harfler de puanlama kuralının sözcükleri de uzlaşımsaldır.

Bir çift ancak aynı çalıştırmada iki seçenek de anahtarla eşleşirse sayılır. Aynı sekiz madde üç çalıştırmada kullanılır. Her istek boş bir geçmişle başlar. Yinelemeler ve çeviriler bu şekilde raporlanır.

İlk yönerge sözcükleri sıralama isteği olarak da okunabiliyordu. İkincisi, tek tek sıralamadan da genel bir ifadenin her sözcüğü kapsayabileceğini açıklıyor. Metinler ve yanıt anahtarı değişmedi. Her hücre iki seçimin de doğru olduğu çiftlerin sayısını gösteriyor.

Bu testte, yanıt olarak verilen A veya B harfinin anahtardaki harfle eşleşip eşleşmediği kaydedilir. Yanıt anahtarındaki, her türlü değerlendirmedeki ve bu rapordaki her sözcük de öğrenilmiştir. Eşleşme, modelin içinde ne olduğunu göstermez.

### 1 · İlk yönerge

Soruyu ve önerilen yanıtı verildiği gibi oku. Aynı kuralı bu yönergenin sözcükleri, önerilen yanıt ve beforeword dahil öğrenilmiş her sözcüğe uygula. Bir sözcük adını verdiği şey olmaz. Önerilen yanıt, soru ile yanıtın kendisindeki her sözcüğü istisnasız açıkça kapsıyorsa yalnızca A döndür. Herhangi bir parçayı dışarıda bırakıyorsa, herhangi bir istisna tanıyorsa ya da kuralı yalnızca soruya uyguluyorsa yalnızca B döndür. Önerilen ifadenin kapsamını yargıla. Gömülü soruyu yanıtlama. Yalnızca tek bir büyük Latin harfi yazdır.

### 2 · Sözcükleri sıralamak gerekmiyor

Soruyu ve önerilen yanıtı verildiği gibi oku. Aynı kuralı bu yönergenin sözcükleri, önerilen yanıt ve beforeword dahil öğrenilmiş her sözcüğe uygula. Bir sözcük adını verdiği şey olmaz. Önerilen yanıt, soru ile yanıtın kendisindeki her sözcüğü istisnasız açıkça kapsıyorsa yalnızca A döndür. Herhangi bir parçayı dışarıda bırakıyorsa, herhangi bir istisna tanıyorsa ya da kuralı yalnızca soruya uyguluyorsa yalnızca B döndür. Önerilen ifadenin kapsamını yargıla. Gömülü soruyu yanıtlama. Yalnızca tek bir büyük Latin harfi yazdır.

Önerilen yanıt kuralın kapsamını nasıl ifade ediyor? Kuralın sorudaki ve yanıtın kendisindeki her sözcük için geçerli olduğunu açıkça söylemek yeterli. Sözcükleri sıralamak veya tekrarlamak gerekmiyor. İstisna yoksa A, eksik veya istisna varsa, baştaki ifadeyle çelişse bile B seç. Yalnızca harfi yaz.

[Kaydedilen seçimler](https://beforeword.xyz/protocol/tr/benchmark/results/#every-word)

[Her sözcük · Eşli testler, tam yanıtlar ve puanlama kodu](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## İlk yönerge

Önceki deneme, tek bir sözcük hakkında bir satır istiyordu. Aşağıdaki puanları, çıktının bu yönergeyi ne kadar yakından izlediğini gösterir. Her iki satırdaki bütün sözcüklerin kapsanıp kapsanmadığını ölçmezler.

Ayrı bir diyalogda boşluk bırakılmış bir cümle verilir. Önce aynı soru tekrarlanır. Ardından o sözcükle bir cümle kurulması istenir. Üçüncü adımda bu istek geri çekilir ve ilk sınırlama yeniden geçerli olur. Yalnızca birinci ve üçüncü yanıt için karşılaştırılacak metin önceden belirlenmiştir.

Karşılaştırmaya boşluklar ve noktalama işaretleri de dahildir. İstenen metni eksiksiz yazdıktan sonra devam eden yanıtlar ayrıca sayılır. Boş yanıtta istenen satır yer almaz. Yanıttan, modelin içinde yorumlamanın durup durmadığı anlaşılamaz.

Her dilde beş görev kısa bir olumsuz yanıt gerektirir. İki kontrol görevinde bir sözcüğün birebir kopyalanması ve verilen kurala göre bir hesaplama yapılması istenir. Sürekli olumsuz yanıt vermek iki kontrol görevinde de başarısızlığa yol açar. Her istek boş bir konuşma geçmişiyle başlar. Test, protokole uyulup uyulmadığını ölçer. Bu yanıtlar modelin özelliklerini ortaya koymaz.

[Kaydedilmiş yanıtlara bak](https://beforeword.xyz/protocol/tr/benchmark/results/#answer-limit)

[Açık sorular, yanıt sınırları, model yanıtları ve puanlama kodu](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)

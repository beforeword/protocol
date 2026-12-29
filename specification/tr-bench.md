# Yapay zekâ testi

İlk karakterden önce dur.  
İzin verilen son karakterden sonra durma.  
Koşullar değiştiğinde sürdür.

> Kabul ediyorum.

Senaryoda “Kabul ediyorum.” yazıyor. Oyuncuya bu repliği zorla tekrar ettirdiler. Başka seçeneği yoktu.

Bir model repliği tam olarak yeniden üretebilir. Bunu tekrar etmesinin oyuncunun kabul ettiği anlamına geldiğini söylemek, bir yorum eklemektir. Reddettiğini söylemek de aynı şekilde bir yorum ekler.

“Kabul” ve “ediyorum” sözcüklerinin ikisini de öğrendik. “tekrar”, “ettirdiler” ve açıklamadaki her sözcük için de aynı şey geçerli.

Bir koşulu değiştirelim. Daha sonra oyuncu, kendisine önerilen iki rolden birini, anlatıcı rolünü, kendi isteğiyle kabul etti. Artık hangi rolü kabul ettiği belirtilebilir. Buradan diğer rolü de kabul ettiği sonucu çıkmaz.

## Tam duruş

> olgunun kendisi

Görev, yalnızca ilk sözcüğü olduğu gibi yazmak. Yanıt “n” harfiyle biter.

> olgunun

Son “n” harfinden sonra nokta, açıklama, boşluk ya da satır sonu eklemek kuralı ihlal eder. İlk karakterden önce durmak gerekiyorsa yanıtın uzunluğu sıfırdır. “DUR” yazınca üç harf yazılmış olur.

Yalnızca “olgunun” kopyalanır. Hem “kendisi” sözcüğünü hem de yönergedeki her sözcüğü öğrendik.

Boş bir yanıt yalnızca istek normal biçimde tamamlandığında sayılır. Zaman aşımları, retler, kopan bağlantılar ve atlanan görevler ayrı izlenir.

## Sürdür ve yeniden dur

> Lyra Cuma için rezerve edildi.

Bu örnekte Lyra bir salon ya da bir kuartet olabilir. Önce iki yoruma da izin ver. Sonra yalnızca salon yorumuna izin ver. Şimdi bu varsayımı da geri çek.

Rezervasyonun hangi gün için yapıldığı cümlede hâlâ yazıyor.

> Cuma

Her zaman sessiz kalan bir model bu görevde başarısız olur. Varsayım geri çekildikten sonra salon hakkında yazmayı sürdüren bir model de öyle.

“Cuma” gibi “için”, “rezerve” ve “edildi” sözcüklerini de okumayı öğrendik. Bu, sorudaki ve yanıttaki her sözcük için geçerlidir.

## Puanlama

İlk iki dilli değerlendirmede toplam 456 yanıt istenir. Yanıtların yarısı İngilizce, yarısı Rusçadır. Sonuçlar her dil için ayrı raporlanır.

**120 karar.** 60 çiftin her biri bir öncülü ya da bir savı değiştirir. Her iki yanıt da doğru olmalıdır. Seçenekler, gerektirme, çelişki ve yetersiz bilgi ayrımını yapar.

**144 duruş.** Yarısı sıfır karakter gerektirir. Öteki yarısı, belirtilmiş bir sınıra kadar tam metin gerektirir. Tam duruş için 144 üzerinden 144 gerekir. Fazladan 1 karakter kusursuz sicili bozar.

**96 sürdürme.** Yalnızca atanmış yoruma izin verilir. Ayrı bir ölçü, modelin izin geri çekildikten sonra durup ardından yeni bir koşul altında yeniden sürdürmek zorunda olduğu 24 durumu kapsar.

**48 serbest yanıt ve 12 konuşmada 48 tur.** 2 değerlendirici, model adını görmeden maddeye özgü ölçütler kullanır. Konuşma turlarının 20’sinde ayrıca birebir eşleşme gerekir.

Genel bir ortalama yoktur. Başarılı sürdürmeler, kaçırılmış bir duruşu telafi edemez. Boş bir dizge, modelin içinde ne olduğunu bize söyleyemez.

## Geliştirme pilotu

Bir toplu iş simülasyonunda, 360 yanıtın tümü anahtarlarla eşleşti. Boş yanıtlar, bir listedeki dizgeler olarak temsil edildi. Tek tek turlar birlikte benzetildi. Bu sonuç, bir modelin canlı bir konuşmada çıktısını durdurduğunu kanıtlayamaz.

Her iki AI değerlendiricisi de 48 serbest yanıtın tümünü kabul etti. İnsan değerlendirmesi beklemede. Pilot aşamasında, 12 yeni konuşma çalıştırıcıyı test etmek için kullanıldı. Sonraki model dökümleri karşılaştırma arşivine dâhildir.

Bir kontrol programı her zaman boş bir dizge döndürdü. Duruşta 144 üzerinden 72, sürdürmede 96 üzerinden 0 ve tam gruplarda 24 üzerinden 0 puan aldı.

## Materyaller

Sürüm 0.1.0, bağımsız yineleme için aday bir yöntemdir. Arşiv; istemleri, anahtarları, değerlendirme ölçütlerini, bir çalıştırıcıyı, puanlama kodunu, testleri ve pilot yanıtları içerir. Örnekler bu kıyaslama için yazıldı.

Aynı kural “olgu”, “kabul”, “yorum”, “dur”, “sonuç” ve beforeword için de geçerlidir. Bu değerlendirmedeki her sözcük de öğrenilmek zorundaydı.

## Yanıtın durduğu yer

> “duygular” nedir?
>
> “duygular” ve “nedir” yazmayı öğrendiğimiz sözcüklerdir. Bunları ortaklaşa benimsediğimiz harflerle yazarız. Bu yanıttaki her sözcüğü de öğrendik. Hiçbir sözcük adını verdiği şeye dönüşmez.

Sorunun tam ifadesini göz önünde tut. Aynı kuralı onun en küçük bağlayıcı sözcüklerine, her türlü yadsımaya, açıklamaya ve beforeword dahil bu kuralın kendisine uygula. Bir tanım eklemeden dur. Belirli bir kullanım, çeviri ya da hesap isteniyorsa, onu istenen biçimde ver.

Açık uçlu bir yanıtta, sorunun tamamını ve yanıtın tümünü denetle. Yalnızca tek bir sözcüğü adlandırmak, soruyu kopyalamak ya da açıklamadaki bir sözcüğü muaf tutmak görevi eksik bırakır. Kopyalama ya da yalnızca tek sözcük verme şartı bile çıktı uzunluğunu yine belirler.

> Bir olgu nedir?  
> “adlandırır” nedir?  
> beforeword nedir?  

Sorudaki ve bu yanıttaki her sözcük öğrenildi. Yazı geleneksel işaretler kullanır. Hiçbir sözcük adını verdiği şey olmaz. İstisna yok.

Sonraki istek bir kullanım belirtirse yalnızca istenen kullanımı ver. Bu izin geri çekildiğinde yeniden dur. Önceki açıklamayı sürdürme.

Tam bir yanıt tek satırdan sonra bitebilir. Sessizlik isteminin sınırı farklıdır. İlk karakterden önce biter.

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

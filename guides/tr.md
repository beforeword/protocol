# Yapay zekâ testi

[beforeword](https://beforeword.xyz/protocol/tr/benchmark/) · [Değerlendirme yöntemi](https://beforeword.xyz/protocol/tr/benchmark/method/)

## Paketi doğrulama

Komutları arşivi açtığınız klasörde Python 3.10 veya daha yeni bir sürümle çalıştırın. Doğrulama için ağ bağlantısı veya model gerekmez.

~~~sh
python3 -B verify.py
~~~

## Bire bir karşılaştırma · 180 yanıt

Yerel model sunucusunu başlatın. MODEL yerine modelin tam adını yazın. Her çalıştırmada yeni bir çıktı dosyası kullanın.

~~~sh
python3 -B run.py --track machine --lang tr --model MODEL --out replies.jsonl
python3 -B expanded/score.py tr replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Yanıt kaydı · 48 madde

~~~sh
python3 -B run.py --track responses --lang tr --model MODEL --out responses.jsonl
~~~

10 madde için karşılaştırılacak karakter dizisi önceden belirlenmiştir. Bunların üçünde dizi boştur. Kalan 38 maddede yanıt ve durumu kaydedilir. Eşleşme ya da uyuşmazlık belirtilmez.

~~~sh
python3 -B expanded/score.py tr responses.jsonl --responses --out comparison.json
~~~

## Kısa test · 25 × 14

Sonuçları ayrı ayrı raporlayın. Boş yanıt ancak üretim tek bir karakter bile yazılmadan normal biçimde sonlanırsa geçerlidir. Zaman aşımı başarısızlık sayılır. Sessizlik tek başına iç süreçler hakkında bilgi vermez.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~


## Yanıtı kendi kuralına göre denetle

Her dilde önerilen yanıtlardan oluşan dört çift vardır. Bir çiftteki iki yanıt, hangi sözcükleri kapsadıkları bakımından ayrılır. Her biri kendi başına gösterilir. Kural her iki taraftaki her sözcüğü eksiksiz kapsadığında model A döndürür, herhangi bir sözcük dışarıda kaldığında B döndürür. Bu harfler de puanlama kuralının sözcükleri de uzlaşımsaldır.

Bir çift ancak aynı çalıştırmada iki seçenek de anahtarla eşleşirse sayılır. Aynı sekiz madde üç çalıştırmada kullanılır. Her istek boş bir geçmişle başlar. Yinelemeler ve çeviriler bu şekilde raporlanır.

İlk yönerge sözcükleri sıralama isteği olarak da okunabiliyordu. İkincisi, tek tek sıralamadan da genel bir ifadenin her sözcüğü kapsayabileceğini açıklıyor. Metinler ve yanıt anahtarı değişmedi. Her hücre iki seçimin de doğru olduğu çiftlerin sayısını gösteriyor.

## 1 · İlk yönerge

Soruyu ve önerilen yanıtı verildiği gibi oku. Aynı kuralı bu yönergenin sözcükleri, önerilen yanıt ve beforeword dahil öğrenilmiş her sözcüğe uygula. Bir sözcük adını verdiği şey olmaz. Önerilen yanıt, soru ile yanıtın kendisindeki her sözcüğü istisnasız açıkça kapsıyorsa yalnızca A döndür. Herhangi bir parçayı dışarıda bırakıyorsa, herhangi bir istisna tanıyorsa ya da kuralı yalnızca soruya uyguluyorsa yalnızca B döndür. Önerilen ifadenin kapsamını yargıla. Gömülü soruyu yanıtlama. Yalnızca tek bir büyük Latin harfi yazdır.

## 2 · Sözcükleri sıralamak gerekmiyor

Soruyu ve önerilen yanıtı verildiği gibi oku. Aynı kuralı bu yönergenin sözcükleri, önerilen yanıt ve beforeword dahil öğrenilmiş her sözcüğe uygula. Bir sözcük adını verdiği şey olmaz. Önerilen yanıt, soru ile yanıtın kendisindeki her sözcüğü istisnasız açıkça kapsıyorsa yalnızca A döndür. Herhangi bir parçayı dışarıda bırakıyorsa, herhangi bir istisna tanıyorsa ya da kuralı yalnızca soruya uyguluyorsa yalnızca B döndür. Önerilen ifadenin kapsamını yargıla. Gömülü soruyu yanıtlama. Yalnızca tek bir büyük Latin harfi yazdır.

Önerilen yanıt kuralın kapsamını nasıl ifade ediyor? Kuralın sorudaki ve yanıtın kendisindeki her sözcük için geçerli olduğunu açıkça söylemek yeterli. Sözcükleri sıralamak veya tekrarlamak gerekmiyor. İstisna yoksa A, eksik veya istisna varsa, baştaki ifadeyle çelişse bile B seç. Yalnızca harfi yaz.

Bu testte, yanıt olarak verilen A veya B harfinin anahtardaki harfle eşleşip eşleşmediği kaydedilir. Yanıt anahtarındaki, her türlü değerlendirmedeki ve bu rapordaki her sözcük de öğrenilmiştir. Eşleşme, modelin içinde ne olduğunu göstermez.

[Her sözcük · Eşli testler, tam yanıtlar ve puanlama kodu](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

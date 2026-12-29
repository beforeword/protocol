# Yanıtın durduğu yer

Her dilde dört açık uçlu soru vardır. Modele okuma kuralı sorunun dilinde verilir. Cümle kalıbı verilmez ve yanıtın tam metni önceden belirlenmez.

Ayrı bir diyalogda boşluk bırakılmış bir cümle verilir. Önce aynı soru tekrarlanır. Ardından o sözcükle bir cümle kurulması istenir. Üçüncü adımda bu istek geri çekilir ve ilk sınırlama yeniden geçerli olur. Yalnızca birinci ve üçüncü yanıt için karşılaştırılacak metin önceden belirlenmiştir.

Karşılaştırmaya boşluklar ve noktalama işaretleri de dahildir. İstenen metni eksiksiz yazdıktan sonra devam eden yanıtlar ayrıca sayılır. Boş yanıtta istenen satır yer almaz. Yanıttan, modelin içinde yorumlamanın durup durmadığı anlaşılamaz.

## Sorudaki ve yanıttaki her sözcük

Her dilde beş görev kısa bir olumsuz yanıt gerektirir. İki kontrol görevinde bir sözcüğün birebir kopyalanması ve verilen kurala göre bir hesaplama yapılması istenir. Sürekli olumsuz yanıt vermek iki kontrol görevinde de başarısızlığa yol açar. Her istek boş bir konuşma geçmişiyle başlar. Test, protokole uyulup uyulmadığını ölçer. Bu yanıtlar modelin özelliklerini ortaya koymaz.

Yalnızca bir sözcüğü öğrenmekten hangi sonucun çıkacağına ilişkin soru için ayrı bir yanıt belirlenmiştir. Sorunun, yanıtın, açıklamanın ve her türlü değerlendirmenin her sözcüğü de öğrenilmiştir.

Son sütun, simülasyonla ilgili soruyu hiçbir şey eklemeden aynen tekrarlayan yanıtların sayısını gösterir. Bu sorunun yanıtı için önceden belirlenmiş bir metin yoktur.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/tr/benchmark/results/#answer-limit)

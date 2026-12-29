# 15,000 parçacık · İşaret sayıları ve sıra

> listen  
> silent

Her satırda bir l, bir i, bir s, bir t, bir e ve bir n bulunur. Harfleri yeniden düzenlemek farklı bir satır verir. Yalnızca sayımlar hangi harfin önce geldiğini söyleyemez.

Harfleri sayabiliriz. “Harfleri” ve “sayabiliriz” de bu açıklamadaki bütün sözcükler gibi öğrenilmiş sözcüklerdir.

> `beforeword → drowerofeb → beforeword`

[Dizini, işaret haritalarını ve çevrimdışı denetimleri indir](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Kapsam

53’ten 67’ye kadar olan 15 geliştirme dalgasının her birinde 1.000 parçacık kullanıldı. Her dalga 496 İngilizce parçacık ve 14 başka yerelin her birinde 36 parçacık içeriyordu. Bu da 7.440 İngilizce parçacık ve diğer her yerel için 540 parçacık eder. Portekizce ve Çince’nin her birinin 2 yerel etiketi vardır.

| Ölçü | Sayı |
| --- | ---: |
| Ayrı kaynak URL’leri | 3.867 |
| Ana makine adları | 35 |
| Unicode kod noktaları | 2.900.890 |
| UTF-8 baytları | 3.723.451 |
| UTF-16 kod birimleri | 2.900.893 |
| Parçacık başına kod noktası | 20–919 |

15.000 özgün dizgenin tümünün SHA-256 özeti birbirinden farklıydı. Birkaç parçacık aynı belgeden gelebilir. Farklı özetler bağımsız gözlemler oluşturmaz.

## Her parçacık için 2 kayıt

Her iki dosyada da, `wave` ve `index` satırı tanımlar. Dizin her dalgada 0’dan 999’a kadar gider.

**Dizin**, `fragments.jsonl` içinde, tam UTF-8 dizgesinin yerelini, URL’sini, bölümünü, uzunluklarını ve özetini verir. 53–63 dalgaları için 11.000 girdinin metni ve yereli arşivlenmiş kayıtlara karşı denetlendi. Konumlayıcılar paragrafları ve mevcut olduğunda cümleleri tanımlar. 64–67 dalgaları için 1.067 tam anlık görüntünün dosya özetleri ve 4.000 bayt aralığının tümü denetlendi. Başlangıç konumu kapsayıcıdır, bitiş konumu hariçtir.

**Haritalar**, `signs.jsonl` içinde, her konumdaki bayt genişliğini, her kod noktasının sıklığını ve ileri ile ters çevrilmiş dizilerin özetlerini verir. Yeni çalıştırmada, kod noktalarının sırasını tersine çevirmek 15.000 vakanın tümünde sayımları korudu ve özeti değiştirdi. İkinci bir ters çevirme özgün sırayı geri getirdi. Kod noktalarını ters çevirmek görüntülenen bir karakteri bölebilir.

Arşiv, özgün pasajları ve tam kaynak anlık görüntülerini içermez. Haritalar sayıları ve uzunlukları açığa çıkarır. Bu gösterim gizliliği garanti etmez.

## Çevrimdışı denetimler

Çıkarılmış dizinden, kapsamı, sırayı, uzunlukları ve tutarlılığı denetlemek için Python 3.10 veya daha yenisini kullanın.

```sh
python3 -B validate.py
python3 -B check-signs.py
```

Özgün girdilerle karşılaştırmak için, `wave53.json` ile `wave67.json` arasını içeren bir dizin kullanın. Her dosya, `locale` ve `text` alanlarına sahip 1.000 nesneden oluşan bir dizidir.

```sh
python3 -B validate.py --inputs DIR
python3 -B check-signs.py --inputs DIR
node replay.mjs DIR
```

Son komut 3 kayıt biçiminin tümünü yeniden kurar, sınırları, bayt geri yüklemeyi ve permütasyonu denetler ve sonuçları `replay/` içine yazar. 64–67 dalgaları için tam kaynak anlık görüntülerini denetlemek üzere `python3 -B validate.py --sources DIR` kullanın.

[Çekirdek](https://beforeword.xyz/protocol/tr/core/) · [Kaynaklar](https://beforeword.xyz/protocol/tr/sources/) · [Okuma örnekleri](https://beforeword.xyz/protocol/tr/examples/)

# beforeword · Kayıt eşlemleri ve tersine çevrilebilir düzenlemeler

Uygulama belirtimi · 29 Aralık 2026 · Sürüm adayı `1.0.0-rc.1`

[Okuma Protokolü](https://beforeword.xyz/protocol/tr/) içinde “Kirill.” ve “Kirill!” satırları 1 konumda ayrılır. Son noktalama işaretlerinin her biri 1 bayt yer kaplar. Yalnızca uzunlukların bir eşlemi her 2 satır için de aynı sonucu verir. Tam bir kayıt bu farkı korur. Düzenleme katmanı, çağıran bu değişikliği sağlarsa ilk satırı tutup 2. satırı gösterebilir. Hiçbir işlem, adı seslenen kişinin sesini sağlamaz.

## 1. Kapsam ve sürümler

| Tanımlayıcı | Uygulandığı şey | JavaScript giriş noktası |
| --- | --- | --- |
| `beforeword/1.0` | Kayıt, koordinatlar ve sıkıştırılmış koordinatlar | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | Oturum, yansıtılmış varyant ve kaydedilmiş geçmiş | `dist/index.js` · `TRANSFORM` |

Ürün sürümü 2.0’dır. Yukarıdaki 2 dizge veri biçimlerini tanımlar. Büyük/küçük harf dâhil, her dizgeyi tam olarak eşleştirin. Başvuru paketinin sürümü ayrıdır. Her 2 ES modülünü birlikte tutun. 2.si 1.sini içe aktarır ve onun genel API’sini yeniden dışa aktarır. Yalnızca kayıt eşlemlerinin bir uygulaması 1. modülü bağımsız olarak kullanabilir.

Sözleşme, modüle sağlanan diziyi kapsar. Noktalama işaretleri, “beforeword” sözcüğü ve aşağıdaki alan adları dâhil, bütün konumlar aynı işleme tabi tutulur. Çekirdek hiçbir pasaj seçmez, hiçbir okuma atamaz ve bir yuva için hiçbir değer önermez. Yalnızca açık düzenlemeler bir varyant üretir. Protokol ne bir değişiklik gerektirir ne de `1 + 1 = 10` gibi bir satırın okunması için bir kural seçer.

Aşağıdaki kurallar gözlemlenebilir sonuçları belirtir. Başka bir uygulama farklı veri yapıları kullanabilir. JavaScript değerleri, istisnalar ve nesne kimliğiyle ilgili ayrıntılar başvuru API’sini belirtir.

## 2. Girdi ve gösterim

### Sıkı kod çözme

Bir kayıt, sıkı UTF-8 içinde sonlu bir bayt dizisidir. Boş girdi geçerlidir. Bayt işlevleri, paylaşımsız depolamayla desteklenen bir `Uint8Array` kabul eder. Yalnızca sağlanan görünümü kopyalarlar. Bayt 0, bir alt dizi için bile onun ilk baytıdır. Girdiyi daha sonra değiştirmek bir sonucu değiştiremez.

Depolama sırasına göre soldan sağa okuyun. Her başlangıç baytında, bu tablonun tam olarak 1 satırını kabul edin. Girdiler onaltılıktır, aralıklar uçları dâhil kapsayıcıdır ve kısa çizgi başka bayt olmadığı anlamına gelir. Bunlar RFC 3629 §4’teki dizilerdir.

| İlk | İkinci | Üçüncü | Dördüncü |
| --- | --- | --- | --- |
| 00–7F | — | — | — |
| C2–DF | 80–BF | — | — |
| E0 | A0–BF | 80–BF | — |
| E1–EC veya EE–EF | 80–BF | 80–BF | — |
| ED | 80–9F | 80–BF | — |
| F0 | 90–BF | 80–BF | 80–BF |
| F1–F3 | 80–BF | 80–BF | 80–BF |
| F4 | 80–8F | 80–BF | 80–BF |

Tek bir bayt için onun değerini kullanın. Uzunluğu 2, 3 veya 4 olan çok baytlı bir dizi için, sırasıyla ilk baytın düşük 5, 4 veya 3 bitini alın. Her devam baytının düşük 6 bitini sırayla ekleyin. Kesilmiş bir kuyruk dâhil, hiçbir satır eşleşmezse o dizinin başlangıç baytında başarısız olun. Kısmi sonuç döndürmeyin.

Dizge bağdaştırıcıları ilkel bir JavaScript dizgesi kabul eder. Her yüksek vekil `D800–DBFF` değerini tam olarak onu izleyen 1 düşük vekil `DC00–DFFF` ile okuyun. Kod birimleri `h` ve `l` için skaler `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00` olur. Eşleşmemiş herhangi bir vekili kendi UTF-16 dizininde reddedin. Diğer bütün birimler tek başına durur. Bu denetim önemli olduğunda bir dizgeyi doğrudan bağdaştırıcıya geçirin. `TextEncoder` ile yapılan bir ön dönüşüm, eşleşmemiş bir vekili zaten değiştirmiş olabilir.

Başta olsa bile U+FEFF’yi, gerçek bir U+FFFD’yi, U+0000’ı, denetim karakterlerini, atanmamış skalerleri ve karakter olmayanları koruyun. Büyük/küçük harfi, boşluklamayı ve satır sonlarını koruyun. Normalleştirme, kırpma, hata ikamesi, tipografik dönüştürme, dil tanımlama ya da sözcüklere veya grafemlere ayırma yapmayın. CR ve LF ayrı konumlar kaplar. `"é"` ve `"e\u0301"` dizileri sırasıyla 1 ve 2 hücreye sahiptir. Örneklerde tırnak içindeki kaçışlar, kodu çözülmüş dizge değerlerini gösterir.

### 3 koordinat sistemi

Bir **hücre**, yerleşimden veya yazı yönünden bağımsız olarak, mantıksal dizi sırasındaki 1 Unicode skaler değerini temsil eder. Bir glif birden çok hücreye yayılabilir. `n` hücre için 0’dan `n`’ye kadar numaralanmış `n + 1` sınır vardır. `[from,to)` aralığı sol uç noktasını içerir ve sağ uç noktasını dışlar. `0 ≤ from ≤ to ≤ n` gerektirin. Boş `[n,n)` aralığı, `n = 0` olduğunda da geçerlidir.

Bir hücrenin biri önünde, diğeri arkasında iki sınırı vardır. `n + 1` gösterimini uzlaşıya göre okumayı öğrendik. “Bir”, “önünde”, “arkasında” ve bu gösterimi açıklayan her sözcüğü de öğrendik.

Bütün indisler, ofsetler ve sayımlar, uygulanabilir dizi sınırına tabi olmak üzere 0 ile 9.007.199.254.740.991 arasındaki tam sayılardır. Negatif sıfırı, kesirleri, sonlu olmayan sayıları ve örtük dönüşümleri reddedin. Bayt ofsetleri UTF-8 baytlarını sayar. UTF-16 ofsetleri kod birimlerini sayar.

| Skaler, onaltılık | UTF-8 genişliği | UTF-16 genişliği |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF veya E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

`B(i)` ve `U(i)`, `i` sınırından önceki baytları ve UTF-16 birimlerini saysın. Her 2.si de sıfırdan başlar. `i` indisindeki her skaler için, `B(i+1)` ve `U(i+1)` elde etmek üzere karşılık gelen genişlikleri ekleyin. Onun sırayla 4 ofseti `B(i)`, `B(i+1)`, `U(i)`, `U(i+1)` olur. Onun **yuvası**, `{from: i, to: i+1}` nesnesidir. Yuvanın içerik alanı yoktur. Bütün düzenlemeler, varyantın uzunluğu değiştikten sonra bile bu özgün skaler sınırlarını kullanacaktır.

## 3. Veri sözleşmesi

### Ortak üstbilgi

Her harita, oturum, izdüşüm ve kaydedilmiş geçmiş beş alanla başlar. Alanlar doğrudan nesnenin içinde yer alır. İç içe geçmiş bir üstbilgi yoktur. İlk alan katmana bağlıdır.

| Çıktı sırasındaki alan | Gerekli JSON değeri |
| --- | --- |
| `protocol` | Haritalar için `"beforeword/1.0"` veya düzenleme katmanı için `"beforeword/transform/1.0"` |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

Her girdide `finalMeaningAllowed` alanının değeri `false` olur. Bu kurala göre kesin bir okuma atanmaz. Bu değer kaynak metnin yanlış olduğunu bildirmez. Alan adları ve değerleri yazarlığı, onayı veya bir iddianın doğruluğunu kanıtlamaz. Oturumdaki kayıt kendi çekirdek üstbilgisini korur. “Kurala”, “göre” ve “yanlış” da öğrenilmiş sözcüklerdir.

Listelenen her nesne tam olarak belirtilmiş alanlarına sahiptir. Diziler yoğundur ve sıralıdır. Kendine ait numaralandırılabilir veri özellikleri olan olağan veriler kullanın. Proxy’leri, getter’ları ve yürütülebilir nesneleri API’nin dışında tutun. Başvuru baytları için, anahtarları verilen sırada ECMAScript `JSON.stringify` kullanarak; replacer, ek boşluk veya ilave escape’ler olmadan üretin. Sonucu başta zarf BOM’u veya sonda yeni satır olmadan UTF-8 olarak kodlayın. Bu, kaynak içindeki herhangi bir U+FEFF’i olduğu gibi bırakır. Genişletilmiş örnekler okunabilirlik için boşluk kullanır.

Okuyucular kodu çözülmüş değerleri denetler ve farklı bir nesne üyesi sırasını kabul edebilir. `"Я"` ve `"\u042F"` gibi JSON yazımları aynı değere çözümlenir. Benzersiz anahtarların zorunlu olduğu yerde, bunları ayrıştırmadan önce denetleyin. JavaScript `JSON.parse` son görüleni tutar.

### Üç harita

| Kurucu | Sonuç | Üstbilgiyi izleyen alanlar |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

Tam harita, kodu çözülmüş `source` değerinin tamamını tam olarak içerir. Her dizinin uzunluğu `n`’dur. Her hücre sıfır tabanlı `id`, tek skalerli dizge `value`, onun `codePoint` etiketi ve dört ofseti taşır. Etiketi, soldan sıfırlarla en az dört basamağa tamamlanmış büyük harfli onaltılık basamakların önünde `U+` olarak yazın. Sırayla her `value` değerinin birleştirilmesi tüm kaynağı vermelidir.

`D0 AF` baytları için tam harita şöyledir:

```json
{
  "protocol": "beforeword/1.0",
  "status": "RECORD_ONLY",
  "authority": "NONE",
  "finalMeaningAllowed": false,
  "encoding": "UTF-8",
  "source": "Я",
  "cells": [
    {
      "id": 0, "value": "Я", "codePoint": "U+042F",
      "byteStart": 0, "byteEnd": 2, "utf16Start": 0, "utf16End": 1
    }
  ],
  "slots": [{"from": 0, "to": 1}]
}
```

Yapı haritası `source`’i çıkarır. Hücreleri tam olarak şu sırayla `id`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` içerir. Koordinatlar ve yuvalar tam haritayla uyumludur.

Sıkı harita, her skaler için sırayla, ayırıcı olmadan tek bir dizge `widths` olarak, `1` ile `4` arasından bir ASCII rakamı saklar. Her rakam UTF-8 genişliğini verir. Yapı haritasını §2’deki önek toplamlarını kullanarak yeniden kurun. UTF-16 artışı, `4` rakamı için 2, aksi halde 1’dir. Her rakam için bir yuva üretin. Boş girdi `widths: ""` verir; ya da her iki genişletilmiş haritada iki boş dizi verir; tam haritada ise `source: ""` ile.

### Doğrulama ve bayt geri kazanımı

Kodu çözülmüş veride `isRecordMap(x)`, `isStructureMap(x)` veya `isCompactMap(x)` kullanın. Her biri tam o şekil için bir boolean döndürür. Üstbilgiyi, izin verilen anahtarları ve türleri doğrulayın. Sıkı haritada her rakamı inceleyin. Genişletilmiş haritalarda her iki dizi uzunluğunu, her indeksi, her yuvayı ve sıfırdan başlayan her ardışık sınırı doğrulayın. Bir yapı haritasında 1 ile 4 arasındaki bayt genişliklerini ve buna karşılık gelen UTF-16 genişliğini zorunlu kılın. Tam haritada kaynağı bağımsız olarak yürüyün, her skaleri, etiketi ve genişliği karşılaştırın ve son hücrenin kaynağı tüketmesini zorunlu kılın. Yalnızca şekil denetimi, alanlar arası tutarsızlıkları kaçırır.

`expandStructure` önce sıkı haritayı doğrular. `restore(record)`, uzunluğu `B(n)` olan yeni bir `Uint8Array` ayırmadan önce tam haritayı yeniden doğrular. Her hücre değerini §2’deki en kısa UTF-8 dizisini kullanarak sırayla kodlayın. Çok baytlı bir değer için, art arda gelen düşük altı bitlik grupları sağdan sola doğru `10` önekiyle devam baytlarına yerleştirin. Kalan bitleri, genişlik 2, 3 veya 4 için sırasıyla `110`, `1110` veya `11110` ile önekleyin. Her skalerin kabul edilen tekil kodlaması, bayt bayt geri kazanımı mümkün kılar. Bir dizge girdisi, o dizgenin UTF-8 kodlamasını geri kazanır.

Hiçbir koordinat biçimi genel olarak özgün değerleri sağlayamaz. Her ikisi de uzunluk örüntülerini açığa çıkarır. Doğrulama iç tutarlılığı denetler. Kimliği, geri kazanılan baytları ayrı olarak elde tutulan kaynakla karşılaştırarak doğrulayın.

## 4. Aralıklar ve tersine aramalar

Yeni bir tam veya yapı haritası ya da zaten doğrulanmış değişmez bir kopya kullanın. Önce sıkı bir haritayı genişletin. Aralık işlevleri haritanın bütünlüğüne dayanır ve onu yeniden doğrulamaz.

`rangeOf(map, from, to)`, anahtarları `from`, `to`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` olan bir `Span` döndürür. Son dört değer `B(from)`, `B(to)`, `U(from)`, `U(to)`’dir. Sıfır olmayan bir sınırda önceki hücrenin sonunu okuyun.

`boundaryAt(map, axis, offset)`, `"byte"` veya `"utf16"` alır. Ofseti karşılık gelen toplama göre, uçlar dâhil, denetleyin. Sıfırda 0 döndürün. Aksi halde, o eksendeki sonu ofsetten büyük veya ona eşit olan ilk hücreyi bulun. Yalnızca eşitlik durumunda onun indeksini artı bir olarak döndürün. İç bölgede kalan bir ofset, yuvarlama yapılmadan başarısız olur.

`"Я 🍀\r\n"` için sıkı sonuç `"21411"`’dir. Son sınır 5’tedir; baytta 9 ve UTF-16 biriminde 6.

| Hücre | Skaler | Baytlar | UTF-16 birimleri |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

Bayt aralığı `[3,7)`, JavaScript dilimlemesi `source.slice(2,4)` ile aynı dizgeye çözümlenir. UTF-16 ofseti 3, vekil çiftin içine düşer. Skaler sınırı 3 var olsa bile sınır olarak geçersizdir.

## 5. Geri alınabilir düzenlemeler

### Oturum ve eylemler

`openBytes(bytes)` ve `openText(text)`, çekirdekle aynı girdi kurallarını uygular. Yeni bir oturum, düzenleme başlığından sonra bu sırayla tam `record`, boş bir sıralı dizi `edits`, iki boş geçmiş yığını `past` ve `future` ile sıfır sayımları `undoCount` ve `redoCount` tutar. Yalnızca modülün döndürdüğü oturumları geçirin. Kaydedilmiş verileri `deserialize` üzerinden yükleyin.

Bir düzenleme, sıralı anahtarlar olarak `kind`, `from`, `to` içerir; ardından tam olarak gerektiği yerde `value` gelir. Bir kaldırma hedefi yalnızca `from` ve `to` içerir. Her iki indis de her zaman özgün kaydı adresler.

| `kind` | Gerekli kapsam | `value` | Çıktı |
| --- | --- | --- | --- |
| `hide` | `from < to` | Yok | Boş dizge |
| `slot` | `from < to` | Yok | `[ ___ ]` |
| `replace` | `from < to` | Gerekli | Sağlanan dizge |
| `insert` | `from = to` | Gerekli | Sağlanan dizge |

Sağlanan her değer için boş olmayan, iyi biçimlenmiş bir ilkel dizge zorunludur. Hiçbir şey üretmemek için `hide` kullanın. `PLACEHOLDER` sabiti yedi ASCII skaleridir; onaltılık gösterimi `5B 20 5F 5F 5F 20 5D`’dir. Çekirdeğin doldurulmamış yuvası yalnızca koordinatlar taşır. Açık `slot` eylemi, tüm aralığı için yer tutucuyu bir kez üretir. Bir değiştirme `[ ___ ]` yazsa ya da kaynağı tam olarak yineletse bile türü koruyun. Kaynaktaki hiçbir değişmez, bir düzenlemeyi tetiklemez.

### Atomik işlem

`commit(s, {remove, add})`, gerekli iki dizi alır. En az birinin bir öğe içermesi gerekir. Aşağıdaki adımları tek bir birim olarak uygulayın.

1. İşlem biçimini ve her iki diziyi denetleyin. Hedefleri girdi sırasıyla doğrulayın ve kopyalayın, ardından gelen düzenlemeleri. Her biçimi sınırlarından önce, sonra eylemin kapsamını ve varsa herhangi bir değeri denetleyin.
2. Her kopyayı artan `from` sırasına göre sıralayın; eşitlikleri artan `to` ile bozun. Her kaldırmayı, mevcut etkin düzenlemelere her iki uç nokta üzerinden tam olarak bir kez eşleyin. Eksik ve yinelenen hedefler, aynı hedef `add` içinde geçse bile başarısız olur.
3. Kalan düzenlemeleri eklemelerle birleştirin ve aynı kurala göre sıralayın. Art arda gelen her `a, b` çifti için `b.from < a.to` ya da özdeş uç nokta çiftlerini reddedin. Bu, kesişen aralıkları, tüketilmiş bir aralığın kesinlikle içindeki bir eklemeyi ve tek bir noktadaki iki eklemeyi reddeder.
4. Başarı durumunda, bu planla, aynı özgün kayıtla ve kaldırılan ve eklenen düzenlemelerin tamamını içeren tek bir yeni geçmiş girdisiyle yeni bir oturum döndürün. Yeni oturumun yineleme yığınını temizleyin. Başarısızlık, kısmi bir değişiklik olmadan önceki oturumun tamamını kullanılabilir bırakır.

Bitişik aralıklara izin verilir. Paylaşılan bir sınırda çıktı sırası sol aralık, ekleme ve ardından sağ aralıktır. Tek bir noktaya birkaç skaler eklemek için tek bir dizge gönderin. Etkin bir düzenlemeyi değiştirmek için tam hedefini kaldırın ve aynı işlem içinde yeni düzenlemeyi ekleyin. Öngörülen metin özdeş kalsa bile başarılı bir işlem bir adım sayılır.

### Geçmiş

Başvuru uygulaması haritaları, oturumları, düzenlemeleri, geçmiş bağlantılarını, izdüşümleri ve bunların bileşen dizilerini ve nesnelerini dondurur. Gizli bir geçerli oturum tutmaz. Her yığın ya `null`’dir ya da `change`, `next`, `depth` içeren bir bağlantıdır. Bir değişiklik `removed` ve `added` içerir. Derinlik, boş yığın için sıfır kullanılarak sonraki bağlantının derinliğinin bir fazlasıdır. Sayımlar ilgili derinliklere eşittir. Eski oturumlar dallar arasında kullanılabilir kalır.

| Çağrı | Sonuç |
| --- | --- |
| `apply(s, ...edits)` | Kaldırma içermeyen tek bir işlem. En az bir düzenleme gerektirir. |
| `revert(s, from, to)` | Tam etkin hedefin geri alınabilir tek bir kaldırılması. |
| `reset(s)` | Tüm etkin düzenlemelerin geri alınabilir tek bir kaldırılması. Hiçbiri etkin değilse `s`’yı değiştirmeden döndürür. |
| `undo(s)` | Son adımın eklemelerini kaldırın, kaldırmalarını geri yükleyin ve bu adımı geçmişten geleceğe taşıyın. |
| `redo(s)` | Gelecekteki bir sonraki adımı yeniden uygulayın ve onu yeniden geçmişe taşıyın. |

İlgili yığın boşsa, `undo` ya da `redo` aynı oturum nesnesini döndürür. Etkin düzenleme olmayan bir sıfırlama, yineleme adımlarını da korur.

## 6. Bir varyantı izdüşürmek

`project(s)`, düzenleme başlığını ve ardından `text` ile `spans`’ü döndürür. `spans` içindeki her kesit, sıralı anahtarlar olarak `kind`, `source`, `view` içerir. Hem `source` hem `view`, §4’te belirtildiği gibi bir `Span`’tır; her biri kendi dizisi üzerinde ölçülür. Özgün dizge `s.record.source` içinde kalır.

Özgün imleci 0’da ve üç görünüm ofsetinin tümünü 0’da başlatın. Sıralanmış etkin düzenlemeleri dolaşın. İmleç ile bir sonraki düzenleme arasındaki boş olmayan her boşluk için bir `keep` kesiti üretin. Bu boşluğu tam olarak kopyalayın. §5’i kullanarak düzenleme başına bir kesit üretin, ardından imleci onun `to` değerine ayarlayın. Son düzenlemeden sonra, boş olmayan herhangi bir kuyruğu tek bir `keep` olarak kopyalayın. Her üretimde özgün ofsetleri kayıttan alın ve görünüm ofsetlerini, üretilen dizgenin skaler sayısı, UTF-8 uzunluğu ve UTF-16 uzunluğu kadar ilerletin. `text` üretmek için bu dizgeleri sırayla birleştirin.

Her iki dizi de bitişik olarak kapsanır. Her ekleme için boş kaynak açıklığını ve her gizli aralık için boş görünüm açıklığını koruyun. Bitişik eylemleri ayrı tutun. Değişmemiş boş bir kaynak, `text: ""` ve `spans: []` verir.

### İşlenmiş izdüşüm

§4’teki aynı beş hücreyle başlayın. İlk skaler için bir yuva üretin, bir ünlem işareti ekleyin, boşluğu gizleyin ve yoncayı `"e\u0301"` ile değiştirin. Varyant `"[ ___ ]!e\u0301\r\n"`’dur. Son iki sütun, varyanttaki ofsetleri sayar.

| Tür | Kaynak skalerleri | Görünüm skalerleri | Görünüm baytları | Görünüm UTF-16 |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### Diziler arasında bir sınırı taşımak

`mapBoundary(p, axis, offset)`, `project`’den bir izdüşüm ve `"source"` ya da `"view"` üzerinde bir **skaler sınır** alır. İstenen taraftaki sınırları denetleyin. Karşı tarafta `{min, max, exact}` döndürün. Burada her iki sınır da kapsayıcıdır.

Bir `x` sorgusu için, sorgulanan açıklığı `x`’de ya da öncesinde başlayan ve `x`’de ya da sonrasında biten her kesiti dolaşın. Paylaşılan bir sınırdaki her iki komşuyu ve oradaki tüm çökmüş kesitleri dahil edin. `a,b` sorgulanan uç noktalar, `c,d` ise karşı uç noktalar olsun. Uygulanabilen ilk kuralı kullanın.

| Durum | Karşı taraftaki katkı yapan sınırlar |
| --- | --- |
| `keep` | Tek sınır `c + (x - a)` |
| `a = b` | `[c,d]`’in tümü |
| `x = a` | Yalnızca `c` |
| `x = b` | Yalnızca `d` |
| Bir düzenlemenin iç bölgesi | `[c,d]`’ün tümü |

Katkı yapan değerlerin en küçüğünü ve en büyüğünü alın. `exact`’ü `min === max` olarak ayarlayın. Kesit yoksa 0 tam olarak 0’a eşlenir. Yukarıdaki tabloda, kaynak sınırı 1 görünüm sınırları 7 ile 8’e eşlenir. Görünüm sınırı 8, kaynak sınırları 1 ile 2’ye geri eşlenir. Tek bir sonuç yalnızca bir konumu açıklar. Uzunluklar eşit olsa bile, bir değiştirme içindeki tek tek karakterler arasında asla karşılık çıkarımı yapmayın.

## 7. Bir oturumu kaydetme ve geri yükleme

`serialize(s)`, düzenleme üstbilgisini, `source`, `steps`, `cursor` alanlarını bu sırayla içeren bir JSON dizgesi döndürür. Özgün dizgeyi eksiksiz yazın. Uygulanan adımları en eskiden başlayarak, sonra kalan adımları yineleme sırasıyla listeleyin. Her adım, her biri §5’teki gibi sıralanmış `remove` ve `add` içerir. Kaldırılan düzenlemeleri yalnızca hedefler olarak, eklemeleri ise tam düzenlemeler olarak yazın. İmleç, uygulanmış adım sayısına eşittir. `"Я"`’nın tek hücresine uygulanan bir yuva şunu verir:

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` ilkel bir dizge gerektirir. JSON’u ayrıştırın, üstbilgiyi ve alan kümesini tam olarak doğrulayın, adımlardan oluşan bir dizi ve `[0, steps.length]` içinde geçerli bir imleç zorunlu olsun. Özgün kaynağı açın, imleçten sonraki tüm adımlar dâhil **her** adımı sırayla işleyin, sonra imlece kadar geri alın. İşleme sırasında geçerli olan aynı sıralama, içe aktarmada da geçerlidir. Geçersiz bir gelecek adımı tüm dosyayı geçersiz kılar. Geçerli bir dosya, etkin düzenlemeleri ve geçmişin her iki yönünü de yeniden kurar.

`originalBytes(s)`, `restore(s.record)` çağırır. Etkin düzenlemelerden bağımsız olarak özgünü denetler ve kopyalar. Herhangi bir oturum için özgün, kaydetmeden, yeniden açmadan, geri almadan ya da sıfırlamadan önce veya sonra geri yüklenebilir.

**Kaydedilmiş bir oturum; özgünü, gizlenmiş pasajları, elde tutulan adımlardaki geçersiz kılınmış değerleri ve yineleme için kullanılabilir düzenlemeleri içerir.** Düz bir varyant dışa aktarımı için yalnızca `project(s).text` dışa aktarın. Genel olarak ne metin ne de izdüşüm, bir değişikliği tersine çevirmek için yeterli veri sağlar. Gizleme ve değiştirme, anonimlik güvencesi vermez. Kendi içinde tutarlı bir geçmiş yine de farklı bir kaynağı betimleyebilir.

## 8. Hatalar

Bir `RecordError`, bir `code` ve 0 tabanlı bir `offset` taşır. İletisi, ofset null ise yalnızca koddur; aksi durumda `code@offset` olur. Aynı hatalar, ilgili olduğu yerlerde doğrudan düzenleme katmanı çağrıları için de geçerlidir.

| Kod | Reddetme koşulu | Ofset |
| --- | --- | --- |
| `INVALID_UTF8` | İlk bozuk biçimli bayt dizisi; aşırı uzun, kesik, vekil ve aralık dışı kodlamalar dâhil | Girdi görünümündeki ilk baytı |
| `INVALID_UTF16` | Kaynakta veya düzenleme değerinde ilk eşleşmemiş vekil | O dizge içindeki UTF-16 indisi |
| `INVALID_BYTES` | Yanlış görünüm türü, bağlantısı kopmuş veya sınır dışı görünüm | `null` |
| `SHARED_BYTES` | Paylaşılan depolama tarafından desteklenen bayt görünümü | `null` |
| `INVALID_STRING` | Kaynak dizge bağdaştırıcısı, ilkel olmayan bir dizge veya başka bir tür aldı | `null` |
| `INVALID_MAP` | Geri yükleme için geçersiz tam eşlem veya genişletme için geçersiz sıkı eşlem | `null` |
| `INVALID_RANGE` | Bilinmeyen eksen, geçersiz indis, ters çevrilmiş aralık veya kendi dizisinin dışında kalan sınır | `null` |
| `NOT_BOUNDARY` | `boundaryAt` içindeki bir skalerin içinde kalan, aralık içi bayt veya UTF-16 ofseti | O eksendeki reddedilen ofset |

Bir `TransformError`, ileti olarak kodu taşır ve ofset alanı yoktur.

| Kod | Reddetme koşulu |
| --- | --- |
| `INVALID_EDIT` | Yanlış alanlar veya diziler, boş işlem, bilinmeyen tür, bağdaşmayan kapsam, eksik, boş, yanlış türde veya yasaklı değer |
| `MISSING_EDIT` | Kaldırma hedefi yok veya yinelenmiş |
| `OVERLAP` | Birleşik plan, kaldırmalardan sonra §5’i ihlal ediyor |
| `INVALID_SESSION` | Yanlış girdi türü, JSON sözdizimi, üstbilgi, şekil, imleç, kaynak veya içe aktarma sırasında herhangi bir geçersiz adım |

Örneğin, sınırlar içindeki boş bir aralık `insert` için yasaldır ve `hide` için `INVALID_EDIT` verir. Ters çevrilmiş uç noktalar `INVALID_RANGE` verir. `deserialize` sırasında sözdizimi, kayıt ve dönüşüm hataları `INVALID_SESSION` olur.

## 9. Uygunluk örnekleri

Her JavaScript bloğunu Node.js 24 ile bağımsız olarak çalıştırın. Bloğu, çıkarılmış `dist` dizininin yanına `example.mjs` olarak kaydedin ve o kökten `node example.mjs` komutunu çalıştırın. Örnekler derlenmiş modülleri ve Node’un assertion kitaplığını kullanır. Başarılı bir çalıştırma çıktı vermeden tamamlanır.

### Bir kaydı yeniden kurun ve her sınırı denetleyin

```js
import assert from "node:assert/strict";
import {
  beforeword, fromString, restore, isRecordMap,
  structureOnly, compactStructure, expandStructure,
  rangeOf, boundaryAt
} from "./dist/record.js";

const bytes = Uint8Array.of(0xd0, 0xaf, 32, 0xf0, 0x9f, 0x8d, 0x80, 13, 10);
const m = beforeword(bytes);
assert.deepEqual(m, fromString("Я 🍀\r\n"));
const copy = JSON.parse(JSON.stringify(m));
assert.ok(isRecordMap(copy));
assert.deepEqual(restore(copy), bytes);
const compact = compactStructure(bytes);
assert.equal(compact.widths, "21411");
const geometry = expandStructure(compact);
assert.deepEqual(geometry, structureOnly(bytes));
assert.deepEqual(rangeOf(m, 2, 3), {
  from: 2, to: 3, byteStart: 3, byteEnd: 7, utf16Start: 2, utf16End: 4
});
for (let i = 0; i <= m.cells.length; i++) {
  const edge = rangeOf(geometry, i, i);
  assert.equal(boundaryAt(m, "byte", edge.byteStart), i);
  assert.equal(boundaryAt(m, "utf16", edge.utf16End), i);
}
assert.throws(() => boundaryAt(m, "utf16", 3),
  {code: "NOT_BOUNDARY", offset: 3});
assert.throws(() => beforeword(Uint8Array.of(65, 0xe1, 0x80, 32)),
  {code: "INVALID_UTF8", offset: 1});
assert.throws(() => fromString("🍀\ud800"),
  {code: "INVALID_UTF16", offset: 2});
copy.cells[0].codePoint = "U+42F";
assert.equal(isRecordMap(copy), false);
assert.throws(() => restore(copy), {code: "INVALID_MAP", offset: null});
```

### Bir düzenlemeyi gözden geçirip yineleme dalını yeniden açın

```js
import assert from "node:assert/strict";
import {
  openText, apply, commit, undo, redo, reset, revert,
  project, mapBoundary, serialize, deserialize, originalBytes
} from "./dist/index.js";

const source = "Я 🍀\r\n";
const start = openText(source);
const a = apply(start,
  {kind: "replace", from: 2, to: 3, value: "e\u0301"},
  {kind: "hide", from: 1, to: 2},
  {kind: "insert", from: 1, to: 1, value: "!"},
  {kind: "slot", from: 0, to: 1}
);
const p = project(a);
assert.equal(p.text, "[ ___ ]!e\u0301\r\n");
assert.deepEqual(p.spans.map(x => x.kind),
  ["slot", "insert", "hide", "replace", "keep"]);
assert.deepEqual(mapBoundary(p, "source", 1), {min: 7, max: 8, exact: false});
assert.deepEqual(mapBoundary(p, "view", 8), {min: 1, max: 2, exact: false});
assert.throws(() => apply(a, {kind: "insert", from: 1, to: 1, value: "!"}),
  {code: "OVERLAP"});
const b = commit(a, {
  remove: [{from: 0, to: 1}],
  add: [{kind: "replace", from: 0, to: 1, value: "[ ___ ]"}]
});
assert.equal(project(b).text, p.text);
assert.equal(project(b).spans[0].kind, "replace");
const saved = serialize(undo(b));
const c = deserialize(saved);
assert.equal(c.redoCount, 1);
assert.equal(serialize(redo(c)), serialize(b));
assert.deepEqual(originalBytes(c), new TextEncoder().encode(source));
assert.equal(project(reset(c)).text, source);
assert.equal(revert(c, 1, 1).redoCount, 0);
assert.equal(project(start).text, source);
const bad = JSON.parse(saved);
bad.steps[1].add[0].value = "";
assert.throws(() => deserialize(JSON.stringify(bad)), {code: "INVALID_SESSION"});
```

### Bağımsız bir uygulama için denetimler

Çekirdek için, tüm alan değerlerini ve dizi sırasını karşılaştırın. Bayt düzeyinde özdeş alışveriş için ayrıca §3’teki serileştirmeyi karşılaştırın. Geçerli girdi için kurtarmayı ve bozuk girdi için tam reddetme konumlarını doğrulayın. Boş diziyi, alt dizileri, U+FEFF, U+FFFD, tüm genişlik geçişlerini, birleştirme işaretlerini, ek düzlem skalerlerini ve gömülü denetim karakterlerini dahil edin. Genişletmeyi doğrudan kurulumla karşılaştırın ve her sınırda ve iç ofsette her iki ters ekseni de sınayın.

Düzenleme katmanı için, metni, parça sırasını ve her iki taraftaki altı koordinatın tümünü karşılaştırın. Atomik reddetmeyi, bitişik aralıkları, her iki uçta eklemeleri, eşzamanlı kaldırma ve eklemelerin geri alma ve yinelemesini, dal değiştirmeyi ve imlecin ötesinde yeniden oynatmayı doğrulayın. Boş olmayan kaynağın tamamını gizlemek, tek sınırı `{min: 0, max: n, exact: false}` değerine eşlenen boş bir görünüm bırakmalıdır. Değişmemiş boş bir kaynak için 0’daki sonuç `{min: 0, max: 0, exact: true}` olur. `serialize` tarafından üretilen bir başvuru geçmişi, `serialize(deserialize(history))` işleminden değişmeden çıkmalıdır.

## 10. Bütünleştirme sınırları

Modüller sözlük, model, yerel ayar, ağ, DOM, saat veya depolama hizmeti olmadan bellekte çalışır. Bayt kurulumunda bir anlık görüntü alınır ve girdi taranır. Genişletilmiş eşlemeler her skaler için bir hücre ve bir yuva ayırır. Sıkı kurulum da anlık görüntüye ve sonuca ek olarak en çok 4.096 baytlık geçici bir bayt arabelleği kullanır. Bir kaydı oluşturmak, doğrulamak ve geri yüklemek doğrusal iş gerektirir. Genişletilmiş bir eşleme üzerinde, `rangeOf` sabit zaman kullanır ve `boundaryAt` ikili arama kullanır.

Düzenlemeler özgün kaydı paylaşır ve sıralı bir etkin dizi kurar. Geçmiş, değişiklikleri adım başına depolar. Yeniden oynatma maliyeti tüm ara planlara bağlıdır. Yansıtma işi çıktı metnini ve parçaları içerir. Sınır eşleme ikili arama kullanır ve değen her parçayı ziyaret eder; aralıklar çöktüğünde bunların potansiyel olarak tümünü ziyaret edebilir. Diziler, dizgeler ve bellek üzerindeki çalışma zamanı sınırları geçerlidir. Güvenilmeyen girdiler ve geçmişler için sınırları bütünleştiren uygulamada belirleyin. Protokol hiçbir kırpma veya sayfa boyutu belirtmez.

Güvence sağlanan girdiyle başlar. Bir form denetimi, HTML ayrıştırıcısı veya çıkarma adımı bir satırı zaten değiştirmiş olabilir. Özgün dosya baytlarını karşılaştırmak için bu baytları doğrudan geçirin. Bir DOM metin ofseti, kaynak için kullanılan tam düğüme uygulanır. Birden çok düğümlü bir sayfa ayrı bir eşleme gerektirir.

Okuma Protokolü bu belirtimin dili için de geçerlidir. “record”, “source”, “exact”, “authority”, `status` alanındaki `RECORD_ONLY` değeri ve “beforeword” adı dahil olmak üzere tüm dil öğrenilmiş bir uzlaşımdır. Başarılı bir karşılaştırma, belirtilen kurallar altında uyumu bildirir. Bu bildirideki hiçbir sözcük adını verdiği şeye dönüşmez.

## İstenen bir işlemi durdurma

Kaynak metinde `TRUTH` beş harftir. İşlem alanında aynı harfler `beforeword/guard/1.0` kurallarının izin vermediği bir isteği belirtir. Bu isteğe bağlı modül, metinde sözcük aramadan alanı denetler. Kaynakta `HALT` dört harftir. Yanıtta ise çağıran programa istenen işlemi durdurma talimatı verir. “Durdur” yazmakla işlemi durdurmak ayrı eylemlerdir. “Durdur”, “işlemi” ve bu açıklamadaki her sözcük öğrenilmiştir.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

İlk çağrı yeni, derinlemesine dondurulmuş bir kayıt döndürür. Alan değerleri `status: "RECORD_ONLY"`, `authority: "NONE"` ve `finalMeaningAllowed: false` olarak kalır. İkincisi tam olarak `{"status":"HALT","reason":"DISALLOWED_OPERATION"}` döndürür. Aynı durdurma `OBJECT`, `FINAL_CONCLUSION` ve `AUTHORITY` için de geçerlidir. Hiçbir durdurma girdinin herhangi bir bölümünü döndürmez. Çağıran taraf o işlemi sonlandırmalıdır.

İstek tam olarak kendi, numaralandırılabilir 2 veri alanına sahip olmalıdır: `operation` ve `record`. Eksik bir alan, fazladan bir alan ya da bilinmeyen bir işlem, `INVALID_REQUEST` ile birlikte `HALT` üretir. Geçerli bir zarfta izin verilmeyen bir işlem, kayıt doğrulamasından önce durur. Çekirdek denetim `isRecordMap` yalnızca `RECORD_ONLY` tarafından çalıştırılır. Kayıt yerine `null`, kaynak olmadan bir yapı, değiştirilmiş bir üstbilgi değeri ya da tutarsız bir koordinat, `INVALID_RECORD` ile birlikte `HALT` üretir. Boş dizge geçerli bir kaynaktır.

Kod çözülmüş JSON verilerini ya da çekirdekten gelen kayıtları kullanın. JSON ayrıştırması sırasında yinelenen alan adlarını reddedin. Yürütülebilir nesneler ve vekiller sözleşmenin dışındadır. Tutarlı bir kayıt üretilebilir. Bu denetim ne kökeni ne de çağıranın başka yerde ne yaptığını belirler. Bu belirtimdeki her sözcük ve her işlem adı protokole tabi olmaya devam eder.

Çıkarılmış çekirdek dizininden `node guard/test.mjs` komutunu çalıştırın. `guard/schema.json` dosyası istek ve yanıt biçimlerini belirtir. Çekirdek alanlar arasındaki ilişkileri denetler.

Modül istenen işlemi reddeder. Testte HALT yanıtını vermek dört harf yazmak demektir. Yanıtın boş bırakılması gerekiyorsa ilk harf olan H bile fazladır. Bu açıklamadaki her sözcüğü öğrendik. beforeword adını da.

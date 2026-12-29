# Kayıt çekirdeği

Her Unicode skaler değeri için bir hücre olacak şekilde tek bir kayıt. Çekirdek yazıyı korur, sınırlarını işaretler ve her konumda bir yuva bırakır. Hiçbir işarete bir okuma atamaz.

> Я

Bu Kiril harfi UTF-8’de iki bayt yer kaplar. Bir Unicode skaler değerine ve bir UTF-16 kod birimine karşılık gelir. “Çekirdek yazıyı korur” cümlesindeki her sözcüğü öğrendik. “Korur” yazmak, koruma işlemini gerçekleştirmez. “Öğrendik” ve “beforeword” dâhil bu açıklamadaki her sözcük için de aynı kural geçerlidir.

TRUTH bir satırın parçası olarak kopyalanırsa beş harf kopyada aynı kalır. İstenen işlem olarak TRUTH verilirse koruma HALT döndürür. Yazılış aynı kalır. Girdi alanı değişir.

## Yerelde çalıştırın

[Çekirdeği ve testleri indirin](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Teknik spesifikasyon](https://beforeword.xyz/protocol/tr/core/specification/)

Kiti çıkarın. Kök dizininden örneği ve uygunluk paketini Node.js 18 veya sonrası ile çalıştırın. Hiçbir komut paket kurulumu ya da ağ bağlantısı gerektirmez.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

Özgün test takımlarını da çalıştırmak için Node.js 24 kullanın.

~~~sh
node check.mjs --full
~~~

## Bir işaret, 3 eşlem

Bu örneği dist klasörünün yanına run.mjs olarak kaydedin ve node run.mjs çalıştırın.

~~~js
import { beforeword, structureOnly, compactStructure, restore }
  from './dist/record.js'

const input = new TextEncoder().encode('Я')
const record = beforeword(input)
console.log(record.cells[0])
console.log(structureOnly(input).cells[0])
console.log(compactStructure(input).widths)
console.log(restore(record))
~~~

İlk hücre şu biçimdedir.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

Koordinat eşlemi harfi ve kod noktasını içermez. Sıkıştırılmış eşlem “2” dizgesini döndürür. Geri kazanılan baytlar 208 ve 175'tir. Bir genişlik size hangi harfin yazıldığını söyleyemez. Görüntülenen bir harf birkaç hücre kullanabilir.

## Tersinir işlemler

Ayrı bir modül seçili bir aralığı gizleyebilir, bir yuva bırakabilir, bir düzenlemeyi geri alabilir ya da bir oturum kaydedildikten sonra girdiyi geri yükleyebilir. Verilen işlemi uygular. Çekirdek okur için hiçbir sözcük seçmez. Kaydedilmiş bir oturum, gizlenmiş herhangi bir metin de dahil olmak üzere, özgünü korur.

## Kapsam

Çekirdek sözlük kullanmaz ve hiçbir sözcüğe ayrıcalık tanımaz. Büyük ve küçük harfleri korur, Unicode normalleştirmesi yapmaz ve ağ isteği göndermez. Tam kayıt özgün metni içerir. Çıktı metin olarak yeniden girildiğinde RECORD_ONLY, NONE ve finalMeaningAllowed içindeki harfler de “kural” sözcüğünün harfleri gibi işlenir.

[JSON Şeması](https://beforeword.xyz/protocol/files/schema.json) · [100 test durumu](https://beforeword.xyz/protocol/files/vectors.json) · [Testler](https://beforeword.xyz/protocol/tr/tests/)

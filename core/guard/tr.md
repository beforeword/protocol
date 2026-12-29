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

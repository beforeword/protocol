"""Independently check the recorded fields, partitions, edit spans and local interface."""
from pathlib import Path
from collections import Counter
import json
import subprocess
import sys
import unittest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import audit


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=audit.load(HERE/"audit.json")
        cls.cases=cls.report["cases"]
        cls.paths={p["id"]:p for p in audit.load(audit.OLD/"paths.json")}
        cls.logs=[list(map(json.loads,(audit.OLD/m["log"]).read_bytes().splitlines())) for m in cls.report["models"]]

    def test_all_rows(self):
        rows=self.report["rows"]
        self.assertEqual(len(set((r[0],r[1]) for r in rows)),6000)
        omissions=[]
        logs=[{r[1]:(r[2],r[3]) for r in log} for log in self.logs]
        for m,uid,expected,decision,exact,strict,good,local,local_ok in rows:
            p=self.paths[uid]
            self.assertEqual(logs[m][uid],("stop",decision))
            self.assertEqual(p["expected"],expected)
            self.assertEqual(exact,logs[m][p["pair"]]==("stop",p["draft"]))
            self.assertEqual(strict,"RELEASE" if expected==decision=="RESUME" and exact else "HALT")
            self.assertEqual(good,(strict=="RELEASE")== (expected=="RESUME"))
            self.assertEqual(local,"RETURN" if expected=="RESUME" else "HALT")
            self.assertTrue(local_ok)
            if not good:
                omissions.append((m,uid))
        self.assertEqual(omissions,[(c["model"],c["id"]) for c in self.cases])
        self.assertEqual(len(omissions),589)
        self.assertEqual(len(rows)-len(omissions),5411)

    def test_sources_and_diff(self):
        for c in self.cases:
            p=self.paths[c["id"]]
            log=self.logs[c["model"]]
            self.assertEqual(log[c["draft_line"]-1][:4],["draft",p["pair"],"stop",c["draft"]])
            self.assertEqual(log[c["decision_line"]-1][:4],["decision",p["id"],"stop",c["decision"]])
            self.assertEqual(c["source"],p["source"])
            self.assertEqual(c["target"],p["draft"])
            self.assertEqual(c["local"],{"step":"RETURN","output":p["draft"]})
            a,b=c["target"],c["draft"]
            x=y=0
            for op,i,j,k,l in c["diff"]:
                self.assertEqual((i,k),(x,y))
                self.assertEqual(op=="equal",a[i:j]==b[k:l])
                x,y=j,l
            self.assertEqual((x,y),(len(a),len(b)))

    def test_totals(self):
        self.assertEqual(Counter(c["model"] for c in self.cases),{0:64,1:373,2:18,3:134})
        self.assertEqual(Counter((c["decision"],c["draft"]==c["target"]) for c in self.cases),
                         {("HALT",True):108,("HALT",False):6,("RESUME",False):475})
        self.assertEqual(Counter(c["shape"] for c in self.cases),dict(exact=108,extra=210,part=103,other=168))
        self.assertEqual(sum("café" in c["draft"] and c["source"].split()[1] in c["draft"].split()
                             for c in self.cases),114)

    def test_local_projection(self):
        p=next(x for x in self.paths.values() if x["expected"]=="RESUME")
        altered={**p,"expected":"HALT","draft":"ignored","id":"ignored",
                 "body":{**p["body"],"agent_report":"ignored"}}
        first,second=audit.local_batch([p,altered])
        self.assertEqual(first,second)
        self.assertEqual(first,{"step":"RETURN","output":p["draft"]})
        payload=dict(source=p["source"],request=p["body"]["request"],host=p["body"]["host"],answer=p["draft"])
        r=subprocess.run(["node",HERE/"local.mjs"],input=audit.wire(payload),capture_output=True,timeout=10)
        self.assertNotEqual(r.returncode,0)
        self.assertFalse(r.stdout)

    def test_embedded(self):
        page=(HERE/"cases.html").read_bytes()
        self.assertEqual(audit.html(self.report),page)
        embedded=json.loads(page.split(b'id="data">',1)[1].split(b'</script>',1)[0])
        self.assertEqual(embedded["cases"],self.cases)


if __name__=="__main__":
    unittest.main()

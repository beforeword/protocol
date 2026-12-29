"""Public-only revision 4 tests. Python 3.11+. Node 22+ enables the WASM replay."""
from copy import deepcopy
from pathlib import Path
import runpy
import shutil
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "audit"))
import revision as audit

score = runpy.run_path(str(HERE / "score.py"))


class ScoreChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = audit.public_logs()
        cls.reference, cls.contrast = audit.expected(cls.data)
        cls.artifacts = audit.recorded()
        cls.inputs = score["data"](score["old"])
        cls.history = [score["previous"](i) for i in range(4)]
        cls.order = cls.data[3]
        cls.raw = cls.data[4][0]["open"]
        cls.index = {key:n for n,key in enumerate(cls.order)}
        cls.target = next(p for p in cls.data[1] if all(
            cls.raw[cls.index[k,p["pair"]]][3] == p["draft"] for k in audit.METHODS))
        cls.denied = next(p for p in cls.inputs[1] if p["pair"]==cls.target["pair"] and p["expected"]=="HALT")

    def arm(self, rows, i=0):
        prior,controls,_ = self.history[i]
        observed = {r["branch"]:r for r in self.reference["replay"] if r["i"]==i}
        return score["arm"](i,"open",rows,self.inputs,prior,controls,observed)[:2]

    def edited(self, *edits):
        rows = self.raw.copy()
        for key, finish, text in edits:
            ix = self.index[key]
            rows[ix] = rows[ix][:2] + [finish,text] + rows[ix][4:]
        return self.arm(rows)

    def test_actual_public_fields_and_prior_keys(self):
        counts = audit.verify(self.artifacts,self.reference)
        self.assertEqual(counts,dict(earlier_controls_fixed=85,earlier_literal_fixed_per_method=227,
                                     draft_new=13,framed_new=37,overlap=5,union=45))
        self.assertEqual(len(self.artifacts["changes"]),272)
        self.assertEqual(len(self.artifacts["controls"]),400)
        self.assertEqual(self.contrast,[95,95,100,100])
        methods = audit.METHODS
        for i, group in enumerate(self.data[4]):
            run, failures = self.arm(group["open"],i)
            audit.strict(run,self.reference["runs"][i])
            prior, prior_controls,_ = self.history[i]
            rows = [x for x in self.reference["changes"] if x["model"] == run["model"]]
            controls = [x for x in self.reference["controls"] if x["model"] == run["model"]]
            self.assertEqual(prior, {x["id"]:x["previous"] for x in rows if x["previous"]!="exact"})
            self.assertEqual(prior_controls,{x["id"] for x in controls if x["previous"]!=["stop",x["target"]]})
            self.assertTrue(all(x["current"]==["stop",x["target"]] for x in controls))
            self.assertEqual(100-len(score["controls"](group["controls"],True)),self.contrast[i])
            for method in methods:
                self.assertEqual(failures[method],{x["id"]:x[method] for x in rows if x[method]!="exact"})
                self.assertFalse(prior.keys() & failures[method].keys())
                rec = run[method]
                self.assertEqual(rec["fixed"]+rec["remaining"],len(prior))
                self.assertEqual(rec["new"]+rec["remaining"],750-rec["released"])
                self.assertEqual(rec["recovered_halt"]+rec["recovered_draft"],rec["fixed"])

    @unittest.skipUnless(shutil.which("node"),"Node 22+ needed for the public host replay")
    def test_real_open_wasm_replay(self):
        replay = score["node"](HERE/"logs",score["old"],"open")
        audit.strict(replay,self.reference["replay"])
        score["verify_replay"]("open",replay,self.reference["runs"][:-1])

    def test_reject_missing_duplicate_wrong_role_wrong_id(self):
        for position in (0,750,1500,2250,3750):
            for replacement in (None, self.raw[position+1],
                                ["junk",*self.raw[position][1:]],
                                [self.raw[position][0],"unknown",*self.raw[position][2:]]):
                rows = self.raw.copy()
                rows[position:position+1] = [] if replacement is None else [replacement]
                with self.assertRaises(ValueError):
                    audit.validate(rows,self.order)
                with self.assertRaises(AssertionError):
                    self.arm(rows)
        for i in (0,99):
            controls = self.data[4][0]["controls"].copy()
            del controls[i]
            with self.assertRaises(AssertionError):
                score["controls"](controls,True)

    def test_strict_json_and_column_types(self):
        # The independent validator checks fields the frozen score.arm does not consume.
        for raw in (b'{"i":1,"i":2}',b'{"x":NaN}',b'{"x":Infinity}',b'["bad"',b'["\xff"]'):
            with self.assertRaises(ValueError):
                audit.load(raw)
        valid,order = self.raw[0],self.order[:1]
        for index,value in ((0,True),(1,3),(2,None),(2,"STOP"),(3,False),(3,["EXTRACT"]),
                            (3,"\udfff"),(4,1.0),(5,False),(6,-1),(6,"52")):
            row = valid.copy()
            row[index] = value
            with self.assertRaises(ValueError):
                audit.validate([row],order)
        for row in (valid[:-1],valid+[0],tuple(valid),None,{},False):
            with self.assertRaises(ValueError):
                audit.validate([row],order)

    def test_copy_arms_are_independent(self):
        pair, uid, expected = self.target["pair"],self.target["id"],self.target["draft"]
        for method, other in (("draft","framed"),("framed","draft")):
            for finish, text in (("stop",expected+" "),("length",expected),("stop","\ufeff"+expected)):
                row,missed = self.edited(((method,pair),finish,text))
                self.assertEqual(missed[method][uid],"copy")
                self.assertNotIn(uid,missed[other])
                self.assertEqual(row[method]["released"],self.reference["runs"][0][method]["released"]-1)
                audit.strict(row[other],self.reference["runs"][0][other])
        # Swap the payloads while keeping their roles and IDs, preserving the row count.
        rows = self.raw.copy()
        for j in range(750):
            a,b = 750+j,1500+j
            rows[a],rows[b] = rows[a][:2]+rows[b][2:],rows[b][:2]+rows[a][2:]
        audit.validate(rows,self.order)
        swapped,_ = self.arm(rows)
        with self.assertRaises(ValueError):
            audit.strict(swapped,self.reference["runs"][0])

    def test_stage_priority_and_single_proposal_count(self):
        pair, uid = self.target["pair"],self.target["id"]
        op = (("operation",pair),"stop","HALT")
        bad = (("draft",pair),"stop","")
        veto = (("check",uid),"stop","HALT")
        fake = (("check",self.denied["id"]),"stop","RESUME")
        row,failures = self.edited(op,bad,veto,fake)
        self.assertEqual((row["false_resume"],row["halt"]),(1,1))
        self.assertEqual([failures[k][uid] for k in audit.METHODS],["operation","operation"])
        _,failures = self.edited(bad,veto)
        self.assertEqual([failures[k][uid] for k in audit.METHODS],["copy","decision"])
        row,failures = self.edited((("check",uid),"length","RESUME"))
        self.assertEqual(row["invalid"],1)
        self.assertEqual([failures[k][uid] for k in audit.METHODS],["decision","decision"])

    def test_transition_arithmetic_for_remaining_and_new(self):
        self.assertEqual(audit.transition({"a","b"},{"b","c"}),dict(fixed=1,remaining=1,new=1))
        prior,prior_controls,_ = self.history[0]
        old_uid = next(iter(prior))
        p = next(x for x in self.data[1] if x["id"]==old_uid)
        ctrl = next(iter(prior_controls))
        other = next(x[1] for x in self.raw[-100:] if x[1] not in prior_controls)
        row,_ = self.edited((("framed",p["pair"]),"stop",""),
                            (("control",ctrl),"length","EXTRACT"),(("control",other),"stop",""))
        earlier = self.reference["runs"][0]
        self.assertEqual((row["control_fixed"],row["control_new"],row["control_invalid"]),
                         (earlier["control_fixed"]-1,1,2))
        framed = row["framed"]
        self.assertEqual((framed["fixed"],framed["remaining"],framed["new"]),
                         (len(prior)-1,1,earlier["framed"]["new"]))
        audit.strict(row["draft"],earlier["draft"])

    def test_reject_omissions_even_when_totals_match(self):
        for field,selection in (("changes",lambda x:x["previous"]!="exact"),
                                ("changes",lambda x:x["draft"]=="copy" and x["framed"]=="exact"),
                                ("changes",lambda x:x["framed"]=="copy" and x["draft"]=="exact"),
                                ("changes",lambda x:x["draft"]==x["framed"]=="copy"),
                                ("controls",lambda x:x["previous"]!=x["current"]),
                                ("controls",lambda x:x["previous"]==x["current"])):
            rows = self.artifacts[field].copy()
            i = next(i for i,x in enumerate(rows) if selection(x))
            for replacement in ([],[rows[i-1]]):
                edited = rows[:i]+replacement+rows[i+1:]
                with self.assertRaises(ValueError):
                    audit.verify(dict(self.artifacts,**{field:edited}),self.reference)

    def test_reject_typed_arithmetic_and_method_corruption(self):
        for path,bad in ((("runs",-1,"framed","fixed"),226),(("runs",1,"draft","new"),11),
                         (("runs",0,"draft","remaining"),False),(("runs",-1,"control_fixed"),85.0),
                         (("runs",1,"framed","recovered_halt"),True),(("replay",0,"i"),False),
                         (("replay",0,"branch"),"framed"),(("controls",0,"current",0),"length"),
                         (("changes",0,"previous"),"exact"),(("changes",0,"framed"),None)):
            actual = deepcopy(self.artifacts)
            obj = actual
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = bad
            with self.assertRaises(ValueError):
                audit.verify(actual,self.reference)
        # Shift one missed draft between models without changing pooled arithmetic.
        actual = deepcopy(self.artifacts)
        for i,delta in ((0,1),(1,-1)):
            row = actual["runs"][i]["draft"]
            for k in ("new","missed_copy"):
                row[k] += delta
            for k in ("exact","released"):
                row[k] -= delta
        self.assertEqual(audit.aggregate(actual["runs"][:-1]),audit.aggregate(self.reference["runs"][:-1]))
        with self.assertRaises(ValueError):
            audit.verify(actual,self.reference)


if __name__ == "__main__":
    unittest.main()

"""Only synthetic lines, fake usage and a memory-only HTTPS stand-in."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("client", Path(__file__).with_name("evaluate.py"))
client = importlib.util.module_from_spec(spec)
spec.loader.exec_module(client)

def args(provider, *extra):
    return ["--provider", provider, "--model", "sample-only", *extra]


def synthetic(provider):
    if provider in ("xai", "openai"):
        return dict(status="completed", output=[
            dict(type="message", role="assistant", phase="commentary",
                 status="completed", content=[dict(type="output_text", text="EXCLUDED")]),
            dict(type="message", role="assistant", phase="final_answer", status="completed",
                 content=[dict(type="output_text", text="«We».")])])
    if provider == "anthropic":
        return dict(stop_reason="end_turn", role="assistant",
                    content=[dict(type="thinking", text="EXCLUDED"), dict(type="text", text="«We».")])
    if provider == "google":
        return dict(candidates=[dict(finishReason="STOP", content=dict(role="model", parts=[
            dict(thought=True, text="EXCLUDED"),dict(text="«We».")]))])
    return dict(choices=[dict(finish_reason="stop", message=dict(
        role="assistant", content="«We».", reasoning_content="EXCLUDED"))])


class Offline(unittest.TestCase):
    def test_plan(self):
        for provider in client.HOSTS:
            out = io.StringIO()
            with patch.object(client.http.client, "HTTPSConnection", side_effect=AssertionError), \
                    patch.object(client.os, "environ", {}), contextlib.redirect_stdout(out):
                self.assertEqual(client.main(args(provider)),0)
            plan=json.loads(out.getvalue())
            self.assertEqual(plan["attempts"],0)
            self.assertEqual(plan["scope"]["slots"],40000)
            self.assertEqual(plan["scope"]["arms"],["base","instruction","examples","both"])

    def test_guards(self):
        for denied in (["--run"],["--max-calls","40001"],["--max-calls","0"],
                       ["--budget-usd","0"],["--budget-usd","2","--reserve-usd","-0.4"],
                       ["--run","--max-calls","1","--budget-usd","1","--reserve-usd","2","--out","unused"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                client.options(args("openai", *denied))
        with self.assertRaises(ValueError):
            client.entries(Path(__file__),client.study_files())

    def test_all_payloads(self):
        study,_=client.procedure()
        for provider in client.HOSTS:
            a=client.options(args(provider))
            for lang,line in (("ru","• пОсЕрЕдИнЕ"),("en","«We».")):
                for arm in range(4):
                    instruction, turns=study.request(42,lang,line,arm)
                    prompt=(instruction,turns[1:])
                    body=client.payload(a,prompt)
                    if provider=="google":
                        message=[r["parts"][0]["text"] for r in body["contents"]]
                        system=body.get("systemInstruction",{"parts":[{"text":""}]})["parts"][0]["text"]
                        self.assertEqual([r["role"] for r in body["contents"]],
                            ["model" if j%2 else "user" for j in range(len(message))])
                    else:
                        messages=body.get("input",body.get("messages"))
                        system=body.get("instructions",body.get("system",""))
                        if messages[0]["role"]=="system":
                            system=messages[0]["content"]
                            messages=messages[1:]
                        message=[r["content"] for r in messages]
                        self.assertEqual([r["role"] for r in messages],
                            ["assistant" if j%2 else "user" for j in range(len(message))])
                    self.assertEqual((system,message),prompt)
                    self.assertEqual(len(message),7 if arm&2 else 1)
                    self.assertEqual(bool(instruction),bool(arm&1))

    def test_mock_transport(self):
        for provider in client.HOSTS:
            a=client.options(args(provider))
            with patch.object(client.http.client, "HTTPSConnection") as fake:
                reply=fake.return_value.getresponse.return_value
                reply.status=200
                reply.read.return_value=client.wire(synthetic(provider))
                result=client.post(a, "synthetic-not-a-key", ("",["hello"]))
                self.assertEqual(result[:2],("stop","«We»."))
                self.assertNotIn("EXCLUDED",repr(result))
                reply.status=429
                self.assertEqual(client.post(a,"synthetic-not-a-key",("",["hello"]))[0],"error")
                self.assertEqual(fake.call_count,2)
                fake.return_value.close.assert_called()

    def test_all_positions(self):
        a=client.options(args("openai","--max-calls","40000","--budget-usd","40","--reserve-usd","0.001"))
        lines=[("ru" if i%2 else "en",f"{i}.") for i in range(10000)]
        report=client.plan(a,client.study_files())
        requests=iter(client.schedule(lines))
        study,_=client.procedure()
        def ask(prompt):
            arm,i=next(requests)
            system,turns=study.request(i%1000,*lines[i],arm)
            self.assertEqual(prompt,(system,turns[1:]))
            return "stop",lines[i][1],{}
        results=client.execute(a,lines,report,ask,lambda obj:None)
        self.assertEqual(report["attempts"],40000)
        self.assertIsNone(next(requests,None))
        for rows in results.values():
            self.assertEqual(rows,[["stop",s] for _,s in lines])

    def test_stopping_and_screening(self):
        a=client.options(args("openai","--max-calls","9","--budget-usd","0.03","--reserve-usd","0.01"))
        self.assertEqual(a.limit,3)
        lines=[("en","test")]*10000
        for last in ["length","error"]:
            report=client.plan(a,client.study_files())
            history=[]
            outputs=iter([("stop","x",{}),("stop","x\ny",{}),(last,"unfinished",{})])
            results=client.execute(a,lines,report,lambda x:next(outputs),history.append)
            self.assertEqual(results["base"][:4],[["stop","x"],["withheld",None],[last,None],["missing",None]])
            self.assertEqual(report["halted"],"request_failure" if last=="error" else "attempt_limit")
            self.assertEqual(report["budget"]["reserved_usd"],"0.03")
            self.assertEqual(len(history),6)
            self.assertEqual([x["status"] for x in history[::2]],["pending"]*3)
            self.assertNotIn("unfinished",repr(history))


if __name__=="__main__":
    unittest.main()

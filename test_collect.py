import unittest, datetime, tempfile, json
from pathlib import Path
from collect import merge,parse,publish

class Test(unittest.TestCase):
    def test_update(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            now=datetime.datetime(2027,1,1,tzinfo=datetime.timezone.utc)
            row={k:{"value":v} for k,v in zip(("year","win","title","id"),["2024","1","Test","123"])}
            fresh=list(parse(1,2027,[row,{},row]))
            self.assertEqual(merge([[1,2017,0,"Old",2],[1,2024,0,"Test",123]],fresh,2027),[fresh[0]])
            publish(p,now,fresh,[])
            a=(p/"index.json").read_bytes()
            with self.assertRaises(ValueError):
                publish(p,now,[],[1])
            self.assertEqual(a,(p/"index.json").read_bytes())
            publish(p,now,[[0,2026,1,"Movie",456]],[1])
            header=json.loads((p/"index.json").read_text())
            data=json.loads((p/"films.json").read_text())
            self.assertEqual(header["revision"],data["revision"])
            self.assertEqual(header["count"],2)

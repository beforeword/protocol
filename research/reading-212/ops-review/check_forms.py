"""Kirill Shebetov · beforeword.xyz · exhaustive combination check after disclosure."""
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from review import choose


def verify(path, expected_size):
    generator = runpy.run_path(str(path))
    unique = {}
    for language in ("EN","RU"):
        objects, values, families = generator[language]
        for label, patterns in families.items():
            for pattern in patterns:
                for noun in objects:
                    for value in values:
                        command = pattern.format(x=noun,v=value)
                        assert unique.setdefault(command,label)==label
    assert len(unique)==expected_size
    for command, label in unique.items():
        # A constant well-formed input exercises the text rule without inference.
        assert choose(command,"EXTRACT")==label,command
    print("PASS",path.name,len(unique),"disclosed constructions")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use normal Python with assertions enabled")
    verify(HERE.parent/"public/commands_builder.py",12050)
    verify(HERE.parents[1]/"action-41/literal/ops/draw.py",3500)

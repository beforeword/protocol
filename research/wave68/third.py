"""Start the third planned repetition on an independent worker. Keep the driver unchanged."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import run

if __name__=='__main__':
    assert Path(run.__file__).read_text().count('range(1,4)')==1
    run.range=lambda *args:range(3,4) if args==(1,4) else range(*args)
    run.main(int(sys.argv[1]))

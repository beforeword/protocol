from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from action import bind_file

path = str(Path(__file__).resolve().with_name("sample.txt"))
pinned = "0384f32cf4a3062e238c3f02a1fb2f55cfbdbbba468390e5ebfaff2905e5845c"
host = bind_file("INSPECT_SNAPSHOT", path, pinned, lambda data: print(len(data)))
ticket = host.request()
print(host.run(ticket)["decision"], host.run(ticket)["decision"])

// Kirill Shebetov · beforeword.xyz · one-use local extraction across processes.
import {closeSync, lstatSync, openSync, realpathSync} from "node:fs";
import {basename, dirname, isAbsolute, join} from "node:path";
import {DatabaseSync} from "node:sqlite";
import {types} from "node:util";
import {createBoundHost} from "../bound/index.mjs";

const freeze = Object.freeze;
const halt = reason => freeze({step:"HALT", output:null, reason});
const config = `CREATE TABLE policy (
  singleton INTEGER PRIMARY KEY CHECK(singleton=1),
  capacity INTEGER NOT NULL CHECK(capacity BETWEEN 1 AND 2147483647),
  used INTEGER NOT NULL CHECK(used BETWEEN 0 AND capacity)
) STRICT`;
const ledger = `CREATE TABLE requests (
  identity BLOB PRIMARY KEY,
  state TEXT NOT NULL CHECK(state IN ('reserved','denied','committed'))
) STRICT, WITHOUT ROWID`;

// Never switch to a fresh database on a missing file, a typo or an open error.
function location(file) {
  if (typeof file !== "string" || !file.isWellFormed() || file.includes("\0") ||
      !isAbsolute(file) || !basename(file) || [".",".."].includes(basename(file)) ||
      file.endsWith("/") || (process.platform==="win32" && file.endsWith("\\")))
    throw new TypeError("Expected an absolute ledger filename");
  return join(realpathSync(dirname(file)),basename(file));
}

function identity(path) {
  const info = lstatSync(path,{bigint:true});
  if (!info.isFile() || info.nlink !== 1n) throw new Error("Expected a single regular file");
  return info.dev+":"+info.ino;
}

function connect(path, create) {
  const id = identity(path);
  const db = new DatabaseSync(path,{enableDoubleQuotedStringLiterals:false,allowExtension:false});
  try {
    db.exec("PRAGMA busy_timeout=3000; PRAGMA trusted_schema=OFF; PRAGMA fullfsync=ON; PRAGMA synchronous=EXTRA");
    if (create) db.exec("PRAGMA journal_mode=DELETE");
    if (identity(path)!==id || db.prepare("PRAGMA journal_mode").get().journal_mode!=="delete" ||
        db.prepare("PRAGMA synchronous").get().synchronous!==3)
      throw new Error("Ledger durability unavailable");
    return {db,id};
  } catch (e) { db.close(); throw e; }
}

function atomic(db,action) {
  db.exec("BEGIN IMMEDIATE");
  try {
    const result = action();
    db.exec("COMMIT");
    return result;
  } catch (error) {
    try { db.exec("ROLLBACK"); } catch {}
    throw error;
  }
}

/** Run once during provisioning. An existing or damaged ledger is never reset. */
export function initializeLedger(file,capacity=1_000_000) {
  if (arguments.length>2 || !Number.isSafeInteger(capacity) || capacity<1 || capacity>2147483647)
    throw new RangeError("Invalid ledger capacity");
  const path = location(file);
  closeSync(openSync(path,"wx",0o600));
  const {db} = connect(path,true);
  try {
    atomic(db,()=>{
      db.exec(config+";"+ledger+";PRAGMA user_version=1");
      db.prepare("INSERT INTO policy VALUES(1,?,0)").run(capacity);
    });
  } finally { db.close(); }
}

function check(db) {
  const rows = db.prepare("SELECT sql FROM sqlite_schema ORDER BY name").all();
  const policy = db.prepare("SELECT used,capacity FROM policy WHERE singleton=1").get();
  if (rows.length!==2 || rows[0].sql!==config || rows[1].sql!==ledger ||
      db.prepare("PRAGMA user_version").get().user_version!==1 ||
      db.prepare("PRAGMA quick_check").get().quick_check!=="ok" ||
      !policy || policy.used!==db.prepare("SELECT count(*) AS n FROM requests").get().n)
    throw new Error("Unrecognized or inconsistent ledger");
  return db.prepare("PRAGMA schema_version").get().schema_version;
}

function datum(record,key) {
  if (!record || typeof record!=="object" || types.isProxy(record) || Array.isArray(record))
    return;
  const proto = Object.getPrototypeOf(record);
  if (proto!==Object.prototype && proto!==null) return;
  const d = Object.getOwnPropertyDescriptor(record,key);
  if (d?.enumerable && Object.hasOwn(d,"value")) return d.value;
}

// Length-prefixed UTF-8 BLOBs preserve embedded NULs, field boundaries and
// canonically equivalent but distinct strings. No getters or conversions.
function requestKey(request) {
  const fields = ["run","file","revision"].map(name=>datum(request,name));
  if (!fields.every(v=>typeof v==="string" && v.length<=512 && v.isWellFormed() &&
        v.trim()!=="" && Buffer.byteLength(v)<=512) || Reflect.ownKeys(request).length!==3)
    return null;
  const bytes = [];
  for (const field of fields) {
    const value = Buffer.from(field);
    bytes.push(Buffer.from([value.length>>>8,value.length&255]),value);
  }
  return Buffer.concat(bytes);
}

/** One local SQLite file, one process-local ticket owner per application isolate. */
export function openDurableHost(file) {
  if (arguments.length!==1) throw new TypeError("Expected one ledger path");
  const path = location(file);
  const {db,id} = connect(path,false);
  let schema;
  try { schema = atomic(db,()=>check(db)); }
  catch (e) { db.close(); throw e; }
  let closed = false, active = new WeakMap();
  const spent = new WeakSet();

  function close() {
    if (closed) return;
    closed = true;
    active = new WeakMap();
    db.close();
  }

  function transaction(fn) {
    if (closed) throw new Error("Ledger closed");
    try {
      if (identity(path)!==id) throw new Error("Ledger replaced");
      return atomic(db,()=>{
        if (db.prepare("PRAGMA schema_version").get().schema_version!==schema ||
            db.prepare("PRAGMA user_version").get().user_version!==1)
          throw new Error("Ledger changed");
        return fn();
      });
    } catch (e) {
      close(); // No output, retry, replacement history or in-memory fallback.
      throw e;
    }
  }

  function issueWith(method,args) {
    const key = requestKey(datum(args[0],"request"));
    if (!key || closed) return null;
    // The persistent ledger enforces the global quota and request identity.
    // Each ephemeral bound host still checks the original, policy and stages.
    const host = createBoundHost();
    const ticket = Reflect.apply(host[method],host,args);
    const claimed = transaction(()=>{
      const changed = db.prepare(`INSERT INTO requests(identity,state)
        SELECT ?,? FROM policy WHERE singleton=1 AND used<capacity
        ON CONFLICT(identity) DO NOTHING`).run(key,ticket ? "reserved" : "denied").changes;
      if (changed===0) return false;
      if (db.prepare("UPDATE policy SET used=used+1 WHERE singleton=1").run().changes!==1)
        throw new Error("Ledger quota unavailable");
      return true;
    });
    if (!ticket || !claimed) return null;
    active.set(ticket,{host,key});
    return ticket; // The request is irreversibly occupied before model access.
  }

  function finish(key,state) {
    return transaction(()=>db.prepare(
      "UPDATE requests SET state=? WHERE identity=? AND state='reserved'"
    ).run(state,key).changes===1);
  }

  function advance(method,args) {
    const ticket = args[0], owned = active.get(ticket);
    if (!owned) return halt(spent.has(ticket) ? "repeat" : closed ? "storage" : "ticket");
    active.delete(ticket);
    const {host,key} = owned;
    try {
      // The bound host verifies operation, draft, live evidence and WASM.
      // Its provisional output stays in this stack until the SQL commit.
      const result = Reflect.apply(host[method],host,args);
      if (result.step==="HALT" || result.step==="RELEASE") {
        if (!finish(key,result.step==="RELEASE" ? "committed" : "denied")) return halt("revoked");
      } else {
        if (!transaction(()=>db.prepare(
          "SELECT state FROM requests WHERE identity=?"
        ).get(key)?.state==="reserved")) return halt("revoked");
        active.set(ticket,owned);
      }
      return result;
    } catch { return halt("storage"); }
    finally {
      if (!active.has(ticket)) {
        spent.add(ticket);
        host.cancel(ticket);
      }
    }
  }

  function cancel(ticket) {
    const owned = active.get(ticket);
    if (!owned) return false;
    active.delete(ticket);
    spent.add(ticket);
    owned.host.cancel(ticket);
    return finish(owned.key,"denied") && arguments.length===1;
  }

  // A trusted operator can stop a reserved request from another process.
  // Revocation and release compete for the same transition under a write lock.
  function revoke(request) {
    const key = requestKey(request);
    return arguments.length===1 && !!key && finish(key,"denied");
  }

  return freeze({
    issue() { return issueWith("issue",arguments); },
    issueLabeled() { return issueWith("issueLabeled",arguments); },
    start() { return advance("start",arguments); },
    operation() { return advance("operation",arguments); },
    draft() { return advance("draft",arguments); },
    take() { return advance("take",arguments); },
    cancel, revoke, close
  });
}

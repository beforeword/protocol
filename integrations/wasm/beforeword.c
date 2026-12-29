/* Experimental byte sessions for a trusted, serial host. Kirill Shebetov. */
#define API(name) __attribute__((export_name(#name)))
enum { HALT = 1, GRANT, RESUME, TAKE, RELEASE, RENEW, RECORD };
enum { UPPER = 1, REVERSE, REPLACE, COUNT, WRAP, EXTRACT };
enum { NEW, HELD, GRANTED, RESUMED, RETURNED, RELEASED, CLOSED };
enum { LIMIT = 4096, CAPACITY = 4 * (LIMIT + 2) };
typedef unsigned char Byte;

static Byte buffer[CAPACITY], original[4 * LIMIT], result[CAPACITY];
static int source[LIMIT], points[LIMIT], offsets[LIMIT + 1], units[LIMIT + 1];
static int state, length, total, operation, first, second, used;
static int count = -1, available = -1;

API(io) Byte *io(void) { return buffer; }
API(size) int size(void) { return available; }
API(cells) int cells(void) { return count; }
API(cell) int cell(int i, int field) {
    if (i < 0 || i >= count) return -1;
    switch (field) {
        case 0: return points[i];
        case 1: return offsets[i];
        case 2: return offsets[i + 1];
        case 3: return units[i];
        case 4: return units[i + 1];
        default: return -1;
    }
}

static int scalar(int cp) {
    return cp >= 0 && cp <= 0x10ffff && (cp < 0xd800 || cp > 0xdfff);
}

/* Strict UTF-8. Preserve BOM, NUL, CR, LF and noncharacters as scalars. */
static int decode(int n, int *out) {
    if (n < 0 || n > 4 * LIMIT) return -1;
    int i = 0, k = 0, unit = 0;
    while (i < n) {
        if (k == LIMIT) return -1;
        offsets[k] = i;
        units[k] = unit;
        int cp = buffer[i++], continuation = 0, minimum = 0;
        if (cp >= 0x80) {
            if (cp < 0xc2 || cp > 0xf4) return -1;
            if (cp < 0xe0) { cp &= 31; continuation = 1; minimum = 0x80; }
            else if (cp < 0xf0) { cp &= 15; continuation = 2; minimum = 0x800; }
            else { cp &= 7; continuation = 3; minimum = 0x10000; }
            for (int j = 0; j < continuation; ++j) {
                if (i >= n || (buffer[i] & 0xc0) != 0x80) return -1;
                cp = (cp << 6) | (buffer[i++] & 63);
            }
        }
        if (!scalar(cp) || cp < minimum) return -1;
        out[k++] = cp;
        unit += cp > 0xffff ? 2 : 1;
    }
    offsets[k] = n;
    units[k] = unit;
    return k;
}

static int equal(const Byte *expected, int n) {
    for (int i = 0; i < n; ++i)
        if (buffer[i] != expected[i]) return 0;
    return 1;
}

static void copy(Byte *dst, const Byte *src, int n) {
    for (int i = 0; i < n; ++i) dst[i] = src[i];
}

static int valid(int op, int a, int b) {
    if (op == UPPER || op == REVERSE) return a == -1 && b == -1;
    if (!scalar(a)) return 0;
    if (op == COUNT) return b == -1;
    if (!scalar(b)) return 0;
    if (op == WRAP || op == REPLACE) return 1;
    if (op != EXTRACT) return 0;
    int left = -1, right = -1;
    for (int i = 0; i < total; ++i) {
        if (source[i] == a) {
            if (left >= 0) return 0;
            left = i;
        }
        if (source[i] == b) {
            if (right >= 0) return 0;
            right = i;
        }
    }
    return left >= 0 && right > left;
}

/* At most LIMIT + 2 scalars. Each encodes to at most four bytes. */
static void emit(int cp) {
    if (cp < 0x80) { result[used++] = (Byte)cp; return; }
    if (cp < 0x800) result[used++] = 0xc0 | (cp >> 6);
    else {
        if (cp < 0x10000) result[used++] = 0xe0 | (cp >> 12);
        else {
            result[used++] = 0xf0 | (cp >> 18);
            result[used++] = 0x80 | ((cp >> 12) & 63);
        }
        result[used++] = 0x80 | ((cp >> 6) & 63);
    }
    result[used++] = 0x80 | (cp & 63);
}

static void apply(void) {
    used = 0;
    if (operation == COUNT) {
        int hits = 0;
        for (int i = 0; i < total; ++i) hits += source[i] == first;
        int divisor = 1;
        while (hits / divisor >= 10) divisor *= 10;
        for (; divisor; divisor /= 10) emit('0' + (hits / divisor) % 10);
        return;
    }
    if (operation == WRAP) emit(first);
    int inside = operation != EXTRACT;
    for (int i = 0; i < total; ++i) {
        int cp = source[operation == REVERSE ? total - 1 - i : i];
        if (!inside) {
            if (cp == first) inside = 1;
            continue;
        }
        if (operation == EXTRACT && cp == second) break;
        if (operation == UPPER && cp >= 'a' && cp <= 'z') cp -= 'a' - 'A';
        if (operation == REPLACE && cp == first) cp = second;
        emit(cp);
    }
    if (operation == WRAP) emit(second);
}

API(step) int step(int kind, int n, int op, int a, int b) {
    count = available = -1;
    int unused = a == -1 && b == -1;
    if (kind == RECORD) {
        /* Standalone inert map. It cannot grant, spend or revive a session. */
        if (!unused || op < 1 || op > 4 || (count = decode(n, points)) < 0) return 0;
        available = n;
        return RECORD;
    }
    switch (kind) {
        case HALT:
            if (state != NEW || !unused || op != 0 || (total = decode(n, source)) < 0) break;
            copy(original, buffer, n);
            length = available = n;
            state = HELD;
            return HALT;
        case GRANT:
        case RENEW:
            if (kind == GRANT ? state != HELD : (state != RETURNED && state != RELEASED)) break;
            if (n != 0 || !valid(op, a, b)) break;
            operation = op;
            first = a;
            second = b;
            used = 0;
            state = GRANTED;
            return kind;
        case RESUME:
            if (state != GRANTED || n != length || op != operation || a != first || b != second ||
                !equal(original, n)) break;
            state = RESUMED;
            return RESUME;
        case TAKE:
            if (state != RESUMED || n != 0 || op != 0 || !unused) break;
            apply();
            copy(buffer, result, used);
            available = used;
            state = RETURNED;
            return TAKE;
        case RELEASE:
            if (state != RETURNED || n != used || !unused || op != 1 || !equal(result, n)) break;
            available = n;
            state = RELEASED;
            return RELEASE;
    }
    state = CLOSED;
    return 0;
}

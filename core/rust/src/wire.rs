//! Canonical wire format from section 3. These readers deliberately accept only
//! the exact UTF-8 bytes the writer emits. Reconstruct from the minimum data,
//! then compare all bytes, including redundant coordinates and header fields.

use crate::{CompactMap, Coordinates, RecordError, RecordMap, Span, StructureMap, HEADER};
use std::fmt::Write;

const BAD: RecordError = RecordError::InvalidMap;

fn header() -> String {
    format!(
        r#"{{"protocol":"{}","status":"{}","authority":"{}","finalMeaningAllowed":{},"encoding":"{}""#,
        HEADER.protocol,
        HEADER.status,
        HEADER.authority,
        HEADER.final_meaning_allowed,
        HEADER.encoding
    )
}

fn push_scalar(out: &mut String, ch: char) {
    match ch {
        '"' => out.push_str("\\\""),
        '\\' => out.push_str("\\\\"),
        '\x08' => out.push_str("\\b"),
        '\x0c' => out.push_str("\\f"),
        '\n' => out.push_str("\\n"),
        '\r' => out.push_str("\\r"),
        '\t' => out.push_str("\\t"),
        '\x00'..='\x1f' => write!(out, "\\u{:04x}", ch as u32).unwrap(),
        _ => out.push(ch),
    }
}

fn geometry(
    mut out: String,
    map: &StructureMap,
    cells: impl Iterator<Item = (Coordinates, Option<char>)>,
) -> Vec<u8> {
    out.push_str(",\"cells\":[");
    for (c, value) in cells {
        if c.id > 0 {
            out.push(',');
        }
        write!(out, "{{\"id\":{}", c.id).unwrap();
        if let Some(ch) = value {
            out.push_str(",\"value\":\"");
            push_scalar(&mut out, ch);
            write!(out, "\",\"codePoint\":\"U+{:04X}\"", ch as u32).unwrap();
        }
        write!(
            out,
            ",\"byteStart\":{},\"byteEnd\":{},\"utf16Start\":{},\"utf16End\":{}}}",
            c.byte_start, c.byte_end, c.utf16_start, c.utf16_end
        )
        .unwrap();
    }
    out.push_str("],\"slots\":[");
    for s in map.slots() {
        if s.from > 0 {
            out.push(',');
        }
        write!(out, "{{\"from\":{},\"to\":{}}}", s.from, s.to).unwrap();
    }
    out.push_str("]}");
    out.into_bytes()
}

fn payload(bytes: &[u8]) -> Result<&str, RecordError> {
    std::str::from_utf8(bytes)
        .map_err(|_| BAD)?
        .strip_prefix(&header())
        .ok_or(BAD)
}

// Only controls need \u escapes in the canonical form. The full byte comparison
// also rejects noncanonical escapes, duplicate members and extra whitespace.
fn read_source(input: &str) -> Result<String, RecordError> {
    let mut source = String::new();
    let mut chars = input.chars();
    while let Some(ch) = chars.next() {
        match ch {
            '"' => return Ok(source),
            '\\' => source.push(match chars.next().ok_or(BAD)? {
                '"' => '"',
                '\\' => '\\',
                'b' => '\x08',
                'f' => '\x0c',
                'n' => '\n',
                'r' => '\r',
                't' => '\t',
                'u' => {
                    let mut v = 0;
                    for _ in 0..4 {
                        v = v * 16 + chars.next().and_then(|c| c.to_digit(16)).ok_or(BAD)?;
                    }
                    char::from_u32(v).ok_or(BAD)?
                }
                _ => return Err(BAD),
            }),
            _ => source.push(ch),
        }
    }
    Err(BAD)
}

impl RecordMap {
    pub fn to_wire(&self) -> Vec<u8> {
        let mut out = header();
        out.push_str(",\"source\":\"");
        for ch in self.source().chars() {
            push_scalar(&mut out, ch);
        }
        out.push('"');
        geometry(
            out,
            self.structure(),
            self.cells()
                .map(|cell| (cell.coordinates, Some(cell.value))),
        )
    }

    /// Verify the complete canonical record before allowing restoration.
    pub fn from_wire(bytes: &[u8]) -> Result<Self, RecordError> {
        let field = payload(bytes)?.strip_prefix(",\"source\":\"").ok_or(BAD)?;
        let map = Self::new(read_source(field)?);
        (map.to_wire() == bytes).then_some(map).ok_or(BAD)
    }
}

impl StructureMap {
    pub fn to_wire(&self) -> Vec<u8> {
        geometry(header(), self, self.cells().map(|cell| (cell, None)))
    }

    /// Recover candidate widths from byte ends. No supplied index controls a
    /// buffer size. All offsets, slots and field names are checked on re-encode.
    pub fn from_wire(bytes: &[u8]) -> Result<Self, RecordError> {
        let body = payload(bytes)?.strip_prefix(",\"cells\":[").ok_or(BAD)?;
        let (cells, _) = body.split_once("],\"slots\":[").ok_or(BAD)?;
        let mut widths = String::new();
        let mut start = 0;
        for suffix in cells.split(",\"byteEnd\":").skip(1) {
            let number = suffix.split_once(',').ok_or(BAD)?.0;
            let end: usize = number.parse().map_err(|_| BAD)?;
            let width = end
                .checked_sub(start)
                .filter(|n| (1..=4).contains(n))
                .ok_or(BAD)?;
            widths.push(char::from(b'0' + width as u8));
            start = end;
        }
        let map = CompactMap { widths }.expand_structure();
        (map.to_wire() == bytes).then_some(map).ok_or(BAD)
    }
}

impl CompactMap {
    pub fn to_wire(&self) -> Vec<u8> {
        format!("{},\"widths\":\"{}\"}}", header(), self.widths()).into_bytes()
    }

    pub fn from_wire(bytes: &[u8]) -> Result<Self, RecordError> {
        let widths = payload(bytes)?
            .strip_prefix(",\"widths\":\"")
            .and_then(|s| s.strip_suffix("\"}"))
            .ok_or(BAD)?;
        Self::from_widths(widths)
    }
}

impl Span {
    pub fn to_wire(&self) -> Vec<u8> {
        format!(
            "{{\"from\":{},\"to\":{},\"byteStart\":{},\"byteEnd\":{},\"utf16Start\":{},\"utf16End\":{}}}",
            self.from, self.to, self.byte_start, self.byte_end, self.utf16_start, self.utf16_end
        ).into_bytes()
    }
}

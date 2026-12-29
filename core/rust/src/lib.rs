//! The record layer of beforeword/1.0. Offsets start at zero, spans are half-open.
//!
//! ```
//! use beforeword_record::{beforeword, compact_structure, Axis, RecordError, RecordMap};
//!
//! let bytes = "Я 🍀\r\n".as_bytes();
//! let map = beforeword(bytes)?;
//! assert_eq!(map.range_of(2, 3)?.byte_end, 7);
//! assert_eq!(map.boundary_at(Axis::Utf16, 3), Err(RecordError::NotBoundary(3)));
//! assert_eq!(compact_structure(bytes)?.widths(), "21411");
//! assert_eq!(RecordMap::from_wire(&map.to_wire())?.restore(), bytes);
//! # Ok::<(), RecordError>(())
//! ```

#![forbid(unsafe_code)]

use std::{fmt, str};

mod wire;

pub const PROTOCOL: &str = "beforeword/1.0";

/// Every map has these same fields, flattened on the wire.
#[derive(Debug, PartialEq, Eq, Clone, Copy)]
pub struct Header {
    pub protocol: &'static str,
    pub status: &'static str,
    pub authority: &'static str,
    pub final_meaning_allowed: bool,
    pub encoding: &'static str,
}

pub const HEADER: Header = Header {
    protocol: PROTOCOL,
    status: "RECORD_ONLY",
    authority: "NONE",
    final_meaning_allowed: false,
    encoding: "UTF-8",
};

#[derive(Debug, PartialEq, Eq, Clone, Copy)]
pub enum RecordError {
    InvalidUtf8(usize),
    InvalidUtf16(usize),
    InvalidMap,
    InvalidRange,
    NotBoundary(usize),
}

impl RecordError {
    pub fn code(self) -> &'static str {
        match self {
            Self::InvalidUtf8(_) => "INVALID_UTF8",
            Self::InvalidUtf16(_) => "INVALID_UTF16",
            Self::InvalidMap => "INVALID_MAP",
            Self::InvalidRange => "INVALID_RANGE",
            Self::NotBoundary(_) => "NOT_BOUNDARY",
        }
    }

    pub fn offset(self) -> Option<usize> {
        match self {
            Self::InvalidUtf8(i) | Self::InvalidUtf16(i) | Self::NotBoundary(i) => Some(i),
            Self::InvalidMap | Self::InvalidRange => None,
        }
    }
}

impl fmt::Display for RecordError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(self.code())?;
        if let Some(i) = self.offset() {
            write!(f, "@{i}")?;
        }
        Ok(())
    }
}

impl std::error::Error for RecordError {}

#[derive(Debug, PartialEq, Eq, Clone, Copy)]
pub enum Axis {
    Byte,
    Utf16,
}

#[derive(Debug, PartialEq, Eq, Clone, Copy)]
pub struct Slot {
    pub from: usize,
    pub to: usize,
}

#[derive(Debug, PartialEq, Eq, Clone, Copy)]
pub struct Span {
    pub from: usize,
    pub to: usize,
    pub byte_start: usize,
    pub byte_end: usize,
    pub utf16_start: usize,
    pub utf16_end: usize,
}

#[derive(Debug, PartialEq, Eq, Clone, Copy)]
pub struct Coordinates {
    pub id: usize,
    pub byte_start: usize,
    pub byte_end: usize,
    pub utf16_start: usize,
    pub utf16_end: usize,
}

#[derive(Debug, PartialEq, Eq, Clone, Copy)]
pub struct Cell {
    pub coordinates: Coordinates,
    pub value: char,
}

impl Cell {
    pub fn code_point(self) -> String {
        format!("U+{:04X}", self.value as u32)
    }
}

#[derive(Debug, PartialEq, Eq, Clone, Copy, Default)]
struct Boundary {
    byte: usize,
    utf16: usize,
}

/// One pair of end offsets per scalar. Boundary zero is implicit.
#[derive(Debug, PartialEq, Eq, Clone)]
pub struct StructureMap {
    ends: Vec<Boundary>,
}

#[derive(Debug, PartialEq, Eq, Clone)]
pub struct RecordMap {
    source: String,
    structure: StructureMap,
}

#[derive(Debug, PartialEq, Eq, Clone)]
pub struct CompactMap {
    widths: String,
}

fn decode(input: &[u8]) -> Result<&str, RecordError> {
    str::from_utf8(input).map_err(|e| RecordError::InvalidUtf8(e.valid_up_to()))
}

/// Decode the supplied slice exactly, including a leading U+FEFF.
pub fn beforeword(input: &[u8]) -> Result<RecordMap, RecordError> {
    Ok(from_string(decode(input)?))
}

/// A Rust string is already a sequence of Unicode scalars.
pub fn from_string(input: &str) -> RecordMap {
    RecordMap::new(input.to_owned())
}

/// Reject unmatched surrogates at their UTF-16 code unit index.
pub fn from_utf16(units: &[u16]) -> Result<RecordMap, RecordError> {
    let mut text = String::new();
    let mut index = 0;
    for scalar in char::decode_utf16(units.iter().copied()) {
        let ch = scalar.map_err(|_| RecordError::InvalidUtf16(index))?;
        text.push(ch);
        index += ch.len_utf16();
    }
    Ok(RecordMap::new(text))
}

/// Validate the bytes without allocating a copy of the text.
pub fn structure_only(input: &[u8]) -> Result<StructureMap, RecordError> {
    Ok(StructureMap::new(decode(input)?))
}

/// Output contains one ASCII digit per scalar.
pub fn compact_structure(input: &[u8]) -> Result<CompactMap, RecordError> {
    let widths = decode(input)?
        .chars()
        .map(|ch| char::from(b'0' + ch.len_utf8() as u8))
        .collect();
    Ok(CompactMap { widths })
}

impl RecordMap {
    fn new(source: String) -> Self {
        let structure = StructureMap::new(&source);
        Self { source, structure }
    }

    pub fn source(&self) -> &str {
        &self.source
    }

    pub fn structure(&self) -> &StructureMap {
        &self.structure
    }

    /// Number of Unicode scalar values.
    pub fn len(&self) -> usize {
        self.structure.len()
    }

    pub fn is_empty(&self) -> bool {
        self.structure.is_empty()
    }

    pub fn cells(&self) -> impl Iterator<Item = Cell> + '_ {
        self.structure
            .cells()
            .zip(self.source.chars())
            .map(|(coordinates, value)| Cell { coordinates, value })
    }

    pub fn slots(&self) -> impl ExactSizeIterator<Item = Slot> + '_ {
        self.structure.slots()
    }

    pub fn range_of(&self, from: usize, to: usize) -> Result<Span, RecordError> {
        self.structure.range_of(from, to)
    }

    pub fn boundary_at(&self, axis: Axis, offset: usize) -> Result<usize, RecordError> {
        self.structure.boundary_at(axis, offset)
    }

    /// Return a fresh copy. All fields are private, cells derive from the source,
    /// and from_wire checks every supplied byte before constructing a public map.
    pub fn restore(&self) -> Vec<u8> {
        self.source.as_bytes().to_vec()
    }
}

impl StructureMap {
    fn new(source: &str) -> Self {
        let mut utf16 = 0;
        let ends = source
            .char_indices()
            .map(|(start, ch)| {
                utf16 += ch.len_utf16();
                Boundary {
                    byte: start + ch.len_utf8(),
                    utf16,
                }
            })
            .collect();
        Self { ends }
    }

    pub fn len(&self) -> usize {
        self.ends.len()
    }

    pub fn is_empty(&self) -> bool {
        self.ends.is_empty()
    }

    pub fn cells(&self) -> impl ExactSizeIterator<Item = Coordinates> + '_ {
        self.ends.iter().enumerate().map(|(id, end)| {
            let start = self.boundary(id);
            Coordinates {
                id,
                byte_start: start.byte,
                byte_end: end.byte,
                utf16_start: start.utf16,
                utf16_end: end.utf16,
            }
        })
    }

    pub fn slots(&self) -> impl ExactSizeIterator<Item = Slot> + '_ {
        (0..self.len()).map(|from| Slot { from, to: from + 1 })
    }

    fn boundary(&self, i: usize) -> Boundary {
        if i == 0 {
            Boundary::default()
        } else {
            self.ends[i - 1]
        }
    }

    pub fn range_of(&self, from: usize, to: usize) -> Result<Span, RecordError> {
        if from > to || to > self.len() {
            return Err(RecordError::InvalidRange);
        }
        let a = self.boundary(from);
        let b = self.boundary(to);
        Ok(Span {
            from,
            to,
            byte_start: a.byte,
            byte_end: b.byte,
            utf16_start: a.utf16,
            utf16_end: b.utf16,
        })
    }

    /// An interior offset is an error even if it is a valid index on another axis.
    pub fn boundary_at(&self, axis: Axis, offset: usize) -> Result<usize, RecordError> {
        if offset == 0 {
            return Ok(0);
        }
        match self.ends.binary_search_by_key(&offset, |end| match axis {
            Axis::Byte => end.byte,
            Axis::Utf16 => end.utf16,
        }) {
            Ok(i) => Ok(i + 1),
            Err(i) if i == self.len() => Err(RecordError::InvalidRange),
            Err(_) => Err(RecordError::NotBoundary(offset)),
        }
    }
}

impl CompactMap {
    pub fn from_widths(widths: &str) -> Result<Self, RecordError> {
        if !widths.bytes().all(|d| matches!(d, b'1'..=b'4')) {
            return Err(RecordError::InvalidMap);
        }
        Ok(Self {
            widths: widths.to_owned(),
        })
    }

    pub fn widths(&self) -> &str {
        &self.widths
    }

    pub fn expand_structure(&self) -> StructureMap {
        let mut end = Boundary::default();
        let ends = self
            .widths
            .bytes()
            .map(|d| {
                end.byte += usize::from(d - b'0');
                end.utf16 += if d == b'4' { 2 } else { 1 };
                end
            })
            .collect();
        StructureMap { ends }
    }
}

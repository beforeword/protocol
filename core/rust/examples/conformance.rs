//! Local test adapter for conformance/compare.mjs. Only raw input crosses stdin.
//! Send one LF-delimited reply per observation. Canonical JSON escapes literal LF.
use beforeword_record::{
    beforeword, compact_structure, from_utf16, structure_only, Axis, CompactMap, RecordError,
    RecordMap, StructureMap,
};
use std::io::{self, Read, Write};

fn line(out: &mut impl Write, wire: &[u8]) -> io::Result<()> {
    out.write_all(wire)?;
    out.write_all(b"\n")
}

fn check(input: &[u8], out: &mut impl Write) -> io::Result<()> {
    let record = match beforeword(input) {
        Ok(map) => map,
        Err(error) => {
            assert_eq!(structure_only(input), Err(error));
            assert_eq!(compact_structure(input), Err(error));
            return writeln!(out, "{error}");
        }
    };
    let structure = structure_only(input).unwrap();
    let compact = compact_structure(input).unwrap();
    let units = record.source().encode_utf16().collect::<Vec<_>>();
    assert_eq!(record, from_utf16(&units).unwrap());
    assert_eq!(&structure, record.structure());
    assert_eq!(structure, compact.expand_structure());

    let full = record.to_wire();
    let coordinates = structure.to_wire();
    let widths = compact.to_wire();
    let reopened = RecordMap::from_wire(&full).unwrap();
    assert_eq!(structure, StructureMap::from_wire(&coordinates).unwrap());
    assert_eq!(compact, CompactMap::from_wire(&widths).unwrap());
    assert_eq!(reopened.restore(), input);
    line(out, &full)?;
    line(out, &coordinates)?;
    line(out, &widths)?;

    let n = structure.len();
    line(out, &record.range_of(0, n).unwrap().to_wire())?;
    for i in 0..=n {
        line(out, &record.range_of(i, i).unwrap().to_wire())?;
        if i < n {
            line(out, &structure.range_of(i, i + 1).unwrap().to_wire())?;
        }
    }
    for (axis, limit) in [(Axis::Byte, input.len()), (Axis::Utf16, units.len())] {
        for offset in 0..=limit + 1 {
            match record.boundary_at(axis, offset) {
                Ok(boundary) => writeln!(out, "{boundary}")?,
                Err(error) => writeln!(out, "{error}")?,
            }
        }
    }
    Ok(())
}

// Error fixtures exercise the same adapters used by callers. Only the fixture
// transport uses little-endian code units for invalid UTF-16 strings.
fn rejected(method: &str, args: &[String], input: &[u8]) -> RecordError {
    match method {
        "fromString" => {
            assert_eq!(input.len() % 2, 0);
            let units: Vec<_> = input
                .chunks_exact(2)
                .map(|b| u16::from_le_bytes([b[0], b[1]]))
                .collect();
            from_utf16(&units).unwrap_err()
        }
        "boundaryAt" => {
            let axis = match args[0].as_str() {
                "byte" => Axis::Byte,
                "utf16" => Axis::Utf16,
                _ => panic!("unexpected axis"),
            };
            beforeword(input)
                .unwrap()
                .boundary_at(axis, args[1].parse().unwrap())
                .unwrap_err()
        }
        "rangeOf" => beforeword(input)
            .unwrap()
            .range_of(args[0].parse().unwrap(), args[1].parse().unwrap())
            .unwrap_err(),
        "restore" => RecordMap::from_wire(input).unwrap_err(),
        "expandStructure" => CompactMap::from_wire(input).unwrap_err(),
        _ => panic!("unexpected fixture method"),
    }
}

fn main() -> io::Result<()> {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input)?;
    let mut out = io::BufWriter::new(io::stdout().lock());
    let args: Vec<_> = std::env::args().skip(1).collect();
    if let Some((method, params)) = args.split_first() {
        writeln!(out, "{}", rejected(method, params, &input))?;
    } else {
        check(&input, &mut out)?;
    }
    out.flush()
}

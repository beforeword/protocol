use beforeword_record::{
    beforeword, compact_structure, from_string, from_utf16, structure_only, Axis, CompactMap,
    RecordError::*, RecordMap, Slot, Span, StructureMap,
};

#[test]
fn empty_has_one_boundary_and_no_slots() {
    let map = beforeword(b"").unwrap();
    assert!(map.is_empty());
    assert_eq!(map.cells().count(), 0);
    assert_eq!(map.slots().len(), 0);
    assert_eq!(compact_structure(b"").unwrap().widths(), "");
    assert_eq!(map.range_of(0, 0).unwrap().byte_start, 0);
    for axis in [Axis::Byte, Axis::Utf16] {
        assert_eq!(map.boundary_at(axis, 0), Ok(0));
        assert_eq!(map.boundary_at(axis, 1), Err(InvalidRange));
    }
}

#[test]
fn offsets_are_relative_to_the_slice_and_storage_is_independent() {
    let mut bytes = [0xff, 0xd0, 0xaf, 0xff];
    let map = beforeword(&bytes[1..3]).unwrap();
    bytes.fill(0);
    let mut out = map.restore();
    assert_eq!(out, [0xd0, 0xaf]);
    out.fill(0);
    assert_eq!(map.restore(), "Я".as_bytes());
    assert_eq!(map.slots().next(), Some(Slot { from: 0, to: 1 }));
    assert_eq!(map.cells().next().unwrap().code_point(), "U+042F");
    assert_eq!(map.to_wire(), r#"{"protocol":"beforeword/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","cells":[{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}],"slots":[{"from":0,"to":1}]}"#.as_bytes());
}

#[test]
fn exact_scalar_intervals_and_inverse_offsets() {
    let map = from_string("Я 🍀\r\n");
    assert_eq!(
        map.range_of(2, 3),
        Ok(Span {
            from: 2,
            to: 3,
            byte_start: 3,
            byte_end: 7,
            utf16_start: 2,
            utf16_end: 4
        })
    );
    let end = map.range_of(5, 5).unwrap();
    assert_eq!(
        (end.byte_start, end.byte_end, end.utf16_start, end.utf16_end),
        (9, 9, 6, 6)
    );
    assert_eq!(map.range_of(2, 1), Err(InvalidRange));
    assert_eq!(map.range_of(0, 6), Err(InvalidRange));
    assert_eq!(map.range_of(usize::MAX, usize::MAX), Err(InvalidRange));
    assert_eq!(map.boundary_at(Axis::Byte, 7), Ok(3));
    assert_eq!(map.boundary_at(Axis::Byte, 6), Err(NotBoundary(6)));
    assert_eq!(map.boundary_at(Axis::Utf16, 3), Err(NotBoundary(3)));
    assert_eq!(map.boundary_at(Axis::Byte, usize::MAX), Err(InvalidRange));
    assert_eq!(map.boundary_at(Axis::Utf16, 7), Err(InvalidRange));
}

#[test]
fn no_normalization_or_interpretation_of_the_protocol_name() {
    let text = "\u{feff}beforeword\0\r\né e\u{301}👩🏽‍💻\u{fffd}\u{10ffff}";
    let map = from_string(text);
    assert_eq!(map.source(), text);
    assert_eq!(map.cells().map(|c| c.value).collect::<String>(), text);
    assert_eq!(map.cells().last().unwrap().code_point(), "U+10FFFF");
    assert_eq!(from_string("é").cells().count(), 1);
    assert_eq!(from_string("e\u{301}").cells().count(), 2);
    let a = from_string("Kirill.");
    let b = from_string("Kirill!");
    assert_eq!(a.structure(), b.structure());
    assert_ne!(a.restore(), b.restore());
}

#[test]
fn malformed_sequences_fail_at_their_first_byte_in_all_projections() {
    let prefix = "Я🌊".as_bytes();
    for tail in [
        &[0x80][..],
        &[0xc0, 0x80],
        &[0xc2],
        &[0xe0, 0x9f, 0xbf],
        &[0xed, 0xa0, 0x80],
        &[0xe1, 0x80, 0x20],
        &[0xf0, 0x8f, 0xbf, 0xbf],
        &[0xf0, 0x90, 0x80],
        &[0xf4, 0x90, 0x80, 0x80],
        &[0xff, 0x80],
    ] {
        let input = [prefix, tail].concat();
        assert_eq!(beforeword(&input), Err(InvalidUtf8(6)));
        assert_eq!(structure_only(&input), Err(InvalidUtf8(6)));
        assert_eq!(compact_structure(&input), Err(InvalidUtf8(6)));
    }
}

#[test]
fn utf16_counts_units_including_both_halves_of_a_valid_pair() {
    let pair = [0xd83c, 0xdf0a];
    assert_eq!(from_utf16(&pair), Ok(from_string("🌊")));
    assert_eq!(from_utf16(&[0xd83c, 0xdf0a, 0xd800]), Err(InvalidUtf16(2)));
    assert_eq!(from_utf16(&[0x41, 0xdfff]), Err(InvalidUtf16(1)));
    assert_eq!(from_utf16(&[0xdbff, 0x61]), Err(InvalidUtf16(0)));
    assert_eq!(from_utf16(&[0xdc00, 0xd800]), Err(InvalidUtf16(0)));
}

#[test]
fn canonical_wire_round_trip_including_all_control_escapes() {
    let controls: String = ('\0'..='\x7f').collect();
    for text in [
        "",
        &controls,
        "\\\"}],\"cells\":[\n",
        "\u{feff}❤️\u{2028}\u{2029}\u{fffd}",
    ] {
        let map = from_string(text);
        let geo = structure_only(text.as_bytes()).unwrap();
        let compact = compact_structure(text.as_bytes()).unwrap();
        assert_eq!(RecordMap::from_wire(&map.to_wire()).unwrap(), map);
        assert_eq!(StructureMap::from_wire(&geo.to_wire()).unwrap(), geo);
        assert_eq!(CompactMap::from_wire(&compact.to_wire()).unwrap(), compact);
        assert_eq!(compact.expand_structure(), geo);
        assert_eq!(map.structure(), &geo);
    }
}

#[test]
fn reject_corrupt_records_before_restoration() {
    let wire = String::from_utf8(from_string("Я").to_wire()).unwrap();
    for (before, after) in [
        ("NONE", "APPROVED"),
        ("false", "true"),
        ("RECORD_ONLY", "OTHER"),
        ("UTF-8", "UTF-16"),
        ("beforeword/1.0", "beforeword/1.1"),
        ("\"source\":\"Я\"", "\"source\":\"ЯЯ\""),
        ("\"value\":\"Я\"", "\"value\":\"я\""),
        ("U+042F", "U+042f"),
        ("\"byteEnd\":2", "\"byteEnd\":1"),
        ("\"id\":0", "\"id\":-0"),
        ("\"utf16End\":1", "\"utf16End\":2"),
        ("\"to\":1", "\"to\":2"),
        ("\"from\":0", "\"from\":1"),
        ("\"cells\":", "\"extra\":0,\"cells\":"),
        ("\"slots\":", "\"slots\":[],\"slots\":"),
        ("Я", "\\uD800"),
        ("Я", "\\u042F"),
    ] {
        let changed = wire.replacen(before, after, 1);
        assert_ne!(wire, changed);
        assert_eq!(
            RecordMap::from_wire(changed.as_bytes()),
            Err(InvalidMap),
            "{before}"
        );
    }
    for i in 0..wire.len() {
        assert_eq!(RecordMap::from_wire(&wire.as_bytes()[..i]), Err(InvalidMap));
    }
}

#[test]
fn validate_geometry_and_ascii_widths_without_a_source() {
    for bad in ["0", "125", "4\n", "1 ", "１２", "103"] {
        assert_eq!(CompactMap::from_widths(bad), Err(InvalidMap));
    }
    let geo = CompactMap::from_widths("14").unwrap().expand_structure();
    let wire = String::from_utf8(geo.to_wire()).unwrap();
    for (before, after) in [
        ("\"byteEnd\":5", "\"byteEnd\":0"),
        ("\"byteEnd\":5", "\"byteEnd\":6"),
        ("\"byteEnd\":5", "\"byteEnd\":18446744073709551616"),
        ("\"utf16End\":3", "\"utf16End\":2"),
        ("\"from\":1", "\"from\":2"),
        ("\"cells\":", "\"source\":\"\",\"cells\":"),
    ] {
        let changed = wire.replace(before, after);
        assert_ne!(wire, changed);
        assert_eq!(StructureMap::from_wire(changed.as_bytes()), Err(InvalidMap));
    }
    assert_eq!(CompactMap::from_wire(wire.as_bytes()), Err(InvalidMap));
    assert_eq!(RecordMap::from_wire(wire.as_bytes()), Err(InvalidMap));
}

#[test]
fn every_unicode_scalar_round_trips_in_bounded_batches() {
    let mut count = 0;
    for page in 0..0x110 {
        let start = page * 4096;
        let text: String = (start..start + 4096).filter_map(char::from_u32).collect();
        let bytes = text.as_bytes();
        let record = beforeword(bytes).unwrap();
        let compact = compact_structure(bytes).unwrap();
        let end = record.len();
        let span = record.range_of(0, end).unwrap();
        assert_eq!(record.restore(), bytes);
        assert_eq!(record.cells().map(|c| c.value).collect::<String>(), text);
        assert_eq!(record.structure(), &compact.expand_structure());
        assert_eq!(span.utf16_end, text.encode_utf16().count());
        assert_eq!(span.byte_end, bytes.len());
        count += end;
    }
    assert_eq!(count, 1_112_064);
}

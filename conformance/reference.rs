//! Print unkeyed and derive-key XOF vectors, or compare requested prefix lengths.
fn main() {
    let mut args = std::env::args().skip(1);
    if args.next().as_deref() == Some("--prefixes") {
        let capacity: usize = args.next().expect("capacity").parse().unwrap();
        let data: Vec<u8> = (0..capacity)
            .map(|i| (i / 1024 * 29 + i * 17 + 5) as u8)
            .collect();
        for length in args {
            match data.get(..length.parse::<usize>().unwrap()) {
                Some(bytes) => println!("{}", blake3::hash(bytes).to_hex()),
                None => println!("rejected"),
            }
        }
        return;
    }
    let data: Vec<u8> = (0..8193).map(|i| (i % 251) as u8).collect();
    for n in [
        0, 1, 63, 64, 65, 1023, 1024, 1025, 2048, 3073, 4096, 5120, 8193,
    ] {
        println!("{n} {}", blake3::hash(&data[..n]).to_hex());
    }

    for n in [0, 3073] {
        let mut derived =
            blake3::Hasher::new_derive_key("iroha 2026-09-30 world-state lthash16 element v1");
        derived.update(&data[..n]);
        let mut out = [0u8; 2048];
        derived.finalize_xof().fill(&mut out);
        println!(
            "derive-key {n} XOF[0..2048] {}",
            blake3::hash(&out).to_hex()
        );
    }
}

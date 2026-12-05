//! Print unkeyed and derive-key XOF reference values for the Makoto tests.
fn main() {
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

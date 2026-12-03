//! Print BLAKE3 digests of i % 251 input prefixes using the Rust crate.
fn main() {
    let data: Vec<u8> = (0..8193).map(|i| (i % 251) as u8).collect();
    for n in [0, 1, 63, 64, 65, 1023, 1024, 1025, 2048, 3073, 8193] {
        println!("{n} {}", blake3::hash(&data[..n]).to_hex());
    }
}

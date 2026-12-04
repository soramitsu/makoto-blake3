# BLAKE3 for Makoto

This Kamotsu library supports BLAKE3 hashing, context-separated key derivation and extendable output. Use
`blake3::hash(&bytes, used)` for a buffer or feed bytes to
`blake3::push` between `blake3::start()` and `blake3::finish(&state)`.
Use `start_derive(&context)` for the derive-key material stream. Pass either stream to `finish_xof(&state, &mut out)` to fill the requested output prefix. Finalizing leaves the stream available for subsequent updates.

Run `kamotsu test` from this directory to check the Rust reference vectors
in the interpreter and native backend. The vectors cover empty input, full
and partial blocks, chunk boundaries, and uneven multi-chunk trees.
`conformance/reference.rs` generated them with the Rust blake3 crate 1.8.7.

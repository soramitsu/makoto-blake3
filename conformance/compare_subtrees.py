"""Compare full and partial 256-leaf subtrees, through the 64 MiB Makoto scratch limit."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
SUBTREE = 256 * 1024
CAPACITY = 256 * SUBTREE
LENGTHS = sorted(
    {
        n * SUBTREE + offset
        for n in (1, 2, 3, 4, 5, 17, 255, 256)
        for offset in (-1, 0, 1)
    }
    | {3 * SUBTREE + 1024, CAPACITY + 1, CAPACITY + 4096}
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kamotsu", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True, help="build of reference.rs")
    args = parser.parse_args()
    want = subprocess.check_output(
        [args.reference.resolve(), "--prefixes", str(CAPACITY), *map(str, LENGTHS)],
        text=True,
    ).splitlines()
    with tempfile.TemporaryDirectory(prefix="blake3-subtrees-") as scratch:
        pkg = Path(scratch)
        (pkg / "src").mkdir()
        library = json.dumps(os.path.relpath(HERE.parent, pkg))
        (pkg / "Kamotsu.toml").write_text(
            '[package]\nname="subtree_check"\nversion="0.1.0"\nedition="2027"\n'
            '[toolchain]\nmakoto="0.1.0"\n[capabilities]\nio=true\n'
            f'[dependencies]\nblake3={{path={library}}}\n')
        source = """
fn run(data: &mut [u8]) uses io {
    let mut i: usize = 0;
    while i < data.len() decreases data.len()-i {
        data[i] = ((i / 1024) *% 29 +% i *% 17 +% 5) as% u8;
        i += 1;
    }
    let lengths = [LENGTHS];
    let mut n: usize = 0;
    while n < lengths.len() decreases lengths.len()-n {
        match blake3::hash(&data, lengths[n]) {
            Some(out) => {
                i = 0;
                while i < 32 decreases 32-i {
                    print_uint(out[i] as u64); print_str(" "); i += 1;
                }
            },
            None => { print_str("rejected"); },
        };
        println();
        n += 1;
    }
}
fn main() uses io { run(&mut scratch_bytes(CAPACITY)); }
"""
        source = source.replace("LENGTHS", ", ".join(f"{n}usize" for n in LENGTHS))
        (pkg / "src/main.mkt").write_text(source.replace("CAPACITY", str(CAPACITY)))
        subprocess.run([args.kamotsu.resolve(), "--package", pkg, "build"], check=True)
        rows = subprocess.check_output([pkg / "target/debug/subtree_check"], text=True).splitlines()
    got = [bytes(map(int, row.split())).hex() if row != "rejected" else row for row in rows]
    if got != want or len(got) != len(LENGTHS):
        raise RuntimeError(f"prefix oracle mismatch, expected {want}, got {got}")
    rejects = got.count("rejected")
    print(f"{len(got)-rejects} subtree-boundary prefixes and {rejects} oversized prefixes matched Rust.")


if __name__ == "__main__":
    main()

"""Check full four- and five-chunk BLAKE3 roots using the existing Rust vectors."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
SIZES = (4 * 1024, 5 * 1024)


def tree_vectors(lines: list[str]) -> dict[int, bytes]:
    results = {}
    for line in lines:
        fields = line.split()
        if fields and fields[0].isdigit() and int(fields[0]) in SIZES:
            results[int(fields[0])] = bytes.fromhex(fields[1])
    if set(results) != set(SIZES) or any(len(d) != 32 for d in results.values()):
        raise ValueError("Rust four- and five-chunk roots are missing or malformed")
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kamotsu", type=Path, required=True)
    parser.add_argument("--reference", type=Path, help="also compare the vectors with a build of reference.rs")
    args = parser.parse_args()
    vectors = tree_vectors((HERE / "vectors.txt").read_text().splitlines())
    if args.reference:
        reference = subprocess.check_output([args.reference.resolve()], text=True)
        if tree_vectors(reference.splitlines()) != vectors:
            raise ValueError("Rust BLAKE3 output differs from the stored vectors")
    with tempfile.TemporaryDirectory(prefix="makoto-blake3-tree-") as scratch:
        package = Path(scratch)
        (package / "src").mkdir()
        library = json.dumps(os.path.relpath(HERE.parent, package))
        (package / "Kamotsu.toml").write_text(
            '[package]\nname="blake3_tree_vectors"\nversion="0.1.0"\nedition="2027"\n'
            '[toolchain]\nmakoto="0.1.0"\n'
            f'[dependencies]\nblake3={{path={library}}}\n'
        )
        source = """fn main() -> u8 {
    let mut data = [0u8; 5120];
    let mut i: usize = 0;
    while i < data.len() decreases data.len() - i {
        data[i] = (i % 251) as u8;
        i += 1;
    }
"""
        for size, digest in sorted(vectors.items()):
            expected = ", ".join(f"{value}u8" for value in digest)
            source += f"    let got{size} = blake3::hash(&data, {size});\n"
            source += f"    if got{size} != Some([{expected}]) {{ return 1; }}\n"
        (package / "src/main.mkt").write_text(source + "    0\n}\n")
        subprocess.run([args.kamotsu.resolve(), "--package", package, "build"], check=True)
        subprocess.run([package / "target/debug/blake3_tree_vectors"], check=True)
    print("Four- and five-chunk roots matched the Rust BLAKE3 vectors.")


if __name__ == "__main__":
    main()

import os, glob, zipfile, tempfile, py_compile, pytest

ZIP_FILES = sorted(glob.glob(r"E:\GITHUB\Earn-Money-Online\products_to_sell\Bundle_*.zip"))

@pytest.mark.parametrize("zip_path", ZIP_FILES, ids=[os.path.basename(z) for z in ZIP_FILES])
def test_bundle_integrity_and_syntax(zip_path):
    assert os.path.getsize(zip_path) > 1024, f"Bundle ZIP is suspiciously small: {zip_path}"
    with tempfile.TemporaryDirectory(prefix="qa_cat_") as tmp:
        with zipfile.ZipFile(zip_path, "r") as zf:
            bad = zf.testzip()
            assert bad is None, f"Corrupted entry {bad} in {zip_path}"
            names = zf.namelist()
            assert len(names) >= 2, f"Too few files inside {zip_path}: {names}"
            for n in names:
                assert "__pycache__" not in n and "qa_suite" not in n, f"Dev artifact leaked into {zip_path}: {n}"
            zf.extractall(tmp)

        py_files = []
        for r, _, fs in os.walk(tmp):
            for fn in fs:
                fp = os.path.join(r, fn)
                assert os.path.getsize(fp) > 0, f"Empty 0-byte file {fn} in {zip_path}"
                if fn.endswith(".py"):
                    py_files.append(fp)

        for py_f in py_files:
            py_compile.compile(py_f, doraise=True)

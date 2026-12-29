"""Create the downloadable classroom dataset after dvc repro."""
import gzip
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def main():
    meta = (DATA / "raw/weather-source.json").read_bytes()
    archive = (DATA / "raw/weather.csv.gz").read_bytes()
    if hashlib.sha256(archive).hexdigest() != json.loads(meta)["sha256"]:
        raise ValueError("Weather archive does not match the source manifest")
    target = DATA / "downloads/HELIO-datasets.zip"
    target.parent.mkdir(exist_ok=True)
    files = {"weather.csv": gzip.decompress(archive), "weather-source.json": meta}
    for name, count in [("solar", 87720), ("demand", 350880)]:
        df = pd.read_parquet(DATA / f"processed/{name}.parquet")
        if len(df) != count or df.isna().any().any():
            raise ValueError(f"Unexpected data in {name}")
        files[name + ".csv"] = df.to_csv(index=False, lineterminator="\n").encode()
    files["README.txt"] = (
        "HELIO | Madagascar | 2024-2025 | Indian/Antananarivo | UTF-8 CSV\n"
        "Weather data by Open-Meteo, ERA5 reanalysis by ECMWF/Copernicus.\n"
        "https://creativecommons.org/licenses/by/4.0/\n"
        "weather.csv: 87 720 hourly records / relevés horaires issus de la réanalyse.\n"
        "solar.csv: pv_per_kwp x kWp = simulated hourly kWh / production horaire simulée.\n"
        "demand.csv: load_fraction x daily kWh = simulated demand / demande horaire simulée.\n"
        "Filter one profile before joining on site + timestamp.\n"
        "Filtrer un profil avant de joindre les tables sur site + timestamp.\n"
        "Excel: UTF-8, comma / virgule, decimal point / point décimal.\n"
    ).encode("utf-8")
    with ZipFile(target, "w") as z:
        for name, content in files.items():
            z.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)
    with ZipFile(target) as z:
        assert z.testzip() is None
        for name in ("weather", "solar", "demand"):
            print(name, len(pd.read_csv(z.open(name + ".csv"))))
    print(target, target.stat().st_size)


if __name__ == "__main__":
    main()

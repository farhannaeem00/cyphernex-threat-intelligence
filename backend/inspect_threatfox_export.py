import zipfile
import csv

path = "threatfox_full.csv.zip"

try:
    with zipfile.ZipFile(path, "r") as archive:
        print("ZIP integrity:", "PASS" if archive.testzip() is None else "FAIL")
        print("Files:", archive.namelist())

        csv_files = [n for n in archive.namelist() if n.lower().endswith(".csv")]

        for filename in csv_files:
            with archive.open(filename) as f:
                reader = csv.DictReader(
                    (line.decode("utf-8", errors="replace") for line in f)
                )
                print("\nCSV:", filename)
                print("Columns:", reader.fieldnames)

                for i, row in enumerate(reader):
                    if i == 0:
                        print("First IOC:", row)
                    if i >= 2:
                        break

except Exception as exc:
    print(type(exc).__name__ + ":", exc)

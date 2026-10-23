from pathlib import Path

def load_hadoop_results():
    result_file = (
        Path(__file__).resolve().parent
        / "output"
        / "hadoop_taxi_results"
        / "part-00000"
    )

    results = {}

    if not result_file.exists():
        return results

    with result_file.open("r", encoding="utf-8") as file:
        for line in file:
            if "\t" not in line:
                continue

            key, value = line.strip().split("\t", 1)
            results[key] = value

    return results

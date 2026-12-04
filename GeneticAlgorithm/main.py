
import os
import csv
import matplotlib.pyplot as plt

from genetic_algorithm import run_experiment


experiments = [
    {
        "name": "experiment_1",
        "N": 4,
        "pc": 0.8,
        "pm": 0.05,
        "G": 30,
        "seed": 42
    },
    {
        "name": "experiment_2",
        "N": 4,
        "pc": 0.4,
        "pm": 0.01,
        "G": 30,
        "seed": 43
    },
    {
        "name": "experiment_3",
        "N": 4,
        "pc": 0.9,
        "pm": 0.15,
        "G": 30,
        "seed": 44
    }
]


results = []

for experiment in experiments:
    result = run_experiment(
        name=experiment["name"],
        N=experiment["N"],
        pc=experiment["pc"],
        pm=experiment["pm"],
        G=experiment["G"],
        seed=experiment["seed"]
    )

    results.append(result)


os.makedirs("results", exist_ok=True)

with open(
    "results/comparison.csv",
    "w",
    newline="",
    encoding="utf-8"
) as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "experiment",
            "N",
            "pc",
            "pm",
            "G",
            "chromosome",
            "x",
            "fitness"
        ]
    )

    writer.writeheader()

    for result in results:
        writer.writerow({
            key: value
            for key, value in result.items()
            if key != "statistics"
        })


plt.figure(figsize=(10, 6))

for result in results:
    generations = [
        item["generation"]
        for item in result["statistics"]
    ]

    maximums = [
        item["maximum"]
        for item in result["statistics"]
    ]

    plt.plot(
        generations,
        maximums,
        marker='o',
        label=result["experiment"]
    )

plt.xlabel("Поколение")
plt.ylabel("Максимальный fitness")
plt.title("Сравнение трех экспериментов")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("results/comparison.png", dpi=150)
plt.close()


print("\nСРАВНЕНИЕ ЭКСПЕРИМЕНТОВ")

for result in results:
    print(
        f'{result["experiment"]}: '
        f'x* = {result["x"]:.4f}, '
        f'f(x*) = {result["fitness"]:.4f}'
    )

print("\nВсе эксперименты завершены.")

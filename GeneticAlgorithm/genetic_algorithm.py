
import random
import csv
import os
import matplotlib.pyplot as plt


def objective_function(x):
    return 1 - abs(2 * x - 1)


def decode_chromosome(chromosome, L):
    decimal_value = int(chromosome, 2)
    x = decimal_value / (2 ** L - 1)
    return decimal_value, x


def calculate_fitness(chromosome, L):
    decimal_value, x = decode_chromosome(chromosome, L)
    return objective_function(x)


def select_parent(population, fitness_values):
    index = random.choices(
        range(len(population)),
        weights=fitness_values,
        k=1
    )[0]
    return index


def crossover(parent1, parent2, pc, L):
    if random.random() < pc:
        point = random.randint(1, L - 1)

        child1 = parent1[:point] + parent2[point:]
        child2 = parent2[:point] + parent1[point:]

        return child1, child2, point, True

    return parent1, parent2, None, False


def mutate(chromosome, pm):
    genes = list(chromosome)
    changes = []

    for i in range(len(genes)):
        if random.random() < pm:
            old_value = genes[i]
            genes[i] = '1' if genes[i] == '0' else '0'
            changes.append(
                (i + 1, old_value, genes[i])
            )

    return ''.join(genes), changes


def run_experiment(name, N, pc, pm, G, L=4, seed=42):
    random.seed(seed)

    output_dir = os.path.join("results", name)
    os.makedirs(output_dir, exist_ok=True)

    population = [
        ''.join(random.choice('01') for _ in range(L))
        for _ in range(N)
    ]

    statistics = []
    population_data = []
    logs = []

    best_chromosome = None
    best_fitness = -1

    for generation in range(1, G + 1):

        fitness_values = [
            calculate_fitness(chromosome, L)
            for chromosome in population
        ]

        current_max = max(fitness_values)
        current_min = min(fitness_values)
        current_avg = sum(fitness_values) / len(fitness_values)

        statistics.append({
            "generation": generation,
            "minimum": current_min,
            "average": current_avg,
            "maximum": current_max
        })

        logs.append(f"\n{'=' * 45}")
        logs.append(f"Поколение: {generation}")
        logs.append("Популяция:")

        for i, chromosome in enumerate(population):
            decimal_value, x = decode_chromosome(chromosome, L)
            fitness = fitness_values[i]

            population_data.append({
                "generation": generation,
                "individual": i + 1,
                "chromosome": chromosome,
                "decimal": decimal_value,
                "x": x,
                "fitness": fitness
            })

            logs.append(
                f"Особь №{i + 1}: "
                f"{chromosome} | "
                f"Десятичное значение: {decimal_value} | "
                f"x: {x:.4f} | "
                f"fitness: {fitness:.4f}"
            )

            if fitness > best_fitness:
                best_fitness = fitness
                best_chromosome = chromosome

        logs.append("Статистика поколения:")
        logs.append(f"Минимальный fitness: {current_min:.4f}")
        logs.append(f"Средний fitness: {current_avg:.4f}")
        logs.append(f"Максимальный fitness: {current_max:.4f}")

        if generation == G:
            break

        new_population = []

        while len(new_population) < N:

            parent1_index = select_parent(population, fitness_values)
            parent2_index = select_parent(population, fitness_values)

            parent1 = population[parent1_index]
            parent2 = population[parent2_index]

            logs.append("\nСелекция:")
            logs.append(f"Родитель 1: особь №{parent1_index + 1} ({parent1})")
            logs.append(f"Родитель 2: особь №{parent2_index + 1} ({parent2})")

            child1, child2, point, crossed = crossover(
                parent1, parent2, pc, L
            )

            logs.append("\nКроссовер:")

            if crossed:
                logs.append("Кроссовер выполнен: да")
                logs.append(f"Точка кроссовера: {point}")
            else:
                logs.append("Кроссовер выполнен: нет")

            logs.append(f"Потомки: {child1} и {child2}")

            child1, changes1 = mutate(child1, pm)
            child2, changes2 = mutate(child2, pm)

            logs.append("\nМутация:")

            for bit, old, new in changes1:
                logs.append(
                    f"Мутация в особи №{len(new_population) + 1}, "
                    f"бит {bit}: {old} -> {new}"
                )

            for bit, old, new in changes2:
                logs.append(
                    f"Мутация в особи №{len(new_population) + 2}, "
                    f"бит {bit}: {old} -> {new}"
                )

            if not changes1 and not changes2:
                logs.append("Мутация не произошла")

            new_population.append(child1)

            if len(new_population) < N:
                new_population.append(child2)

        population = new_population

    decimal_value, best_x = decode_chromosome(best_chromosome, L)

    logs.append("\nИТОГОВЫЙ РЕЗУЛЬТАТ")
    logs.append(f"Лучшая хромосома: {best_chromosome}")
    logs.append(f"Десятичное значение: {decimal_value}")
    logs.append(f"Найденное x*: {best_x:.4f}")
    logs.append(f"Максимальный fitness: {best_fitness:.4f}")

    with open(
        os.path.join(output_dir, "log.txt"),
        "w",
        encoding="utf-8"
    ) as file:
        file.write("\n".join(logs))

    with open(
        os.path.join(output_dir, "population.csv"),
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "generation",
                "individual",
                "chromosome",
                "decimal",
                "x",
                "fitness"
            ]
        )
        writer.writeheader()
        writer.writerows(population_data)

    with open(
        os.path.join(output_dir, "statistics.csv"),
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "generation",
                "minimum",
                "average",
                "maximum"
            ]
        )
        writer.writeheader()
        writer.writerows(statistics)

    generations = [item["generation"] for item in statistics]
    maximums = [item["maximum"] for item in statistics]

    plt.figure(figsize=(10, 6))
    plt.plot(
        generations,
        maximums,
        marker='o',
        label="Максимальный fitness"
    )
    plt.axhline(
        y=1.0,
        linestyle='--',
        label="Теоретический максимум"
    )
    plt.xlabel("Поколение")
    plt.ylabel("Fitness")
    plt.title(f"Генетический алгоритм: {name}")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(
        os.path.join(output_dir, "fitness.png"),
        dpi=150
    )
    plt.close()

    print(f"\n{name}")
    print(f"Лучшая хромосома: {best_chromosome}")
    print(f"x*: {best_x:.4f}")
    print(f"f(x*): {best_fitness:.4f}")
    print(f"Результаты сохранены в {output_dir}")

    return {
        "experiment": name,
        "N": N,
        "pc": pc,
        "pm": pm,
        "G": G,
        "chromosome": best_chromosome,
        "x": best_x,
        "fitness": best_fitness,
        "statistics": statistics
    }

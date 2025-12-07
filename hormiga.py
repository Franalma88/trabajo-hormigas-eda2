import random
import math
import matplotlib.pyplot as plt


def distancia(p1, p2):
    return math.dist(p1, p2)

def longitud_ruta(ruta, puntos):
    total = 0
    for i in range(len(ruta) - 1):
        total += distancia(puntos[ruta[i]], puntos[ruta[i+1]])
    
    total += distancia(puntos[ruta[-1]], puntos[ruta[0]])
    return total

def elegir_siguiente(actual, disponibles, feromonas, visibilidad, alpha, beta):
    probs = []
    for j in disponibles:
        tau = feromonas[actual][j] ** alpha
        eta = visibilidad[actual][j] ** beta
        probs.append(tau * eta)
    total = sum(probs)

    
    if total == 0:
        return random.choice(disponibles)

    
    probs = [p / total for p in probs]


    r = random.random()
    acumulado = 0
    for idx, p in enumerate(probs):
        acumulado += p
        if r <= acumulado:
            return disponibles[idx]


    return disponibles[-1]

def construir_ruta(n, feromonas, visibilidad, alpha, beta):
    inicio = random.randrange(n)
    ruta = [inicio]
    disponibles = list(range(n))
    disponibles.remove(inicio)

    actual = inicio
    while disponibles:
        siguiente = elegir_siguiente(actual, disponibles, feromonas, visibilidad, alpha, beta)
        ruta.append(siguiente)
        disponibles.remove(siguiente)
        actual = siguiente
    return ruta

def aco(puntos, n_hormigas=20, iteraciones=50, alpha=1.0, beta=2.0, rho=0.5, Q=100, seed=None):
    if seed is not None:
        random.seed(seed)

    n = len(puntos)

    
    feromonas = [[1.0 for _ in range(n)] for _ in range(n)]

    
    visibilidad = [[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                visibilidad[i][j] = 1 / distancia(puntos[i], puntos[j])
            else:
                visibilidad[i][j] = 0

    mejor_ruta = None
    mejor_dist = float("inf")

    for it in range(iteraciones):
        rutas = []
        distancias = []

        
        for _ in range(n_hormigas):
            ruta = construir_ruta(n, feromonas, visibilidad, alpha, beta)
            d = longitud_ruta(ruta, puntos)
            rutas.append(ruta)
            distancias.append(d)

            if d < mejor_dist:
                mejor_dist = d
                mejor_ruta = ruta

        
        for i in range(n):
            for j in range(n):
                feromonas[i][j] *= (1 - rho)

        
        for ruta, d in zip(rutas, distancias):
            deposito = Q / d
            for i in range(len(ruta)-1):
                a, b = ruta[i], ruta[i+1]
                feromonas[a][b] += deposito
                feromonas[b][a] += deposito
            
            a, b = ruta[-1], ruta[0]
            feromonas[a][b] += deposito
            feromonas[b][a] += deposito

        print(f"Iteración {it+1}: mejor distancia = {mejor_dist:.3f}")

    return mejor_ruta, mejor_dist, feromonas


def dibujar_grafo_y_ruta(puntos, ruta):
    """
    Dibuja:
      - Los nodos (ciudades) como puntos.
      - El grafo completo con aristas finas.
      - La mejor ruta como un ciclo resaltado.
    """
    x = [p[0] for p in puntos]
    y = [p[1] for p in puntos]

    
    plt.figure(figsize=(8, 6))

    
    n = len(puntos)
    for i in range(n):
        for j in range(i+1, n):
            xs = [puntos[i][0], puntos[j][0]]
            ys = [puntos[i][1], puntos[j][1]]
            plt.plot(xs, ys, linewidth=0.5, alpha=0.3)

    
    if ruta is not None:
        ruta_cerrada = ruta + [ruta[0]]
        xs_ruta = [puntos[i][0] for i in ruta_cerrada]
        ys_ruta = [puntos[i][1] for i in ruta_cerrada]
        plt.plot(xs_ruta, ys_ruta, linewidth=2.5)

    
    plt.scatter(x, y, s=50)

    
    for idx, (xp, yp) in enumerate(puntos):
        plt.text(xp + 0.1, yp + 0.1, str(idx), fontsize=10)

    plt.title("Grafo de ciudades y mejor ruta encontrada por ACO")
    plt.xlabel("X")
    plt.ylabel("Y")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    puntos = [
        (0, 0),
        (1, 5),
        (4, 2),
        (6, 6),
        (8, 3),
        (3, 7),
        (7, 1),
    ]

    mejor_ruta, mejor_dist, feromonas = aco(
        puntos,
        n_hormigas=20,
        iteraciones=50,
        alpha=1.0,
        beta=2.0,
        rho=0.5,
        Q=100,
        seed=42  
    )

    print("Mejor ruta (índices):", mejor_ruta)
    print("Distancia total:", mejor_dist)

    
    dibujar_grafo_y_ruta(puntos, mejor_ruta)

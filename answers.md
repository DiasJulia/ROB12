# TP RO312: Laser scan matching through ICP

> Rascunho do relatório. Entrega final: **PDF com respostas + código colado** (não mandar os `.py`).
> Toda resposta precisa ser **justificada com medidas** do `icpTest.py` (erro médio, variância, tempo).

---

## 0. Entendendo o código fornecido

### 0.1 O algoritmo ICP (em minhas palavras)
- [ ] Quais são as etapas de uma iteração do ICP em `icp.py`?
  1. Nearest neighbor search: para cada ponto do scan de entrada, encontra o ponto mais próximo (distância euclidiana) no scan de referência. A busca usa uma KDTree, que descarta regiões inteiras do espaço: a distância não é calculada para todos os pontos do scan de referência, só para os candidatos próximos.
  2. Compute transform: calcula a transformação que melhor alinha os pontos correspondentes. (Detalhar SVD, etc. no relatório final)
  3. Apply transform: aplica a transformação calculada aos pontos do scan de entrada.
- [ ] Qual é o critério de parada?
  O critério de parada é a diferença entre o erro residual da iteração atual e a iteração anterior ser menor que um threshold. (Não haver mais progresso) Ou quando o número máximo de iterações é atingido.
- [ ] O que significam `R` e `t` retornados? Em que referencial estão?
  `R` é a matriz de rotação e `t` é o vetor de translação que melhor alinha o scan de entrada ao scan de referência. Eles estão no referencial do mapa global, ou seja, as coordenadas x e y do mapa obtidas considerando a odometria do robô. A transformação é aplicada ao scan de entrada para que ele se alinhe ao scan de referência.

### 0.2 O protocolo de teste (`icpTest.py`)
> **Relação entre os arquivos:** o `icpTest.py` não é um algoritmo separado. Ele é o **banco de testes** da função `icp()` de `icp.py`: a cada teste, chama `icp.icp(refscan, scan, 200, 1e-7)` e mede o erro da pose obtida. Toda modificação feita em `icp()` (Q1, Q2, Q4) é avaliada simplesmente rodando de novo o `icpTest.py`. Da mesma forma, o `icpLocalization.py` (Q3) usa a mesma função `icp()`, só que em sequência sobre o dataset inteiro.

- [x] O que é feito com o scan 55? Que perturbação é aplicada (faixas de translação e rotação)?
  Os 56 primeiros scans do dataset U2IS são lidos. O scan 55 é sempre o scan a alinhar. A cada teste:
  1. sorteia-se um scan de referência `idref` entre 0 e 49 (`np.random.randint(50)`). Ele faz o papel de `model` no `icp`;
  2. aplica-se ao scan 55 um deslocamento aleatório: translação em $[-0{,}5;\,0{,}5]$ m em cada eixo (`rand - 0.5`) e rotação em $[-0{,}3;\,0{,}3]$ rad ≈ ±17° (`0.6*rand - 0.3`);
  3. o ICP realinha o scan deslocado sobre o scan de referência.
- [x] Como o erro é calculado?
  Depois do ICP, a pose obtida para o scan 55 é comparada com `scanTruePose`, uma **estimativa manual** da pose verdadeira. Erro de translação = norma euclidiana de $(\Delta x, \Delta y)$; erro de rotação = $|\Delta\theta|$. O script mostra a média e a variância desses erros sobre os `nb_test` testes, além do tempo médio por ICP.
  ⚠️ Como os pontos do scan de referência estão posicionados pela odometria e a "verdade" é manual, o erro medido contém um **viés** que não vem do ICP (ver 0.3).
- [x] Observação: `nb_test = 10` e o scan de referência é sorteado. O que isso implica para a confiabilidade das medidas?
  Com só 10 testes e sorteios diferentes a cada execução (scan de referência e perturbação), a média é razoavelmente estável, mas a **variância oscila bastante** entre execuções. Uma execução sozinha não basta para concluir que um filtro melhorou ou piorou algo: é preciso **repetir cada configuração (~3 vezes) e tirar a média**. *(Isso motivou o protocolo final abaixo.)*

- [x] **Protocolo final adotado** (ajustes no `icpTest.py`):
  - `np.random.seed(0)`: todas as variantes são testadas **nos mesmos sorteios** (mesmos scans de referência e mesmas perturbações), então a comparação é justa e os erros são reprodutíveis;
  - `nb_test = 100` em vez de 10, para estabilizar a média e a variância;
  - o tempo é medido **só em volta da chamada `icp.icp(...)`** ("Mean ICP time"), sem contar o desenho e o salvamento das figuras ("Mean computation time" continua medindo o total);
  - `plt.pause(0.1)` desativado; uma figura é salva a cada 10 testes.

### 0.3 Baseline: protocolo inicial (10 testes, sem seed)
> Primeiras medições, feitas com o `icpTest.py` original. Elas motivaram a mudança de protocolo (ver 0.2) e **não servem de referência** para as questões seguintes: para isso, ver a **0.4**.

| Execução | Erro transl. médio [m] (var) | Erro rot. médio [rad] (var) | Tempo médio por ICP [s] |
|---|---|---|---|
| 1 | 1.835e-01 (2.347e-04) | 1.556e-02 (3.941e-05) | 0.083 |
| 2 | 1.838e-01 (1.601e-04) | 1.622e-02 (4.765e-05) | 0.089 |
| 3 | 1.895e-01 (1.116e-04) | 1.772e-02 (1.201e-05) | 0.070 |
| 4 | 1.890e-01 (1.065e-04) | 1.748e-02 (3.265e-05) | 0.089 |
| **Média** | **1.864e-01 (1.532e-04)** | **1.675e-02 (3.293e-05)** | **0.083** |

<details>
<summary>Logs brutos das execuções 1 a 4</summary>

```
PS ...\Code_ICP_Localization> python3 .\icpTest.py
Reading u2is dataset
Finished reading 56 scans
Running ICP, finished with mean point corresp. error 0.068741
Running ICP, finished with mean point corresp. error 0.060639
Running ICP, finished with mean point corresp. error 0.068409
Running ICP, finished with mean point corresp. error 0.062196
Running ICP, finished with mean point corresp. error 0.026570
Running ICP, finished with mean point corresp. error 0.068589
Running ICP, finished with mean point corresp. error 0.035110
Running ICP, finished with mean point corresp. error 0.063980
Running ICP, finished with mean point corresp. error 0.068249
Running ICP, finished with mean point corresp. error 0.068249
Mean (var) translation error : 1.834816e-01 (2.346790e-04)
Mean (var) rotation error : 1.556401e-02 (3.940569e-05)
Mean computation time : 0.082812

PS ...\Code_ICP_Localization> python3 .\icpTest.py
Reading u2is dataset
Finished reading 56 scans
Running ICP, finished with mean point corresp. error 0.068697
Running ICP, finished with mean point corresp. error 0.067585
Running ICP, finished with mean point corresp. error 0.068589
Running ICP, finished with mean point corresp. error 0.026502
Running ICP, finished with mean point corresp. error 0.062196
Running ICP, finished with mean point corresp. error 0.048466
Running ICP, finished with mean point corresp. error 0.068789
Running ICP, finished with mean point corresp. error 0.062339
Running ICP, finished with mean point corresp. error 0.066775
Running ICP, finished with mean point corresp. error 0.063980
Mean (var) translation error : 1.838312e-01 (1.601220e-04)
Mean (var) rotation error : 1.622244e-02 (4.765243e-05)
Mean computation time : 0.089063

PS ...\Code_ICP_Localization> python3 .\icpTest.py
Reading u2is dataset
Finished reading 56 scans
Running ICP, finished with mean point corresp. error 0.060769
Running ICP, finished with mean point corresp. error 0.068988
Running ICP, finished with mean point corresp. error 0.069299
Running ICP, finished with mean point corresp. error 0.060892
Running ICP, finished with mean point corresp. error 0.069065
Running ICP, finished with mean point corresp. error 0.069065
Running ICP, finished with mean point corresp. error 0.060912
Running ICP, finished with mean point corresp. error 0.055635
Running ICP, finished with mean point corresp. error 0.068589
Running ICP, finished with mean point corresp. error 0.062339
Mean (var) translation error : 1.894671e-01 (1.115858e-04)
Mean (var) rotation error : 1.772043e-02 (1.201123e-05)
Mean computation time : 0.070312

PS ...\Code_ICP_Localization> python3 .\icpTest.py
Reading u2is dataset
Finished reading 56 scans
Running ICP, finished with mean point corresp. error 0.065672
Running ICP, finished with mean point corresp. error 0.063928
Running ICP, finished with mean point corresp. error 0.058996
Running ICP, finished with mean point corresp. error 0.068988
Running ICP, finished with mean point corresp. error 0.065672
Running ICP, finished with mean point corresp. error 0.043940
Running ICP, finished with mean point corresp. error 0.069407
Running ICP, finished with mean point corresp. error 0.063980
Running ICP, finished with mean point corresp. error 0.069506
Running ICP, finished with mean point corresp. error 0.069284
Mean (var) translation error : 1.889933e-01 (1.065190e-04)
Mean (var) rotation error : 1.748211e-02 (3.264869e-05)
Mean computation time : 0.089063
```
</details>

Comentários sobre o baseline:
- **Erro de translação grande, mas estável (viés):** ~0,19 m em média, com desvio padrão de apenas ~1 cm ($\sqrt{\text{var}} \approx \sqrt{1{,}5\times10^{-4}} \approx 0{,}012$ m). O erro é quase o mesmo em todos os testes, então é um **erro sistemático**, e não falha do ICP.
- **Origem do viés:** o ICP alinha o scan 55 sobre os pontos do scan de referência, que estão posicionados pela **odometria** (que tem deriva). Além disso, `scanTruePose` é uma **estimativa manual** da pose verdadeira. Mesmo um alinhamento perfeito mostraria esse "erro".
- **Consequência para a análise:** nenhum filtro vai levar o erro médio a ~0. Para comparar as variantes, o mais informativo é a **variação em relação ao baseline** e o **desvio padrão / variância**, que mostram a robustez (uma convergência ruim num dos testes aumenta muito a variância).
- **Residual de correspondência (0,027 a 0,069 m):** ele não vai a zero mesmo depois da convergência, por causa dos **pontos sem correspondência real** no outro scan (partes do ambiente vistas por um scan e não pelo outro). Como o scan de referência é sorteado (`idref` entre 0 e 49), a sobreposição com o scan 55 muda de um teste para outro, e o residual muda junto. O ruído do laser só contribui com uma parte constante.
- **Variabilidade entre execuções:** com só 10 testes por execução, a variância muda bastante de uma execução para outra (1,1e-04 a 2,3e-04). Por isso **cada configuração foi rodada pelo menos 3 vezes** (4 no caso do baseline) e os resultados foram tirados pela média.
- **Tempo:** ~0,08 s por ICP. Os tempos medidos são múltiplos de 0,0015625 s, o que indica a resolução limitada do relógio (`time.process_time()` no Windows). Diferenças de tempo pequenas devem ser interpretadas com cautela.

### 0.4 Baseline: protocolo final (seed 0, 100 testes, sem filtro) ⭐ referência

| Configuração | Erro transl. médio [m] (var) | Desvio padrão transl. [m] | Erro rot. médio [rad] (var) | Desvio padrão rot. [rad] | Tempo médio ICP [s] | Tempo total por teste [s] |
|---|---|---|---|---|---|---|
| sem filtro | 1.852e-01 (1.736e-04) | 0.013 | 1.518e-02 (3.442e-05) | 0.0059 | 0.0055 (5.3–5.7, 4 exec.) | 0.020 |

> **Medida de tempo:** o tempo do ICP é medido com `time.perf_counter()` (alta resolução) em volta da chamada `icp.icp(...)`. Ele inclui o custo de qualquer pré-processamento feito dentro de `icp()` (por exemplo, o filtro da Q1). Uma primeira medida com `process_time()` deu 0,007656 s, mas esse valor era um múltiplo exato do "tick" de 15,625 ms do relógio no Windows (0,7656 s = 49 × 15,625 ms): cada chamada de ~5 ms era medida como 0 ou 15,6 ms. Por isso troquei de relógio.
>
> Com a seed fixa, os erros são idênticos de uma execução para outra (verificado: 4 execuções deram exatamente os mesmos valores). Só o tempo varia ligeiramente.

Comentários:
- Com o protocolo final, o erro continua com o mesmo **viés** (~0,185 m, desvio padrão ~1 cm), coerente com a 0.3.
- O ICP em si leva só **~5 ms**. Os ~0,08 s medidos na 0.3 incluíam o desenho das figuras e o `plt.pause`, ou seja, eram dominados pela visualização, não pelo ICP.
- Nas figuras, o scan após o ICP (verde) se sobrepõe bem ao de referência (azul), mesmo partindo de deslocamentos grandes (vermelho). Algumas partes do scan de referência (por exemplo, o segmento em (8, −7)) não têm equivalente no scan alinhado: são os **pontos sem correspondência** que mantêm o residual acima de zero.

| Teste 0 | Teste 20 | Teste 70 |
|---|---|---|
| ![baseline teste 0](Figures/baseline_icpTest_00.png) | ![baseline teste 20](Figures/baseline_icpTest_20.png) | ![baseline teste 70](Figures/baseline_icpTest_70.png) |

<details>
<summary>Resumo do log (100 testes)</summary>

```
PS ...\Code_ICP_Localization> python3 .\icpTest.py
Reading u2is dataset
Finished reading 56 scans
Running ICP, ... (100 linhas, mean point corresp. error entre 0.026502 e 0.070240)
Mean (var) translation error : 1.852329e-01 (1.735503e-04)
Mean (var) rotation error : 1.518132e-02 (3.442402e-05)
Mean ICP time : 0.005300  (repetições: 0.005544 / 0.005701 / 0.005646 → média 0.005548)
Mean computation time : 0.019375
```
</details>

---

## Questão 1: Filtragem de pontos (pontos muito próximos)

### Ideia / método escolhido
**Motivação**
- O laser mede em passos angulares fixos Δθ, então dois pontos vizinhos que atingem uma superfície a distância d ficam separados por ≈ d·Δθ. Perto do robô os pontos ficam **amontoados**; longe, ficam **esparsos**.
- No cálculo da transformação (centróides e matriz $C$) todos os pontos têm o mesmo peso. As regiões densas, perto do robô, acabam **dominando** o alinhamento, em detrimento do ambiente como um todo. Uniformizar a densidade pode, portanto, mudar o **erro**, e não só o tempo.
- Além disso, pontos redundantes aumentam o custo de cada iteração (mais buscas de vizinho, matrizes maiores) sem trazer informação nova.

**Regra e parâmetro**
- Um ponto é descartado se estiver a menos de `minDist` de um ponto **já mantido**.
- Parâmetro: `minDist` (em metros), a distância mínima entre pontos mantidos.

**Escolha do método**
- *Sequencial:* percorrer os pontos na ordem do laser, comparando cada um com o último ponto mantido. É simples e linear (uma passada), mas só enxerga vizinhos **consecutivos no array**. Dois pontos próximos no espaço e separados no array (quinas, oclusões, um objeto na frente de uma parede) não são detectados.
- *KDTree (escolhido):* encontra os vizinhos **reais no espaço**, independentemente da ordem de aquisição. Ela custa mais (construção da árvore + uma consulta por ponto). O filtro roda uma vez só, antes do loop do ICP, mas as medidas mostraram que esse custo não é desprezível: 1,2 a 2,0 ms, ou seja, 20 a 35% do tempo de um ICP (ver Análise).

**Pseudocódigo**
```
construir uma KDTree com os pontos de dat
removido = vetor booleano de tamanho N, todo False
para cada ponto i, em ordem:
    se removido[i]: pular
    senão (i é mantido):
        vizinhos = todos os pontos a menos de minDist de i   (query_ball_point)
        marcar removido[j] = True para todo j em vizinhos, exceto o próprio i
dat_filt = dat[:, pontos não removidos]
```
O array **não é alterado durante o loop** (só a máscara), então os índices devolvidos pela árvore continuam válidos.

### Código
```python
def remove_close_points(dat, minDist):
    """
    Remove points that are too close to each other
    - input
    dat : 2xN array of points
    minDist : minimum distance between points
    - output
    dat_filt : 2xM array of filtered points
    """

    # Create a KDTree for the points
    tree = KDTree(dat.T)
    index_track = np.zeros(dat.shape[1], dtype=bool)  # Track which points have been removed

    # Choose the reference point and find all points that are closer than minDist
    for i in range(dat.shape[1]):
        x = dat[:, i]
        if index_track[i]:
            continue

        index = tree.query_ball_point(x, minDist)

        index.remove(i)  # remove the reference point from the list of points to remove

        index_track[index] = True  # mark the points to remove

    # Create the filtered array of points
    dat_filt = dat[:, ~index_track]

    return dat_filt
```

Chamada no TODO de `icp()` (novo parâmetro `minDist=0.0`, onde 0 = sem filtro):
```python
    if minDist > 0.0:
        dat_filt = remove_close_points(dat, minDist)
    else:
        dat_filt = dat
```

Pendências:
- [x] Corrigir `remove_close_points` (teste com 10 pontos espaçados de 1 cm, `minDist = 0.045` → esperado: pontos 0 e 5. Obs.: `query_ball_point` inclui pontos a distância **≤** r; com 0.05 exato, o ponto 5 também cairia na bola do ponto 0).
- [x] Chamar a função no TODO de `icp()` (parâmetro `minDist`, 0 = sem filtro).
- [x] Imprimir o nº de pontos antes/depois do filtro.
- [x] Estimar o espaçamento típico entre pontos consecutivos (ver análise abaixo).

### Análise do espaçamento entre pontos (escolha da faixa de `minDist`)
Script: `analyseDatasets.py`. Analisa os mesmos 56 scans do `icpTest` (U2IS), com o mesmo limite `maxRange = 10` m, e calcula a distância entre cada par de pontos **consecutivos** (na ordem de aquisição do laser).

**Notação:** $d$ = range, a distância medida pelo feixe entre o laser e o ponto; $\Delta\theta$ = passo angular entre dois feixes consecutivos. Laser com 541 feixes por scan, $\Delta\theta = 0{,}5° = 0{,}00873$ rad. Dois feixes vizinhos que atingem uma superfície (perpendicular ao feixe) a uma distância $d$ geram pontos separados por ≈ $d\cdot\Delta\theta$. Na análise, o $d$ de cada par é a **média dos ranges dos dois pontos** do par. O $\Delta\theta$ é **constante**: todos os scans do U2IS têm exatamente os mesmos ângulos (de −135° a +135°, passo de 0,5°). Ele só muda de um laser para outro: o dataset FR079 tem 360 feixes de −90° a +90°.

![Histograma do espaçamento entre pontos consecutivos](Figures/point_spacing.png)

*Histograma da distância entre pontos consecutivos de um mesmo scan (escala log), com os percentis p5 a p90 marcados.*

**Estatísticas (25 387 pares)**

| min | p5 | p25 | p50 (mediana) | p75 | p90 | p95 | máx | média |
|---|---|---|---|---|---|---|---|---|
| ~0 | 0.0078 | 0.0134 | 0.0219 | 0.0449 | 0.0937 | 0.2361 | 7.80 | 0.119 |

**Mediana por faixa de range** (valores em m)

| Range [m] | Nº pares | Mediana do espaçamento | $d\cdot\Delta\theta$ (centro da faixa) |
|---|---|---|---|
| 0–1 | 3937 | 0.0089 | 0.0044 |
| 1–2 | 12132 | 0.0172 | 0.0131 |
| 2–3 | 3164 | 0.0242 | 0.0218 |
| 3–4 | 2129 | 0.0305 | 0.0305 |
| 4–5 | 1927 | 0.0510 | 0.0393 |
| 5–6 | 1300 | 0.0588 | 0.0480 |
| 6–7 | 667 | 0.0569 | 0.0567 |
| 7–8 | 56 | 4.81 ⚠️ | 0.0654 |
| 9–10 | 75 | 0.1180 | 0.0829 |

**Observações**
- O espaçamento **cresce com o range** e acompanha $d\cdot\Delta\theta$ (tabela por faixa), o que confirma a motivação da Q1: perto do robô (1–2 m, onde está a **maior parte dos pares**), os pontos ficam muito mais densos. $d\cdot\Delta\theta$ é um limite inferior: superfícies vistas de forma oblíqua geram espaçamentos maiores.
- **Outliers:** a média (0,119 m) e o máximo (7,8 m) são muito maiores que a mediana. São pares "consecutivos" no array, mas que pertencem a objetos diferentes (descontinuidades de profundidade, buracos de leituras inválidas). Por isso a mediana e os percentis são as referências usadas.
- A faixa 7–8 m tem só 56 pares, dominados por esses saltos, então a mediana dela não é representativa.
- **Leituras inválidas:** existem 72 leituras com range = 0,001 m (pontos na posição do laser). São leituras inválidas do sensor que **passam pelo filtro `ranges < maxRange`** e viram pontos na posição do próprio laser.
- **Faixa escolhida para `minDist`:** o `minDist` remove os pares com espaçamento **menor** que ele. Com p5 (0,008 m), só ~5% dos pares estão abaixo, e o filtro quase não remove nada. Com p90 (0,094 m), ~90% estão abaixo, e o filtro remove demais. Foram testados os valores intermediários, que cobrem de "filtra pouco" a "filtra metade":
  - **p25 = 0,013 m**
  - **p50 = 0,022 m**
  - **p75 = 0,045 m**

### Resultados

Protocolo final (seed 0, 100 testes, scan 55). Tempo do ICP medido com `perf_counter`, **incluindo o filtro**.

| `minDist` [m] | Pontos restantes (de 461) | Erro transl. [m] (var) | σ transl. [m] | Erro rot. [rad] (var) | σ rot. [rad] | Tempo ICP [ms] | Custo do filtro [ms]* |
|---|---|---|---|---|---|---|---|
| 0 (sem filtro) | 461 (100%) | 0.1852 (1.736e-04) | 0.0132 | 0.0152 (3.442e-05) | 0.0059 | **5.5** (5.3–5.7, 4 exec.) | 0 |
| 0.013 (p25) | 386 (84%) | 0.1849 (1.168e-04) | 0.0108 | 0.0188 (3.808e-05) | 0.0062 | 7.4 | 2.0 |
| 0.022 (p50) | 312 (68%) | 0.1925 (1.684e-04) | 0.0130 | 0.0195 (3.761e-05) | 0.0061 | 6.1 | 1.6 |
| 0.045 (p75) | 208 (45%) | 0.1908 (1.393e-04) | 0.0118 | 0.0179 (3.186e-05) | 0.0056 | **4.8** (4.6–5.0, 4 exec.) | 1.2 |

\* Custo de `remove_close_points` sozinho no scan 55 (média de 20 chamadas), medido à parte.

<details>
<summary>Saídas finais das 3 execuções</summary>

```
minDist = 0.013 (386 pontos)
Mean (var) translation error : 1.848825e-01 (1.168486e-04)
Mean (var) rotation error : 1.880355e-02 (3.807925e-05)
Mean ICP time : 0.007399
Mean computation time : 0.022500

minDist = 0.022 (312 pontos)
Mean (var) translation error : 1.925060e-01 (1.683658e-04)
Mean (var) rotation error : 1.952237e-02 (3.760522e-05)
Mean ICP time : 0.006126
Mean computation time : 0.019531

minDist = 0.045 (208 pontos)
Mean (var) translation error : 1.908024e-01 (1.393477e-04)
Mean (var) rotation error : 1.788077e-02 (3.186265e-05)
Mean ICP time : 0.004803
Mean computation time : 0.018594
```
</details>

### Análise
- **Nº de pontos:** o filtro remove 16%, 32% e 55% dos pontos, coerente com os percentis escolhidos.
- **Efeito no tempo:** os tempos foram medidos **sem os `print` de contagem de pontos** (que custavam ~0,3 a 1,4 ms por chamada e distorciam a medida). O filtro em si custa 1,2 a 2,0 ms (loop Python com uma consulta à KDTree por ponto), e esse custo entra no tempo do ICP. Descontado esse custo, o loop do ICP leva ~5,4 ms (p25), ~4,5 ms (p50) e ~3,6 ms (p75), contra 5,5 ms sem filtro: **quanto menos pontos, mais rápidas as iterações**, mas o ganho é menor que proporcional (−55% de pontos → ~−35% de tempo de loop), porque parte do custo não depende de `dat`: a KDTree de `ref` (que **não** é filtrado) é reconstruída a cada iteração. No balanço, só o **p75 compensa o custo do filtro** (4,8 ms contra 5,5 ms, **−14%**); o p25 fica **mais lento** que o baseline (7,4 ms). Repetibilidade do tempo: o baseline e o p75 foram rodados 4 vezes cada. Baseline: 5,30 / 5,54 / 5,70 / 5,65 ms (média 5,55 ms, ±0,2 ms). p75: 4,80 / 4,63 / 4,78 / 4,95 ms (média 4,79 ms, ±0,16 ms). As duas faixas **não se sobrepõem** (máx. do p75 = 4,95 < mín. do baseline = 5,30), então o ganho de ~0,76 ms é real, e não ruído. Os erros são idênticos entre repetições (seed fixa). As configurações p25 e p50 foram rodadas só uma vez: diferenças de alguns décimos de ms entre elas ficam no limite do ruído.
- **Efeito no erro de translação:** as variações (−0,3 a +7 mm) são **menores que o desvio padrão** (~1,2 cm) e muito menores que o viés de ~18,5 cm, então não são significativas. O p25 dá a menor variância (1,17e-4 contra 1,74e-4), mas com uma única série de 100 testes é uma indicação fraca.
- **Efeito no erro de rotação:** as três versões filtradas têm erro de rotação um pouco maior (0,018 a 0,0195 rad contra 0,0152 rad, ≈ +0,2°). A diferença ainda é menor que um desvio padrão (~0,006 rad), mas aparece nos três casos. Uma hipótese: os pontos densos perto do robô, removidos pelo filtro, ajudavam a restringir a rotação.
- **Residual (mean point corresp. error):** sobe com o filtro (~0,065 → ~0,073 m). Isso **não** indica um alinhamento pior: o filtro remove justamente os pontos densos e próximos, que têm distâncias de correspondência pequenas. A média passa a ser feita sobre pontos mais esparsos e mais distantes, então o residual não é comparável entre configurações diferentes.
- **Limites deste teste:** o caso é "fácil": é sempre o mesmo scan (55), com perturbações moderadas, e o baseline já converge bem em todos os testes. O ganho esperado da densidade uniforme (não deixar as regiões densas dominarem) pode aparecer mais em casos difíceis, como na Q3.
- **Valor escolhido:** nenhum valor melhora a precisão de forma significativa. A escolha é então um **compromisso com o tempo**: **`minDist = 0,045 m` (p75)** é o único que deixa o ICP mais rápido que o baseline, mesmo pagando o custo do filtro. Ele usa menos da metade dos pontos, a variação do erro de translação (+6 mm) fica dentro do desvio padrão, e ele tem a melhor variância de rotação entre os filtrados. O **p25 (0,013 m)** é o que menos altera o erro, mas fica mais lento que não filtrar.

---

## Questão 2: Filtragem de matchings (manter uma fração r dos melhores)

### Ideia / método
- O que define um "melhor" matching?
- ...

**Decisão de implementação: cálculo do `meandist`**

O `meandist` é calculado sobre **todos os pares**, antes do corte (`meandist = np.mean(distance)`, logo após o `tree.query`). Ele tem dois papéis:
- **Critério de parada** (`abs(olddist - meandist) < thres`): só precisa detectar que o alinhamento parou de mudar. Quando a transformação se estabiliza, os pontos param de se mover e **todas** as distâncias se estabilizam, sejam as dos pares mantidos ou as de todos os pares. As duas definições funcionam para parar o loop.
- **Residual devolvido/impresso:** calculado sobre todos os pares, ele mantém **a mesma definição do baseline** e continua comparável entre valores de r. Se fosse calculado só sobre os pares mantidos, ficaria coerente com o critério minimizado pelo SVD, mas **diminuiria artificialmente** com r, porque descartar as maiores distâncias baixa a média mesmo sem melhorar o alinhamento. É o mesmo efeito observado na Q1 com o filtro de pontos.

Mesmo assim, o residual é só um indicador secundário. A comparação entre valores de r se apoia no **erro de pose** medido pelo `icpTest`.

### Código
```python
# colar aqui o trecho de dat_matched / index
```

### Resultados

| r | Erro transl. (var) | Erro rot. (var) | Tempo (s) | Nº iterações (opcional) |
|---|---|---|---|---|
| 1.0 | | | | |
| | | | | |
| | | | | |
| | | | | |

### Análise
- Por que remover matchings ruins ajuda (ou não)?
- O que acontece quando r fica muito pequeno?
- Valor escolhido:

---

## Questão 3: `icpLocalization` com o melhor setting

### Configuração usada
- Filtro de pontos: ...
- r: ...

### Resultados visuais

| step | Parâmetros de filtro | Tempo total (s) | Qualidade visual (comentário) | Figura |
|---|---|---|---|---|
| | | | | `fig_...png` |
| | | | | |
| | | | | |

### Análise
- Efeito de `step` (o que muda entre scans consecutivos quando `step` aumenta?):
- Efeito dos filtros:
- **Compromisso proposto** (qualidade × tempo):

---

## Questão 4: Filtragem por distâncias similares entre vizinhos

### Ideia / método
- Que quantidade é comparada entre pares vizinhos? Qual é o limiar?
- ...

### Código
```python
# colar aqui
```

### Resultados

| Limiar | Erro transl. (var) | Erro rot. (var) | Tempo (s) |
|---|---|---|---|
| sem filtro | | | |
| | | | |
| | | | |

### Análise
- ...

---

## Conclusão
- ...

## Anexo: código final de `icp.py`
```python
# colar a função icp completa no final
```

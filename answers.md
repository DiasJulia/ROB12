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
- **Origem do viés:** o ICP alinha o scan 55 sobre os pontos do scan de referência, que estão posicionados pela **odometria** (que tem deriva). Além disso, `scanTruePose` é uma **estimativa manual** da pose verdadeira. Mesmo um alinhamento perfeito mostraria esse "erro". *(Revisado na Q2: com r = 0,9 o erro médio cai para 0,158 m, com desvio padrão de 3,5 mm, então uma parte desse viés vinha dos pontos sem correspondência, e não só da odometria.)*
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
- **Valor escolhido:** **r = 0,9**. É o melhor em **todas** as métricas de precisão: menor erro médio (translação e rotação), menor variância (inclusive menor que a do baseline) e nenhuma falha em 100 testes. O custo é ~1,7× o tempo (9,5 contra 5,7 ms). Valores menores (≤ 0,8) começam a gerar falhas de convergência sem melhorar a média.

### Por que a variância piora a partir de r = 0,8
**1. Uma única falha basta para explicar a variância.**
- Com r = 0,8, a média (0,1604 m) é só 2,7 mm maior que com r = 0,9 (0,1577 m), mas a variância é **118×** maior.
- Supondo que os outros 99 testes dão ~0,158 m (como com r = 0,9), o teste que falhou teria erro ≈ 0,158 + 100 × 0,0027 ≈ **0,43 m**.
- Um único teste a ~0,27 m da média contribui com ≈ 0,27² / 100 ≈ 7×10⁻⁴ m² para a variância. Isso é da mesma ordem dos 1,5×10⁻³ m² medidos (o resto vem dos testes bons, que também ficam um pouco mais espalhados).
- Conclusão: a variância não sobe porque **todos** os testes pioram um pouco, e sim porque **um teste** converge para o lugar errado. A variância é muito sensível a falhas raras.

**2. Por que essa falha aparece com r = 0,8 e não com r = 0,9.** *(hipótese)*
- O corte só ajuda se descartar os pares **errados** (pontos sem correspondência real).
- Se a fração de pontos sem correspondência for da ordem de ~10%, então r = 0,9 descarta mais ou menos **só** esses pontos.
- Com r = 0,8, o corte passa a descartar também **pares corretos**: os 10% a mais são bons pares que, naquele momento, estão um pouco mais longe.
- Nas primeiras iterações, os scans ainda estão desalinhados. Os pares "mais próximos" nesse momento podem ser coincidências (paredes diferentes que se cruzam), e não as correspondências corretas.
- Com r menor, sobram menos pares para "votar" na transformação, e um grupo de pares errados que concordam entre si pode dominar a seleção.
- O ICP então converge para um **mínimo local**: uma posição errada em que os pares selecionados ficam todos próximos, e o algoritmo "se convence" de que convergiu.
- Por isso as falhas aparecem em testes específicos (o 13 e o 73), que provavelmente têm um deslocamento inicial maior ou uma geometria mais ambígua.
- *Para verificar a hipótese dos ~10%:* medir, no baseline já convergido, que fração dos pares tem distância bem acima do típico.

### Tópicos para elaborar (rascunho em frases simples)
- O ICP original usa todos os pares, inclusive os pontos que não existem no outro scan.
- Esses pontos sem correspondência têm as maiores distâncias e puxam a transformação para o lado errado.
- Cortar os piores pares (r < 1) remove a maior parte deles.
- Com r = 0,9, o erro médio cai 15% em translação e 58% em rotação.
- Com r = 0,9, o desvio padrão cai de 13 mm para 3,5 mm.
- O erro fica quase igual em todos os testes, então os ~0,158 m restantes são o viés da referência (odometria + pose manual).
- Parte do "viés" do baseline (~2,7 cm) vinha, na verdade, dos pontos sem correspondência.
- Abaixo de r = 0,9, aparecem falhas de convergência.
- Uma falha isolada é suficiente para multiplicar a variância.
- Quanto menor o r, mais falhas: 1 (0,8), 1 (0,7), 3 (0,6), ~39 (0,4), quase todas (0,2).
- Com r pequeno, sobram poucos pares, e eles podem ser os errados nas primeiras iterações.
- O ICP pode então convergir para um mínimo local (posição errada).
- Os testes que falham mudam com r, então a convergência fica sensível perto desses valores.
- Todo corte aumenta o tempo, provavelmente por precisar de mais iterações.
- O r = 0,9 custa ~1,7× o tempo do baseline (9,5 contra 5,7 ms).
- O r = 0,9 é o melhor compromisso: precisão melhor, robustez melhor e tempo aceitável.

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
def remove_bad_matchings(dat, index, dist, r):
    """
    Remove points that are too far from their matching point
    - input
    dat : 2xN array of points
    index : array of indices of the matching points in ref
    dist : array of distances to the matching points
    r : proportion of points to keep (0.0 to 1.0)
    - output
    dat_filt : 2xK array of filtered points
    index_filt : array of indices of the matching points in ref for the filtered points
    """
    # Compute the distance threshold to keep the closest r proportion of points
    limit = np.percentile(dist, r*100)
    keep_indices = np.where(dist <= limit)[0]

    # Create the filtered arrays
    dat_filt = dat[:, keep_indices]
    index_filt = index[keep_indices]

    return dat_filt, index_filt
```

No loop de `icp()` (novo parâmetro `r=1.0`, onde 1 = sem filtro):
```python
        # ----- Find nearest Neighbors for each point, using kd-trees for speed
        tree = KDTree(ref.T)
        distance, index = tree.query(dat_filt.T)
        meandist = np.mean(distance)

        if r < 1.0:
            dat_matched, index = remove_bad_matchings(dat_filt, index, distance, r)
        else:
            dat_matched = dat_filt
```
A transformação calculada com `dat_matched` é aplicada a **todos** os pontos de `dat_filt`: os pares descartados numa iteração podem voltar a ser selecionados na seguinte.

### Resultados
Protocolo final (seed 0, 100 testes), **sem filtro de pontos** (`minDist = 0`) para isolar o efeito de r.

| r | Erro transl. [m] (var) | σ transl. [m] | Erro rot. [rad] (var) | σ rot. [rad] | Tempo ICP [ms] | Testes com residual > 0,1 m* |
|---|---|---|---|---|---|---|
| 1.0 (baseline) | 0.1852 (1.736e-04) | 0.013 | 0.0152 (3.442e-05) | 0.006 | 5.7 | 0 |
| **0.9** | **0.1577** (1.240e-05) | **0.0035** | **0.0063** (8.598e-06) | **0.0029** | 9.5 | **0** |
| 0.8 | 0.1604 (1.464e-03) | 0.038 | 0.0073 (2.322e-04) | 0.015 | 10.6 | 1 |
| 0.7 | 0.1603 (2.569e-03) | 0.051 | 0.0093 (1.629e-03) | 0.040 | 13.5 | 1 |
| 0.6 | 0.1681 (6.368e-03) | 0.080 | 0.0127 (2.490e-03) | 0.050 | 18.8 | 3 |
| 0.4 | 0.2299 (1.727e-02) | 0.131 | 0.0752 (7.732e-03) | 0.088 | 21.5 | ~39 |
| 0.2 | 0.3320 (2.600e-02) | 0.161 | 0.1314 (8.250e-03) | 0.091 | 10.5 | quase todos |

\* Indicador aproximado de **falha de convergência**: no baseline, o residual fica sempre entre 0,026 e 0,070 m. Um residual acima de 0,1 m indica que o scan convergiu para a posição errada.

<details>
<summary>Saídas finais</summary>

```
r = 0.2 → Mean (var) translation error : 3.320462e-01 (2.600467e-02)
          Mean (var) rotation error : 1.314141e-01 (8.249592e-03)
          Mean ICP time : 0.010536
r = 0.4 → Mean (var) translation error : 2.299419e-01 (1.726515e-02)
          Mean (var) rotation error : 7.520002e-02 (7.732320e-03)
          Mean ICP time : 0.021515
r = 0.6 → Mean (var) translation error : 1.680912e-01 (6.368086e-03)
          Mean (var) rotation error : 1.267130e-02 (2.489561e-03)
          Mean ICP time : 0.018772
r = 0.7 → Mean (var) translation error : 1.602751e-01 (2.569057e-03)
          Mean (var) rotation error : 9.267391e-03 (1.629493e-03)
          Mean ICP time : 0.013473
r = 0.8 → Mean (var) translation error : 1.603760e-01 (1.463766e-03)
          Mean (var) rotation error : 7.285101e-03 (2.321735e-04)
          Mean ICP time : 0.010646
r = 0.9 → Mean (var) translation error : 1.577493e-01 (1.239697e-05)
          Mean (var) rotation error : 6.325506e-03 (8.597771e-06)
          Mean ICP time : 0.009495
r = 1.0 → Mean (var) translation error : 1.852329e-01 (1.735503e-04)
          Mean (var) rotation error : 1.518132e-02 (3.442402e-05)
          Mean ICP time : 0.005685
```
</details>

### Análise
*(rascunho: revisar e completar)*
- **Por que cortar ajuda:** com r = 0,9, o erro médio de translação cai de 0,185 para **0,158 m** (−15%), e o de rotação cai para menos da metade (0,015 → **0,006 rad**). Os 10% de pares descartados são justamente os de maior distância: em grande parte, **pontos sem correspondência real** (partes do ambiente vistas só por um dos scans). No ICP original, eles puxam os centróides e a matriz $C$ para o lado errado. Sem eles, a pose fica mais perto da verdade.
- **O "viés" não vinha só da odometria:** no baseline, o erro de ~0,185 m foi atribuído à odometria e à pose verdadeira estimada à mão. Com o corte, o erro **médio** cai abaixo disso, então uma parte desse viés era causada pelo próprio ICP, por causa dos pontos sem correspondência. Com r = 0,9, o desvio padrão cai para **3,5 mm** (contra 13 mm no baseline): o erro passa a ser quase idêntico em todos os testes. Os ~0,158 m restantes são, provavelmente, o viés "verdadeiro" (odometria + pose de referência manual). A variação do baseline vinha da quantidade de pontos sem correspondência, que muda com o scan de referência sorteado.
- **Variância e falhas:** com r = 0,9, a variância **diminui** (−93% em translação, −75% em rotação) e não há nenhuma falha. A partir de r = 0,8, a variância **aumenta** à medida que r diminui. A causa são as falhas de convergência (residual > 0,1 m): 1 teste com r = 0,8, 1 com 0,7, 3 com 0,6, ~39 com 0,4 e quase todos com 0,2. Como os 100 testes são os mesmos (seed), dá para comparar teste a teste: o 13º falha com r = 0,8 e 0,6; o 73º falha com 0,7 e 0,6. As falhas não são "monotônicas" por teste, o que mostra que perto desses valores a convergência fica sensível à seleção dos pares nas primeiras iterações.
- **O que acontece com r pequeno:** nas primeiras iterações, os scans ainda estão desalinhados, e os pares "mais próximos" não são necessariamente os corretos. Com r pequeno, o ICP usa só um pequeno grupo de pares que **concordam entre si**, mesmo que errados, e converge para um mínimo local. Além disso, com poucos pares, eles podem ficar concentrados numa só região (uma parede), o que deixa a translação ao longo dela mal determinada.
- **Tempo:** todo corte aumenta o tempo, e o aumento cresce quando r diminui (5,7 → 9,5 → 10,6 → 13,5 → 18,8 → 21,5 ms para r = 1 → 0,4). O custo do `percentile` a cada iteração é pequeno, então o aumento vem principalmente de **mais iterações**: como o conjunto de pares mantidos muda de uma iteração para outra, o `meandist` demora mais a estabilizar. A exceção é r = 0,2 (10,5 ms), possivelmente porque o ICP para cedo num mínimo errado. (Para confirmar, seria preciso contar as iterações.)
- **Valor escolhido:** **r = 0,8**. Tem o menor erro médio em translação e rotação, ao custo de uma falha em 100 testes e de ~2× o tempo. Valores menores pioram tanto o erro quanto a robustez.

---

## Questão 3: `icpLocalization` com o melhor setting

### Entendendo o `icpLocalization.py`
- **Quais scans são alinhados:** `s1` e `s2` estão separados por 5 scans, definidos no `step`. A referência é o `s1`, e o `s2` é alinhado sobre ele.
- **Por que corrigir todos os scans futuros:** os próximos scans têm que partir dessa nova posição. A pose de odometria de todos os scans seguintes carrega o mesmo erro que o `s2` tinha, então a correção `R, t` é aplicada a todos eles. Assim, o próximo ICP já começa de uma posição corrigida (o `s2` corrigido vira o `s1` da próxima iteração), e a movimentação vai sendo incrementada desse jeito.
- **Número de ICPs:** o dataset U2IS completo tem 845 scans. Com `step = 5`, o ICP roda **168 vezes** (`range(1, 840, 5)`).
- **Acúmulo de erros:** cada scan é alinhado só com o anterior, sem mapa e sem fechamento de laço. Os erros se acumulam: um erro na trajetória se propaga para a frente, para todos os scans seguintes. Um erro de rotação é ainda pior, porque o deslocamento que ele causa cresce com a distância percorrida depois dele.

### Efeito esperado do `step` (antes dos testes)
- **`step` pequeno:** consome muito poder computacional (mais ICPs para percorrer o mesmo trajeto), e o erro dos ICPs se acumula (mais elos na cadeia, cada um com um pequeno erro).
- **`step` grande:** a sobreposição entre os scans é pequena, ou seja, menos pares dão match (mais pontos sem correspondência). O deslocamento a ser corrigido é muito grande, então há mais chance de cair em mínimos locais. Como cada scan depende do anterior, uma única falha estraga todo o resto do mapa.
- **Ligação com a Q2:** o r = 0,9 foi escolhido com o `icpTest`, onde a fração de pontos sem correspondência parecia ser ~10%. Com `step` grande, essa fração deve aumentar. *(A verificar: o r ideal muda com o `step`?)*

### Configuração usada
- Filtro de pontos: `minDist = 0,045` m (p75, escolhido na Q1)
- r: `r = 0,9` (escolhido na Q2)
- step: `step = 5` (168 ICPs), melhor custo-benefício (ver abaixo)

### Resultados visuais
#### Efeito dos filtros (`step = 5`, 168 ICPs)
Filtro de pontos com o valor escolhido na Q1, `minDist = 0,045` (p75). (Uma primeira rodada com 0,013 deu mapas visualmente iguais aos de 0,045.)

| Configuração | `minDist` | `r` | Qualidade visual | Residual final (último ICP) | Figura |
|---|---|---|---|---|---|
| ICP original | 0 | 1.0 | ruim: deriva angular acumulada (paredes duplicadas e giradas, mapa girado); pouco melhor que a odometria | 0.531 | `icp_localization_minDist_0.0_r_1.0_step_5.png` |
| só Q2 | 0 | 0.9 | **boa**: paredes finas, retas e ortogonais; corredores coerentes | 0.233 | `icp_localization_minDist_0.0_r_0.9_step_5.png` |
| só Q1 | 0.045 | 1.0 | ruim, parecida com o ICP original (deriva angular acumulada, paredes duplicadas) | 0.689 | `icp_localization_minDist_0.045_r_1.0_step_5.png` |
| Q1 + Q2 | 0.045 | 0.9 | **boa**, praticamente igual a "só Q2" | 0.009 | `icp_localization_minDist_0.045_r_0.9_step_5.png` |

| ICP original (`minDist` = 0, r = 1) | Só Q2 (`minDist` = 0, r = 0,9) |
|---|---|
| ![ICP original](Figures/icp_localization_minDist_0.0_r_1.0_step_5.png) | ![só Q2](Figures/icp_localization_minDist_0.0_r_0.9_step_5.png) |

| Só Q1 (`minDist` = 0,045, r = 1) | Q1 + Q2 (`minDist` = 0,045, r = 0,9) |
|---|---|
| ![só Q1](Figures/icp_localization_minDist_0.045_r_1.0_step_5.png) | ![Q1 + Q2](Figures/icp_localization_minDist_0.045_r_0.9_step_5.png) |

*Rascunho de observações:*
- **Deriva angular acumulada** = a mesma parede aparece várias vezes, cada cópia um pouco mais girada que a anterior. Acontece quando alguns ICPs erram a rotação: como cada scan é corrigido em relação ao anterior, o erro passa para todos os scans seguintes e vai se somando.
- O corte de matchings (r = 0,9) é o que faz a diferença: sem ele, o mapa sofre deriva angular acumulada; com ele, a planta fica reconhecível.
- O filtro de pontos (Q1) quase não muda a qualidade, coerente com a Q1 (efeito pequeno na precisão).
- Com o ICP original, alguns ICPs erram, e o erro de **rotação** se propaga para todo o resto do mapa (deriva angular acumulada: paredes duplicadas e giradas).
- Os residuais têm picos nos **mesmos trechos** em todas as configurações (por volta do 52º ao 61º ICP e do 155º ao 158º; o maior pico chega a 0,99 m com Q1 + Q2 e 0,88 m só com Q1): são trechos difíceis da trajetória, provavelmente curvas ou rotações no lugar, em que o robô gira muito em 5 scans. Com r = 0,9, os picos diminuem, mas continuam.
- Mesmo com r = 0,9, aparecem alguns scans desalinhados (pontos em ciano na diagonal, perto de x ≈ 1–3), provavelmente de um desses trechos difíceis.

#### Tempo de cálculo (`step = 5`, 168 ICPs)
Tempo medido com `perf_counter`: só a chamada `icp.icp` (acumulada) e o laço inteiro (ICP + correção dos scans futuros + `scatter`). 3 execuções por configuração (faixa = mín–máx).

| Configuração | `minDist` | `r` | Tempo por ICP (ms) | ICP total (s) | Laço total (s) |
|---|---|---|---|---|---|
| ICP original | 0 | 1.0 | 3,72–3,87 | 0,63–0,65 | 1,25–1,29 |
| só Q1 | 0.045 | 1.0 | 3,74–3,83 | 0,63–0,64 | 1,28 |
| só Q2 | 0 | 0.9 | 4,70–4,78 | 0,79–0,80 | 1,42–1,44 |
| **Q1 + Q2** | 0.045 | 0.9 | **4,26–4,38** | 0,72–0,74 | 1,35–1,38 |

*Rascunho de observações:*
- O ICP é só **metade** do laço: o resto (~0,65 s, igual em todas as configurações) é a correção dos scans futuros e o display. A correção transforma todos os scans seguintes a cada passo, então o custo cresce com o quadrado do número de ICPs; é um custo desta implementação (bastaria guardar a pose acumulada e aplicar só no próximo scan).
- O r = 0,9 deixa cada ICP ~25% mais lento (3,8 → 4,7 ms), menos que no icpTest (5,5 → 9,5 ms): no icpTest os scans estavam mais distantes um do outro, então havia mais pontos sem correspondência e mais iterações, e o corte é feito em toda iteração.
- O filtro de pontos (Q1) mantém um pequeno ganho de tempo junto com o r = 0,9 (~8%), sem mudar a qualidade, então mantenho `minDist = 0,045`. (Ganho menor que no icpTest; mencionar só brevemente.)

#### Efeito do `step`
Configuração: `minDist = 0,045`, `r = 0,9`.

| step | Nº de ICPs | Tempo por ICP (ms) | ICP total (s) | Laço total (s) | Qualidade visual | Figura |
|---|---|---|---|---|---|---|
| 1 | 843 | 4,51 | ≈ 3,80 | 12,26 | boa; paredes um pouco mais grossas, sem os picos de residual (máx. 0,11 m) | `icp_localization_minDist_0.045_r_0.9_step_1.png` |
| 5 | 168 | 4,26–4,38 | 0,72–0,74 | 1,35–1,38 | boa | `icp_localization_minDist_0.045_r_0.9_step_5.png` |
| 10 | 84 | 5,88 | ≈ 0,49 | 0,85 | piorou: paredes duplicadas e levemente giradas, parte de cima confusa; picos de residual até 0,87 m | `icp_localization_minDist_0.045_r_0.9_step_10.png` |

### Análise
- **Efeito do `step`:** quanto maior o `step`, mais distantes ficam os dois scans de cada ICP e menos ICPs são feitos. Com step pequeno, cada ICP é mais fácil (step 1 não tem nenhum pico de residual: máx. 0,11 m), mas são muito mais ICPs encadeados, e o custo cresce. O tempo por ICP quase não muda entre step 1 e 5 (4,5 e 4,3 ms), porque o critério de parada é o erro parar de evoluir, e não atingir um valor de erro; com step 10 ele sobe (5,9 ms), porque com scans mais distantes são precisas mais iterações.
- **Custo da correção dos scans futuros:** o ICP total cresce linearmente com o nº de ICPs (0,73 → 3,8 s do step 5 para o 1), mas o resto do laço cresce muito mais (0,65 → 8,5 s), porque a correção transforma todos os scans seguintes a cada passo. É custo desta implementação.
- **Limite de qualidade:** o mapa degrada **entre step 5 e step 10**: com step 10, aparecem paredes duplicadas e levemente giradas.
- **Efeito dos filtros:** o r = 0,9 é o que salva o mapa; o `minDist` não muda a qualidade e dá um pequeno ganho de tempo junto com o r = 0,9.
- **Compromisso proposto:** **step 5** com `minDist = 0,045` e `r = 0,9`, melhor custo-benefício: o mapa é visualmente tão bom quanto o do step 1, com um laço ~9× mais rápido (1,37 s contra 12,3 s). O step 1 só ganha em robustez (elimina os picos nos trechos difíceis), o que não aparece no mapa final; e a partir do step 10 a qualidade cai.

---

## Questão 4: Filtragem por distâncias similares entre vizinhos

### Ideia
- O ICP procura uma transformação rígida (rotação + translação).
- Uma transformação rígida não muda a distância entre dois pontos.
- Então, se dois pontos vizinhos de `dat` estão bem associados, a distância entre eles é igual à distância entre os pontos associados em `ref`.
- Se essas duas distâncias são muito diferentes, pelo menos um dos dois matchings está errado.

### Método
- Vizinhos = pontos **consecutivos** de `dat` (na ordem do laser).
- Para cada par de vizinhos $(i, i+1)$:
  - $d_{dat} = |p_i - p_{i+1}|$ (distância em `dat`)
  - $d_{ref} = |q_i - q_{i+1}|$ (distância entre os pontos associados em `ref`)
  - o par é bom se $|d_{dat} - d_{ref}| <$ limiar.
- Um ponto **fica** se pelo menos um dos seus dois pares (com o vizinho da esquerda ou da direita) é bom.
- O filtro é aplicado a cada iteração, logo depois da busca dos vizinhos mais próximos e **antes** do corte r da Q2.
- O `meandist` continua calculado sobre todos os pares (mesma decisão da Q2).

### Onde o filtro age no ICP
- O loop do ICP não muda. O filtro só muda **quais pares** entram no cálculo da transformação.
- Os pares que ficam são usados para calcular os centróides e a matriz $C$.
- Cada par "vota" na rotação dentro de $C$. Um par errado vota numa rotação errada.
- Sem os pares errados, $C$ fica mais correta, e a SVD dá uma rotação e uma translação melhores a cada iteração.
- Isso tem dois efeitos: a pose final fica mais perto da verdade, e o ICP cai menos em mínimos locais.
- A transformação é aplicada em todos os pontos, inclusive nos descartados naquela iteração.
- O icpTest só **mede** essa melhora (erro de pose), porque é o único caso em que conhecemos a pose verdadeira.

### Escolha da faixa do limiar
Script: `analysePairDistances.py`.
- Repete os sorteios dos 20 primeiros testes do icpTest (seed 0).
- Alinha cada scan com o ICP (r = 0,9, que não teve nenhuma falha na Q2).
- Com os scans alinhados, quase todos os matchings estão certos.
- Mede $|d_{dat} - d_{ref}|$ para todos os pares de vizinhos (9200 pares).

![Diferença das distâncias entre vizinhos depois do alinhamento](Figures/pair_distance_diff.png)

| p25 | p50 | p75 | p90 | p95 | p99 |
|---|---|---|---|---|---|
| 0,002 m | 0,009 m | 0,023 m | 0,050 m | 0,105 m | 0,31 m |

| Limiar | Pares aceitos (scans alinhados) |
|---|---|
| 0,01 m | 54% |
| 0,02 m | 71% |
| 0,05 m | 90% |
| 0,1 m | 95% |
| 0,2 m | 98% |

- Mesmo com os scans alinhados, a diferença não é zero.
- Motivo: `ref` é amostrado. O vizinho mais próximo não é exatamente o mesmo ponto físico. O erro é da ordem do espaçamento entre pontos (mediana ~2 cm, ver Q1).
- A maior parte dos pares fica entre 1 mm e 5 cm.
- A cauda acima de ~0,1 m (~5% dos pares) são provavelmente matchings errados (partes vistas só por um scan, bordas de objetos).
- O pico em $10^{-4}$ são diferenças praticamente nulas (agrupadas ali por causa do eixo log).
- Conclusão: 0,01 e 0,02 m são pequenos demais (descartam muitos pares bons). A faixa razoável é **0,05 a 0,1 m**.
- Limiares testados: os percentis do histograma, **p50 = 0,009**, **p75 = 0,023**, **p90 = 0,05** e **p95 = 0,105 m** (com os scans alinhados, aceitam ~50%, 75%, 90% e 95% dos pares).
- Limitação: o alinhamento usado é a estimativa do ICP, não a pose verdadeira (que não é conhecida para os scans de referência).

### Código
```python
def remove_inconsistent_matchings(dat, index, ref, threshold):
    """
    Remove points that have discrepant distances to their neighbors in 
    the data scan in comparison to the distances between the 
    corresponding points in the reference scan.
    - input
    dat : 2xN array of points
    index : array of indices of the matching points in ref
    ref : 2xM array of reference points
    threshold : maximum allowed difference in distance between neighboring points
    - output
    dat_filt : 2xK array of filtered points
    index_filt : array of indices of the matching points in ref for the filtered points
    keep : boolean mask of the kept points (to filter other arrays, e.g. distance)
    """
    # Compute the distances between neighboring points in the data scan
    dat_distances = np.linalg.norm(np.diff(dat, axis=1), axis=0)

    # Compute the distances between the corresponding points in the reference scan
    ref_distances = np.linalg.norm(np.diff(ref[:, index], axis=1), axis=0)

    # Compute the absolute difference in distances
    distance_diff = np.abs(dat_distances - ref_distances)

    # ok_pair[k] is True if the pair of neighbors (k, k+1) is consistent (size N-1)
    ok_pair = distance_diff < threshold

    # A point is kept if it is consistent with at least one of its neighbors:
    left = np.concatenate(([False], ok_pair))
    right = np.concatenate((ok_pair, [False]))
    keep = left | right  # boolean mask of size N

    # Create the filtered arrays
    dat_filt = dat[:, keep]
    index_filt = index[keep]

    return dat_filt, index_filt, keep

# Dentro do loop do icp(), logo depois do tree.query e do meandist:
        if threshold_pairwise > 0.0:
            dat_cons, index, keep = remove_inconsistent_matchings(dat_filt, index, ref, threshold_pairwise)
            distance = distance[keep]  # filter distance array to keep only the valid points
        else:
            dat_cons = dat_filt
        # ... depois vem o corte r da Q2, usando dat_cons
```

### Resultados

Protocolo final (seed 0, 100 testes), `minDist = 0`, `r = 1` (só o filtro da Q4). Falha = residual final > 0,1 m.

| Limiar | Percentil | Erro transl. (var) | σ transl. | Erro rot. (var) | Tempo ICP | Falhas |
|---|---|---|---|---|---|---|
| sem filtro (baseline) | | 0,1852 (1,736e-04) | 0,013 | 0,0152 (3,442e-05) | 5,5 ms | 0 |
| 0,009 | p50 | 0,2084 (2,034e-02) | 0,143 | 0,0187 (2,761e-03) | 24,2 ms | 7 |
| 0,023 | p75 | **0,1671** (2,324e-03) | 0,048 | **0,0093** (2,369e-03) | 9,9 ms | 2 |
| 0,05 | p90 | 0,1825 (1,888e-04) | 0,014 | 0,0157 (3,943e-05) | 7,2 ms | 0 |
| 0,105 | p95 | 0,1820 (1,548e-04) | 0,012 | 0,0151 (3,867e-05) | 6,9 ms | 0 |

Combinado com os melhores da Q1 e Q2 (`minDist = 0,045`, `r = 0,9`):

| Limiar | Percentil | Erro transl. (var) | σ transl. | Erro rot. (var) | Tempo ICP | Falhas |
|---|---|---|---|---|---|---|
| sem filtro Q4 | | 0,1594 (2,680e-05) | 0,0052 | 0,0080 (1,471e-05) | 6,7–6,9 ms | 0 |
| 0,009 | p50 | 0,2291 (4,374e-02) | 0,209 | 0,0923 (7,114e-02) | 16,9 ms | 22 |
| 0,023 | p75 | 0,1978 (3,023e-02) | 0,174 | 0,0324 (1,161e-02) | 15,9 ms | 7 |
| 0,05 | p90 | 0,1576 (1,036e-05) | 0,0032 | **0,0053** (7,801e-06) | 15,5 ms | 0 |
| **0,105** | p95 | **0,1565** (**9,500e-06**) | **0,0031** | 0,0067 (7,374e-06) | 8,5 ms | 0 |

### Análise
- **0,05 e 0,105 (p90, p95):** quase não mudam nada. O erro cai ~3 mm, bem menos que um desvio padrão. O tempo sobe ~25–30%. O filtro é seguro, mas quase inútil sozinho.
- **0,023 (p75):** é o único que melhora a média (0,167 m, perto do r = 0,9 da Q2, 0,158 m) e reduz bem a rotação. Mas aparecem 2 falhas, e a variância sobe ~13×. Mesmo padrão da Q2 com r pequeno.
- **0,009 (p50):** joga fora metade dos pares bons (como o histograma previa). Sobram poucos pares, 7 falhas, e o ICP fica 4× mais lento.
- **Tempo:** sempre sobe. O filtro em si é barato (vetorizado), mas o ICP precisa de mais iterações.
- **Por que o filtro só age com limiar pequeno:**
  - Pense num ponto de uma parede que só `dat` vê (a parte da parede fora do campo de visão de `ref`).
  - Esse ponto e o seu vizinho são associados ao **mesmo** ponto de `ref` (a ponta da parede).
  - Então $d_{ref} \approx 0$ e $d_{dat} \approx$ espaçamento (~2 cm): a diferença é ~2 cm.
  - Só um limiar ≤ ~0,02 m pega esses pares. Com 0,05 ou 0,105, eles passam.
- **Comparação com a Q2:** o filtro da Q4 detecta pares **incoerentes entre si**. Mas os pontos sem correspondência muitas vezes são **coerentes**: caem juntos no mesmo lugar errado. O corte r da Q2 pega esses pontos pela distância grande. Por isso a Q2 funcionou melhor.
- **Combinado com `minDist = 0,045` e `r = 0,9`:**
  - Com limiar pequeno (0,009 e 0,023), fica **muito pior**: 22 e 7 falhas. Os dois filtros juntos (corte r + Q4) tiram pares demais, e o ICP cai em mínimos locais.
  - Com 0,05 e 0,105, melhora um pouco: o erro médio cai ~2–3 mm (0,159 → 0,157 m) e a variância cai ~60% (σ de 5,2 para 3,1 mm). Nenhuma falha.
  - O melhor é **0,105 (p95)**: menor erro médio e menor variância de todos os testes do TP. Custo: o ICP fica ~25% mais lento (6,8 → 8,5 ms).
  - O 0,05 deu 15,5 ms (bem mais lento que o 0,105). Foi uma única execução; não sei se é ruído ou mais iterações.
- **Conclusão da Q4:** sozinho, o filtro quase não ajuda (ou falha, com limiar pequeno). Junto com o corte r, um limiar largo (p95 = 0,105 m) dá um pequeno ganho de precisão e estabilidade, com custo de tempo. O ganho é bem menor que o da Q2.

---

## Extensão: matching um-para-um

### Motivação
- Na Q4, vimos que os pontos sem correspondência caem **juntos** no mesmo ponto de `ref` (por exemplo, a ponta de uma parede vista só por um scan).
- Esses pares são coerentes entre si, então passam pelo filtro de vizinhos da Q4.
- Ideia: um ponto de `ref` só pode ser par de **um** ponto de `dat`.

### Verificação da hipótese: quantos duplicados existem e onde?
Script: `analyseDuplicates.py`.
- Mesmo protocolo do `analysePairDistances.py`: 20 primeiros testes do icpTest (seed 0), alinhados com ICP r = 0,9.
- Depois do alinhamento, cada ponto de `dat` é associado ao vizinho mais próximo em `ref`.
- "Duplicado" = ponto cujo par em `ref` também é usado por um ponto mais próximo (é o ponto que o filtro um-para-um removeria).

![Distância de matching: duplicados × únicos](Figures/duplicate_matchings.png)

| Medida (9220 pontos) | Valor |
|---|---|
| Pontos duplicados | 36% |
| Distância de matching mediana | duplicados 4,2 cm, únicos 1,0 cm |
| Matchings longos (> 0,1 m, sem correspondência) | 12% dos pontos |
| **Desses, quantos são duplicados** | **93%** |
| Matchings curtos (≤ 0,1 m) que são duplicados | 28% |

- **A hipótese está confirmada:** 93% dos pontos sem correspondência são duplicados. No histograma, quase toda a cauda acima de 0,1 m é vermelha.
- Olhando um caso, os duplicados longos ficam nas **pontas das paredes** (partes vistas só por um dos scans).
- **Mas o filtro também corta pares bons:** 28% dos matchings curtos são duplicados. Eles ficam nas regiões **densas perto do robô**, onde dois pontos corretos de `dat` caem no mesmo ponto de `ref`.
- No total, a extensão descarta 36% dos pontos, e muitos estão certos.
- Funciona mesmo assim porque os pares bons descartados estão em regiões que têm pontos de sobra (paredes densas e próximas): a transformação continua bem determinada. E quase todos os ruins (93%) são descartados.
- Isso também explica por que, junto com a extensão, o r precisa ser alto (0,95): ela já corta bastante.

### Método
- Quando vários pontos de `dat` apontam para o mesmo ponto de `ref`, fica só o **mais próximo**; os outros são descartados.
- Implementação: percorrer os pares do mais próximo para o mais distante; um ponto de `ref` já usado não pode ser usado de novo.
- Aplicado a cada iteração, logo depois da busca dos vizinhos, **antes** da Q4 e do corte r.
- Sem parâmetro para ajustar (só liga/desliga: `unique_matchings=True`).

### Código
```python
def remove_duplicate_matchings(dat, index, dist):
    """
    Remove points that are matched to the same reference point
    - input
    dat : 2xN array of points
    index : array of indices of the matching points in ref
    dist : array of distances between the points and their matches
    - output
    dat_filt : 2xK array of filtered points
    index_filt : array of indices of the matching points in ref for the filtered points
    """

    # Create a boolean mask to keep track of which reference points have been matched
    seen = np.zeros(np.max(index) + 1, dtype=bool)
    keep = np.zeros(len(index), dtype=bool)

    for i in np.argsort(dist):
        idx = index[i]
        if not seen[idx]:
            keep[i] = True
            seen[idx] = True

    # Create the filtered arrays
    dat_filt = dat[:, keep]
    index_filt = index[keep]

    return dat_filt, index_filt, keep

# Dentro do loop do icp(), logo depois do tree.query e do meandist:
        if unique_matchings:
            dat_unique, index, keep = remove_duplicate_matchings(dat_filt, index, distance)
            distance = distance[keep]  # filter distance array to keep only the valid points
        else:
            dat_unique = dat_filt
        # ... depois vêm a Q4 (com dat_unique) e o corte r
```

### Resultados
Protocolo final (seed 0, 100 testes). U = matching um-para-um ligado.

| Configuração (minDist / r / Q4) | U | Erro transl. (var) | σ transl. | Erro rot. (var) | Falhas | Tempo ICP |
|---|---|---|---|---|---|---|
| 0 / 1,0 / 0 (baseline) | | 0,1852 (1,736e-04) | 0,0132 | 0,0152 (3,442e-05) | 0 | 4,8 ms |
| 0 / 1,0 / 0 | ✔ | **0,1582** (1,236e-05) | 0,0035 | **0,0041** (7,552e-06) | 0 | 13,7 ms |
| 0,045 / 1,0 / 0 | ✔ | 0,1626 (3,140e-05) | 0,0056 | **0,0035** (3,989e-06) | 0 | 7,3 ms |
| 0 / 0,9 / 0 (Q2) | | 0,1577 (1,240e-05) | 0,0035 | 0,0063 (8,598e-06) | 0 | 9,2 ms |
| 0,045 / 0,9 / 0,105 (melhor sem extensão) | | 0,1565 (9,500e-06) | 0,0031 | 0,0067 (7,374e-06) | 0 | ~8 ms |
| 0 / 0,95 / 0 | ✔ | **0,1561** (6,176e-06) | **0,0025** | 0,0051 (8,844e-06) | 0 | 15,0 ms |
| 0 / 0,97 / 0 | ✔ | 0,1569 (8,054e-06) | 0,0028 | 0,0053 (9,076e-06) | 0 | 16,8 ms |
| 0,045 / 0,95 / 0 | ✔ | 0,1584 (1,033e-05) | 0,0032 | 0,0061 (8,704e-06) | 0 | 11,2 ms |
| 0 / 0,9 / 0 | ✔ | 0,1580 (8,186e-04) | 0,0286 | 0,0070 (4,337e-04) | 1 | 21,0 ms |
| 0,045 / 0,9 / 0 | ✔ | 0,1593 (6,682e-04) | 0,0258 | 0,0075 (4,055e-04) | 1 | 15,6 ms |
| 0,045 / 0,9 / 0,105 | ✔ | 0,1675 (4,293e-03) | 0,0655 | 0,0129 (1,803e-03) | 3 | 17,4 ms |
| 0 / 1,0 / 0,105 | ✔ | 0,1566 (9,776e-06) | 0,0031 | 0,0062 (9,475e-06) | 0 | 12,5 ms |

### Análise
- **Sozinha, a extensão faz o papel do r = 0,9:** mesmo erro (0,158 m) e mesma variância, sem nenhum parâmetro para ajustar.
- Ela não precisa saber quantos pontos não têm correspondência: descarta exatamente os duplicados, que mudam de um par de scans para outro.
- **Melhor rotação do TP:** 0,0035–0,0041 rad, contra 0,0063 com r = 0,9. Os pontos que caíam na ponta da parede puxavam a rotação.
- **Junto com o r:** funciona, mas só com r **alto** (0,95–0,97). A extensão já tira boa parte dos pares ruins, então o r só precisa tirar o que sobra. Com r = 0,95: 0,1561 m e σ = 2,5 mm, o melhor resultado em translação do TP, sem falhas.
- Com r = 0,9, os dois cortes juntos tiram pares demais, e as falhas voltam (1 a 3), como na Q2 com r pequeno.
- Junto com a Q4 (0,105) e r = 1: resultado parecido com o da extensão sozinha. A Q4 não acrescenta muito.
- **Tempo:** sobe (4,8 → 13,7 ms), porque a função usa um laço em Python sobre os pontos em cada iteração. Com `minDist = 0,045`, há metade dos pontos e o tempo cai para 7,3 ms. Dá para vetorizar com `np.unique`.
- **Escolha:**
  - melhor rotação e sem parâmetro: extensão sozinha (com ou sem `minDist`);
  - melhor translação: extensão + r = 0,95.
  - As diferenças em translação entre as melhores configurações (1–3 mm) são menores do que este teste consegue separar (um único scan, viés de ~0,156 m da pose de referência manual).

### Teste no `icpLocalization` (Q4 e extensão, `step = 5`)
Mesma configuração da Q3 (`step = 5`, 168 ICPs). **Pico de residual** = o maior "mean point corresp. error" impresso entre os 168 ICPs da execução, ou seja, o ICP que terminou pior alinhado (sem contar o último, que varia muito e não representa o mapa). Mostra o quanto o método sofre nos trechos difíceis. Tempo de uma execução cada (o tempo varia bastante entre sessões).

| minDist | r | Q4 | U | Mapa | Pico de residual | Residual final | Tempo por ICP | Figura |
|---|---|---|---|---|---|---|---|---|
| 0 | 1,0 | 0,105 | | ❌ deriva angular acumulada (igual ao ICP original) | 0,56 | 0,007 | 7,4 ms | `..._0.0_r_1.0_step_5_threshold_0.105_False.png` |
| 0,045 | 1,0 | 0,105 | | ❌ deriva angular acumulada | 0,87 | 0,664 | 5,6 ms | `..._0.045_r_1.0_step_5_threshold_0.105_False.png` |
| 0 | 0,9 | 0,105 | | ✅ boa (igual a "só Q2") | — | 0,234 | 7,1 ms | `..._0.0_r_0.9_step_5_threshold_0.105_False.png` |
| 0,045 | 0,9 | 0,105 | | ✅ boa | 0,95 | 0,009 | 7,3–8,2 ms | `..._0.045_r_0.9_step_5_threshold_0.105_False.png` |
| **0** | **1,0** | 0 | ✔ | ✅ **boa** | **0,38** | 1,277 | 9,7 ms | `..._0.0_r_1.0_step_5_threshold_0.0_True.png` |
| 0,045 | 1,0 | 0 | ✔ | ✅ boa, algumas paredes tortas na sala de cima à esquerda | 0,86 | 1,170 | 7,1 ms | `..._0.045_r_1.0_step_5_threshold_0.0_True.png` |
| 0,045 | 0,95 | 0 | ✔ | ✅ boa, paredes finas | 0,83 | 0,330 | 9,0 ms | `..._0.045_r_0.95_step_5_threshold_0.0_True.png` |
| 0,045 | 0,9 | 0,105 | ✔ | ✅ boa | 0,83 | 1,038 | 10,6 ms | `..._0.045_r_0.9_step_5_threshold_0.105_True.png` |
| 0,045 | 0,95 | 0,105 | ✔ | ✅ boa | 0,83 | 1,000 | 9,7 ms | `..._0.045_r_0.95_step_5_threshold_0.105_True.png` |

Referências da Q3: ICP original ❌ (pico 0,58); só Q2 (0 / 0,9) ✅ (pico 0,42); Q1 + Q2 (0,045 / 0,9) ✅ (pico 0,99).

| Só Q4 (0 / 1,0 / 0,105) | Só extensão (0 / 1,0 / U) |
|---|---|
| ![só Q4](Figures/icp_localization_minDist_0.0_r_1.0_step_5_threshold_0.105_False.png) | ![só extensão](Figures/icp_localization_minDist_0.0_r_1.0_step_5_threshold_0.0_True.png) |

| Extensão + Q1 + r = 0,95 (0,045 / 0,95 / U) | Tudo junto (0,045 / 0,9 / 0,105 / U) |
|---|---|
| ![extensão + Q1 + r](Figures/icp_localization_minDist_0.045_r_0.95_step_5_threshold_0.0_True.png) | ![tudo junto](Figures/icp_localization_minDist_0.045_r_0.9_step_5_threshold_0.105_True.png) |

*Rascunho de observações:*
- **A Q4 sozinha não salva o mapa:** com r = 1, o mapa sofre deriva angular acumulada, com ou sem `minDist`. Confirma o icpTest: o filtro de vizinhos deixa passar os pontos sem correspondência.
- **A extensão sozinha salva o mapa**, sem nenhum parâmetro: mesmo nível do r = 0,9 da Q3.
- Com a extensão sozinha, o **pico de residual é o menor de todas as execuções** (0,38 m, contra 0,42 com só Q2 e 0,83–0,99 com `minDist`). Os trechos difíceis passam melhor.
- Com `minDist = 0,045`, os picos sobem para ~0,83–0,86 em todas as configurações. Hipótese: com menos pontos, os trechos difíceis (curvas) ficam mais frágeis.
- Extensão + `minDist` sem o r: mapa bom, mas com algumas paredes tortas na sala de cima. Com r = 0,95, elas ficam mais finas.
- Tudo junto (Q1 + Q2 + Q4 + extensão) também dá um mapa bom, mas não visivelmente melhor, e é o mais lento (~10 ms por ICP).
- **Conclusão:** no `icpLocalization`, a extensão sozinha é a configuração mais simples que funciona (sem parâmetro) e a mais robusta nos trechos difíceis. O preço é o tempo (~9,7 ms por ICP, por causa do laço em Python).

---

## Conclusão

### Resumo por questão
- **Q1 (filtro de pontos próximos):** com `minDist = 0,045` m (p75 do espaçamento), o ICP fica ~14% mais rápido no icpTest, sem mudar a precisão de forma significativa. Mais que isso remove pontos demais.
- **Q2 (manter uma fração r dos melhores pares):** é o filtro que mais melhora o resultado. Com r = 0,9, o erro de translação cai de 0,185 para 0,158 m e o desvio padrão de 13 para 3,5 mm, sem falhas. Com r pequeno (≤ 0,8), o ICP cai em mínimos locais.
- **Q3 (localização):** o r = 0,9 é o que evita a deriva angular acumulada no mapa. O `step = 5` é o melhor custo-benefício: o mapa é tão bom quanto com `step = 1`, com um laço ~9× mais rápido, e degrada a partir de `step = 10`.
- **Q4 (coerência entre vizinhos):** sozinho quase não ajuda, e com limiar pequeno causa falhas. Junto com Q1 e Q2, um limiar largo (0,105 m, p95) dá um pequeno ganho de precisão e estabilidade.
- **Extensão (matching um-para-um):** resolve a fraqueza encontrada na Q4. Sozinha, faz o papel do r = 0,9 sem nenhum parâmetro, dá a melhor rotação do TP e o mapa mais robusto nos trechos difíceis do `icpLocalization`.

### O que aprendemos
- O principal problema do ICP neste dataset são os **pontos sem correspondência** (partes vistas só por um dos scans). Eles puxam o cálculo da transformação para o lado errado.
- Todos os filtros que funcionaram atacam esse problema: o corte r (pela distância grande) e o um-para-um (pelos pontos que caem juntos no mesmo ponto de `ref`).
- Filtrar demais também é ruim: com poucos pares, o ICP cai em mínimos locais. Os filtros juntos precisam ser mais leves do que cada um sozinho (por exemplo, r = 0,95 com o um-para-um).
- O filtro de pontos próximos (Q1) serve mais para o tempo do que para a precisão.
- Na localização, o erro de **rotação** é o mais grave: ele passa para todos os scans seguintes e se acumula.

### Melhor resultado
O melhor resultado foi o matching um-para-um, que remove diretamente os pontos sem correspondência (a principal fonte de erro identificada), sem parâmetro a ajustar, com a menor deriva de rotação e a maior robustez na localização; em translação, ele empata com o melhor corte r, dentro da precisão do teste.

### Configuração recomendada
- **icpTest (precisão):** um-para-um + r = 0,95 (0,156 m, σ = 2,5 mm), ou `minDist = 0,045` + r = 0,9 + Q4 0,105 (0,157 m, σ = 3,1 mm). As diferenças entre as melhores configurações (1–3 mm) são menores do que este teste consegue separar.
- **icpLocalization:** um-para-um sozinho com `step = 5`: sem parâmetro e o menor pico de residual (0,38 m).

### Limitações
- O icpTest usa um único scan (o 55) e uma pose de referência estimada à mão: o viés de ~0,156 m que sobra vem dessa estimativa, não do ICP.
- No `icpLocalization` não há pose verdadeira: a qualidade foi avaliada visualmente e pelos residuais.
- O tempo varia bastante entre sessões (até ±50%); só as comparações feitas em sequência são confiáveis.
- A árvore KD de `ref` é reconstruída a cada iteração (código original), embora `ref` não mude. Movê-la para fora do laço deixaria todas as versões mais rápidas.

## Anexo: código final de `icp.py`
```python
"""
 Simple 2D ICP implementation
 author: David Filliat
"""

import numpy as np
from scipy.spatial import KDTree
import math


# A few helper function

def angle_wrap(a):
    """
    Keep angle between -pi and pi
    """
    return np.fmod(a + np.pi, 2*np.pi ) - np.pi


def mean_angle(angleList):
    """
    Compute the mean of a list of angles
    """

    mcos = np.mean(np.cos(angleList))
    msin = np.mean(np.sin(angleList))

    return math.atan2(msin, mcos)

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

def remove_bad_matchings(dat, index, dist, r):
    """
    Remove points that are too far from their matching point
    - input
    dat : 2xN array of points
    index : array of indices of the matching points in ref
    dist : array of distances to the matching points
    r : proportion of points to keep (0.0 to 1.0)
    - output
    dat_filt : 2xK array of filtered points
    index_filt : array of indices of the matching points in ref for the filtered points
    """
    # Compute the distance threshold to keep the closest r proportion of points
    limit = np.percentile(dist, r*100)
    keep_indices = np.where(dist <= limit)[0]

    # Create the filtered arrays
    dat_filt = dat[:, keep_indices]
    index_filt = index[keep_indices]

    return dat_filt, index_filt

def remove_inconsistent_matchings(dat, index, ref, threshold):
    """
    Remove points that have discrepant distances to their neighbors in 
    the data scan in comparison to the distances between the 
    corresponding points in the reference scan.
    - input
    dat : 2xN array of points
    index : array of indices of the matching points in ref
    ref : 2xM array of reference points
    threshold : maximum allowed difference in distance between neighboring points
    - output
    dat_filt : 2xK array of filtered points
    index_filt : array of indices of the matching points in ref for the filtered points
    keep : boolean mask of the kept points (to filter other arrays, e.g. distance)
    """
    # Compute the distances between neighboring points in the data scan
    dat_distances = np.linalg.norm(np.diff(dat, axis=1), axis=0)

    # Compute the distances between the corresponding points in the reference scan
    ref_distances = np.linalg.norm(np.diff(ref[:, index], axis=1), axis=0)

    # Compute the absolute difference in distances
    distance_diff = np.abs(dat_distances - ref_distances)

    # ok_pair[k] is True if the pair of neighbors (k, k+1) is consistent (size N-1)
    ok_pair = distance_diff < threshold

    # A point is kept if it is consistent with at least one of its neighbors:
    left = np.concatenate(([False], ok_pair))
    right = np.concatenate((ok_pair, [False]))
    keep = left | right  # boolean mask of size N

    # Create the filtered arrays
    dat_filt = dat[:, keep]
    index_filt = index[keep]

    return dat_filt, index_filt, keep

def remove_duplicate_matchings(dat, index, dist):
    """
    Remove points that are matched to the same reference point
    - input
    dat : 2xN array of points
    index : array of indices of the matching points in ref
    dist : array of distances between the points and their matches
    - output
    dat_filt : 2xK array of filtered points
    index_filt : array of indices of the matching points in ref for the filtered points
    """

    # Create a boolean mask to keep track of which reference points have been matched
    seen = np.zeros(np.max(index) + 1, dtype=bool)
    keep = np.zeros(len(index), dtype=bool)

    for i in np.argsort(dist):
        idx = index[i]
        if not seen[idx]:
            keep[i] = True
            seen[idx] = True

    # Create the filtered arrays
    dat_filt = dat[:, keep]
    index_filt = index[keep]

    return dat_filt, index_filt, keep

def icp(model, data, maxIter, thres, minDist=0.0, r=1.0, threshold_pairwise=0.0, unique_matchings=False):
    """
    ICP (iterative closest point) algorithm
    Simple ICP implementation for teaching purpose
    - input
    model : scan taken as the reference position
    data : scan to align on the model
    maxIter : maximum number of ICP iterations
    thres : threshold to stop ICP when correction is smaller
    minDist : minimum distance between points to filter, 0.0 means no filtering
    threshold_pairwise : threshold for pairwise distance comparison
    unique_matchings : if True, remove duplicate matchings
    r : proportion of points to keep (0.0 to 1.0)
    - output
    R : rotation matrix
    t : translation vector
    meandist : mean point distance after convergence
    """

    print('Running ICP, ', end='')

    # Various inits
    olddist = float("inf")  # residual error
    maxRange = 10  # limit on the distance of points used for ICP

    # Create array of x and y coordinates of valid readings for reference scan
    valid = model["ranges"] < maxRange
    ref = np.array([model["x"], model["y"]])
    ref = ref[:, valid]

    # Create array of x and y coordinates of valid readings for processed scan
    valid = data["ranges"] < maxRange
    dat = np.array([data["x"], data["y"]])
    dat = dat[:, valid]

    # ----------------------- TODO ------------------------
    # Filter data points too close to each other
    # Put the result in dat_filt
    if minDist > 0.0:
        # print(dat.shape[1], "points before filtering, ", end='')
        dat_filt = remove_close_points(dat, minDist)
        # print(dat_filt.shape[1], "points after filtering")
    else:
        dat_filt = dat

    # Initialize transformation to identity
    R = np.eye(2)
    t = np.zeros((2, 1))

    # Main ICP loop
    for iter in range(maxIter):

        # ----- Find nearest Neighbors for each point, using kd-trees for speed
        tree = KDTree(ref.T)
        distance, index = tree.query(dat_filt.T)
        meandist = np.mean(distance)

        # ----- Remove duplicate matchings
        if unique_matchings:
            dat_unique, index, keep = remove_duplicate_matchings(dat_filt, index, distance)
            distance = distance[keep]  # filter distance array to keep only the valid points
        else:
            dat_unique = dat_filt

        # ----- Remove inconsistent matchings based on pairwise distances
        if threshold_pairwise > 0.0:
            dat_cons, index, keep = remove_inconsistent_matchings(dat_unique, index, ref, threshold_pairwise)
            distance = distance[keep]  # filter distance array to keep only the valid points
        else:
            dat_cons = dat_unique

        # ----------------------- TODO ------------------------
        # filter points matchings, keeping only the closest ones
        # you have to modify :
        # - 'dat_matched' with the points
        # - 'index' with the corresponding point index in ref
        if r < 1.0:
            dat_matched, index = remove_bad_matchings(dat_cons, index, distance, r)
        else:
            dat_matched = dat_cons

        # ----- Compute transform

        # Compute point mean
        mdat = np.mean(dat_matched, 1)
        mref = np.mean(ref[:, index], 1)

        # Use SVD for transform computation
        C = np.transpose(dat_matched.T-mdat) @ (ref[:, index].T - mref)
        u, s, vh = np.linalg.svd(C)
        Ri = vh.T @ u.T
        Ti = mref - Ri @ mdat

        # Apply transformation to points
        dat_filt = Ri @ dat_filt
        dat_filt = np.transpose(dat_filt.T + Ti)

        # Update global transformation
        R = Ri @ R
        t = Ri @ t + Ti.reshape(2, 1)

        # Stop when no more progress
        if abs(olddist-meandist) < thres:
            break

        # store mean residual error to check progress
        olddist = meandist

    print("finished with mean point corresp. error {:f}".format(meandist))

    return R, t, meandist
```

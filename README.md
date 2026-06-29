# Comparação de SLAM e AMCL

**Autora:** Mariana Farias da Silva

Este pacote foi desenvolvido como parte da atividade da disciplina na UFBA, PPGEE0037 - TOPICOS ESPECIAIS EM ENGENHARIA ELETRICA IV - T01 (2026.1) (Robótica), utilizando o robô Clearpath Husky e o ambiente simulado do laboratório LaR no Gazebo.

Este pacote contém os arquivos necessários para gerar mapas usando Gmapping e Hector SLAM, além de rodar e avaliar a localização com o AMCL no simulador do LaR Gazebo.

> **Aviso Importante:** É obrigatório ter o ambiente simulado `lar_gazebo` clonado e configurado no seu computador para que este projeto funcione. A execução do pacote depende do contêiner Docker e do modelo do robô fornecidos por ele (https://github.com/lar-deeufba/lar_gazebo).

## Configuração Inicial e Compilação
Se você precisar compilar o código novamente (por exemplo, após modificar os pacotes):
Abra um terminal, vá até a pasta do simulador e inicie um shell no Docker:
```bash
cd caminho/para/o/lar_gazebo
./scripts/shell.sh
```
Dentro do container, você pode executar a compilação a qualquer momento:
```bash
catkin build
```

---

## 1. Geração dos Mapas (O Mapeamento Completo)
Para rodar o processo de mapeamento de forma organizada, você utilizará **4 abas de terminal independentes**. Em cada nova aba que você precisar executar comandos do ROS, lembre-se de sempre inicializar o ambiente entrando no shell do Docker através do script `./scripts/shell.sh`.

### Terminal 1: Abrir o mundo e o robô
Neste primeiro terminal, inicie o simulador Gazebo com o laboratório e o robô Husky:
```bash
cd caminho/para/o/lar_gazebo
./scripts/run_husky.sh
```
*(Deixe este terminal aberto rodando a simulação. Se o Gazebo iniciar pausado, dê Play).*

### Terminal 2: Controlar o robô (Teleoperação)
Abra uma **nova aba de terminal**, entre no ambiente do Docker e inicie o controle do robô pelo teclado:
```bash
cd caminho/para/o/lar_gazebo
./scripts/shell.sh

# Controle o robô enviando comandos de velocidade:
rosrun teleop_twist_keyboard teleop_twist_keyboard.py cmd_vel:=/husky_velocity_controller/cmd_vel
```

### Terminal 3: Gerar o Mapa (SLAM)
Abra a **terceira aba de terminal**, entre no ambiente do Docker e inicie o algoritmo de mapeamento.

Para usar o **Gmapping**:
```bash
cd caminho/para/o/lar_gazebo
./scripts/shell.sh

roslaunch comparacao_slam_husky gmapping.launch
```

Para usar o **Hector SLAM**:
*(Para não gerar conflitos, encerre o processo do Gmapping com Ctrl+C. É altamente recomendado também reiniciar a simulação no Terminal 1 fechando e abrindo o Gazebo novamente para limpar o ambiente).*
```bash
cd caminho/para/o/lar_gazebo
./scripts/shell.sh

roslaunch comparacao_slam_husky hector.launch
```

### Terminal 4: Salvar o Mapa
Com o mapeamento rodando, navegue com o robô (pelo Terminal 2) até explorar todo o ambiente. Assim que o mapa estiver bom, abra uma **quarta aba de terminal**, entre no container e salve o mapa:
```bash
cd caminho/para/o/lar_gazebo
./scripts/shell.sh

# Para salvar o mapa gerado pelo Gmapping:
rosrun map_server map_saver -f /ws/src/comparacao_slam_husky/maps/map_gmapping

# Ou para salvar o mapa gerado pelo Hector:
# rosrun map_server map_saver -f /ws/src/comparacao_slam_husky/maps/map_hector
```
---

## 2. Avaliação do AMCL
Para testar a localização, certifique-se de que nenhum algoritmo de mapeamento esteja rodando.

> **IMPORTANTE:** Antes de cada avaliação do AMCL, você **deve reiniciar a simulação no Gazebo (Terminal 1)**. Feche o simulador (`Ctrl+C`) e abra-o novamente com `./scripts/run_husky.sh`. Isso garante que o robô retorne para a origem `(0,0)`, que é a posição inicial padrão em que o AMCL espera encontrar o robô. Se você não fizer isso, o AMCL será iniciado assumindo a posição errada e o erro gerado será gigantesco.

**Com mapa do Gmapping:**
```bash
roslaunch comparacao_slam_husky amcl_evaluation.launch \
map_file:=/ws/src/comparacao_slam_husky/maps/map_gmapping.yaml
```

**Com mapa do Hector:**
```bash
roslaunch comparacao_slam_husky amcl_evaluation.launch \
map_file:=/ws/src/comparacao_slam_husky/maps/map_hector.yaml \
map_name:=hector
```

Ande com o robô pelo ambiente usando a teleoperação. Ao terminar a rota, encerre a avaliação pressionando `Ctrl+C` no terminal de avaliação. 
Isso irá gerar e salvar um gráfico da trajetória (`.png`) e um arquivo `.csv` que agora inclui tanto os dados brutos lidos a cada instante quanto os resumos estatísticos (RMSE e Erro Final de posição e orientação) salvos na primeira linha.

---

## Resultados e Discussão

### Mapas Gerados

| Gmapping | Hector SLAM |
|:---:|:---:|
| ![Mapa Gmapping](map_gmapping.png) | ![Mapa Hector](map_hector.png) |

### Avaliação Qualitativa dos Mapas
- **Completude e distorções:** Os dois métodos mapearam a sala principal com a geometria correta. O Gmapping combina a odometria das rodas com o laser, enquanto o Hector SLAM depende apenas do emparelhamento de varreduras a laser (scan-matching). O mapa do Gmapping ficou com paredes retas e contínuas e obstáculos internos bem definidos. O mapa do Hector também é utilizável, mas apresenta pontos espalhados dentro da área livre (obstáculos falsos) e paredes mais irregulares em alguns trechos.
- **Regiões desconhecidas:** Nos dois mapas há um leque de raios que atravessa uma abertura à esquerda da sala em direção a uma área que não foi mapeada, que fica como região desconhecida.
- **Melhor mapa gerado:** Do ponto de vista visual e estrutural, o Gmapping gerou o mapa mais limpo, com menos obstáculos falsos.

### Avaliação Quantitativa do AMCL

Os gráficos abaixo mostram a trajetória estimada pelo AMCL comparada com o Ground Truth (posição real do Gazebo):

| Gmapping | Hector SLAM |
|:---:|:---:|
| ![Trajetória Gmapping](amcl_traj_gmapping.png) | ![Trajetória Hector](amcl_traj_hector.png) |

| Métrica | Gmapping | Hector SLAM |
| :--- | :--- | :--- |
| RMSE de posição | `0.213 m` | `0.186 m` |
| Erro médio de posição | `0.159 m` | `0.155 m` |
| Erro final de posição | `0.023 m` | `0.279 m` |
| Erro máximo de posição | `0.445 m` | `0.430 m` |
| Desvio padrão do erro (estabilidade) | `0.141 m` | `0.103 m` |
| Erro de orientação (Yaw) médio | `0.65°` | `1.06°` |

### Conclusão

O Gmapping gerou o mapa com paredes mais regulares e menos obstáculos falsos, sendo o melhor mapa do ponto de vista estrutural. Essa diferença de qualidade do mapa se mantém independente da execução.

Na localização com o AMCL, os dois mapas levaram a resultados próximos nesta simulação. O Hector teve RMSE e desvio padrão um pouco menores (0.186 m e 0.103 m), enquanto o Gmapping teve erro final e erro de orientação menores (0.023 m e 0.65°). Nos dois casos a estimativa acompanhou o Ground Truth ao longo de quase todo o percurso. Ou seja, no ambiente simulado a localização ficou equivalente entre os dois mapas, sem um vencedor claro.

Vale notar que o AMCL é um filtro de partículas com componente aleatória, e a trajetória percorrida muda a cada execução, então o RMSE de uma única run varia entre as rodadas. A comparação estável entre os métodos está na qualidade do mapa, em que o Gmapping leva vantagem.

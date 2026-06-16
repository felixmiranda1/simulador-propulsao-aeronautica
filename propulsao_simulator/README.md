# Simulador de Desempenho de Motores Aeronauticos

Este projeto implementa um simulador generico, modular e validavel para motores `turbofan`, `turbojet`, `ramjet` e `turboprop`, seguindo a ordem fisica do roteiro do trabalho de Propulsao Aeronautica AC-701 / PEE T34.

O foco desta entrega e a infraestrutura do simulador. Os Exercicios 1 e 2 nao sao resolvidos aqui.

## Objetivo

- Simular ponto de projeto e fora do ponto de projeto.
- Organizar o codigo para uso local e em Google Colab.
- Preservar estados intermediarios para validacao passo a passo.
- Deixar as correcoes off-design explicitadas e centralizadas.

## Motores implementados

- `turbofan`
- `turbojet`
- `ramjet`
- `turboprop`

## Como rodar no Colab

1. Envie a pasta `propulsao_simulator/` para o ambiente do Colab.
2. Abra `main_demo.ipynb`.
3. Rode a celula de instalacao opcional, se necessario:

```python
!pip install pandas matplotlib
```

4. Execute as secoes do notebook na ordem apresentada.

## Como rodar localmente

Dentro da pasta [propulsao_simulator](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator>):

```bash
python3 -m unittest discover -s tests
python3 examples/example_design_turbofan.py
python3 examples/example_off_design_turbofan.py
python3 examples/example_turboprop.py
```

## Estrutura do codigo

- [propulsao/__init__.py](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator/propulsao/__init__.py>): interface publica do pacote
- [propulsao/constants.py](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator/propulsao/constants.py>): constantes e conversoes
- [propulsao/types.py](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator/propulsao/types.py>): dataclasses de entrada
- [propulsao/atmosphere.py](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator/propulsao/atmosphere.py>): velocidade do som, atmosfera ISA e correcoes
- [propulsao/gas_dynamics.py](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator/propulsao/gas_dynamics.py>): relacoes termodinamicas
- [propulsao/components.py](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator/propulsao/components.py>): componentes isolados
- [propulsao/off_design.py](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator/propulsao/off_design.py>): correcoes fora do ponto
- [propulsao/jet_engine.py](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator/propulsao/jet_engine.py>): simulacao de motores a jato
- [propulsao/turboprop.py](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator/propulsao/turboprop.py>): simulacao de turbo-helice
- [propulsao/validation.py](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator/propulsao/validation.py>): validacao e impressao passo a passo
- [propulsao/plots.py](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator/propulsao/plots.py>): graficos genericos

## Unidades usadas

Internamente o simulador trabalha em SI:

- temperatura em `K`
- pressao em `Pa`
- velocidade em `m/s`
- vazao massica em `kg/s`
- calor especifico em `J/(kg.K)`
- poder calorifico em `J/kg`
- potencia em `W`
- empuxo em `N`
- razoes de pressao adimensionais
- eficiencias adimensionais
- `N1` e `N2` em fracao entre `0` e `1`

## Como inserir um novo motor

1. Crie ou reutilize um conjunto de parametros em `types.py`.
2. Monte a sequencia de componentes apropriada em um novo modulo ou em uma nova funcao de simulacao.
3. Reaproveite funcoes de [components.py](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator/propulsao/components.py>) e [off_design.py](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator/propulsao/off_design.py>).
4. Adicione um exemplo e um teste minimo.

## Simulacao no ponto de projeto

```python
from propulsao import (
    FlightCondition,
    GasProperties,
    ComponentEfficiencies,
    JetEngineDesignParams,
    simulate_jet_engine_design,
)
```

Monte os parametros, defina a condicao de voo e chame `simulate_jet_engine_design(...)` ou `simulate_turboprop_design(...)`.

## Simulacao fora do ponto de projeto

Use `simulate_jet_engine_off_design(...)`, `simulate_turboprop_off_design(...)` e as funcoes de varredura por `N2`.

As correcoes polinomiais do roteiro foram centralizadas em [off_design.py](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator/propulsao/off_design.py>). Para garantir reproducao do ponto nominal, os polinomios sao normalizados para que o fator valha exatamente `1` em `N = 1`.

## Validacao contra exemplos

O modulo [validation.py](</Users/felixmiranda/PEE - ITA/Propulsão/propulsao_simulator/propulsao/validation.py>) oferece:

- `validate_against_reference(result, reference_values, tolerance=...)`
- `print_step_by_step(result)`

Os valores de referencia dos exemplos 2.1, 2.2, 2.3, 7.1, 7.2 e 7.3 devem ser inseridos quando estiverem disponiveis.

## O que ainda falta calibrar ou conferir

- Conferencia final dos polinomios off-design diretamente contra o PDF original, caso se queira uma reproducao numerica identica a um material rasterizado.
- Insercao dos valores de referencia oficiais dos exemplos para validacao completa.
- Calibracao especifica do turbo-helice para o caso do fabricante, sem ainda resolver o exercicio.

## Limitacoes e cuidados

- Modelo unidimensional simplificado.
- Dependencia das equacoes e correcoes fornecidas no roteiro.
- Necessidade de manter consistencia de unidades.
- Atencao ao valor do poder calorifico no enunciado do turbo-helice: aparece `4500 kJ/kg`, enquanto o valor tipico e o usado em outros pontos do trabalho e `45000 kJ/kg`.
- Necessidade de conferir os polinomios de correcao fora do ponto de projeto diretamente no material fonte, se a avaliacao exigir reproducao identica ao arredondamento do PDF.
- A formula de empuxo da helice `T = eta_pr * Pot_g / u` e singular para `u = 0`. O simulador nao esconde isso: para operacao estatica, e necessario informar uma velocidade propulsiva equivalente de calibracao ou trabalhar diretamente com potencia.

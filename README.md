# Otimização de anúncios em aplicativos móveis

Aplicação interativa em **Streamlit** baseada no problema de monetização do jogo **Doom & Destiny**, apresentado no artigo *On the monetization of mobile apps*.

## O que o programa faz

- permite escolher entre o cenário baseado em anúncios (Equação 4) e o cenário baseado na versão paga (Equação 5);
- permite analisar `γ`, `p`, `k`, `ε` ou `δ`, mantendo as outras variáveis congeladas;
- calcula simbolicamente a primeira e a segunda derivadas;
- encontra pontos críticos internos;
- classifica máximos e mínimos locais;
- compara pontos críticos com as fronteiras para encontrar máximo e mínimo globais no intervalo;
- aplica uma restrição de experiência `E(γ) = 1 − γ`;
- converte a intensidade normalizada em anúncios por hora para fins didáticos;
- compara a política de Doom & Destiny (um anúncio a cada três minutos) com outras políticas.

## Arquivos

- `app.py`: interface Streamlit;
- `models.py`: equações, variáveis e conversões;
- `optimizer.py`: derivadas, raízes e classificação dos extremos;
- `requirements.txt`: dependências;
- `executar_app.bat`: inicializador para Windows.

## Instalação no Windows

Abra o terminal na pasta do projeto e execute:

```bash
py -m venv .venv
.venv\Scripts\activate
py -m pip install --upgrade pip
pip install -r requirements.txt
```

Depois execute:

```bash
streamlit run app.py
```

Também é possível clicar duas vezes em `executar_app.bat`. Na primeira execução, o arquivo cria o ambiente virtual e instala as dependências.

## Uso durante a apresentação

1. Escolha o cenário de monetização.
2. Selecione a variável a ser analisada.
3. Informe os valores das quatro variáveis congeladas.
4. Defina o intervalo.
5. Observe o gráfico do lucro, as derivadas e a classificação dos extremos.
6. Troque a variável livre para demonstrar como o comportamento muda.
7. Na aba Doom & Destiny, compare a frequência original com o máximo matemático e com a recomendação restrita pela experiência.

## Observações matemáticas

O programa trabalha em intervalos fechados. Portanto, o máximo e o mínimo globais podem aparecer em um ponto crítico interno ou em uma das fronteiras. Algumas variáveis podem produzir uma função linear depois que as demais são congeladas; nesse caso, não existe ponto crítico interno e os extremos ocorrem nas fronteiras.

Os valores são normalizados e a conversão para anúncios por hora é didática. Uma aplicação comercial real exigiria dados observados do aplicativo.

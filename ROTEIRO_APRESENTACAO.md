# 📐 Roteiro de Apresentação — Cálculo I
## Tema: Otimização de Problemas de Lucro e Custo utilizando Derivadas

---

## Visão Geral

A apresentação segue o fluxo do aplicativo interativo.
A tela do computador ficará projetada e cada integrante apresenta uma parte,
rolando a página conforme fala.

**Duração estimada:** 15–20 minutos  
**Material necessário:** Notebook com o aplicativo rodando (`streamlit run app.py`)

**Notação usada:**
- **L(x)** = Função de Lucro
- **x** = Intensidade de anúncios (de 0 a 1)
- **L'(x)** = Primeira derivada (taxa de variação do lucro)
- **L''(x)** = Segunda derivada (concavidade)
- **x*** = Ponto crítico (onde L'(x) = 0)

---

## 👤 Integrante 1 — Introdução e o Problema (≈ 5 min)

### O que apresentar:
A parte **inicial** da tela — a contextualização e o Passo 1.

### Roteiro sugerido:

1. **Abrir a apresentação** e ler o título do trabalho na tela.

2. **Explicar o problema real:**
   > "Imaginem que vocês são donos de um jogo de celular. O jogo tem uma versão gratuita
   > com propagandas e uma versão paga sem propagandas. A pergunta é:
   > quantos anúncios por hora devemos colocar para ganhar o máximo de dinheiro possível?
   > Se colocarmos poucos, ganhamos pouco. Se colocarmos muitos, o jogador desiste.
   > Existe um ponto ideal — e é isso que o Cálculo resolve."

3. **Mostrar a tabela** (Versão Gratuita vs Paga) na tela.

4. **Explicar x (intensidade de anúncios):**
   > "Usamos a variável x, um número de 0 a 1, para representar a intensidade de anúncios.
   > Zero é nenhum anúncio, 1 seria o máximo absoluto."

5. **Mostrar a fórmula do lucro** L(x) na tela e explicar:
   > "Essa é a função L(x) que modela o lucro total do desenvolvedor.
   > L é o lucro e x é a intensidade dos anúncios.
   > Ela foi obtida a partir de um estudo econômico real sobre o jogo Doom & Destiny."

6. **Interagir com o slider** (barra de intensidade de anúncios) e mostrar à turma
   como o ponto vermelho se move na curva de lucro:
   > "Vejam que se eu coloco poucos anúncios, o lucro é baixo.
   > Se coloco muito, o lucro cai também. Tem um pico ali no meio...
   > Mas onde exatamente? É isso que o próximo integrante vai explicar."

### Dica:
Deixe o slider num valor baixo (tipo 0.15) para que a turma veja claramente
que o chute está longe do ótimo. Isso cria a curiosidade para o Passo 2.

---

## 👤 Integrante 2 — O Método Matemático: Derivadas (≈ 7 min)

### O que apresentar:
Os Passos 2 e 3 — Primeira e Segunda Derivada.

**Essa é a parte mais importante para a nota.** O professor quer ver que vocês
entendem o conceito de derivada aplicado à otimização.

### Roteiro sugerido:

1. **Rolar até o Passo 2** e explicar o conceito de derivada:
   > "Olhar o gráfico e tentar chutar onde é o pico não é um método confiável.
   > O Cálculo nos dá uma ferramenta precisa: a Primeira Derivada.
   > A derivada L'(x) mede a taxa de variação — ou seja, ela diz se o lucro está
   > subindo ou caindo em cada ponto."

2. **Apontar para as caixas de conceito** (lado esquerdo e direito da tela):
   > "Quando L'(x) é positiva, o lucro está crescendo.
   > Quando L'(x) é negativa, está caindo.
   > E no exato ponto onde o lucro para de crescer e começa a cair,
   > L'(x) é ZERO. Esse ponto chamamos de ponto crítico."

3. **Mostrar a fórmula da derivada** na tela:
   > "Essa é a derivada L'(x) que o programa calculou.
   > Igualamos ela a zero e resolvemos para achar x."

4. **Mostrar o gráfico da derivada** e explicar as cores:
   > "A região verde mostra onde L'(x) é positiva — lucro crescendo.
   > A região vermelha mostra onde L'(x) é negativa — lucro caindo.
   > E o ponto vermelho ali é exatamente onde L'(x) cruza o zero.
   > Esse é o nosso ponto crítico!"

5. **Rolar até o Passo 3** (Segunda Derivada):
   > "Mas só achar um ponto onde L'(x) é zero não basta.
   > Pode ser um máximo ou um mínimo. Precisamos confirmar.
   > Pra isso usamos o teste da segunda derivada, L''(x)."

6. **Explicar a regra:**
   > "Se L''(x*) for negativa, a curva é côncava para baixo — parece uma montanha — então é MÁXIMO.
   > Se for positiva, é côncava pra cima — parece um vale — seria mínimo."

7. **Apontar para o gráfico da 2ª derivada** e o valor calculado:
   > "Vejam: o programa calculou L''(x*) e o resultado deu negativo.
   > Portanto, confirmamos: esse ponto é um MÁXIMO do lucro."

### Dica:
Se o professor perguntar "por que a segunda derivada confirma?",
explique que L''(x) mede a **concavidade** (se a curva "abre pra cima ou pra baixo").
Se necessário, desenhe rapidamente no quadro uma parábola de cabeça para baixo
e mostre que a derivada segunda é negativa.

---

## 👤 Integrante 3 — Resultado Final e Conclusão (≈ 5 min)

### O que apresentar:
O Passo 4 — Resultado, interpretação no mundo real e comparação com o jogo.

### Roteiro sugerido:

1. **Rolar até o Passo 4** e mostrar a tabela resumo:
   > "Vamos recapitular o processo completo:
   > Primeiro modelamos a função de lucro L(x).
   > Depois calculamos L'(x) e igualamos a zero para achar o ponto crítico x*.
   > Então usamos L''(x*) para confirmar que é um máximo.
   > E o resultado é esse aqui."

2. **Mostrar o resultado verde na tela** (a caixa com o resultado final):
   > "O lucro é maximizado quando x é igual a [valor].
   > Em termos práticos, isso significa colocar [X] anúncios por hora,
   > ou seja, um anúncio a cada [Y] minutos."

3. **Mostrar a comparação lado a lado:**
   > "Olhem que interessante: o Doom & Destiny original usa 1 anúncio a cada 3 minutos.
   > O nosso cálculo sugere [resultado].
   > Com a otimização usando derivadas, o lucro seria [X]% diferente."

4. **Conclusão:**
   > "Esse exemplo mostra como o Cálculo Diferencial tem aplicação direta
   > em problemas reais de negócios. Usar derivadas para otimização
   > é algo que empresas de tecnologia fazem o tempo todo:
   > encontrar o ponto ideal que maximiza lucro, minimiza custo,
   > ou equilibra variáveis conflitantes.
   > O método é sempre o mesmo: modelar a função, derivar, igualar a zero, e testar com a segunda derivada."

5. **Abrir para perguntas da turma.**

### Dica:
Se alguém perguntar "mas isso funciona com qualquer função?", responda:
> "Sim! O método funciona para qualquer função diferenciável.
> O processo é sempre o mesmo: derivar, igualar a zero, e testar a segunda derivada.
> Neste trabalho usamos uma função de lucro, mas poderia ser custo de produção,
> receita, ou qualquer grandeza que queremos otimizar."

---

## 🎯 Dicas Gerais para a Apresentação

| Dica | Detalhes |
|------|----------|
| **Não leiam da tela** | Usem a tela como apoio visual, mas expliquem com as próprias palavras |
| **Interajam com o slider** | Quando o Integrante 1 estiver apresentando, mova o controle e mostre a curva mudando em tempo real |
| **Foquem no conceito** | O professor quer saber se vocês entendem POR QUE a derivada encontra o máximo, não o código em si |
| **Se der erro** | Se o programa travar, expliquem o conceito no quadro: "L'(x) = 0 → ponto crítico → L''(x) < 0 → máximo" |

## ⚡ Como rodar o aplicativo

Antes da apresentação, abra o terminal na pasta do projeto e execute:

```
streamlit run app.py
```

Ou clique duas vezes no arquivo `executar_app.bat`.

O aplicativo vai abrir no navegador. Use a tela do projetor para mostrar à turma.

---

*Boa apresentação!* 🎓
